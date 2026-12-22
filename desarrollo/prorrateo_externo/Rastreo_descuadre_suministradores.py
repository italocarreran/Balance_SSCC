# -*- coding: utf-8 -*-
"""
Rastreo del descuadre de plata por Suministrador en el prorrateo (v12), SIN
correr el prorrateo. Solo lee archivos; escribe un único Excel.

Se deja en la misma carpeta que Prorratea_Sobrecostos_CO_modificado_v12.py,
después de correrlo (usa los mismos archivos de entrada y salida):

    python Rastreo_descuadre_suministradores.py

Por qué puede no cuadrar. Lo que paga cada Suministrador sale por DOS caminos:

  9  (9_Pagos_Retiros / hoja PAGO_RETIRO): pago de cada cuarto x columna
     Prorrata del parquet de retiros, medidor por medidor. En v12 además se
     reparte la plata de los medidores del mes anterior que no están en el mes.
  11 (pago_empresas / hojas PAGO_EMPRESAS, "PAGA"): pago de cada cuarto x
     kWh del Suministrador / kWh total del cuarto (Medida_kWh, NO la columna
     Prorrata), y después cruce con "Central Empresa.xlsx" por CONFIGURACION.

El script recalcula los dos caminos por Suministrador y por servicio (Tipo) y
separa la diferencia 9 - 11 en tres partes que suman exacto (A + B + C):

  A. Prorrata vs kWh: la columna Prorrata no es igual a kWh/kWh total del
     cuarto (o no suma 1 en algún cuarto). Mueve plata entre Suministradores y,
     si no suma 1, cambia el total del servicio.
  B. Reparto v12 del mes anterior (solo la 9): 9 del archivo - 9 recalculada.
     Debería ser 0 por Suministrador salvo los que ya no están en el mes.
  C. Cruce con Central Empresa (solo la 11): PAGA del archivo - 11 recalculada.
     Una Central repetida duplica plata; una CONFIGURACION sin Central la pierde.

Y además revisa, por servicio:
  - Pagos de cuartos que no están en el parquet de retiros (se pierden en los
    dos caminos: no cuadran contra el archivo de origen).
  - Tipos que no están en ningún grupo del Excel (no salen en el 4_ ni en
    Pago_Sobrecostos aunque estén en la 9 y en pago_empresas).
  - Suministradores sin fila en coordinados (se caen de la 9 en el cruce).

Hojas del Excel de salida:
  Resumen               totales por servicio en cada paso.
  Por_Suministrador     una fila por Suministrador y servicio con 9, 11 y la
                        diferencia separada en A, B, C. Ordenada por |9 - 11|.
  Cuartos_prorrata      cuartos donde la Prorrata no suma 1 (plata que sobra
                        o falta por servicio).
  Prorrata_vs_kWh       (cuarto, Suministrador) donde Prorrata y kWh difieren,
                        con la plata que mueve. Las 5.000 más grandes.
  Pagos_sin_retiro      pagos de cuartos sin retiros.
  Centrales_repetidas   Central repetida en Central Empresa.xlsx.
  Config_sin_central    CONFIGURACION de pagos sin Central.
  Tipos_fuera_excel     servicios que no salen en las planillas.
  Sum_sin_coordinado    Suministradores sin fila en coordinados.

Septiembre: el cruce usa Bloque_15min tal cual (no corrige el día de cambio
de hora), así que en septiembre algunas cifras pueden correrse.
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd

# =============================================================================
# PARÁMETROS (los mismos del v12)
# =============================================================================
AAMM = "2611"
RET_PARQUET = "retiros_y_prorrata_por_medidor.parquet"
PAGOS_PARQUET = "pagos.parquet"
CSV_PRORRATA_MES_ANTERIOR = f"SAE_{AAMM}_prorrata_mes_anterior.csv"
# La 9 PLABACOM (con el reparto del mes anterior). La 9 real (9_Pagos_Retiros_AAMM.csv)
# no tiene reparto: por Suministrador es igual a la "9 recalculada".
OUT_PAGO_RETIROS_CSV = f"02 Salida/9_Pagos_Retiros_PLABACOM_{AAMM}.csv"
PAGO_EMPRESAS_PARQUET = "pago_empresas.parquet"
CENTRALES_XLSX = "Central Empresa.xlsx"
COORD_XLSX = "coordinados_export_1794528839754.xlsx"
COORD_SHEET = "data"
COORD_USECOLS = "A:D"
SALIDA = f"Rastreo_descuadre_suministradores_{AAMM}.xlsx"

# Tipos que salen en las planillas (TIPO_GRUPOS del script 03 del v12).
TIPOS_EN_EXCEL = {
    "C.Frec", "CO", "CO_ERNC", "BESS", "CPF(+)", "CPF(-)", "CSF(+)", "CSF(-)",
    "CTF(+)", "CTF(-)", "CRA", "REA", "SCMT", "OTRO",
}

TOL_PRORRATA = 1e-6   # tolerancia para "la prorrata suma 1"
TOL_PLATA = 1.0       # pesos: diferencias menores no se listan
MAX_FILAS_DETALLE = 5000
# Los CSV traen textos con comas entre comillas (ej. "HIPERMERCADOS TOTTUS S.A,").
OPC_CSV = "header=true, all_varchar=true, quote='\"', escape='\"'"


def q(nombre):
    return '"' + str(nombre).replace('"', '""') + '"'


def lit(ruta):
    return "'" + str(ruta).replace("'", "''") + "'"


def existe(ruta):
    return bool(str(ruta).strip()) and Path(ruta).exists()


def aviso(msg):
    print(f"⚠️ {msg}", flush=True)


def info(msg):
    print(msg, flush=True)


def columnas(con, sql):
    return list(con.execute(f"DESCRIBE {sql}").fetchdf()["column_name"])


def buscar_col(cols, *nombres):
    por_minus = {c.lower(): c for c in cols}
    for n in nombres:
        if n.lower() in por_minus:
            return por_minus[n.lower()]
    return None


def main():
    for ruta in (RET_PARQUET, PAGOS_PARQUET):
        if not existe(ruta):
            sys.exit(f"No encuentro {ruta}. Deja este script en la carpeta del prorrateo.")
    if AAMM[2:] == "09":
        aviso("Septiembre: se cruza por Bloque_15min sin corregir el cambio de hora.")

    con = duckdb.connect()

    # -------------------------------------------------------------------------
    # 1) Retiros: parquet del mes + prorrata del mes anterior (ventana 0)
    # -------------------------------------------------------------------------
    cols_ret = columnas(con, f"SELECT * FROM read_parquet({lit(RET_PARQUET)})")
    llave = buscar_col(cols_ret, "clave", "medidor")
    sel = (f'CAST("Cuarto de Hora" AS INTEGER) AS qh, CAST(Suministrador AS VARCHAR) AS sumi, '
           f'TRY_CAST(Medida_kWh AS DOUBLE) AS kwh, TRY_CAST(Prorrata AS DOUBLE) AS prorrata, '
           f'CAST({q(llave) if llave else "NULL"} AS VARCHAR) AS clave')
    partes = [f"SELECT {sel}, 'mes' AS origen FROM read_parquet({lit(RET_PARQUET)})"]
    if existe(CSV_PRORRATA_MES_ANTERIOR):
        cols_ant = columnas(con, f"SELECT * FROM read_csv_auto({lit(CSV_PRORRATA_MES_ANTERIOR)}, "
                                 f"{OPC_CSV})")
        llave_ant = buscar_col(cols_ant, "clave", "medidor")
        partes.append(
            f"""SELECT TRY_CAST("Cuarto de Hora" AS INTEGER) AS qh, CAST(Suministrador AS VARCHAR) AS sumi,
                   TRY_CAST(NULLIF(trim(Medida_kWh), '') AS DOUBLE) AS kwh,
                   TRY_CAST(NULLIF(trim(Prorrata), '') AS DOUBLE) AS prorrata,
                   CAST({q(llave_ant) if llave_ant else "NULL"} AS VARCHAR) AS clave, 'mes anterior' AS origen
                FROM read_csv_auto({lit(CSV_PRORRATA_MES_ANTERIOR)}, {OPC_CSV})""")
        info(f"Retiros: {RET_PARQUET} + {CSV_PRORRATA_MES_ANTERIOR}")
    else:
        info(f"Retiros: {RET_PARQUET} (sin prorrata del mes anterior)")
    con.execute("CREATE TEMP TABLE ret AS " + " UNION ALL ".join(partes))

    # -------------------------------------------------------------------------
    # 2) Pagos por cuarto y servicio (mismo filtro del v12: Sobrecosto != 0)
    # -------------------------------------------------------------------------
    cols_pag = columnas(con, f"SELECT * FROM read_parquet({lit(PAGOS_PARQUET)})")
    cfg = buscar_col(cols_pag, "CONFIGURACION")
    con.execute(f"""
    CREATE TEMP TABLE pagos AS
    SELECT TRY_CAST(Bloque_15min AS INTEGER) AS qh, TRIM(CAST(Tipo AS VARCHAR)) AS tipo,
           {f"TRIM(CAST({q(cfg)} AS VARCHAR))" if cfg else "NULL"} AS cfg,
           TRY_CAST(Sobrecosto AS DOUBLE) AS pago
    FROM read_parquet({lit(PAGOS_PARQUET)})
    """)
    con.execute("""
    CREATE TEMP TABLE pagos_ok AS
    SELECT * FROM pagos
    WHERE pago IS NOT NULL AND NOT isnan(pago) AND pago <> 0 AND qh IS NOT NULL AND tipo <> ''
    """)
    con.execute("CREATE TEMP TABLE pago_qh AS SELECT qh, tipo, SUM(pago) AS pago FROM pagos_ok GROUP BY 1, 2")

    # Prorrata por cuarto: suma de Prorrata y kWh total
    con.execute("""
    CREATE TEMP TABLE qh_tot AS
    SELECT qh, SUM(prorrata) AS suma_prorrata, SUM(kwh) AS kwh_total FROM ret GROUP BY 1
    """)
    # Por (cuarto, Suministrador): Prorrata sumada vs kWh / kWh total
    con.execute("""
    CREATE TEMP TABLE qh_sum AS
    SELECT r.qh, r.sumi, SUM(r.prorrata) AS prorrata,
           CASE WHEN t.kwh_total = 0 THEN NULL ELSE SUM(r.kwh) / t.kwh_total END AS parte_kwh
    FROM ret r JOIN qh_tot t USING (qh)
    GROUP BY r.qh, r.sumi, t.kwh_total
    """)

    # -------------------------------------------------------------------------
    # 3) Los dos caminos recalculados por Suministrador y servicio
    # -------------------------------------------------------------------------
    por_sum = con.execute("""
    SELECT s.sumi AS Suministrador, p.tipo AS Tipo,
           SUM(s.prorrata * p.pago)              AS nueve_recalc,
           SUM(COALESCE(s.parte_kwh, 0) * p.pago) AS once_recalc
    FROM qh_sum s JOIN pago_qh p USING (qh)
    GROUP BY 1, 2
    """).fetchdf()

    # 9 del archivo
    nueve_arch = None
    if existe(OUT_PAGO_RETIROS_CSV):
        nueve_arch = con.execute(f"""
        SELECT CAST(Suministrador AS VARCHAR) AS Suministrador, CAST(Tipo_pago AS VARCHAR) AS Tipo,
               SUM(TRY_CAST(pago AS DOUBLE)) AS nueve_archivo
        FROM read_csv_auto({lit(OUT_PAGO_RETIROS_CSV)}, {OPC_CSV})
        GROUP BY 1, 2
        """).fetchdf()
    else:
        aviso(f"No está {OUT_PAGO_RETIROS_CSV}: sin columna '9 archivo'.")

    # 11 del archivo (PAGA y RECIBE)
    once_arch = recibe = None
    if existe(PAGO_EMPRESAS_PARQUET):
        emp = con.execute(f"""
        SELECT CAST(Empresa AS VARCHAR) AS Empresa, CAST(Tipo AS VARCHAR) AS Tipo,
               CAST(transaccion AS VARCHAR) AS transaccion, SUM(pago_prorrateado) AS plata
        FROM read_parquet({lit(PAGO_EMPRESAS_PARQUET)}) GROUP BY 1, 2, 3
        """).fetchdf()
        once_arch = (emp[emp["transaccion"] == "PAGA"]
                     .rename(columns={"Empresa": "Suministrador", "plata": "once_archivo"})
                     .drop(columns="transaccion"))
        recibe = emp[emp["transaccion"] == "RECIBE"].groupby("Tipo")["plata"].sum()
    else:
        aviso(f"No está {PAGO_EMPRESAS_PARQUET}: sin columna '11 archivo'.")

    llaves = ["Suministrador", "Tipo"]
    tabla = por_sum
    if nueve_arch is not None:
        # La 9 sale con el Suministrador recortado (v12: str.strip antes de
        # exportar); la 11 no. Se cruza la 9 por el nombre recortado.
        tabla["_s9"] = tabla["Suministrador"].astype(str).str.strip()
        nueve_arch = nueve_arch.assign(_s9=nueve_arch["Suministrador"].astype(str).str.strip())
        tabla = tabla.merge(nueve_arch.drop(columns="Suministrador"), on=["_s9", "Tipo"], how="outer")
        tabla["Suministrador"] = tabla["Suministrador"].fillna(tabla["_s9"])
        tabla = tabla.drop(columns="_s9")
    if once_arch is not None:
        tabla = tabla.merge(once_arch, on=llaves, how="outer")
    for c in ("nueve_recalc", "once_recalc", "nueve_archivo", "once_archivo"):
        if c not in tabla.columns:
            tabla[c] = float("nan")
    num = ["nueve_recalc", "once_recalc", "nueve_archivo", "once_archivo"]
    hay9, hay11 = nueve_arch is not None, once_arch is not None
    for c, hay in (("nueve_archivo", hay9), ("once_archivo", hay11)):
        if hay:
            tabla[c] = tabla[c].fillna(0.0)
    tabla["nueve_recalc"] = tabla["nueve_recalc"].fillna(0.0)
    tabla["once_recalc"] = tabla["once_recalc"].fillna(0.0)

    nueve = tabla["nueve_archivo"] if hay9 else tabla["nueve_recalc"]
    once = tabla["once_archivo"] if hay11 else tabla["once_recalc"]
    tabla["Diferencia 9 - 11"] = nueve - once
    tabla["A. Prorrata vs kWh"] = tabla["nueve_recalc"] - tabla["once_recalc"]
    tabla["B. Reparto v12 mes anterior (9)"] = (tabla["nueve_archivo"] - tabla["nueve_recalc"]) if hay9 else 0.0
    tabla["C. Cruce Central Empresa (11)"] = -(tabla["once_archivo"] - tabla["once_recalc"]) if hay11 else 0.0
    tabla = tabla.rename(columns={
        "nueve_recalc": "9 recalculada (Prorrata)", "once_recalc": "11 recalculada (kWh)",
        "nueve_archivo": "9 archivo", "once_archivo": "11 PAGA archivo",
    })
    tabla = tabla.reindex(tabla["Diferencia 9 - 11"].abs().sort_values(ascending=False).index)

    # Totales por Suministrador (todos los servicios)
    cols_plata = [c for c in tabla.columns if c not in llaves]
    tot_sum = tabla.groupby("Suministrador", as_index=False)[cols_plata].sum()
    tot_sum.insert(1, "Tipo", "(todos)")
    tot_sum = tot_sum.reindex(tot_sum["Diferencia 9 - 11"].abs().sort_values(ascending=False).index)

    # -------------------------------------------------------------------------
    # 4) Detalles
    # -------------------------------------------------------------------------
    cuartos = con.execute(f"""
    SELECT t.qh AS "Cuarto de Hora", t.suma_prorrata AS "Suma Prorrata", t.kwh_total AS "kWh total",
           p.tipo AS Tipo, p.pago AS "Pago del cuarto",
           p.pago * (COALESCE(t.suma_prorrata, 0) - 1) AS "Plata de más (+) o de menos (-) en la 9"
    FROM qh_tot t JOIN pago_qh p USING (qh)
    WHERE abs(COALESCE(t.suma_prorrata, 0) - 1) > {TOL_PRORRATA}
    ORDER BY abs(p.pago * (COALESCE(t.suma_prorrata, 0) - 1)) DESC
    """).fetchdf()

    prorr_kwh = con.execute(f"""
    SELECT s.qh AS "Cuarto de Hora", s.sumi AS Suministrador, p.tipo AS Tipo,
           s.prorrata AS "Prorrata (9)", s.parte_kwh AS "kWh / kWh total (11)",
           p.pago AS "Pago del cuarto",
           p.pago * (s.prorrata - COALESCE(s.parte_kwh, 0)) AS "Plata 9 - 11"
    FROM qh_sum s JOIN pago_qh p USING (qh)
    WHERE abs(p.pago * (COALESCE(s.prorrata, 0) - COALESCE(s.parte_kwh, 0))) > {TOL_PLATA}
    ORDER BY abs("Plata 9 - 11") DESC
    LIMIT {MAX_FILAS_DETALLE}
    """).fetchdf()

    sin_retiro = con.execute("""
    SELECT p.tipo AS Tipo, COUNT(DISTINCT p.qh) AS "Cuartos", SUM(p.pago) AS "Plata perdida",
           MIN(p.qh) AS "Primer cuarto", MAX(p.qh) AS "Último cuarto"
    FROM pago_qh p LEFT JOIN qh_tot t USING (qh)
    WHERE t.qh IS NULL
    GROUP BY 1 ORDER BY abs(SUM(p.pago)) DESC
    """).fetchdf()

    # Central Empresa (el script 02 del v12 lee la PRIMERA hoja)
    cent_rep = pd.DataFrame(columns=["Central", "Veces"])
    cfg_sin = pd.DataFrame(columns=["CONFIGURACION", "Plata"])
    if existe(CENTRALES_XLSX):
        cent = pd.read_excel(CENTRALES_XLSX, sheet_name=0)
        if "Central" in cent.columns:
            cent["Central"] = cent["Central"].astype(str).str.strip()
            vc = cent["Central"].value_counts()
            cent_rep = vc[vc > 1].rename_axis("Central").reset_index(name="Veces")
            if cfg:
                plata_cfg = con.execute(
                    "SELECT cfg AS CONFIGURACION, tipo AS Tipo, SUM(pago) AS Plata FROM pagos_ok GROUP BY 1, 2"
                ).fetchdf()
                cent_rep = cent_rep.merge(
                    plata_cfg.rename(columns={"CONFIGURACION": "Central"}), on="Central", how="left")
                cent_rep["Plata duplicada"] = cent_rep["Plata"].fillna(0) * (cent_rep["Veces"] - 1)
                cfg_sin = plata_cfg[~plata_cfg["CONFIGURACION"].isin(set(cent["Central"]))]
        else:
            aviso(f"{CENTRALES_XLSX} (primera hoja) no tiene columna 'Central'.")
    else:
        aviso(f"No está {CENTRALES_XLSX}: no reviso centrales.")

    tipos_fuera = con.execute(
        "SELECT tipo AS Tipo, SUM(pago) AS Plata FROM pagos_ok GROUP BY 1 ORDER BY 1").fetchdf()
    tipos_fuera = tipos_fuera[~tipos_fuera["Tipo"].isin(TIPOS_EN_EXCEL)]

    sum_sin_coord = pd.DataFrame(columns=["Suministrador"])
    if existe(COORD_XLSX):
        try:
            coord = pd.read_excel(COORD_XLSX, sheet_name=COORD_SHEET, usecols=COORD_USECOLS)
            coord = coord.rename(columns={"Nombre Corto": "Suministrador"})
            nombres = set(coord["Suministrador"].astype(str).str.strip())
            sums = tot_sum[["Suministrador", "9 recalculada (Prorrata)"]]
            sum_sin_coord = sums[~sums["Suministrador"].astype(str).str.strip().isin(nombres)]
        except Exception as e:  # noqa: BLE001
            aviso(f"No pude leer {COORD_XLSX}: {e}")

    # -------------------------------------------------------------------------
    # 5) Resumen por servicio
    # -------------------------------------------------------------------------
    origen = con.execute("SELECT tipo AS Tipo, SUM(pago) AS v FROM pagos GROUP BY 1").fetchdf()
    resumen = pd.DataFrame({"Tipo": sorted(set(origen["Tipo"].dropna()) | set(tabla["Tipo"].dropna()))})
    m = lambda s: resumen["Tipo"].map(s).fillna(0.0)  # noqa: E731
    resumen["1. pagos.parquet"] = m(origen.set_index("Tipo")["v"])
    resumen["2. Pagos de cuartos sin retiro"] = m(sin_retiro.set_index("Tipo")["Plata perdida"]
                                                 if len(sin_retiro) else pd.Series(dtype=float))
    g = tabla.groupby("Tipo")
    resumen["3. 9 recalculada (Prorrata)"] = m(g["9 recalculada (Prorrata)"].sum())
    resumen["4. 9 archivo"] = m(g["9 archivo"].sum()) if hay9 else float("nan")
    resumen["5. 11 recalculada (kWh)"] = m(g["11 recalculada (kWh)"].sum())
    resumen["6. 11 PAGA archivo"] = m(g["11 PAGA archivo"].sum()) if hay11 else float("nan")
    resumen["7. 11 RECIBE archivo"] = m(recibe) if recibe is not None else float("nan")
    resumen["Origen - 9 archivo"] = resumen["1. pagos.parquet"] - resumen["4. 9 archivo"]
    resumen["Origen - 11 PAGA"] = resumen["1. pagos.parquet"] - resumen["6. 11 PAGA archivo"]
    resumen["PAGA - RECIBE"] = resumen["6. 11 PAGA archivo"] - resumen["7. 11 RECIBE archivo"]
    resumen["Sale en planillas"] = resumen["Tipo"].isin(TIPOS_EN_EXCEL).map({True: "sí", False: "NO"})
    total = resumen.drop(columns=["Tipo", "Sale en planillas"]).sum()
    resumen = pd.concat([resumen, pd.DataFrame([{"Tipo": "TOTAL", **total.to_dict()}])], ignore_index=True)

    # -------------------------------------------------------------------------
    # 6) Consola: lo más importante
    # -------------------------------------------------------------------------
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.float_format", lambda x: f"{x:,.0f}")
    info("\n=== Resumen por servicio ===")
    info(resumen.to_string(index=False))
    info("\n=== Suministradores con mayor diferencia 9 - 11 (todos los servicios) ===")
    info(tot_sum.head(15)[["Suministrador", "Diferencia 9 - 11", "A. Prorrata vs kWh",
                           "B. Reparto v12 mes anterior (9)", "C. Cruce Central Empresa (11)"]].to_string(index=False))
    for nombre, df_ in (("cuartos donde la Prorrata no suma 1", cuartos),
                        ("cuartos con pagos sin retiro", sin_retiro),
                        ("Centrales repetidas", cent_rep),
                        ("CONFIGURACION sin Central", cfg_sin),
                        ("servicios que no salen en las planillas", tipos_fuera),
                        ("Suministradores sin coordinado", sum_sin_coord)):
        if len(df_):
            aviso(f"{len(df_):,} fila(s): {nombre}.")

    # -------------------------------------------------------------------------
    # 7) Excel
    # -------------------------------------------------------------------------
    hojas = {
        "Resumen": resumen,
        "Por_Suministrador": pd.concat([tot_sum, tabla], ignore_index=True),
        "Cuartos_prorrata": cuartos.head(MAX_FILAS_DETALLE),
        "Prorrata_vs_kWh": prorr_kwh,
        "Pagos_sin_retiro": sin_retiro,
        "Centrales_repetidas": cent_rep,
        "Config_sin_central": cfg_sin,
        "Tipos_fuera_excel": tipos_fuera,
        "Sum_sin_coordinado": sum_sin_coord,
    }
    try:
        import xlsxwriter  # noqa: F401
        motor = "xlsxwriter"
    except ImportError:
        motor = "openpyxl"
    with pd.ExcelWriter(SALIDA, engine=motor) as xl:
        for nombre, hoja in hojas.items():
            hoja.to_excel(xl, sheet_name=nombre, index=False)
            if motor == "xlsxwriter":
                ws = xl.sheets[nombre]
                plata = xl.book.add_format({"num_format": "#,##0"})
                for k, col in enumerate(hoja.columns):
                    es_num = pd.api.types.is_float_dtype(hoja[col])
                    ws.set_column(k, k, max(12, min(40, len(str(col)) + 2)), plata if es_num else None)
                ws.freeze_panes(1, 0)
    info(f"\n✅ Listo -> {SALIDA}")


if __name__ == "__main__":
    main()
