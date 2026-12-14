# -*- coding: utf-8 -*-
"""
Comparador de versiones — Sobrecostos (SC), C.Frec y RCO
=========================================================

Compara dos versiones (v1 = anterior, v2 = nueva) de:
  - SC    : Sobrecostos_energia_AAMM.csv
  - Cfrec : Pagos_SC_Cfrec_AAMM.csv
  - RCO   : Remuneracion_CO_AAMM.csv

Para cada bloque (fecha-hora + cuarto de hora + configuración + unidad) indica si es
nuevo, eliminado o modificado, cuánto cambió el monto y POR QUÉ: separa el efecto
de cada variable (CMg, CV, generación, dólar, FD, MRE, CVd...) y lista todas las
columnas que cambiaron (consigna, tipo, excepción, flags de servicio, etc.).

Salida: un Excel con una hoja "Resumen" y una hoja por comparación.

Uso: ejecutar el script; se abre una ventana para elegir las carpetas/archivos.
"""

import json
import os
import queue
import re
import socket
import subprocess
import sys
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

# =============================================================================
# PARÁMETROS
# =============================================================================
TOL_MONTO = 1.0        # CLP: diferencias menores se consideran "sin cambio"
TOL_REL = 1e-9         # tolerancia relativa para variables numéricas
TOL_ABS = 1e-6         # tolerancia absoluta para variables numéricas

# Archivos y su patrón de búsqueda automática dentro de la carpeta de cada versión
COMPARACIONES = {
    "SC": {
        "titulo": "Sobrecostos energía (SC)",
        "patron": r"^Sobrecostos_energia_\d{4}.*\.csv$",
        "valor": "Sobrecosto",
    },
    "Cfrec": {
        "titulo": "Sobrecostos control de frecuencia (Pagos_SC_Cfrec)",
        "patron": r"^Pagos_SC_Cfrec_\d{4}.*\.csv$",
        "valor": "Sobrecosto",
    },
    "RCO": {
        "titulo": "Costo de oportunidad (Remuneracion_CO)",
        "patron": r"^Remuneracion_CO_\d{4}.*\.csv$",
        "valor": "RCO",
    },
}

# Columnas que identifican un bloque
KEY_CANDIDATAS = ["FECHA_HORA", "CUARTO_HORA", "CONFIGURACION", "UNIDAD GENERADORA"]

# Columnas que no se reportan como "cambio" (son parte de la llave o derivadas de ella)
NO_REPORTAR = {"FECHA_HORA", "CUARTO_HORA", "CONFIGURACION", "UNIDAD GENERADORA",
               "Bloque_15min", "Fecha", "Hora", "__occ"}

# Nombres amigables de las variables
NOMBRES = {
    "CMg[USD/MWh]": "CMg",
    "GENERACION": "Generación",
    "CV": "CV",
    "CVd": "CVd",
    "Dolar": "Dólar",
    "MRE_Total": "MRE",
    "FD_equivalente": "FD equivalente",
    "FD_factor": "FD / descuento",
    "Regla especial": "Excepción",
    "CONSIGNAS": "Consigna",
}

# Columnas que se muestran v1/v2 lado a lado en el detalle
COLS_DETALLE = {
    "SC": ["CONSIGNAS", "Tipo", "Regla especial", "GENERACION", "CV", "CMg[USD/MWh]", "Dolar",
           "MT Bloque"],
    "Cfrec": ["CONSIGNAS", "Tipo", "Regla especial", "GENERACION", "CV", "CMg[USD/MWh]", "Dolar",
              "CPF(+)", "CPF(-)", "CSF(+)", "CSF(-)", "CTF(+)", "CTF(-)", "Sobrecosto_SinFD"],
    "RCO": ["CONSIGNAS", "Tipo", "Regla especial", "GENERACION", "CV", "CVd", "CMg[USD/MWh]",
            "Dolar", "MRE_Total", "EG", "FD_CPF", "FD_CSF", "FD_CTF", "FD_equivalente",
            "Participacion_CPF(+)", "Participacion_CPF(-)", "Participacion_CSF",
            "ID Reemplazo"],
}


# =============================================================================
# FÓRMULAS (para separar el efecto de cada variable)
# =============================================================================
def _num(d, c):
    if c not in d.columns:
        return pd.Series(0.0, index=d.index)
    return pd.to_numeric(d[c], errors="coerce").fillna(0.0)


def formula_sc(d):
    """Sobrecosto = (CV - CMg) * Generación * Dólar."""
    return (d["CV"] - d["CMg[USD/MWh]"]) * d["GENERACION"] * d["Dolar"]


def formula_cfrec(d):
    """Sobrecosto = (CV - CMg) * Generación * Dólar * factor FD/descuento."""
    return (d["CV"] - d["CMg[USD/MWh]"]) * d["GENERACION"] * d["Dolar"] * d["FD_factor"]


def formula_rco(d):
    """RCO = max(MRE*(CMg-CVd)*FDeq*$,0) + max((CV-CVd)*Gen*$*FDeq,0)  (sin CCA para FA)."""
    co = (d["MRE_Total"] * (d["CMg[USD/MWh]"] - d["CVd"]) * d["FD_equivalente"] * d["Dolar"]).clip(lower=0)
    cca = ((d["CV"] - d["CVd"]) * d["GENERACION"] * d["Dolar"] * d["FD_equivalente"]).clip(lower=0)
    out = co + cca * (1 - d["__FA"])
    return out * d["__habil"]


def preparar_vars(d, tipo):
    """Deja en un DataFrame numérico las variables de la fórmula."""
    v = pd.DataFrame(index=d.index)
    for c in ["CV", "CMg[USD/MWh]", "GENERACION", "Dolar"]:
        v[c] = _num(d, c)
    if tipo == "Cfrec":
        sin_fd = _num(d, "Sobrecosto_SinFD")
        con_fd = _num(d, "Sobrecosto")
        v["FD_factor"] = np.where(sin_fd.abs() > 1e-9, con_fd / sin_fd.where(sin_fd.abs() > 1e-9, 1), 1.0)
    if tipo == "RCO":
        for c in ["MRE_Total", "CVd", "FD_equivalente"]:
            v[c] = _num(d, c)
        ug = d.get("UNIDAD GENERADORA", pd.Series("", index=d.index)).astype(str).str.upper()
        v["__FA"] = _num(d, "FA").clip(0, 1)
        hora = pd.to_datetime(d["FECHA_HORA"], errors="coerce").dt.hour
        fuera = ug.eq("NUEVARENCA-FA") & ~hora.between(7, 22)
        v["__habil"] = np.where(fuera, 0.0, 1.0)
    return v


FORMULAS = {
    "SC": (formula_sc, ["CMg[USD/MWh]", "CV", "GENERACION", "Dolar"]),
    "Cfrec": (formula_cfrec, ["CMg[USD/MWh]", "CV", "GENERACION", "Dolar", "FD_factor"]),
    "RCO": (formula_rco, ["CMg[USD/MWh]", "CV", "CVd", "GENERACION", "MRE_Total",
                          "FD_equivalente", "Dolar"]),
}


# =============================================================================
# LECTURA
# =============================================================================
def _inspeccionar_csv(ruta, max_lineas=60):
    """
    Detecta codificación, separador y la fila donde está el encabezado (la que tiene
    FECHA_HORA). Devuelve (encoding, sep, fila_encabezado, columnas) o None si no es una tabla válida.
    """
    with open(ruta, "rb") as f:
        crudo = b"".join(f.readline() for _ in range(max_lineas))
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texto = crudo.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    lineas = texto.splitlines()
    for i, linea in enumerate(lineas):
        if "FECHA_HORA" in linea.upper():
            sep = max([",", ";", "\t", "|"], key=linea.count)
            cols = [c.strip().strip('"') for c in linea.split(sep)]
            return enc, sep, i, cols
    return None


def leer_csv(ruta, log=print):
    t0 = time.time()
    info = _inspeccionar_csv(ruta)
    if info is None:
        raise ValueError(f"{Path(ruta).name}: no se encontró una fila de encabezado con FECHA_HORA "
                         f"en las primeras líneas. ¿Es el archivo correcto?")
    enc, sep, fila, _ = info
    df = pd.read_csv(ruta, low_memory=False, encoding=enc, sep=sep, skiprows=fila)
    df.columns = [str(c).strip() for c in df.columns]
    extra = []
    if fila:
        extra.append(f"saltó {fila} líneas antes del encabezado")
    if sep != ",":
        extra.append(f"separador '{sep}'")
    if enc != "utf-8-sig":
        extra.append(f"codificación {enc}")
    nota = f" [{', '.join(extra)}]" if extra else ""
    log(f"   Leído {Path(ruta).name}: {len(df):,} filas ({time.time() - t0:.1f} s){nota}")
    return df


def preparar_llave(df):
    df = df.copy()
    keys = [c for c in KEY_CANDIDATAS if c in df.columns]
    if "FECHA_HORA" not in keys:
        raise KeyError("El archivo no tiene columna FECHA_HORA.")
    df["FECHA_HORA"] = pd.to_datetime(df["FECHA_HORA"], errors="coerce")
    for c in ["CONFIGURACION", "UNIDAD GENERADORA"]:
        if c in df.columns:
            df[c] = df[c].astype("string").str.strip().fillna("")
    if "CUARTO_HORA" in df.columns:
        df["CUARTO_HORA"] = pd.to_numeric(df["CUARTO_HORA"], errors="coerce").fillna(-1).astype(int)
    # Contador para filas repetidas con la misma llave (p. ej., filas FA duplicadas)
    df["__occ"] = df.groupby(keys, dropna=False).cumcount()
    return df, keys + ["__occ"]


# =============================================================================
# COMPARACIÓN
# =============================================================================
def _iguales(a, b):
    """Compara dos Series elemento a elemento (numérico con tolerancia, texto exacto)."""
    na = pd.to_numeric(a, errors="coerce")
    nb = pd.to_numeric(b, errors="coerce")
    ambos_num = (na.notna() | a.isna()) & (nb.notna() | b.isna()) & (na.notna() | nb.notna())
    num_eq = np.isclose(na.fillna(0), nb.fillna(0), rtol=TOL_REL, atol=TOL_ABS) & (na.isna() == nb.isna())
    sa = a.astype("string").fillna("").str.strip()
    sb = b.astype("string").fillna("").str.strip()
    txt_eq = sa == sb
    return pd.Series(np.where(ambos_num, num_eq, txt_eq), index=a.index)


def _fmt(x):
    if pd.isna(x) or (isinstance(x, str) and x.strip() == ""):
        return "vacío"
    try:
        f = float(x)
        if abs(f) >= 1000:
            return f"{f:,.0f}".replace(",", ".")
        return f"{f:.4g}".replace(".", ",")
    except (TypeError, ValueError):
        return str(x)


def comparar(tipo, ruta_v1, ruta_v2, log=print):
    cfg = COMPARACIONES[tipo]
    col_val = cfg["valor"]
    log(f"▶ {tipo}: {cfg['titulo']}")
    d1, keys = preparar_llave(leer_csv(ruta_v1, log))
    d2, keys2 = preparar_llave(leer_csv(ruta_v2, log))
    keys = [k for k in keys if k in keys2]

    for d in (d1, d2):
        if col_val not in d.columns:
            raise KeyError(f"No existe la columna '{col_val}' en uno de los archivos de {tipo}.")
        d[col_val] = pd.to_numeric(d[col_val], errors="coerce").fillna(0.0)

    m = d1.merge(d2, on=keys, how="outer", suffixes=("_v1", "_v2"), indicator=True)
    m["Estado"] = m["_merge"].map({"left_only": "Eliminada (solo v1)",
                                   "right_only": "Nueva (solo v2)",
                                   "both": "Ambas"}).astype(str)
    m = m.drop(columns="_merge")
    m["Monto v1"] = m[f"{col_val}_v1"].fillna(0.0)
    m["Monto v2"] = m[f"{col_val}_v2"].fillna(0.0)
    m["Diferencia"] = m["Monto v2"] - m["Monto v1"]

    ambas = m["Estado"].eq("Ambas")
    m.loc[ambas & (m["Diferencia"].abs() > TOL_MONTO), "Estado"] = "Modificada"
    m.loc[ambas & (m["Diferencia"].abs() <= TOL_MONTO), "Estado"] = "Sin cambio en monto"

    # ---- Columnas que cambiaron (texto) ----
    comunes = [c for c in d1.columns if c in d2.columns and c not in keys
               and c not in NO_REPORTAR and c != col_val]
    log(f"   Revisando cambios en {len(comunes)} columnas...")
    partes = []
    n_cambios = pd.Series(0, index=m.index)
    for c in comunes:
        a, b = m[f"{c}_v1"], m[f"{c}_v2"]
        dif = ~_iguales(a, b) & m["Estado"].isin(["Modificada", "Sin cambio en monto"])
        if dif.any():
            nombre = NOMBRES.get(c, c)
            txt = pd.Series("", index=m.index)
            txt[dif] = nombre + ": " + a[dif].map(_fmt) + " → " + b[dif].map(_fmt)
            partes.append(txt)
            n_cambios += dif.astype(int)
    if tipo == "Cfrec" and {"Sobrecosto_SinFD_v1", "Sobrecosto_SinFD_v2"} <= set(m.columns):
        # Factor FD/descuento = Sobrecosto / Sobrecosto_SinFD (no es columna del archivo)
        def _factor(con, sin):
            con = pd.to_numeric(con, errors="coerce")
            sin = pd.to_numeric(sin, errors="coerce")
            return (con / sin.where(sin.abs() > 1e-9)).fillna(1.0)
        f1 = _factor(m[f"{col_val}_v1"], m["Sobrecosto_SinFD_v1"])
        f2 = _factor(m[f"{col_val}_v2"], m["Sobrecosto_SinFD_v2"])
        dif = ~np.isclose(f1, f2, rtol=1e-6, atol=1e-6) & m["Estado"].isin(["Modificada", "Sin cambio en monto"])
        if dif.any():
            txt = pd.Series("", index=m.index)
            txt[dif] = "FD / descuento: " + f1[dif].map(_fmt) + " → " + f2[dif].map(_fmt)
            partes.append(txt)
            n_cambios += dif.astype(int)
    if partes:
        cambios = pd.concat(partes, axis=1).apply(lambda r: " | ".join(x for x in r if x), axis=1)
    else:
        cambios = pd.Series("", index=m.index)
    m["Cambios detectados"] = cambios
    m["N° variables cambiadas"] = n_cambios

    # ---- Efecto de cada variable (sustitución una a una desde v1) ----
    formula, drivers = FORMULAS[tipo]
    efectos_cols = []
    idx = m.index[m["Estado"].eq("Modificada")]
    m["Fórmula reproduce"] = ""
    if len(idx):
        sub = m.loc[idx]
        x1 = preparar_vars(sub.rename(columns=lambda c: c[:-3] if c.endswith("_v1") else c), tipo)
        x2 = preparar_vars(sub.rename(columns=lambda c: c[:-3] if c.endswith("_v2") else c), tipo)
        base = formula(x1)
        fin = formula(x2)
        rep = (np.isclose(base, m.loc[idx, "Monto v1"], rtol=1e-4, atol=1.0)
               & np.isclose(fin, m.loc[idx, "Monto v2"], rtol=1e-4, atol=1.0))
        m.loc[idx, "Fórmula reproduce"] = np.where(rep, "Sí", "No")
        suma = pd.Series(0.0, index=idx)
        for dvr in drivers:
            xt = x1.copy()
            xt[dvr] = x2[dvr]
            ef = formula(xt) - base
            col = f"Efecto {NOMBRES.get(dvr, dvr)}"
            m.loc[idx, col] = np.where(rep, ef, np.nan)
            efectos_cols.append(col)
            suma += ef
        m.loc[idx, "Efecto interacción/otros"] = np.where(rep, m.loc[idx, "Diferencia"] - suma, np.nan)
        efectos_cols.append("Efecto interacción/otros")

    # ---- Causa principal ----
    m["Causa principal"] = ""
    if efectos_cols:
        ef = m.loc[idx, efectos_cols].abs()
        con_ef = ef.notna().any(axis=1) & (ef.max(axis=1) > TOL_MONTO)
        causa = ef.idxmax(axis=1).str.replace("Efecto ", "", regex=False)
        m.loc[idx[con_ef], "Causa principal"] = causa[con_ef]
    # Si no hay fórmula que explique, usar la primera columna cambiada relevante
    sin_causa = m["Estado"].eq("Modificada") & m["Causa principal"].eq("")
    prioridad = ["Regla especial", "Tipo", "CONSIGNAS", "ID Reemplazo", "CPF(+)", "CPF(-)", "CSF(+)",
                 "CSF(-)", "CTF(+)", "CTF(-)"]
    for c in prioridad:
        if f"{c}_v1" in m.columns:
            dif = sin_causa & ~_iguales(m[f"{c}_v1"], m[f"{c}_v2"])
            m.loc[dif, "Causa principal"] = NOMBRES.get(c, c)
            sin_causa &= ~dif
    m.loc[sin_causa, "Causa principal"] = np.where(
        m.loc[sin_causa, "Cambios detectados"].ne(""), "Ver cambios detectados", "Sin variable identificada")
    m.loc[m["Estado"].eq("Sin cambio en monto") & m["N° variables cambiadas"].gt(0),
          "Causa principal"] = "Cambio sin efecto en el monto"
    m.loc[m["Estado"].eq("Nueva (solo v2)"), "Causa principal"] = "Bloque solo en v2"
    m.loc[m["Estado"].eq("Eliminada (solo v1)"), "Causa principal"] = "Bloque solo en v1"
    # Cambio de excepción / tipo se reporta aunque la fórmula lo explique
    for c in ["Regla especial", "Tipo"]:
        if f"{c}_v1" in m.columns:
            dif = m["Estado"].eq("Modificada") & ~_iguales(m[f"{c}_v1"], m[f"{c}_v2"])
            m.loc[dif, "Causa principal"] = NOMBRES.get(c, c) + " (" + m.loc[dif, "Causa principal"] + ")"

    # ---- Armar detalle ----
    for c in ["CONFIGURACION", "UNIDAD GENERADORA"]:
        if c not in m.columns:
            m[c] = ""
    m["Fecha"] = m["FECHA_HORA"].dt.date
    m["Hora"] = m["FECHA_HORA"].dt.hour + 1
    cols_key = ["FECHA_HORA", "Fecha", "Hora"] + (["CUARTO_HORA"] if "CUARTO_HORA" in m.columns else []) \
        + ["UNIDAD GENERADORA", "CONFIGURACION"]
    cols_lado = []
    for c in COLS_DETALLE[tipo]:
        if f"{c}_v1" in m.columns:
            cols_lado += [f"{c}_v1", f"{c}_v2"]
    cols_out = cols_key + ["Estado", "Monto v1", "Monto v2", "Diferencia", "Causa principal",
                           "Cambios detectados", "N° variables cambiadas", "Fórmula reproduce"] \
        + efectos_cols + cols_lado
    det = m.loc[~m["Estado"].eq("Sin cambio en monto") | m["N° variables cambiadas"].gt(0), cols_out].copy()
    det["__abs"] = det["Diferencia"].abs()
    det = det.sort_values(["__abs", "FECHA_HORA"], ascending=[False, True]).drop(columns="__abs")

    # ---- Resumen ----
    res = {
        "tipo": tipo,
        "titulo": cfg["titulo"],
        "v1": str(ruta_v1),
        "v2": str(ruta_v2),
        "total_v1": m["Monto v1"].sum(),
        "total_v2": m["Monto v2"].sum(),
        "estados": m["Estado"].value_counts().to_dict(),
        "por_estado_monto": m.groupby("Estado")["Diferencia"].sum().to_dict(),
    }
    if efectos_cols:
        res["efectos"] = m[efectos_cols].sum().to_dict()
        res["efectos"]["(filas nuevas/eliminadas)"] = m.loc[m["Estado"].str.contains("solo"), "Diferencia"].sum()
        res["efectos"]["(fórmula no reproduce)"] = m.loc[m["Fórmula reproduce"].eq("No"), "Diferencia"].sum()
    por_u = m.groupby("UNIDAD GENERADORA").agg(**{"Monto v1": ("Monto v1", "sum"),
                                                  "Monto v2": ("Monto v2", "sum"),
                                                  "Diferencia": ("Diferencia", "sum"),
                                                  "Bloques modificados": ("Estado", lambda s: (s == "Modificada").sum()),
                                                  "Bloques nuevos": ("Estado", lambda s: (s == "Nueva (solo v2)").sum()),
                                                  "Bloques eliminados": ("Estado", lambda s: (s == "Eliminada (solo v1)").sum())})
    if efectos_cols:
        efu = m.groupby("UNIDAD GENERADORA")[efectos_cols].sum()
        por_u["Causa principal"] = efu.abs().idxmax(axis=1).str.replace("Efecto ", "", regex=False)
        sin = efu.abs().max(axis=1) <= TOL_MONTO
        por_u.loc[sin.reindex(por_u.index, fill_value=True), "Causa principal"] = ""
        sol = m[m["Estado"].str.contains("solo")].groupby("UNIDAD GENERADORA")["Diferencia"].sum().abs()
        mod = efu.abs().max(axis=1)
        mayor_sol = (sol.reindex(por_u.index, fill_value=0) > mod.reindex(por_u.index, fill_value=0))
        por_u.loc[mayor_sol & (por_u["Diferencia"].abs() > TOL_MONTO), "Causa principal"] = "Bloques nuevos/eliminados"
    por_u = por_u[por_u["Diferencia"].abs() > TOL_MONTO]
    por_u = por_u.reindex(por_u["Diferencia"].abs().sort_values(ascending=False).index).reset_index()
    res["por_unidad"] = por_u

    log(f"   Total v1: {res['total_v1']:,.0f} | v2: {res['total_v2']:,.0f} | "
        f"Dif: {res['total_v2'] - res['total_v1']:,.0f} | filas con cambios: {len(det):,}")
    return res, det


# =============================================================================
# EXCEL
# =============================================================================
def escribir_excel(resultados, ruta_salida, log=print):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    t0 = time.time()
    wb = Workbook()
    ws = wb.active
    ws.title = "Resumen"
    azul = PatternFill("solid", fgColor="1F4E78")
    blanco_b = Font(bold=True, color="FFFFFF")
    negrita = Font(bold=True)
    FMT_CLP = '#,##0;[Red]-#,##0'

    fila = 1
    ws.cell(fila, 1, "Comparación de versiones").font = Font(bold=True, size=14)
    fila += 1
    ws.cell(fila, 1, f"Generado: {datetime.now():%Y-%m-%d %H:%M}")
    fila += 2

    for res, _ in resultados:
        ws.cell(fila, 1, f"{res['tipo']} — {res['titulo']}").font = Font(bold=True, size=12, color="1F4E78")
        fila += 1
        for etiqueta, valor in [("Archivo v1", res["v1"]), ("Archivo v2", res["v2"])]:
            ws.cell(fila, 1, etiqueta).font = negrita
            ws.cell(fila, 2, valor)
            fila += 1
        dif = res["total_v2"] - res["total_v1"]
        pct = dif / res["total_v1"] if res["total_v1"] else np.nan
        for etiqueta, valor, fmt in [("Total v1 [CLP]", res["total_v1"], FMT_CLP),
                                     ("Total v2 [CLP]", res["total_v2"], FMT_CLP),
                                     ("Diferencia [CLP]", dif, FMT_CLP),
                                     ("Diferencia %", pct, "0.00%")]:
            ws.cell(fila, 1, etiqueta).font = negrita
            c = ws.cell(fila, 2, None if pd.isna(valor) else float(valor))
            c.number_format = fmt
            fila += 1
        fila += 1

        # Bloques por estado
        ws.cell(fila, 1, "Estado").font = blanco_b
        ws.cell(fila, 2, "N° bloques").font = blanco_b
        ws.cell(fila, 3, "Diferencia [CLP]").font = blanco_b
        for k in range(1, 4):
            ws.cell(fila, k).fill = azul
        fila += 1
        for est, n in sorted(res["estados"].items()):
            ws.cell(fila, 1, est)
            ws.cell(fila, 2, int(n))
            c = ws.cell(fila, 3, float(res["por_estado_monto"].get(est, 0.0)))
            c.number_format = FMT_CLP
            fila += 1
        fila += 1

        # Efectos por variable
        if res.get("efectos"):
            ws.cell(fila, 1, "Explicación de la diferencia").font = blanco_b
            ws.cell(fila, 2, "Efecto [CLP]").font = blanco_b
            for k in range(1, 3):
                ws.cell(fila, k).fill = azul
            fila += 1
            for k, v in res["efectos"].items():
                if abs(v) < TOL_MONTO:
                    continue
                ws.cell(fila, 1, k.replace("Efecto ", ""))
                c = ws.cell(fila, 2, float(v))
                c.number_format = FMT_CLP
                fila += 1
            fila += 1

        # Por unidad
        pu = res["por_unidad"]
        ws.cell(fila, 1, f"Diferencia por unidad ({len(pu)} unidades con cambios)").font = negrita
        fila += 1
        for j, col in enumerate(pu.columns, start=1):
            c = ws.cell(fila, j, col)
            c.font = blanco_b
            c.fill = azul
        fila += 1
        for row in pu.itertuples(index=False):
            for j, v in enumerate(row, start=1):
                c = ws.cell(fila, j, v if not isinstance(v, (np.floating, np.integer)) else v.item())
                if pu.columns[j - 1] in ("Monto v1", "Monto v2", "Diferencia"):
                    c.number_format = FMT_CLP
            fila += 1
        fila += 2

    for col, ancho in zip("ABCDEFGHI", [34, 60, 18, 18, 16, 16, 16, 22, 10]):
        ws.column_dimensions[col].width = ancho

    # Hojas de detalle
    for res, det in resultados:
        wsd = wb.create_sheet(res["tipo"])
        cols = list(det.columns)
        wsd.append(cols)
        for j in range(1, len(cols) + 1):
            c = wsd.cell(1, j)
            c.font = blanco_b
            c.fill = azul
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for row in det.itertuples(index=False, name=None):
            wsd.append([None if (isinstance(v, float) and np.isnan(v)) or v is pd.NaT or v is pd.NA
                        else (v.item() if isinstance(v, (np.floating, np.integer)) else
                              (v.to_pydatetime() if isinstance(v, pd.Timestamp) else v))
                        for v in row])
        n = len(det) + 1
        for j, col in enumerate(cols, start=1):
            letra = get_column_letter(j)
            if col in ("Monto v1", "Monto v2", "Diferencia") or col.startswith("Efecto"):
                for r in range(2, n + 1):
                    wsd.cell(r, j).number_format = FMT_CLP
                wsd.column_dimensions[letra].width = 15
            elif col == "Cambios detectados":
                wsd.column_dimensions[letra].width = 70
            elif col == "FECHA_HORA":
                for r in range(2, n + 1):
                    wsd.cell(r, j).number_format = "yyyy-mm-dd hh:mm"
                wsd.column_dimensions[letra].width = 17
            elif col in ("UNIDAD GENERADORA", "CONFIGURACION", "Causa principal", "Estado"):
                wsd.column_dimensions[letra].width = 24
            else:
                wsd.column_dimensions[letra].width = 12
            if col.endswith("_v2"):
                for r in range(1, 2):
                    wsd.cell(r, j).fill = PatternFill("solid", fgColor="2E75B6")
        wsd.row_dimensions[1].height = 32
        wsd.freeze_panes = "H2"
        wsd.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{n}"
        log(f"   Hoja {res['tipo']}: {len(det):,} filas")

    wb.save(ruta_salida)
    log(f"✔ Excel guardado en {time.time() - t0:.1f} s: {ruta_salida}")


# =============================================================================
# CONFIG Y UTILIDADES DE VENTANA
# =============================================================================
CONFIG_PATH = Path(__file__).with_name("config_comparador.json")


def get_usuario():
    usuario = os.environ.get("USERNAME") or os.environ.get("USER") or "desconocido"
    return f"{socket.gethostname()}_{usuario}"


def leer_config():
    try:
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f).get(get_usuario(), {})
    except Exception:
        pass
    return {}


def guardar_config(data):
    try:
        todo = {}
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                todo = json.load(f)
        todo.setdefault(get_usuario(), {}).update(data)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(todo, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def abrir_en_explorador(ruta, es_archivo=False):
    p = Path(ruta)
    if not p.exists():
        return
    carpeta = p.parent if es_archivo else p
    if sys.platform == "win32":
        subprocess.Popen(["explorer", str(carpeta)])
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(carpeta)])
    else:
        subprocess.Popen(["xdg-open", str(carpeta)])


def buscar_archivo(carpeta, patron_regex, col_valor=None):
    """
    Busca el archivo que calza con el patrón. Si hay varios, prefiere:
      1) los que tienen una tabla con FECHA_HORA (y la columna de monto),
      2) el nombre más simple (sin sufijos como _resumen, _copia),
      3) el más reciente.
    """
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        return None
    patron = re.compile(patron_regex, re.IGNORECASE)
    cand = [f for f in carpeta.iterdir() if f.is_file() and patron.search(f.name)
            and not f.name.startswith("~$")]
    if not cand:
        return None

    def puntaje(f):
        try:
            info = _inspeccionar_csv(f, max_lineas=20)
        except Exception:
            info = None
        valido = info is not None and (col_valor is None or col_valor in info[3])
        return (1 if valido else 0, -len(f.stem), f.stat().st_mtime)

    cand.sort(key=puntaje, reverse=True)
    return cand[0]


def fmt_tiempo(seg):
    m, s = divmod(int(seg), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


# =============================================================================
# VENTANA
# =============================================================================
def main():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    cfg = leer_config()
    root = tk.Tk()
    root.title("Comparador de versiones — SC / C.Frec / RCO")
    root.geometry("1000x760")

    # Botones fijos abajo
    frame_btns = tk.Frame(root)
    frame_btns.pack(side="bottom", fill="x", pady=8)

    canvas = tk.Canvas(root, borderwidth=0, highlightthickness=0)
    scroll = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    cont = tk.Frame(canvas)
    win = canvas.create_window((0, 0), window=cont, anchor="nw")

    def _ajustar(_=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfig(win, width=canvas.winfo_width())
    cont.bind("<Configure>", _ajustar)
    canvas.bind("<Configure>", _ajustar)
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))

    def color(lbl, valor, es_archivo):
        if not valor or valor.startswith("["):
            lbl.config(fg="red" if valor else "gray")
        elif (es_archivo and Path(valor).is_file()) or (not es_archivo and Path(valor).is_dir()):
            lbl.config(fg="blue")
        else:
            lbl.config(fg="red")

    # ---------------- Carpetas de versión ----------------
    vars_carpeta = {}
    labels = {}
    fr_carp = tk.LabelFrame(cont, text="Carpetas de cada versión (busca los 3 archivos automáticamente)",
                            padx=10, pady=6)
    fr_carp.pack(fill="x", padx=20, pady=(10, 4))

    def selector_carpeta(parent, ver):
        fila = tk.Frame(parent)
        fila.pack(fill="x", pady=2)
        tk.Label(fila, text=f"Carpeta {ver}:", width=12, anchor="w",
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        var = tk.StringVar(value=cfg.get(f"carpeta_{ver}", ""))
        lbl = tk.Label(fila, textvariable=var, anchor="w", cursor="hand2", font=("Segoe UI", 9))
        lbl.pack(side="left", fill="x", expand=True)
        lbl.bind("<Button-1>", lambda e: abrir_en_explorador(var.get()) if var.get() else None)

        def sel():
            ini = var.get() if var.get() and Path(var.get()).is_dir() else ""
            r = filedialog.askdirectory(title=f"Carpeta de la versión {ver}", initialdir=ini)
            if r:
                var.set(r)
                guardar_config({f"carpeta_{ver}": r})
                color(lbl, r, False)
                autodetectar(ver)
        tk.Button(fila, text="Examinar", command=sel).pack(side="right")
        vars_carpeta[ver] = var
        labels[f"carpeta_{ver}"] = lbl
        color(lbl, var.get(), False)

    selector_carpeta(fr_carp, "v1")
    selector_carpeta(fr_carp, "v2")

    # ---------------- Slots ----------------
    vars_arch = {}
    vars_activo = {}

    def selector_archivo(parent, tipo, ver):
        fila = tk.Frame(parent)
        fila.pack(fill="x", pady=1)
        tk.Label(fila, text=f"{ver}:", width=4, anchor="w").pack(side="left")
        var = tk.StringVar(value=cfg.get(f"{tipo}_{ver}", ""))
        lbl = tk.Label(fila, textvariable=var, anchor="w", cursor="hand2", font=("Segoe UI", 9))
        lbl.pack(side="left", fill="x", expand=True)
        lbl.bind("<Button-1>", lambda e: abrir_en_explorador(var.get(), True) if var.get() else None)

        def sel():
            ini = var.get()
            ini = str(Path(ini).parent) if ini and Path(ini).exists() else vars_carpeta[ver].get()
            r = filedialog.askopenfilename(title=f"{tipo} {ver}", initialdir=ini,
                                           filetypes=[("CSV", "*.csv"), ("Todos", "*.*")])
            if r:
                var.set(r)
                guardar_config({f"{tipo}_{ver}": r})
                color(lbl, r, True)
        tk.Button(fila, text="Examinar", command=sel).pack(side="right")
        vars_arch[(tipo, ver)] = var
        labels[(tipo, ver)] = lbl
        color(lbl, var.get(), True)

    for tipo, c in COMPARACIONES.items():
        fr = tk.LabelFrame(cont, text=f"{tipo} — {c['titulo']}", padx=10, pady=6)
        fr.pack(fill="x", padx=20, pady=4)
        var_act = tk.BooleanVar(value=cfg.get(f"activo_{tipo}", True))
        vars_activo[tipo] = var_act
        tk.Checkbutton(fr, text="Comparar", variable=var_act,
                       command=lambda t=tipo, v=var_act: guardar_config({f"activo_{t}": v.get()})
                       ).pack(anchor="w")
        selector_archivo(fr, tipo, "v1")
        selector_archivo(fr, tipo, "v2")

    def autodetectar(ver):
        carpeta = vars_carpeta[ver].get()
        if not carpeta or not Path(carpeta).is_dir():
            return
        for tipo, c in COMPARACIONES.items():
            f = buscar_archivo(carpeta, c["patron"], c["valor"])
            val = str(f) if f else "[no encontrado en la carpeta]"
            vars_arch[(tipo, ver)].set(val)
            color(labels[(tipo, ver)], val, True)
            if f:
                guardar_config({f"{tipo}_{ver}": val})

    # ---------------- Salida ----------------
    fr_sal = tk.LabelFrame(cont, text="Carpeta de salida (vacío = carpeta v2)", padx=10, pady=6)
    fr_sal.pack(fill="x", padx=20, pady=4)
    var_sal = tk.StringVar(value=cfg.get("salida", ""))
    lbl_sal = tk.Label(fr_sal, textvariable=var_sal, anchor="w", cursor="hand2", font=("Segoe UI", 9))
    lbl_sal.pack(side="left", fill="x", expand=True)
    lbl_sal.bind("<Button-1>", lambda e: abrir_en_explorador(var_sal.get()) if var_sal.get() else None)

    def sel_sal():
        r = filedialog.askdirectory(title="Carpeta de salida", initialdir=var_sal.get() or "")
        if r:
            var_sal.set(r)
            guardar_config({"salida": r})
            color(lbl_sal, r, False)
    tk.Button(fr_sal, text="Examinar", command=sel_sal).pack(side="right")
    color(lbl_sal, var_sal.get(), False)

    # ---------------- Progreso ----------------
    var_estado = tk.StringVar(value="Listo")
    var_tiempo = tk.StringVar(value="00:00:00")
    tk.Label(cont, textvariable=var_estado, anchor="w").pack(fill="x", padx=20, pady=(8, 0))
    tk.Label(cont, textvariable=var_tiempo, font=("Consolas", 10, "bold"), fg="#2d7a2d").pack()
    progress = ttk.Progressbar(cont, mode="determinate", length=400)
    progress.pack(fill="x", padx=20)
    txt_log = tk.Text(cont, height=12, font=("Consolas", 9))
    txt_log.pack(fill="both", expand=True, padx=20, pady=6)

    cola = queue.Queue()
    estado = {"running": False, "t0": 0.0, "salida": None}

    def log(msg):
        cola.put(("log", str(msg)))

    def procesar_cola():
        try:
            while True:
                tipo_msg, val = cola.get_nowait()
                if tipo_msg == "log":
                    txt_log.insert("end", val + "\n")
                    txt_log.see("end")
                elif tipo_msg == "prog":
                    progress["value"] = val
                elif tipo_msg == "estado":
                    var_estado.set(val)
                elif tipo_msg == "fin":
                    terminar(val)
        except queue.Empty:
            pass
        if estado["running"]:
            var_tiempo.set(fmt_tiempo(time.time() - estado["t0"]))
        root.after(200, procesar_cola)

    def trabajo(tareas, ruta_salida):
        ok = False
        try:
            resultados = []
            n = len(tareas)
            for i, (tipo, r1, r2) in enumerate(tareas):
                cola.put(("estado", f"Comparando {tipo}... ({i + 1}/{n})"))
                resultados.append(comparar(tipo, r1, r2, log))
                cola.put(("prog", (i + 1) / (n + 1) * 100))
            cola.put(("estado", "Escribiendo Excel..."))
            escribir_excel(resultados, ruta_salida, log)
            cola.put(("prog", 100))
            ok = True
        except Exception as e:
            log(f"ERROR: {e}\n{traceback.format_exc()}")
        cola.put(("fin", ok))

    def terminar(ok):
        estado["running"] = False
        btn.config(state="normal", bg="#2d7a2d")
        var_estado.set("Terminado" if ok else "Terminado con errores (ver log)")
        if ok and estado["salida"]:
            if messagebox.askyesno("Listo", f"Comparación guardada en:\n{estado['salida']}\n\n¿Abrir el archivo?"):
                try:
                    os.startfile(estado["salida"])  # Windows
                except AttributeError:
                    abrir_en_explorador(estado["salida"], True)

    def ejecutar():
        tareas = []
        for tipo in COMPARACIONES:
            if not vars_activo[tipo].get():
                continue
            r1, r2 = vars_arch[(tipo, "v1")].get(), vars_arch[(tipo, "v2")].get()
            if not (r1 and Path(r1).is_file() and r2 and Path(r2).is_file()):
                messagebox.showerror("Faltan archivos", f"{tipo}: falta el archivo v1 o v2.")
                return
            tareas.append((tipo, r1, r2))
        if not tareas:
            messagebox.showwarning("Nada que comparar", "Marca al menos una comparación.")
            return
        carpeta_sal = var_sal.get() or str(Path(tareas[0][2]).parent)
        m = re.search(r"_(\d{4})", Path(tareas[0][2]).name)
        periodo = m.group(1) if m else ""
        nombre = f"Comparacion_{periodo}_{'_'.join(t[0] for t in tareas)}_{datetime.now():%Y%m%d_%H%M}.xlsx"
        estado["salida"] = str(Path(carpeta_sal) / nombre)

        txt_log.delete("1.0", "end")
        progress["value"] = 0
        btn.config(state="disabled", bg="#aaaaaa")
        estado["running"] = True
        estado["t0"] = time.time()
        threading.Thread(target=trabajo, args=(tareas, estado["salida"]), daemon=True).start()

    btn = tk.Button(frame_btns, text="Comparar seleccionados", bg="#2d7a2d", fg="white",
                    font=("Segoe UI", 10, "bold"), command=ejecutar)
    btn.pack(side="left", padx=8, expand=True)
    tk.Button(frame_btns, text="Cerrar", command=root.destroy).pack(side="left", padx=8, expand=True)

    root.after(200, procesar_cola)
    root.mainloop()


if __name__ == "__main__":
    main()
