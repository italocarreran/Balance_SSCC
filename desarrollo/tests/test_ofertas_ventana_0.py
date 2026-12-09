# -*- coding: utf-8 -*-
"""
Ventana 0 completa desde noviembre 2026 (pedido del usuario, 2026-12-09):
"para noviembre tiene que tomar la ultima ventana de octubre y dejar
pendiente la ultima ventana de noviembre". La oferta completa de la
ventana 0 exige tambien el 31 de octubre (desde INICIO_VENTANA), que sale
del *OfertasSSCC* de octubre dejado en la misma carpeta Ofertas/.
"""

import os
import tempfile
import time
import unittest
from pathlib import Path

import pandas as pd

from Script.nucleo import rutas as rutas_mod
from Script.nucleo.medidores import construir_ofertas_sscc

silencio = lambda *a, **k: None  # noqa: E731

DICCIONARIO = pd.DataFrame([
    [None] * 5,
    ["Balance_BESS", "FD", "Subastas", "Ofertas", "FMA_CPF"],
    ["SAE-UNO", "BESS UNO", "SAE-UNO-SUB", "BESS UNO", "Uno - BESS"],
    ["SAE-DOS", "BESS DOS", "SAE-DOS-SUB", "BESS DOS", "Dos - BESS"],
])


def _archivo_ofertas(ruta, anio, mes, dias, incompletos=()):
    """Ofertas con CPF_RS en todas las horas; (nombre, dia, hora) en incompletos sin ofertar."""

    filas = [["Nombre", "Año", "Mes", "Día", "Hora", "x", "y", "Servicio", "Ofertado"]]
    for nombre in ("BESS UNO", "BESS DOS"):
        for dia in dias:
            for hora in range(1, 25):
                si = "No" if (nombre, dia, hora) in incompletos else "Sí"
                filas.append([nombre, anio, mes, dia, hora, None, None, "CPF_RS", si])
    pd.DataFrame(filas).to_excel(ruta, index=False, header=False)
    return ruta


def _medidores(dias=30):
    filas = []
    for clave in ("SAE-UNO", "SAE-DOS"):
        for dia in range(1, dias + 1):
            for hora in range(1, 25):
                for _ in range(4):
                    filas.append({
                        "clave": clave, "Dia": dia,
                        "Ventana": dia if hora >= 10 else dia - 1,
                    })
    return pd.DataFrame(filas)


def _completa(resumen, central, ventana):
    fila = resumen[(resumen["Central"] == central) & (resumen["Ventana T"] == ventana)]
    return int(fila["Completa"].iloc[0]), float(fila["Oferta"].iloc[0])


class BuscarArchivos(unittest.TestCase):

    def test_cada_mes_por_lo_que_trae_adentro(self):
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            nov = _archivo_ofertas(carpeta / "Ofertas_OfertasSSCC_nov.xlsx", 2026, 11, [1, 2])
            octubre = _archivo_ofertas(carpeta / "OfertasSSCC_octubre.xlsx", 2026, 10, [30, 31])
            # El de octubre se dejo despues: igual no pasa por el del mes.
            ahora = time.time()
            os.utime(nov, (ahora - 100, ahora - 100))
            os.utime(octubre, (ahora, ahora))
            self.assertEqual(rutas_mod.buscar_archivo_ofertas(carpeta, 2026, 11), nov)
            self.assertEqual(rutas_mod.buscar_archivo_ofertas_anterior(carpeta, 2026, 11), octubre)
            # Octubre (el caso de octubre) toma el suyo y no tiene anterior.
            self.assertEqual(rutas_mod.buscar_archivo_ofertas(carpeta, 2026, 10), octubre)
            self.assertIsNone(rutas_mod.buscar_archivo_ofertas_anterior(carpeta, 2026, 10))

    def test_enero_busca_diciembre(self):
        self.assertEqual(rutas_mod.mes_anterior(2027, 1), (2026, 12))


class VentanaCero(unittest.TestCase):

    def _correr(self, anio, mes, incompletos_nov=(), incompletos_oct=(), con_octubre=True):
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            nov = _archivo_ofertas(
                carpeta / "OfertasSSCC_nov.xlsx", 2026, 11, range(1, 31), incompletos_nov
            )
            anterior = None
            if con_octubre:
                anterior = _archivo_ofertas(
                    carpeta / "OfertasSSCC_oct.xlsx", 2026, 10, range(1, 32), incompletos_oct
                )
            df_wxy, resumen, avisos = construir_ofertas_sscc(
                _medidores(), nov, DICCIONARIO, anio, mes, registrar=silencio,
                ruta_ofertas_anterior=anterior,
            )
        return df_wxy, resumen, avisos

    def test_con_los_dos_dias_completos_la_ventana_0_es_completa(self):
        _, resumen, _ = self._correr(2026, 11)
        self.assertEqual(_completa(resumen, "SAE-UNO", 0), (1, 96.0))
        # La ultima de noviembre (30) sigue pendiente: no esta en el resumen.
        self.assertFalse((resumen["Ventana T"] == 30).any())
        self.assertEqual(_completa(resumen, "SAE-UNO", 29), (1, 96.0))

    def test_el_31_de_octubre_incompleto_deja_la_ventana_0_incompleta(self):
        _, resumen, _ = self._correr(2026, 11, incompletos_oct={("BESS UNO", 31, 20)})
        self.assertEqual(_completa(resumen, "SAE-UNO", 0), (0, 36.0))
        self.assertEqual(_completa(resumen, "SAE-DOS", 0), (1, 96.0))

    def test_una_hora_del_31_antes_del_inicio_tambien_cuenta(self):
        # La oferta completa es del dia: si falta la hora 3 del 31, el dia
        # no esta completo y la ventana 0 tampoco.
        _, resumen, _ = self._correr(2026, 11, incompletos_oct={("BESS DOS", 31, 3)})
        self.assertEqual(_completa(resumen, "SAE-DOS", 0)[0], 0)

    def test_el_1_de_noviembre_incompleto_tambien(self):
        _, resumen, _ = self._correr(2026, 11, incompletos_nov={("BESS UNO", 1, 2)})
        self.assertEqual(_completa(resumen, "SAE-UNO", 0), (0, 60.0))

    def test_sin_el_archivo_de_octubre_avisa_y_queda_como_antes(self):
        _, resumen, avisos = self._correr(2026, 11, con_octubre=False)
        self.assertEqual(_completa(resumen, "SAE-UNO", 0), (1, 36.0))
        self.assertTrue(any("mes anterior" in a for a in avisos))

    def test_antes_de_noviembre_no_se_mira_el_mes_anterior(self):
        _, resumen, avisos = self._correr(2026, 10, con_octubre=True)
        # (el archivo es de noviembre: solo importa que la ventana 0 espere 36)
        self.assertEqual(_completa(resumen, "SAE-UNO", 0), (1, 36.0))

    def test_el_listado_horario_trae_las_horas_del_31(self):
        df_wxy, _, _ = self._correr(2026, 11, incompletos_oct={("BESS UNO", 31, 20)})
        por_hora = df_wxy.attrs["por_hora"]
        uno = por_hora[por_hora["Central"] == "SAE-UNO"]
        del_31 = uno[(uno["Dia"] == 31) & (uno["Ventana"] == 0)]
        self.assertEqual(list(del_31["Hora"]), list(range(10, 25)))
        self.assertEqual(dict(zip(del_31["Hora"], del_31["Oferta completa"]))[20], 0)
        self.assertEqual(dict(zip(del_31["Hora"], del_31["Oferta completa"]))[19], 1)
        # Van antes del dia 1.
        self.assertEqual(int(uno.iloc[0]["Dia"]), 31)


class FilaDelArbol(unittest.TestCase):

    def test_la_ventana_muestra_el_archivo_del_mes_anterior(self):
        from Script import nucleo

        with tempfile.TemporaryDirectory() as carpeta:
            base = Path(carpeta)
            ofertas = nucleo.resolver_rutas(base, "2611")["ofertas_dir"]
            ofertas.mkdir(parents=True)
            _archivo_ofertas(ofertas / "OfertasSSCC_nov.xlsx", 2026, 11, [1])

            filas = {f["id"]: f for f in nucleo.revisar_estructura(base, "2611")[1]}
            self.assertEqual(filas["ofertas"]["etiqueta"], "OfertasSSCC_nov.xlsx")
            self.assertEqual(filas["ofertas_anterior"]["estado"], "pendiente")

            _archivo_ofertas(ofertas / "OfertasSSCC_oct.xlsx", 2026, 10, [31])
            filas = {f["id"]: f for f in nucleo.revisar_estructura(base, "2611")[1]}
            self.assertEqual(filas["ofertas"]["etiqueta"], "OfertasSSCC_nov.xlsx")
            self.assertEqual(filas["ofertas_anterior"]["estado"], "ok")
            self.assertEqual(filas["ofertas_anterior"]["etiqueta"], "OfertasSSCC_oct.xlsx")

            # Octubre no lo pide.
            filas = {f["id"]: f for f in nucleo.revisar_estructura(base, "2610")[1]}
            self.assertNotIn("ofertas_anterior", filas)


if __name__ == "__main__":
    unittest.main()
