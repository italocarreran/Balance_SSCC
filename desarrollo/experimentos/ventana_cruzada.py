# -*- coding: utf-8 -*-
"""
EXPERIMENTO: la ventana que cruza el fin de mes, mirando hacia adelante.

Pedido del usuario (2026-12-21): "hacer el ejercicio de ejemplo con el
ultimo mes, octubre y noviembre, que ya estan". Alternativa en evaluacion
a la regla de hoy (VENTANA_FINAL_PENDIENTE, obs. O2026-0052718): la
ventana que parte el ultimo dia del mes (periodo 10) y termina el dia 1
del siguiente (periodo 9) se calcula COMPLETA al cierre del mes, con los
CMg, ofertas, medidas y subastas del dia 1 que ya estan al dia 5; cada
mes paga SOLO sus periodos (el monto de la ventana ya va repartido por
periodo a prorrata de la reserva, columna CE). Lo unico que no esta al
cierre es el FD y el FMA del dia 1: se estiman y el mes siguiente corrige.

Toma el 11_PAGOS_BESS de NOVIEMBRE (su ventana 0 es justo esa ventana,
31-oct periodo 10 a 1-nov periodo 9, completa y con FD y FMA reales) y
el de octubre de su carpeta 'Mes anterior/'. Solo mira esa ventana y
solo Calculo RE545 (E Costos no cambia con esto). Escenarios, por central:

  1. Hoy: la ventana completa, pagada entera en noviembre.
  2. Mirar adelante, FD/FMA reales: el mismo monto, partido en la parte
     de octubre (filas del 31-oct) y la de noviembre (filas del 1-nov).
  3. Mirar adelante, FD/FMA estimados: las filas de Subastas del 1-nov,
     periodos 1 a 9, llevan el promedio de octubre de la misma central,
     servicio (Concepto) y hora del dia (sin dato, 1). Se recalcula la
     ventana. Su parte de octubre es lo que se habria pagado al cierre;
     la diferencia contra el 2 es la correccion que paga el mes siguiente.
  4. Ventanas parciales: el 31-oct (periodos 10 a 24) y el 1-nov
     (periodos 1 a 9) valorizados como dos ventanas separadas, con la
     misma oferta completa de la ventana entera. Es el efecto del CMg.

Como se mide (con el motor real del programa): se corre la seccion RE545
sobre copias de los dos 11_ (en <carpeta del 11_>/Log/experimento_
ventana_cruzada/), se capturan las entradas y la hoja ya calculada justo
al salir de calcular_hoja_re545 y se corta ahi (no se escribe ninguna
planilla). Los escenarios se recalculan desde la hoja con las mismas
funciones que el cuadro Impacto FD (reservas, resumen y componentes).

Uso:
    Con ventana: abrir este archivo en VS Code y darle Play, o doble
    clic. Se elige el 11_ de noviembre y se aprieta "Simular".

    Por consola (desde la carpeta del programa):
    python desarrollo/experimentos/ventana_cruzada.py <11_PAGOS_BESS_2611.xlsx>
"""

import re
import shutil
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import pandas as pd  # noqa: E402

from Script import nucleo  # noqa: E402
from Script.nucleo import proceso  # noqa: E402
from Script.nucleo.factores_subastas import (  # noqa: E402
    COLUMNA_FD_SUBASTAS, COLUMNA_FMA_SUBASTAS, subastas_con_fd_y_fma,
)
from Script.nucleo.hojas_entrada import subastas_con_nombre_balance_bess  # noqa: E402
from Script.nucleo.parametros import (  # noqa: E402
    CARPETA_MES_ANTERIOR, INICIO_VENTANA, PREFIJO_SALIDA,
)
from Script.nucleo.re545 import calcular_s_re545, calcular_u_v_re545  # noqa: E402
from Script.nucleo.re545_componentes import calcular_componentes_re545  # noqa: E402
from Script.nucleo.re545_reservas import (  # noqa: E402
    calcular_reservas_re545, construir_dic_reservas_subastas,
)
from Script.nucleo.re545_resumen import construir_resumen_ventanas_re545  # noqa: E402
from Script.nucleo.rutas import buscar_11_anterior, periodo_desde_aamm  # noqa: E402

# Ultimo periodo de la ventana en el dia siguiente (el 9 si parte en el 10).
ULTIMO_PERIODO_DIA_1 = INICIO_VENTANA - 1

# Ventana que se le da a la parte del mes anterior en el escenario 4.
VENTANA_PARTE_ANTERIOR = -1

# Columnas (nombres internos de Calculo RE545) de la hoja de filas.
FILAS_DIAGNOSTICO = (
    "clave", "Mes", "Dia", "Hora", "Minutos", "T", "R", "CMg", "S",
    "Energia_Positiva", "Energia_Negativa", "SoC", "AU",
    "BI", "BJ", "BM", "BS", "BN", "BO", "BU", "CC", "CE",
)

C_HOY = "1. Hoy: ventana completa, pagada en el mes siguiente"
C_REAL_ANT = "2. Mirar adelante real: parte mes anterior"
C_REAL_MES = "2. Mirar adelante real: parte mes"
C_EST_ANT = "3. Mirar adelante estimado: parte mes anterior (pagado al cierre)"
C_EST_MES = "3. Mirar adelante estimado: parte mes (recalculo)"
C_CORRECCION = "3. Correccion que paga el mes siguiente (real - estimado)"
C_PAR_ANT = "4. Parciales: parte mes anterior"
C_PAR_MES = "4. Parciales: parte mes"
C_PAR_TOTAL = "4. Parciales: total"
C_PAR_DIF = "4. Parciales - hoy"

COLUMNAS = (
    C_HOY, C_REAL_ANT, C_REAL_MES, C_EST_ANT, C_EST_MES, C_CORRECCION,
    C_PAR_ANT, C_PAR_MES, C_PAR_TOTAL, C_PAR_DIF,
)


def _silencio(*_args, **_kwargs):
    return None


class _Capturado(BaseException):
    """Corta generar_pagos_bess apenas sale Calculo RE545 (no escribe nada)."""


# ============================================================
# CAPTURA: las entradas y la hoja de Calculo RE545 de un 11_
# ============================================================

def capturar_re545(carpeta, aamm, escribir=print):
    """
    Corre la seccion RE545 de la carpeta y devuelve un dict con las
    entradas de calcular_hoja_re545, la hoja con nombres internos
    ("base") y la Subastas con FD y FMA ("subastas"). No escribe la
    planilla: corta al salir del calculo.
    """

    captura = {}
    original = proceso.calcular_hoja_re545
    paralelo = proceso.CALCULO_EN_PARALELO

    def capturar(registrar=print, **entradas):
        resultado = original(registrar=registrar, **entradas)
        subastas = subastas_con_fd_y_fma(
            entradas["df_subastas"], entradas["df_fd_csf"], entradas["df_fd_cpf"],
            entradas["tablas_fma"], entradas["diccionario"], registrar=_silencio,
        )
        subastas = subastas_con_nombre_balance_bess(
            subastas, entradas["diccionario"], registrar=_silencio,
        )
        captura.update(entradas)
        captura["base"] = resultado[1]
        captura["subastas"] = subastas
        raise _Capturado()

    proceso.calcular_hoja_re545 = capturar
    proceso.CALCULO_EN_PARALELO = False
    try:
        nucleo.generar_pagos_bess(carpeta, {"re545"}, registrar=_silencio, aamm=aamm)
    except _Capturado:
        pass
    finally:
        proceso.calcular_hoja_re545 = original
        proceso.CALCULO_EN_PARALELO = paralelo

    if "base" not in captura:
        raise RuntimeError(f"No se pudo calcular Calculo RE545 de {aamm}.")
    return captura


# ============================================================
# ESCENARIOS
# ============================================================

def estimar_fd_fma(subastas_anterior, mes_anterior):
    """
    Promedio del FD y del FMA del mes anterior por central, servicio
    (Concepto) y hora del dia, en los periodos 1 a ULTIMO_PERIODO_DIA_1.
    """

    df = subastas_anterior
    mes = pd.to_numeric(df["Mes"], errors="coerce")
    hora = pd.to_numeric(df["Hora_dia"], errors="coerce")
    df = df[mes.eq(mes_anterior) & hora.between(1, ULTIMO_PERIODO_DIA_1)].copy()
    df["Hora_dia"] = pd.to_numeric(df["Hora_dia"], errors="coerce")
    for col in (COLUMNA_FD_SUBASTAS, COLUMNA_FMA_SUBASTAS):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return (
        df.groupby(["Configuración", "Concepto", "Hora_dia"], dropna=False)
        [[COLUMNA_FD_SUBASTAS, COLUMNA_FMA_SUBASTAS]].mean()
        .reset_index()
    )


def subastas_con_estimado(subastas, estimado, mes):
    """
    La Subastas del mes con el FD y el FMA de las filas del dia 1,
    periodos 1 a ULTIMO_PERIODO_DIA_1, cambiados por el estimado (sin
    estimado para esa central, servicio y hora: 1). Devuelve
    (subastas, filas cambiadas, filas sin estimado).
    """

    df = subastas.copy()
    dia = pd.to_numeric(df["Dia"], errors="coerce")
    hora = pd.to_numeric(df["Hora_dia"], errors="coerce")
    elegidas = (
        pd.to_numeric(df["Mes"], errors="coerce").eq(mes) & dia.eq(1)
        & hora.between(1, ULTIMO_PERIODO_DIA_1)
    )
    claves = pd.DataFrame({
        "Configuración": df.loc[elegidas, "Configuración"],
        "Concepto": df.loc[elegidas, "Concepto"],
        "Hora_dia": hora[elegidas],
    })
    cruzado = claves.merge(
        estimado, on=["Configuración", "Concepto", "Hora_dia"], how="left",
    )
    cruzado.index = claves.index
    sin_estimado = int(cruzado[COLUMNA_FD_SUBASTAS].isna().sum())
    for col in (COLUMNA_FD_SUBASTAS, COLUMNA_FMA_SUBASTAS):
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[elegidas, col] = cruzado[col].fillna(1.0)
    return df, int(elegidas.sum()), sin_estimado


def recalcular(df, subastas, resumen_ventana, dic_capacidad, dic_eficiencia,
               dic_factor, rehacer_ventanas=False):
    """
    Calculo RE545 de nuevo desde las reservas (como el cuadro Impacto FD).
    Con rehacer_ventanas, tambien el ranking del CMg (S), EiniT y EalmT
    (U, V), que dependen de la ventana T.
    """

    df = df.copy()
    if rehacer_ventanas:
        df["S"] = calcular_s_re545(df)
        df["U"], df["V"] = calcular_u_v_re545(df, dic_capacidad, dic_eficiencia)
    for interno, serie in calcular_reservas_re545(
        df, construir_dic_reservas_subastas(subastas), registrar=_silencio,
    ).items():
        df[interno] = serie
    resumen = construir_resumen_ventanas_re545(
        df, resumen_ventana, dic_capacidad, registrar=_silencio,
    )
    for interno, serie in calcular_componentes_re545(
        df, resumen, dic_factor, registrar=_silencio,
    ).items():
        df[interno] = serie
    return df


def _monto(df, filtro):
    """Suma del Monto a compensar (CE) por central en las filas del filtro."""

    ce = pd.to_numeric(df["CE"], errors="coerce").fillna(0.0)
    clave = df["clave"].fillna("").astype(str).str.strip()
    return ce[filtro].groupby(clave[filtro]).sum()


def detalle(df, resumen_ventana, dic_capacidad, escenario, ventanas=(VENTANA_PARTE_ANTERIOR, 0)):
    """
    Por central y ventana: EiniT, EalmT, reservas, Edisp_T, Componente 1,
    Componente 2, monto, descarga y carga. Para ver de donde sale cada
    monto (pedido 2026-12-21: los ceros de las parciales).
    """

    resumen = construir_resumen_ventanas_re545(
        df, resumen_ventana, dic_capacidad, registrar=_silencio,
    )
    resumen["Ventana"] = pd.to_numeric(resumen["Ventana"], errors="coerce")
    resumen = resumen[resumen["Ventana"].isin(ventanas)]
    t = pd.to_numeric(df["T"], errors="coerce")
    filas = df[t.isin(ventanas)]
    grupo = [
        filas["clave"].fillna("").astype(str).str.strip(),
        pd.to_numeric(filas["T"], errors="coerce"),
    ]
    sumas = pd.DataFrame({
        col: pd.to_numeric(filas[interno], errors="coerce").fillna(0.0)
        for col, interno in (
            ("Componente 1", "BO"), ("Componente 2", "CC"), ("Monto", "CE"),
            ("Descarga kWh", "Energia_Positiva"), ("Carga kWh", "Energia_Negativa"),
        )
    }).groupby(grupo).sum()
    sumas.index.names = ["Central", "Ventana"]
    sumas = sumas.reset_index()
    resumen["Central"] = resumen["Central"].fillna("").astype(str).str.strip()
    junto = resumen[[
        "Central", "Ventana", "Oferta Completa", "EiniT", "EalmT",
        "Total Reservas* FD *FMA", "Edisp_T",
    ]].merge(sumas, on=["Central", "Ventana"], how="outer")
    junto.insert(0, "Escenario", escenario)
    return junto


def escenarios(captura_mes, subastas_anterior, anio, mes, escribir=print):
    """
    Tabla por central con los cuatro escenarios de la ventana 0 (ver el
    docstring del modulo) y la tabla del FD/FMA estimado.
    """

    mes_anterior = 12 if mes == 1 else mes - 1
    base = captura_mes["base"].reset_index(drop=True)
    subastas = captura_mes["subastas"]
    resumen_ventana = captura_mes["df_resumen_ventana"]
    cap = captura_mes["dic_capacidad"]
    efi = captura_mes["dic_eficiencia"]
    factor = captura_mes["dic_factor"]

    t = pd.to_numeric(base["T"], errors="coerce")
    mes_fila = pd.to_numeric(base["Mes"], errors="coerce")
    ventana_0 = t.eq(0)
    parte_ant = ventana_0 & mes_fila.eq(mes_anterior)
    parte_mes = ventana_0 & mes_fila.eq(mes)
    if not parte_ant.any():
        raise RuntimeError(
            "La ventana 0 no trae filas del mes anterior: falta el 11_ de ese "
            f"mes en '{CARPETA_MES_ANTERIOR}/' o el mes es anterior a la regla."
        )
    detalles = [detalle(base, resumen_ventana, cap, "1-2. Ventana completa (real)")]
    escribir(
        f"  Ventana 0: {int(parte_ant.sum()):,} filas del mes anterior y "
        f"{int(parte_mes.sum()):,} del mes."
    )

    # 1 y 2: la hoja tal cual.
    tabla = pd.DataFrame({
        C_HOY: _monto(base, ventana_0),
        C_REAL_ANT: _monto(base, parte_ant),
        C_REAL_MES: _monto(base, parte_mes),
    })

    # 3: FD y FMA del dia 1 estimados con el mes anterior.
    estimado = estimar_fd_fma(subastas_anterior, mes_anterior)
    sub_est, cambiadas, sin_estimado = subastas_con_estimado(subastas, estimado, mes)
    escribir(
        f"  FD/FMA estimado: {cambiadas:,} filas de Subastas del dia 1 "
        f"(periodos 1 a {ULTIMO_PERIODO_DIA_1}); {sin_estimado:,} sin dato del "
        "mes anterior quedan en 1."
    )
    df_est = recalcular(base, sub_est, resumen_ventana, cap, efi, factor)
    tabla[C_EST_ANT] = _monto(df_est, parte_ant)
    tabla[C_EST_MES] = _monto(df_est, parte_mes)
    detalles.append(detalle(df_est, resumen_ventana, cap, "3. Ventana completa (FD/FMA del dia 1 estimado)"))

    # 4: dos ventanas parciales, con la oferta completa de la entera.
    df_par = base.copy()
    df_par["T"] = t.where(~parte_ant, VENTANA_PARTE_ANTERIOR)
    copia = resumen_ventana[
        pd.to_numeric(resumen_ventana["Ventana T"], errors="coerce").eq(0)
    ].copy()
    copia["Ventana T"] = VENTANA_PARTE_ANTERIOR
    resumen_par = pd.concat([copia, resumen_ventana], ignore_index=True)
    df_par = recalcular(
        df_par, subastas, resumen_par, cap, efi, factor, rehacer_ventanas=True,
    )
    detalles.append(detalle(df_par, resumen_par, cap, "4. Parciales (-1 = parte mes anterior, 0 = parte mes)"))
    t_par = pd.to_numeric(df_par["T"], errors="coerce")
    tabla[C_PAR_ANT] = _monto(df_par, t_par.eq(VENTANA_PARTE_ANTERIOR))
    tabla[C_PAR_MES] = _monto(df_par, t_par.eq(0))

    tabla = tabla.fillna(0.0)
    tabla[C_CORRECCION] = tabla[C_REAL_ANT] - tabla[C_EST_ANT]
    tabla[C_PAR_TOTAL] = tabla[C_PAR_ANT] + tabla[C_PAR_MES]
    tabla[C_PAR_DIF] = tabla[C_PAR_TOTAL] - tabla[C_HOY]
    tabla = tabla[list(COLUMNAS)]
    tabla = tabla[tabla.abs().sum(axis=1) > 0]
    tabla.index.name = "Central"
    tabla.loc["TOTAL"] = tabla.sum()
    escenarios.ultimo_detalle = pd.concat(detalles, ignore_index=True)
    # Filas de la ventana 0 (completa y partida), para revisar la curva.
    columnas = [c for c in FILAS_DIAGNOSTICO if c in base.columns or c in df_par.columns]
    filas_base = base.loc[ventana_0, [c for c in columnas if c in base.columns]].copy()
    filas_base.insert(0, "Escenario", "1-2. Completa")
    filas_par = df_par.loc[
        t_par.isin([VENTANA_PARTE_ANTERIOR, 0]), [c for c in columnas if c in df_par.columns]
    ].copy()
    filas_par.insert(0, "Escenario", "4. Parciales")
    escenarios.ultimas_filas = pd.concat([filas_base, filas_par], ignore_index=True)
    return tabla, estimado


# ============================================================
# PRINCIPAL
# ============================================================

def partes_nombre(ruta):
    """
    '11_PAGOS_BESS_2611_Definitivo.xlsx' -> ('2611', '_Definitivo'): el
    AAMM y lo que venga despues, tal cual (Preliminar, Definitivo o lo
    que se agregue). Sin nada despues, ('2611', '').
    """

    hallado = re.search(r"(\d{4})(.*)$", Path(ruta).stem.replace(PREFIJO_SALIDA, "", 1))
    if not hallado:
        raise RuntimeError(f"No se encuentra el AAMM en el nombre {Path(ruta).name}.")
    return hallado.group(1), hallado.group(2)


def _preparar(trabajo, ruta_11, aamm, auxiliares, anterior=None):
    """Carpeta de trabajo con la copia del 11_ (y del anterior en 'Mes anterior/')."""

    # Carpeta nueva en cada corrida: no se borra la anterior (en OneDrive
    # borrarla puede dar "Acceso denegado", reporte del usuario 2026-12-21).
    trabajo.mkdir(parents=True)
    # Con el nombre que busca el programa (sin Preliminar/Definitivo).
    shutil.copy2(ruta_11, trabajo / nucleo.nombre_salida(aamm))
    if auxiliares.is_dir():
        shutil.copytree(auxiliares, trabajo / "Auxiliares")
    if anterior is not None:
        (trabajo / CARPETA_MES_ANTERIOR).mkdir()
        shutil.copy2(anterior, trabajo / CARPETA_MES_ANTERIOR / anterior.name)


SUPUESTOS = (
    "Solo la ventana 0 del 11_ elegido (la ultima ventana del mes anterior) y solo Calculo RE545.",
    "Montos = suma del Monto a compensar (CE) de las filas, que ya viene repartido por periodo a prorrata de la reserva con FD y FMA.",
    "1. Hoy: la ventana completa con FD y FMA reales, pagada entera en el mes siguiente.",
    "2. Mirar adelante real: el mismo calculo; la parte del mes anterior son las filas del ultimo dia de ese mes, la del mes las del dia 1.",
    f"3. Mirar adelante estimado: FD y FMA de Subastas del dia 1, periodos 1 a {ULTIMO_PERIODO_DIA_1}, = promedio del mes anterior por central, Concepto y hora del dia (sin dato: 1). La parte del mes anterior es lo que se pagaria al cierre; Correccion = real - estimado.",
    "4. Parciales: la parte del mes anterior y la del mes como dos ventanas separadas (curva de CMg, EiniT, EalmT y Edisp_T de cada una), con la misma oferta completa de la ventana entera.",
    "El calculo usa el codigo actual: si la planilla se genero con otra version, el escenario 1 puede no calzar exacto con lo que dice la planilla.",
)


def main(ruta_planilla, trabajo=None, escribir=print):
    ruta = Path(ruta_planilla).resolve()
    aamm, sufijo = partes_nombre(ruta)
    anio, mes = periodo_desde_aamm(aamm)
    anterior = buscar_11_anterior(ruta.parent / CARPETA_MES_ANTERIOR, anio, mes)
    if anterior is None:
        raise RuntimeError(
            f"No esta el 11_ del mes anterior en {ruta.parent / CARPETA_MES_ANTERIOR} "
            "(boton Traer)."
        )
    aamm_ant, sufijo_ant = partes_nombre(anterior)
    trabajo = Path(trabajo or ruta.parent / "Log" / "experimento_ventana_cruzada")
    trabajo = trabajo / time.strftime("%Y%m%d_%H%M%S")
    auxiliares = ruta.parent / "Auxiliares"

    inicio = time.time()
    escribir(f"Calculando RE545 de {aamm_ant} (para estimar su FD y FMA)...")
    _preparar(trabajo / aamm_ant, anterior, aamm_ant, auxiliares)
    captura_ant = capturar_re545(trabajo / aamm_ant, aamm_ant)
    escribir(f"  listo en {time.time() - inicio:.0f} s")

    inicio = time.time()
    escribir(f"Calculando RE545 de {aamm} (con su ventana 0)...")
    _preparar(trabajo / aamm, ruta, aamm, auxiliares, anterior)
    captura = capturar_re545(trabajo / aamm, aamm)
    escribir(f"  listo en {time.time() - inicio:.0f} s")

    tabla, estimado = escenarios(captura, captura_ant["subastas"], anio, mes, escribir=escribir)

    # Lleva lo que traen los nombres despues del AAMM, completo
    # (pedido del usuario: "que termine con [...] lo que se agregue, sin
    # abreviar"): Ventana_cruzada_2610_Definitivo_2611_Preliminar.xlsx.
    final = trabajo / f"Ventana_cruzada_{aamm_ant}{sufijo_ant}_{aamm}{sufijo}.xlsx"
    with pd.ExcelWriter(final) as w:
        tabla.to_excel(w, sheet_name="Por central")
        escenarios.ultimo_detalle.to_excel(w, sheet_name="Detalle por ventana", index=False)
        escenarios.ultimas_filas.to_excel(w, sheet_name="Filas ventana 0", index=False)
        estimado.to_excel(w, sheet_name="FD y FMA estimado", index=False)
        pd.DataFrame({"Supuestos": SUPUESTOS}).to_excel(w, sheet_name="Supuestos", index=False)

    total = tabla.loc["TOTAL"]
    escribir("")
    escribir(f"Ventana {aamm_ant} -> {aamm}, total de todas las centrales [CLP]:")
    for columna in COLUMNAS:
        escribir(f"  {columna}: {total[columna]:,.0f}")
    escribir(f"\nResultado: {final}")
    main.ultima_tabla = tabla
    main.ultima_carpeta = trabajo
    return final


# ============================================================
# VENTANA: elegir el 11_ y apretar "Simular"
# ============================================================

def ventana():
    import queue
    import threading
    import tkinter as tk
    from tkinter import filedialog, scrolledtext

    root = tk.Tk()
    root.title("Ventana que cruza el fin de mes (mirar adelante)")
    root.geometry("900x560")

    var_ruta = tk.StringVar()
    cola = queue.Queue()

    tk.Label(
        root, font=("Segoe UI", 9), justify="left", anchor="w", wraplength=860,
        text=("Elige el 11_PAGOS_BESS del mes (noviembre). Su carpeta tiene que "
              "tener el 11_ del mes anterior en 'Mes anterior/'. Los originales "
              "no se tocan: trabaja sobre copias en Log/experimento_ventana_cruzada."),
    ).pack(fill="x", padx=12, pady=(10, 4))

    marco = tk.Frame(root)
    marco.pack(fill="x", padx=12, pady=4)
    tk.Entry(marco, textvariable=var_ruta, font=("Segoe UI", 9)).pack(
        side="left", fill="x", expand=True)

    def examinar():
        elegido = filedialog.askopenfilename(
            title="Elige el 11_PAGOS_BESS_AAMM.xlsx", parent=root,
            filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")],
        )
        if elegido:
            var_ruta.set(elegido)

    tk.Button(marco, text="Examinar", command=examinar).pack(side="left", padx=(8, 0))
    boton = tk.Button(
        root, text="▶  Simular", width=16, bg="#1f5fa8", fg="white",
        font=("Segoe UI", 10, "bold"),
    )
    boton.pack(anchor="w", padx=12, pady=6)
    texto = scrolledtext.ScrolledText(root, font=("Consolas", 9))
    texto.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def correr():
        try:
            main(var_ruta.get(), escribir=lambda linea: cola.put(str(linea)))
        except Exception as error:  # noqa: BLE001 - se muestra en la ventana
            cola.put(f"ERROR: {error}")
        cola.put(None)

    def simular():
        if not var_ruta.get():
            return
        boton.config(state="disabled")
        texto.delete("1.0", "end")
        threading.Thread(target=correr, daemon=True).start()

    def mirar():
        try:
            while True:
                linea = cola.get_nowait()
                if linea is None:
                    boton.config(state="normal")
                else:
                    texto.insert("end", linea + "\n")
                    texto.see("end")
        except queue.Empty:
            pass
        root.after(200, mirar)

    boton.config(command=simular)
    mirar()
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(sys.argv[1], *sys.argv[2:3])
    else:
        ventana()
