# -*- coding: utf-8 -*-
"""Herramientas/Comparador_Versiones_15min.py: compara dos versiones de SC, C.Frec y RCO."""

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Herramientas"))
import Comparador_Versiones_15min as cv  # noqa: E402


def escribir(ruta, filas, encabezado_extra=0, sep=","):
    df = pd.DataFrame(filas)
    with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
        for _ in range(encabezado_extra):
            f.write("titulo\n")
        df.to_csv(f, index=False, sep=sep)


def fila_sc(hora, cmg, gen=10.0, cv_=100.0, dolar=900.0, unidad="U1"):
    return {"FECHA_HORA": f"2026-11-01 {hora:02d}:00", "CUARTO_HORA": 1,
            "CONFIGURACION": "C1", "UNIDAD GENERADORA": unidad,
            "CV": cv_, "CMg[USD/MWh]": cmg, "GENERACION": gen, "Dolar": dolar,
            "Tipo": "A", "Sobrecosto": (cv_ - cmg) * gen * dolar}


class TestComparador(unittest.TestCase):

    def test_sc_separa_el_efecto_del_cmg(self):
        with tempfile.TemporaryDirectory() as tmp:
            v1, v2 = Path(tmp) / "Sobrecostos_energia_2611_v1.csv", Path(tmp) / "Sobrecostos_energia_2611_v2.csv"
            escribir(v1, [fila_sc(1, 50), fila_sc(2, 60), fila_sc(3, 70, unidad="U2")])
            # Hora 1 cambia el CMg, hora 2 igual, hora 3 se elimina, hora 4 es nueva.
            escribir(v2, [fila_sc(1, 40), fila_sc(2, 60), fila_sc(4, 70)],
                     encabezado_extra=2, sep=";")
            res, det = cv.comparar("SC", v1, v2, log=lambda *_: None)
            self.assertEqual(res["estados"]["Modificada"], 1)
            self.assertEqual(res["estados"]["Nueva (solo v2)"], 1)
            self.assertEqual(res["estados"]["Eliminada (solo v1)"], 1)
            mod = det[det["Estado"].eq("Modificada")].iloc[0]
            self.assertEqual(mod["Causa principal"], "CMg")
            self.assertAlmostEqual(mod["Efecto CMg"], 10 * 10 * 900)
            self.assertEqual(mod["Fórmula reproduce"], "Sí")

            salida = Path(tmp) / "comparacion.xlsx"
            cv.escribir_excel([(res, det)], salida, log=lambda *_: None)
            hojas = pd.read_excel(salida, sheet_name=None)
            self.assertEqual(list(hojas), ["Resumen", "SC"])
            self.assertEqual(len(hojas["SC"]), 3)

    def test_busca_el_archivo_en_la_carpeta(self):
        with tempfile.TemporaryDirectory() as tmp:
            escribir(Path(tmp) / "Sobrecostos_energia_2611.csv", [fila_sc(1, 50)])
            (Path(tmp) / "Sobrecostos_energia_2611_resumen.csv").write_text("x\n1\n")
            hallado = cv.buscar_archivo(tmp, cv.COMPARACIONES["SC"]["patron"], "Sobrecosto")
            self.assertEqual(hallado.name, "Sobrecostos_energia_2611.csv")

    def test_cfrec_y_rco(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = {"FECHA_HORA": "2026-11-01 10:00", "CUARTO_HORA": 2, "CONFIGURACION": "C1",
                    "UNIDAD GENERADORA": "U1", "CV": 100.0, "CMg[USD/MWh]": 50.0,
                    "GENERACION": 10.0, "Dolar": 900.0}
            uno = dict(base, Sobrecosto_SinFD=450000.0, Sobrecosto=225000.0)
            dos = dict(base, Sobrecosto_SinFD=450000.0, Sobrecosto=360000.0)
            a, b = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            escribir(a, [uno])
            escribir(b, [dos])
            res, det = cv.comparar("Cfrec", a, b, log=lambda *_: None)
            self.assertEqual(det.iloc[0]["Causa principal"], "FD / descuento")

            rco = dict(base, MRE_Total=5.0, CVd=40.0, FD_equivalente=1.0, FA=0)
            rco1 = dict(rco, RCO=5 * (50 - 40) * 900 + (100 - 40) * 10 * 900)
            rco2 = dict(rco, CVd=30.0, RCO=5 * (50 - 30) * 900 + (100 - 30) * 10 * 900)
            escribir(a, [rco1])
            escribir(b, [rco2])
            res, det = cv.comparar("RCO", a, b, log=lambda *_: None)
            self.assertEqual(det.iloc[0]["Fórmula reproduce"], "Sí")
            self.assertEqual(det.iloc[0]["Causa principal"], "CVd")


if __name__ == "__main__":
    unittest.main()
