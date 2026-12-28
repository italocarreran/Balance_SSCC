# -*- coding: utf-8 -*-
"""
Experimento de la ventana que cruza el fin de mes (mirar hacia adelante),
desarrollo/experimentos/ventana_cruzada.py. Pedido del usuario
(2026-12-21): "hacer el ejercicio de ejemplo con octubre y noviembre", y
que el archivo que genera termine con lo que traen los 11_ despues del
AAMM (Preliminar, Definitivo...), completo.

Usa el caso sintetico de test_ofertas_ventana_0 (31-oct y 1-2 nov, FD y
FMA = 1), con los 11_ renombrados con sufijo.
"""

import unittest

import pandas as pd

from desarrollo.experimentos import ventana_cruzada as vc
from desarrollo.tests.test_ofertas_ventana_0 import Caso


class Nombres(unittest.TestCase):

    def test_aamm_y_lo_que_venga_despues(self):
        self.assertEqual(vc.partes_nombre("11_PAGOS_BESS_2611_Definitivo.xlsx"), ("2611", "_Definitivo"))
        self.assertEqual(vc.partes_nombre("11_PAGOS_BESS_2610 Preliminar 2.xlsx"), ("2610", " Preliminar 2"))
        self.assertEqual(vc.partes_nombre("11_PAGOS_BESS_2611.xlsx"), ("2611", ""))


class Estimado(unittest.TestCase):

    def test_promedio_del_mes_anterior_en_los_periodos_1_a_9(self):
        anterior = pd.DataFrame({
            "Mes": [10, 10, 10, 10], "Dia": [30, 31, 31, 31], "Hora_dia": [3, 3, 3, 12],
            "Configuración": ["A"] * 4, "Concepto": ["CPF(+)"] * 4,
            "FD": [0.8, 0.6, 1.0, 0.1], "FMA": [1.0, 1.0, 1.0, 1.0],
        })
        estimado = vc.estimar_fd_fma(anterior, 10)
        self.assertEqual(len(estimado), 1)  # la hora 12 no cuenta
        self.assertAlmostEqual(estimado["FD"].iloc[0], 0.8)

        mes = pd.DataFrame({
            "Mes": [10, 11, 11, 11, 11], "Dia": [31, 1, 1, 1, 2], "Hora_dia": [3, 3, 5, 12, 3],
            "Configuración": ["A", "A", "A", "A", "A"], "Concepto": ["CPF(+)"] * 5,
            "FD": [0.5] * 5, "FMA": [1.0] * 5,
        })
        nuevo, cambiadas, sin_dato = vc.subastas_con_estimado(mes, estimado, 11)
        # Solo el 1-nov de 1 a 9: la hora 3 con el estimado, la 5 sin dato -> 1.
        self.assertEqual((cambiadas, sin_dato), (2, 1))
        self.assertEqual([round(x, 9) for x in nuevo["FD"]], [0.5, 0.8, 1.0, 0.5, 0.5])


class DePuntaAPunta(Caso):

    def test_los_escenarios_de_la_ventana_0(self):
        self.traer()
        anterior = next(self.dir_antes.glob("11_PAGOS_BESS_2610*"))
        anterior.rename(anterior.with_name("11_PAGOS_BESS_2610_Definitivo.xlsx"))
        nov = self.nov.rename(self.nov.with_name("11_PAGOS_BESS_2611_Preliminar.xlsx"))

        final = vc.main(nov, escribir=lambda *_: None)

        self.assertEqual(final.name, "Ventana_cruzada_2610_Definitivo_2611_Preliminar.xlsx")
        self.assertTrue(final.exists())
        total = vc.main.ultima_tabla.loc["TOTAL"]
        self.assertGreater(total[vc.C_HOY], 0)
        # Mirar adelante con datos reales: el mismo monto, partido.
        self.assertAlmostEqual(total[vc.C_REAL_ANT] + total[vc.C_REAL_MES], total[vc.C_HOY], places=4)
        self.assertGreater(total[vc.C_REAL_ANT], 0)
        # Con FD y FMA = 1 en los dos meses, el estimado es el real.
        self.assertAlmostEqual(total[vc.C_CORRECCION], 0.0, places=4)
        # Las parciales se calculan aparte.
        self.assertAlmostEqual(total[vc.C_PAR_TOTAL], total[vc.C_PAR_ANT] + total[vc.C_PAR_MES], places=4)
        self.assertGreater(total[vc.C_PAR_ANT], 0)


if __name__ == "__main__":
    unittest.main()
