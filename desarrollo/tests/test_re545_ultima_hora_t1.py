# -*- coding: utf-8 -*-
"""
Energia Asignada Ultima hora (BZ) de RE545, obs. O2026-0053532 (AES):
con el flag de la ventana T+1 en 1, se cuentan sus inyecciones reales en
orden cronologico hasta completar el Margen ultima hora de la ventana T
(BX) o hasta el primer retiro. Antes eran 8 kWh fijos por cuarto.
"""

import unittest

import pandas as pd

from Script.nucleo.re545_componentes import calcular_componentes_re545
from desarrollo.tests.test_impacto_fd import _re545

silencio = lambda *a, **kw: None  # noqa: E731


def _bz(margen, energias_v6):
    """BZ de la ventana 6 con el flag en 1 y el margen de la 5 dado."""

    re, _, _, _, factor = _re545(1.0)
    v6 = re["T"].eq(6)
    positiva = [max(e, 0.0) for e in energias_v6]
    negativa = [min(e, 0.0) for e in energias_v6]
    re.loc[v6, "Energia_Positiva"] = positiva
    re.loc[v6, "Energia_Negativa"] = negativa
    resumen = pd.DataFrame({
        "Central": ["SAE-DEMO", "SAE-DEMO"], "Ventana": [5, 6],
        "Edisp_T": [0.0, 0.0], "Margen ultima hora": [margen, 0.0],
        "flag ultima hora": [0, 1],
    })
    columnas = calcular_componentes_re545(re, resumen, factor, registrar=silencio)
    return (
        list(columnas["BX"][v6]), list(columnas["BZ"][v6]),
        list(columnas["BZ"][~v6]),
    )


class UltimaHoraEnTMas1(unittest.TestCase):

    def test_cuenta_inyecciones_reales_hasta_el_margen(self):
        # 12 cuartos: 4 de 100, 4 de 0 y 4 de 50; margen 450.
        bx, bz, otra = _bz(450.0, [100.0] * 4 + [0.0] * 4 + [50.0] * 4)
        self.assertEqual(set(bx), {450.0})
        self.assertEqual(bz, [100.0] * 4 + [0.0] * 4 + [50.0, 0.0, 0.0, 0.0])
        self.assertEqual(sum(otra), 0.0)  # la ventana 5 no tiene flag

    def test_se_corta_en_el_primer_retiro(self):
        bz = _bz(1000.0, [100.0, 100.0, -20.0] + [100.0] * 9)[1]
        self.assertEqual(bz, [100.0, 100.0] + [0.0] * 10)

    def test_sin_margen_no_se_asigna_nada(self):
        self.assertEqual(sum(_bz(0.0, [100.0] * 12)[1]), 0.0)


if __name__ == "__main__":
    unittest.main()
