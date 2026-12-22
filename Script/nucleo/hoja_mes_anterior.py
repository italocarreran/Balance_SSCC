# -*- coding: utf-8 -*-
"""
La hoja 'Mes anterior': la ultima ventana del mes anterior, importada a
la planilla.

Pedido del usuario (2026-12-22): "todo tiene que ser autocontenido [...]
lo unico que se corre que viene de afuera es cuando yo importo cosas".
Calculo E Costos, Calculo RE545, PRORRATA_RETIROS y el SAE abrian cada
vez el 11_ de 'Mes anterior/' para armar la ventana 0 (ver
ventana_anterior.py). Ahora ese archivo se lee UNA vez, al importar esta
hoja, y el calculo trabaja con la hoja.

Trae, un cuadro al lado del otro y ya con las horas y los cuartos
corridos (de -1 para atras), lo mismo que devuelve
ventana_anterior.leer_ventana_anterior(), mas la prorrata de retiros de
esos cuartos. Un cuadro que el 11_ no traia no se escribe.
"""

from pathlib import Path

import pandas as pd

from . import ventana_anterior
from .lector import leer_excel
from .lectura import leer_tabla_bajo_titulo, titulo_de_cuadro
from .parametros import CARPETA_MES_ANTERIOR, HOJA_MES_ANTERIOR
from .prorrata_retiros import COL_CUARTO, COL_PRORRATA, COL_SUMINISTRADOR
from .rutas import buscar_11_anterior
from .utiles import ErrorEntrada, _texto_seguro

_FMA = "FMA "
_NOMBRES = {
    "datos": "De donde sale",
    "medidores": "Medidores",
    "wxy": "Oferta completa del ultimo dia",
    "cmg": "CMg",
    "subastas": "Subastas",
    "fd_csf": "FD CSF",
    "fd_cpf": "FD CPF",
    "prorrata": "Prorrata de retiros",
}


def _aamm_anterior(anio, mes):
    a, m = ventana_anterior.anterior(anio, mes)
    return f"{a % 100:02d}{m:02d}"


def importar(ruta_11, anio, mes, registrar=print):
    """La VentanaAnterior del 11_ (con .prorrata), para escribir la hoja."""

    try:
        ventana = ventana_anterior.leer_ventana_anterior(
            ruta_11, anio, mes, registrar=registrar
        )
    except ErrorEntrada:
        # Un 11_ sin la hoja FMA alcanza para E Costos (RE545 lo exige al
        # calcular). Si falta otra cosa, esto vuelve a dar su error.
        ventana = ventana_anterior.leer_ventana_anterior(
            ruta_11, anio, mes, registrar=registrar, quiere_fma=False
        )
        registrar(f"  [AVISO] {Path(ruta_11).name} no trae el FMA: RE545 lo va a pedir.")
    cuartos = set(
        pd.to_numeric(ventana.medidores["Cuarto de Hora"], errors="coerce")
        .dropna().astype(int)
    )
    try:
        ventana.prorrata = ventana_anterior.leer_prorrata_anterior(
            ruta_11, cuartos, registrar=registrar
        )
    except ErrorEntrada as error:
        registrar(f"  [AVISO] la hoja '{HOJA_MES_ANTERIOR}' va sin prorrata: {error}")
        ventana.prorrata = None
    ventana.aamm = _aamm_anterior(anio, mes)
    return ventana


def cuadros(ventana):
    """[(titulo, tabla)] de la hoja, en orden."""

    datos = pd.DataFrame({
        "Dato": ["Periodo", "Archivo", "Ultima hora del mes", "Ultimo cuarto del mes",
                 "Trae FMA"],
        "Valor": [ventana.aamm, ventana.ruta.name, ventana.desfase_horas,
                  ventana.desfase_cuartos,
                  "no" if ventana.tablas_fma is None else "si"],
    })
    tablas = [
        (_NOMBRES["datos"], datos),
        (_NOMBRES["medidores"], ventana.medidores),
        (_NOMBRES["wxy"], ventana.wxy),
        (_NOMBRES["cmg"], ventana.cmg),
        (_NOMBRES["subastas"], ventana.subastas),
        (_NOMBRES["fd_csf"], ventana.fd_csf),
        (_NOMBRES["fd_cpf"], ventana.fd_cpf),
    ]
    tablas += [(_FMA + clave, t) for clave, t in (ventana.tablas_fma or {}).items()]
    tablas.append((_NOMBRES["prorrata"], ventana.prorrata))
    return [
        (titulo_de_cuadro(i, nombre), tabla)
        for i, (nombre, tabla) in enumerate(
            ((n, t) for n, t in tablas if t is not None and len(t.columns)), 1
        )
    ]


def leer(ruta_salida, anio, mes, registrar=print):
    """
    La VentanaAnterior guardada en la hoja, o None si la planilla no la
    tiene o es de otro periodo (una planilla copiada de otro mes).
    """

    ruta_salida = Path(ruta_salida)
    if not ruta_salida.is_file():
        return None
    try:
        crudo = leer_excel(ruta_salida, sheet_name=HOJA_MES_ANTERIOR, header=None)
    except ValueError:
        return None
    if len(crudo) < 3:
        return None

    tablas = {}
    for col in range(crudo.shape[1]):
        titulo = _texto_seguro(crudo.iloc[1, col])
        if " — " not in titulo:
            continue
        ancho = 0
        while (col + ancho < crudo.shape[1]
               and _texto_seguro(crudo.iloc[2, col + ancho])):
            ancho += 1
        tablas[titulo.split(" — ", 1)[1]] = leer_tabla_bajo_titulo(
            ruta_salida, HOJA_MES_ANTERIOR, crudo, col, ancho, fila_titulo=1
        )
    if _NOMBRES["datos"] not in tablas or _NOMBRES["medidores"] not in tablas:
        return None

    datos = dict(tablas[_NOMBRES["datos"]].itertuples(index=False, name=None))
    aamm = str(datos["Periodo"]).split(".")[0].zfill(4)
    if aamm != _aamm_anterior(anio, mes):
        registrar(
            f"  [AVISO] La hoja '{HOJA_MES_ANTERIOR}' es de {aamm} y este mes "
            f"necesita {_aamm_anterior(anio, mes)}: no se usa."
        )
        return None

    def tabla(clave):
        return tablas.get(_NOMBRES[clave])

    fma = {n[len(_FMA):]: t for n, t in tablas.items() if n.startswith(_FMA)}
    ventana = ventana_anterior.VentanaAnterior(
        str(datos["Archivo"]), int(datos["Ultima hora del mes"]),
        int(datos["Ultimo cuarto del mes"]), tabla("medidores"), tabla("wxy"),
        tabla("cmg"), tabla("subastas"), tabla("fd_csf"), tabla("fd_cpf"),
        None if str(datos["Trae FMA"]) == "no" else fma,
    )
    ventana.prorrata = tabla("prorrata")
    ventana.aamm = aamm
    return ventana


def obtener(rutas, anio, mes, registrar=print):
    """
    (ventana, origen) para el calculo. origen = "hoja" (lo normal),
    "archivo" (la planilla todavia no tiene la hoja: se importa ahora y
    quien llama la deja escrita, igual que con 'Centrales') o None si no
    hay ni hoja ni 11_ (ventana None).
    """

    ventana = leer(rutas["salida"], anio, mes, registrar)
    if ventana is not None:
        registrar(
            f"Ventana 0: {len(ventana.medidores):,} fila(s) de la hoja "
            f"'{HOJA_MES_ANTERIOR}' entran como ventana 0."
        )
        return ventana, "hoja"

    ruta = buscar_11_anterior(rutas["mes_anterior_dir"], anio, mes)
    if ruta is None:
        return None, None
    registrar(
        f"  La planilla no tiene la hoja '{HOJA_MES_ANTERIOR}': se importa "
        f"ahora de {CARPETA_MES_ANTERIOR}/{ruta.name}."
    )
    return importar(ruta, anio, mes, registrar), "archivo"


def prorrata_de(ventana, cuartos):
    """La prorrata guardada de esos cuartos (vacia si no hay)."""

    columnas = [COL_CUARTO, COL_SUMINISTRADOR, COL_PRORRATA]
    if ventana.prorrata is None or ventana.prorrata.empty:
        return pd.DataFrame(columns=columnas)
    df = ventana.prorrata[columnas].copy()
    df[COL_CUARTO] = pd.to_numeric(df[COL_CUARTO], errors="coerce")
    df = df[df[COL_CUARTO].isin(cuartos)].reset_index(drop=True)
    df[COL_CUARTO] = df[COL_CUARTO].astype(int)
    df[COL_SUMINISTRADOR] = df[COL_SUMINISTRADOR].fillna("").astype(str).str.strip()
    df[COL_PRORRATA] = pd.to_numeric(df[COL_PRORRATA], errors="coerce").fillna(0.0)
    return df
