# -*- coding: utf-8 -*-
"""
Impacto FD: lo que se deja de pagar por el factor de desempeno, por
central y ventana, en Calculo E Costos y en Calculo RE545.

Observacion O2026-0053465 (Engie, noviembre 2026): con el metodo nuevo
el FD se aplica a la energia antes de valorizar (E Costos: a la energia
de carga y descarga de cada cuarto; RE545: a la reserva, AU), asi que
no hay una columna "Descuento FD" que mostrar. Pedido del usuario
(2026-12-21): "un ultimo cuadro de cada lado, con el impacto FD.
Cuadro N°5: Impacto FD (FD=1 - FD real)".

Como el FD entra antes de la curva, del maximo y del piso en 0, el
descuento no sale de una resta fila a fila: se repite el calculo desde
donde entra el FD con FD = 1 en todas las horas, y se compara el monto
de cada central + ventana con el real.

  E Costos  AM:AQ = 1 -> AS:BC de nuevo (energia ajustada, curva,
            asignacion, valorizacion y monto). La prorrata (AG:AK) no
            cambia: con FD = 1 el factor de la hora es la suma de las
            prorratas.
  RE545     FD de cada fila de Subastas = 1 -> AC:AU, el resumen por
            central + ventana y BI:CE de nuevo. El FMA no cambia.

El escenario se calcula en silencio: sus avisos y alertas son los
mismos del calculo real, que ya quedaron en el registro.
"""

import pandas as pd

from .ecostos_prorratas import calcular_energia_ajustada
from .ecostos_valorizacion import (
    calcular_acumulados_ajustados, calcular_asignacion_ajustada,
    calcular_monto_a_compensar, calcular_valorizacion,
)
from .factores_subastas import COLUMNA_FD_SUBASTAS
from .re545_componentes import calcular_componentes_re545
from .re545_reservas import (
    calcular_reservas_re545, construir_dic_reservas_subastas,
)
from .re545_resumen import construir_resumen_ventanas_re545


TITULO_IMPACTO_FD = "Impacto FD (FD=1 - FD real)"

COL_CENTRAL = "Configuracion"
COL_VENTANA_ECOSTOS = "Ciclo de Carga del mes"
COL_VENTANA_RE545 = "Ventana de valorizacion"
COL_MONTO_FD_1 = "Monto con FD = 1"
COL_MONTO_REAL = "Monto con FD real"
COL_IMPACTO = "Impacto FD"

COLUMNAS_PLATA = (COL_MONTO_FD_1, COL_MONTO_REAL, COL_IMPACTO)

# Comentario en el nombre de cada columna del cuadro (en la hoja).
NOTAS_IMPACTO_FD = {
    COL_MONTO_FD_1: (
        "Monto a compensar de la central y ventana repitiendo el calculo "
        "con FD = 1 en todas las horas (E Costos: FD de AM:AQ; RE545: FD "
        "de cada fila de Subastas). Todo lo demas, igual."
    ),
    COL_MONTO_REAL: (
        "Suma del Monto a compensar de la hoja para la central y ventana "
        "(con el FD real)."
    ),
    COL_IMPACTO: (
        "Monto con FD = 1 - Monto con FD real: lo que se deja de pagar "
        "por el factor de desempeño."
    ),
}

# Columnas del FD en E Costos (AO y AR, CTF, siempre en 0).
_FD_E_COSTOS = ("AM", "AN", "AP", "AQ")


def _silencio(*_args, **_kwargs):
    return None


def _por_grupo(df, ventana, monto):
    """Suma del monto por (clave, ventana), con la ventana numerica."""

    return (
        pd.DataFrame({
            "clave": df["clave"].fillna("").astype(str).str.strip(),
            "ventana": pd.to_numeric(df[ventana], errors="coerce"),
            "monto": pd.to_numeric(df[monto], errors="coerce").fillna(0.0),
        })
        .groupby(["clave", "ventana"], dropna=False)["monto"].sum()
    )


def _tabla(real, con_fd_1, nombre_ventana):
    """Cuadro final: central, ventana, FD = 1, real e impacto."""

    junto = pd.concat(
        [con_fd_1.rename(COL_MONTO_FD_1), real.rename(COL_MONTO_REAL)],
        axis=1,
    ).fillna(0.0)
    junto[COL_IMPACTO] = junto[COL_MONTO_FD_1] - junto[COL_MONTO_REAL]
    junto = junto.reset_index()
    junto.columns = [COL_CENTRAL, nombre_ventana, *COLUMNAS_PLATA]
    return (
        junto.sort_values([COL_CENTRAL, nombre_ventana], kind="stable")
        .reset_index(drop=True)
    )


def impacto_fd_e_costos(df_ecostos, dic_factor, final_pendiente=None):
    """
    Cuadro N° 5 de Calculo E Costos. df_ecostos: la hoja con nombres
    internos, ya completa (completar_calculo_e_costos_grupos).
    """

    df = df_ecostos.copy()
    for columna in _FD_E_COSTOS:
        df[columna] = 1.0
    df["AS"], df["AT"] = calcular_energia_ajustada(df)
    df["AU"], df["AV"] = calcular_acumulados_ajustados(df)
    df["AW"], df["AX"] = calcular_asignacion_ajustada(df, dic_factor)
    df["AY"], df["AZ"], df["BA"] = calcular_valorizacion(
        df, registrar=_silencio
    )
    df["BC"] = calcular_monto_a_compensar(
        df, registrar=_silencio, final_pendiente=final_pendiente
    )

    return _tabla(
        _por_grupo(df_ecostos, "Copia_Ventana", "BC"),
        _por_grupo(df, "Copia_Ventana", "BC"),
        COL_VENTANA_ECOSTOS,
    )


def impacto_fd_re545(
    df_re545, df_subastas_re545, df_resumen_ventana, dic_capacidad,
    dic_factor, final_pendiente=None,
):
    """
    Cuadro de Impacto FD de Calculo RE545. df_re545: la hoja con nombres
    internos, ya completa (con BI:CE). df_subastas_re545: la Subastas
    con FD y FMA con que se calculo (subastas_con_fd_y_fma, con el
    nombre Balance_BESS).
    """

    subastas = df_subastas_re545.copy()
    subastas[COLUMNA_FD_SUBASTAS] = 1.0

    df = df_re545.copy()
    for interno, serie in calcular_reservas_re545(
        df, construir_dic_reservas_subastas(subastas), registrar=_silencio,
    ).items():
        df[interno] = serie
    resumen = construir_resumen_ventanas_re545(
        df, df_resumen_ventana, dic_capacidad, registrar=_silencio,
        final_pendiente=final_pendiente,
    )
    for interno, serie in calcular_componentes_re545(
        df, resumen, dic_factor, registrar=_silencio,
    ).items():
        df[interno] = serie

    return _tabla(
        _por_grupo(df_re545, "T", "CE"),
        _por_grupo(df, "T", "CE"),
        COL_VENTANA_RE545,
    )
