# -*- coding: utf-8 -*-
"""
Cuadro de Impacto FD (obs. O2026-0053465, Engie): el monto de cada
central + ventana con FD = 1, el real y la diferencia, en E Costos y en
RE545.
"""

import unittest

import pandas as pd

from Script.nucleo.diccionarios import _normaliza_cuarto
from Script.nucleo.impacto_fd import (
    COL_IMPACTO, COL_MONTO_FD_1, COL_MONTO_REAL, COL_VENTANA_RE545,
    impacto_fd_e_costos, impacto_fd_re545,
)
from Script.nucleo.re545 import completar_calculo_re545, construir_calculo_re545
from Script.nucleo.re545_componentes import calcular_componentes_re545
from Script.nucleo.re545_resumen import construir_resumen_ventanas_re545
from Script.nucleo.utiles import normalizar

from Script import nucleo
from desarrollo.tests.test_ecostos_fd_nuevo import (
    FD_CPF, FD_CSF, bloque_fd, calculo_base, subastas,
)

silencio = lambda *a, **kw: None  # noqa: E731


def calcular(fd_cpf=FD_CPF, fd_csf=FD_CSF):
    """El caso de test_ecostos_fd_nuevo (ciclo 1) con un ciclo 2 detras:
    asi el 1 no es la ultima ventana del mes (esa queda en 0)."""

    base = calculo_base()
    siguiente = base.iloc[[-1]].assign(
        **{"Hora": 3, "Hora Mes": 3, "Cuarto de Hora": 9,
           "Energia_Positiva": 0.0, "Energia_Negativa": 0.0,
           "Copia_Ventana": 2}
    )
    base = pd.concat([base, siguiente], ignore_index=True)
    df = nucleo.completar_calculo_e_costos_grupos(
        base, subastas(), {"sae a": 0.4}, None, fd_csf, fd_cpf,
        registrar=silencio,
    )
    return df, []


class ImpactoFDECostos(unittest.TestCase):

    def test_con_fd_real_el_impacto_es_fd_1_menos_real(self):
        df, _ = calcular()
        tabla = impacto_fd_e_costos(df, {"sae a": 0.4})

        self.assertEqual(len(tabla), 2)
        fila = tabla.iloc[0]
        self.assertEqual(fila["Configuracion"], "SAE A")
        self.assertAlmostEqual(fila[COL_MONTO_REAL], float(df["BC"].sum()))
        self.assertGreater(fila[COL_MONTO_FD_1], fila[COL_MONTO_REAL])
        self.assertAlmostEqual(
            fila[COL_IMPACTO], fila[COL_MONTO_FD_1] - fila[COL_MONTO_REAL]
        )

    def test_con_fd_1_el_impacto_es_cero(self):
        unos = {1: (1.0, 1.0), 2: (1.0, 1.0)}
        df, _ = calcular(
            fd_cpf=bloque_fd("CPF(+)", "CPF(-)", unos),
            fd_csf=bloque_fd("CSF(+)", "CSF(-)", unos),
        )
        tabla = impacto_fd_e_costos(df, {"sae a": 0.4})
        self.assertAlmostEqual(float(tabla[COL_IMPACTO].sum()), 0.0)
        self.assertGreater(float(tabla[COL_MONTO_REAL].sum()), 0.0)

    def test_no_toca_la_hoja_real(self):
        df, _ = calcular(fd_cpf=FD_CPF, fd_csf=FD_CSF)
        antes = df.copy()
        impacto_fd_e_costos(df, {"sae a": 0.4})
        pd.testing.assert_frame_equal(df, antes)


CENTRAL, BARRA = "SAE-DEMO", "B-DEMO"


def _re545(fd):
    """Una central, ventana 5 (no es la ultima: la 6 va despues)."""

    filas, dic_cmg = [], {}
    for ventana, dia in ((5, 30), (6, 31)):
        for h in (9, 10, 11):
            for q in range(4):
                cuarto = (24 * (dia - 1) + h - 1) * 4 + q + 1
                filas.append({
                    "Mes": 3, "Dia": dia, "Hora": h, "Minutos": q * 15,
                    "Hora Mes": 24 * (dia - 1) + h, "Cuarto de Hora": cuarto,
                    "clave": CENTRAL,
                    "Gen_Unidad": {9: -1000.0, 10: 500.0, 11: 600.0}[h],
                    "SoC": 0.2, "Ventana": ventana, "Copia_Ventana": ventana,
                    "Ventana_No_Completa": 0,
                })
                dic_cmg[BARRA.upper() + "|" + _normaliza_cuarto(cuarto)] = (
                    (20.0, 20.0) if h == 9 else (80.0, 80.0)
                )
    k = normalizar(CENTRAL)
    re = construir_calculo_re545(
        pd.DataFrame(filas), {k: BARRA}, dic_cmg, registrar=silencio
    )
    subastas = pd.DataFrame([
        {"Concepto": "CPF(+)", "Control": "CPF", "Sub_Baj": "SUBIDA",
         "Mes": 3, "Dia": dia, "Hora_dia": h, "Hora_mes": 24 * (dia - 1) + h,
         "Configuración": CENTRAL, "Energía SSCC": 3.0, "FD": fd, "FMA": 1.0}
        for dia in (30, 31) for h in (9, 10, 11)
    ])
    capacidad, eficiencia, factor = {k: 40.0}, {k: 0.85}, {k: 10.0}
    re = completar_calculo_re545(
        re, subastas, capacidad, eficiencia, registrar=silencio
    )
    oferta = pd.DataFrame([
        {"Central": CENTRAL, "Ventana T": v, "Oferta": 8, "Completa": 1}
        for v in (5, 6)
    ])
    resumen = construir_resumen_ventanas_re545(
        re, oferta, capacidad, registrar=silencio
    )
    for interno, serie in calcular_componentes_re545(
        re, resumen, factor, registrar=silencio
    ).items():
        re[interno] = serie
    return re, subastas, oferta, capacidad, factor


class ImpactoFDRE545(unittest.TestCase):

    def _tabla(self, fd):
        re, subastas, oferta, capacidad, factor = _re545(fd)
        return re, impacto_fd_re545(re, subastas, oferta, capacidad, factor)

    def test_fd_bajo_uno_deja_plata_sin_pagar(self):
        re, tabla = self._tabla(0.5)
        fila = tabla.loc[tabla[COL_VENTANA_RE545].eq(5)].iloc[0]
        real = float(pd.to_numeric(re.loc[re["T"].eq(5), "CE"]).sum())
        self.assertAlmostEqual(fila[COL_MONTO_REAL], real)
        self.assertGreater(fila[COL_MONTO_FD_1], fila[COL_MONTO_REAL])
        self.assertAlmostEqual(
            fila[COL_IMPACTO], fila[COL_MONTO_FD_1] - fila[COL_MONTO_REAL]
        )

    def test_con_fd_1_no_hay_impacto(self):
        _, tabla = self._tabla(1.0)
        self.assertGreater(float(tabla[COL_MONTO_REAL].sum()), 0.0)
        self.assertAlmostEqual(float(tabla[COL_IMPACTO].abs().sum()), 0.0)

    def test_la_ultima_ventana_sigue_en_cero(self):
        _, tabla = self._tabla(0.5)
        ultima = tabla.loc[tabla[COL_VENTANA_RE545].eq(6)].iloc[0]
        self.assertEqual(ultima[COL_MONTO_FD_1], 0.0)
        self.assertEqual(ultima[COL_IMPACTO], 0.0)


if __name__ == "__main__":
    unittest.main()
