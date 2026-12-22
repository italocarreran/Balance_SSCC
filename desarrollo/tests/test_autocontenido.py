# -*- coding: utf-8 -*-
"""
Todo calculo sale de la planilla (pedido del usuario 2026-12-22): "todo
tiene que ser autocontenido [...] lo unico que se corre que viene de
afuera es cuando yo importo cosas".

Se importa y calcula un noviembre con su ventana 0 de octubre, se BORRAN
las carpetas de origen, se vuelve a calcular todo y tiene que dar lo
mismo. Y lo que se corrige a mano en una hoja importada se respeta.
"""

import shutil
import unittest
import zipfile

import openpyxl
import pandas as pd

from Script import nucleo
from Script.nucleo import recalculo
from Script.nucleo.parametros import HOJA_COMPENSACION_CENTRAL, HOJA_MES_ANTERIOR
from desarrollo.tests.test_ofertas_ventana_0 import Caso, silencio

CALCULO = {"ecostos", "re545"}
TODAS = CALCULO | {"compensacion_central", "prorrata_retiros", "resumen"}
HOJAS = (
    nucleo.HOJA_CALCULO_ECOSTOS, nucleo.HOJA_CALCULO_RE545,
    HOJA_COMPENSACION_CENTRAL, nucleo.HOJA_PRORRATA_RETIROS, nucleo.HOJA_RESUMEN,
)
VIEJO, NUEVO = "El Roble Solar SpA", "El_Roble_Solar_SpA"


class Autocontenido(Caso):

    def setUp(self):
        super().setUp()
        self.libro = self.base / nucleo.nombre_salida("2611")
        self.traer()
        # El mismo pagador en noviembre (Excel de prorrata) y en octubre
        # (11_ anterior), con el nombre con espacios.
        self._renombrar(self.dir_antes / self.oct.name, "OCTUBRE A", VIEJO,
                        (nucleo.HOJA_PRORRATA_RETIROS,))
        carpeta = self.base / "Prorrata retiros"
        carpeta.mkdir()
        pd.DataFrame({
            "Cuarto de Hora": list(range(1, 193)) * 2,
            "Suministrador": [VIEJO] * 192 + ["OTRA"] * 192,
            "Prorrata": [0.4] * 192 + [0.6] * 192,
        }).to_excel(carpeta / "Prorrata_Retiros_2611_def.xlsx",
                    sheet_name="Prorrata 15min", index=False)
        nucleo.generar_consolidado(
            self.base, "2611", {"centrales", "mes_anterior"}, registrar=silencio)

    def _pagos(self, secciones):
        lineas = []
        nucleo.generar_pagos_bess(
            self.base, set(secciones), registrar=lineas.append, aamm="2611")
        return "\n".join(str(l) for l in lineas)

    def _borrar_origenes(self):
        for carpeta in (self.dir_antes, self.base / "Prorrata retiros",
                        self.base / "Auxiliares", self.base / "Cmg"):
            shutil.rmtree(carpeta)

    @staticmethod
    def _renombrar(ruta, de, a, hojas):
        libro = openpyxl.load_workbook(ruta)
        n = 0
        for hoja in hojas:
            for fila in libro[hoja].iter_rows():
                for celda in fila:
                    if celda.value == de:
                        celda.value = a
                        n += 1
        libro.save(ruta)
        assert n, (ruta, de)

    def _editar_prorrata(self, *cambios):
        """
        Reemplaza textos en la hoja PRORRATA_RETIROS como si se editara en
        Excel. No con openpyxl: borraria los valores ya calculados de las
        formulas de las otras hojas, que Excel si guarda.
        """

        copia = self.libro.with_suffix(".tmp")
        editadas = 0
        with zipfile.ZipFile(self.libro) as viejo, zipfile.ZipFile(copia, "w") as nuevo:
            for info in viejo.infolist():
                datos = viejo.read(info)
                if "reparto del monto del cuarto".encode() in datos:
                    for de, a in cambios:
                        self.assertIn(de.encode(), datos)
                        datos = datos.replace(de.encode(), a.encode())
                    editadas += 1
                nuevo.writestr(info, datos)
        self.assertEqual(editadas, 1)
        copia.replace(self.libro)

    def _hojas(self, ruta=None):
        with pd.ExcelFile(ruta or self.libro) as libro:
            return {h: pd.read_excel(libro, sheet_name=h, header=None) for h in HOJAS}

    def _resumen(self):
        df = pd.read_excel(self.libro, sheet_name=nucleo.HOJA_RESUMEN, header=2)
        df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]
        df.columns = [str(c).split(" [")[0] for c in df.columns]
        return df.dropna(subset=["NOMBRE"]).set_index("NOMBRE")

    def _iguales(self, esperado, actual):
        for hoja in HOJAS:
            pd.testing.assert_frame_equal(esperado[hoja], actual[hoja], obj=hoja)

    def test_sin_las_carpetas_da_exactamente_lo_mismo(self):
        self._pagos(TODAS)
        antes = self._hojas()
        bloques = pd.to_numeric(antes[nucleo.HOJA_PRORRATA_RETIROS].iloc[3:, 4])
        self.assertEqual((bloques.min(), (bloques < 0).sum()), (-60, 120))
        self._borrar_origenes()
        for secciones in ({"ecostos"}, {"re545"}, {"compensacion_central"},
                          {"prorrata_retiros"}, {"resumen"}):
            self._pagos(secciones)
        self._iguales(antes, self._hojas())

    def test_la_hoja_da_lo_mismo_que_leer_el_11(self):
        self._pagos(TODAS)
        desde_hoja = self._hojas()
        libro = openpyxl.load_workbook(self.libro)
        del libro[HOJA_MES_ANTERIOR]
        libro.save(self.libro)
        texto = self._pagos(TODAS)
        self.assertIn("se importa ahora", texto)
        self._iguales(desde_hoja, self._hojas())
        # Y quedo importada: la proxima ya no abre el 11_.
        self.assertIn(HOJA_MES_ANTERIOR, pd.ExcelFile(self.libro).sheet_names)
        self.assertNotIn("se importa ahora", self._pagos({"ecostos"}))

    def test_el_nombre_corregido_en_la_hoja_llega_al_resumen(self):
        self._pagos(TODAS)
        antes = self._resumen()
        self._editar_prorrata((VIEJO, NUEVO))
        texto = self._pagos({"resumen"})
        self.assertNotIn("Prorrata_Retiros_2611", texto)
        despues = self._resumen()
        self.assertNotIn(VIEJO, despues.index)
        self.assertAlmostEqual(despues.loc[NUEVO, "PAGA"], antes.loc[VIEJO, "PAGA"])
        self.assertEqual(len(despues), len(antes))

    def test_si_cambia_el_calculo_el_resumen_pone_al_dia_la_prorrata(self):
        self._pagos(TODAS)
        # Como si la hoja fuera de un calculo anterior: otro monto en el
        # primer cuarto que tiene plata.
        monto = next(
            v for v in self._hojas()[nucleo.HOJA_PRORRATA_RETIROS].iloc[3:, 2] if v
        )
        self._editar_prorrata(
            (VIEJO, NUEVO), (f"<v>{monto}</v>", f"<v>{monto + 1000}</v>"))
        self.assertIn("se actualiza tambien", self._pagos({"resumen"}))
        hojas = self._hojas()[nucleo.HOJA_PRORRATA_RETIROS]
        self.assertIn(NUEVO, set(hojas[5]))
        self.assertNotIn(VIEJO, set(hojas[5]) | set(hojas[10]))
        # Al dia: la segunda vez no la vuelve a escribir.
        self.assertNotIn("se actualiza tambien", self._pagos({"resumen"}))

    def test_un_peso_corregido_tambien_pone_al_dia_la_prorrata(self):
        self._pagos(TODAS)
        self._editar_prorrata(("<v>0.4</v>", "<v>0.9</v>"))
        self.assertIn("se actualiza tambien", self._pagos({"resumen"}))
        hoja = self._hojas()[nucleo.HOJA_PRORRATA_RETIROS]
        totales = dict(zip(hoja.iloc[3:, 9], hoja.iloc[3:, 10]))
        for nombre, paga in self._resumen()["PAGA"].items():
            if paga:
                self.assertAlmostEqual(totales[nombre], paga)

    def test_un_11_anterior_sin_fma_sirve_para_e_costos(self):
        for ruta in (self.dir_antes / self.oct.name, self.libro):
            libro = openpyxl.load_workbook(ruta)
            del libro[nucleo.HOJA_FMA if ruta != self.libro else HOJA_MES_ANTERIOR]
            libro.save(ruta)
        self.assertIn("no trae el FMA", self._pagos({"ecostos"}))
        with self.assertRaises(nucleo.ErrorEntrada) as error:
            self._pagos({"re545"})
        self.assertIn("no trae el FMA", str(error.exception))

    def test_el_recalculo_de_los_coordinados_trae_la_ventana_0(self):
        self._pagos(TODAS)
        self._borrar_origenes()
        copia = recalculo.recalcular(self.libro, TODAS, registrar=silencio)
        self._iguales(self._hojas(), self._hojas(copia))

    def test_una_hoja_de_otro_mes_no_se_usa(self):
        from Script.nucleo import hoja_mes_anterior

        avisos = []
        self.assertIsNone(hoja_mes_anterior.leer(self.libro, 2026, 12, avisos.append))
        self.assertIn("es de 2610", avisos[0])
        self.assertIsNotNone(hoja_mes_anterior.leer(self.libro, 2026, 11, silencio))

    def test_el_arbol_muestra_la_hoja_solo_si_corresponde(self):
        def ids(aamm):
            return {f["id"]: f["estado"]
                    for f in nucleo.revisar_estructura(self.base, aamm)[1]}
        self.assertEqual(ids("2611")["consolidado:mes_anterior"], "ok")
        self.assertNotIn("consolidado:mes_anterior", ids("2610"))


if __name__ == "__main__":
    unittest.main()
