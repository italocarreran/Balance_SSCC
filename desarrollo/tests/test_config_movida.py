# -*- coding: utf-8 -*-
"""__config__ adentro del balance (2026-12-27) y lo que se trae de las de antes."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from Script import config
from Script.nucleo import sellos

REPO = Path(__file__).resolve().parents[2]


def _escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos), encoding="utf-8")


class TestConfigMovida(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name).resolve()
        self.programa = self.raiz / "Balance_SSCC"
        self.nueva = self.programa / "__config__"
        self.al_lado = self.raiz / "__config__"
        self.revisor = self.raiz / "Revisor_Relq" / "__config__"
        carpeta, anteriores = config.carpetas_de_config(self.programa)
        self.assertEqual(carpeta, self.nueva)
        parche = mock.patch.multiple(
            config,
            CARPETA_CONFIG=carpeta,
            CARPETAS_ANTERIORES=anteriores,
            RUTA_CONFIG=carpeta / "config.json",
            RUTA_TOKENS=carpeta / "tks.json",
            RUTA_CONFIG_ANTIGUA=self.programa / "config.json",
        )
        parche.start()
        self.addCleanup(parche.stop)

    def test_tokens_del_revisor_se_copian(self):
        datos = {"coordinador": {"prmte": "AAA", "generacion_real": "BBB"}}
        _escribir(self.revisor / "tks.json", datos)
        # Se encuentran aunque todavia no se hayan copiado.
        self.assertEqual(config.clave_api(config.CLAVE_PRMTE), "AAA")
        config.traer_de_antes()
        self.assertEqual(
            json.loads((self.nueva / "tks.json").read_text("utf-8")), datos)
        self.assertEqual(
            json.loads((self.revisor / "tks.json").read_text("utf-8")), datos)

    def test_tokens_en_claves_api_de_una_de_antes(self):
        for carpeta, clave in ((self.revisor, "prmte"),
                               (self.al_lado, "generacion_real")):
            _escribir(carpeta / "config.json", {"claves_api": {clave: "X" + clave}})
        self.assertEqual(config.clave_api("prmte"), "Xprmte")
        config.traer_de_antes()
        self.assertEqual(
            json.loads((self.nueva / "tks.json").read_text("utf-8")),
            {"coordinador": {"prmte": "Xprmte",
                             "generacion_real": "Xgeneracion_real"}})

    def test_los_tokens_de_adentro_mandan(self):
        _escribir(self.nueva / "tks.json", {"coordinador": {"prmte": "NUEVO"}})
        _escribir(self.al_lado / "tks.json", {
            "coordinador": {"prmte": "VIEJO", "generacion_real": "BBB"}})
        config.traer_de_antes()
        self.assertEqual(
            json.loads((self.nueva / "tks.json").read_text("utf-8")),
            {"coordinador": {"prmte": "NUEVO", "generacion_real": "BBB"}})

    def test_ajustes_de_las_dos_de_antes(self):
        _escribir(self.revisor / "config.json", {config.MODO_BESS: {"PC1_italo": {
            "aamm": "2605", "proceso": "R01P",
            "carpetas_por_periodo": {"2605": "T:/mayo"}}}})
        al_lado = {config.MODO_BESS: {"PC1_italo": {
            "aamm": "2606", "carpetas_por_periodo": {"2606": "T:/junio"}}}}
        _escribir(self.al_lado / "config.json", al_lado)
        self.assertEqual(config.seccion_usuario(config.MODO_BESS, "PC1_italo"), {
            "aamm": "2606", "proceso": "R01P",
            "carpetas_por_periodo": {"2605": "T:/mayo", "2606": "T:/junio"}})
        config.actualizar_seccion_usuario(
            config.MODO_BESS, "PC1_italo", {"aamm": "2604"})
        self.assertEqual(
            config.seccion_usuario(config.MODO_BESS, "PC1_italo")["aamm"], "2604")
        self.assertEqual(
            json.loads((self.al_lado / "config.json").read_text("utf-8")), al_lado)

    def test_listas_de_las_herramientas(self):
        _escribir(self.revisor / "puntos_prmte.json", {"puntos": [1]})
        _escribir(self.revisor / "comparar_meses.json", {"a": "viejo"})
        _escribir(self.nueva / "comparar_meses.json", {"a": "nuevo"})
        config.traer_de_antes()
        for nombre, esperado in (("puntos_prmte.json", {"puntos": [1]}),
                                 ("comparar_meses.json", {"a": "nuevo"})):
            self.assertEqual(
                json.loads((self.nueva / nombre).read_text("utf-8")), esperado)

    def test_de_cada_hoja_vale_el_sello_mas_nuevo(self):
        libro = self.raiz / "caso" / "11_PAGOS_BESS_2606.xlsx"
        self.assertTrue(sellos.ruta_sellos(libro).is_relative_to(self.nueva))
        _escribir(sellos.ruta_sellos(libro, self.revisor), {"A": 10, "B": 50})
        _escribir(sellos.ruta_sellos(libro, self.al_lado), {"A": 20, "B": 5})
        self.assertEqual(sellos.leer_sellos(libro), {"A": 20, "B": 50})
        sellos.sellar(libro, ["C"], 7)
        self.assertEqual(
            json.loads(sellos.ruta_sellos(libro).read_text("utf-8")),
            {"A": 20, "B": 50, "C": 7})

    def test_herramientas(self):
        self.revisor.mkdir(parents=True)
        carpeta = self.programa / "Herramientas"
        carpeta.mkdir(parents=True)
        for nombre in ("Buscar_Puntos_PRMTE", "Buscar_Rutas_PI",
                       "Comparar_meses_BESS", "Actualizar_desde_GitHub"):
            with self.subTest(nombre):
                codigo = (REPO / "Herramientas" / f"{nombre}.py").read_text("utf-8")
                copia = carpeta / f"{nombre}.py"
                copia.write_text(codigo, encoding="utf-8")
                spec = importlib.util.spec_from_file_location(nombre, copia)
                modulo = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(modulo)
                except ImportError as error:
                    self.skipTest(str(error))
                self.assertEqual(modulo.carpeta_config(), self.revisor)
                self.nueva.mkdir()
                self.assertEqual(modulo.carpeta_config(), self.nueva)
                self.nueva.rmdir()


if __name__ == "__main__":
    unittest.main()
