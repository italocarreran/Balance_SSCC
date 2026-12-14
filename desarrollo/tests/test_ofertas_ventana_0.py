# -*- coding: utf-8 -*-
"""
Ventana 0 completa desde noviembre 2026, con el 11_ del mes anterior.

Pedidos del usuario (2026-12-09): "para noviembre tiene que tomar la
ultima ventana de octubre y dejar pendiente la ultima ventana de
noviembre", y "sacar el FMA, el FD, el SoC y todo lo demas del otro lado
[...] que lo unico que tenga que tomar el codigo sea el ultimo archivo
11". El 11_ de octubre va en <BESS>/Mes anterior/; la plata de sus
cuartos se reparte con la prorrata de octubre.

Se arman dos 11_ sinteticos chicos (una central): octubre con su dia 31
y noviembre con sus dias 1 y 2.
"""

import os
import tempfile
import time
import unittest
from pathlib import Path

import pandas as pd

from Script import nucleo
from Script.nucleo import rutas as rutas_mod
from Script.nucleo import ventana_anterior
from Script.nucleo.lectura import fila_de_encabezado, sin_margen_izquierdo
from Script.nucleo.medidores import construir_ofertas_sscc
from Script.nucleo.unidades import sin_unidades
from desarrollo.tests.test_control_corrida import escribir_tabla

silencio = lambda *a, **k: None  # noqa: E731
CENTRAL, BARRA = "SAE UNO", "BARRA A"


def _filas_mes(anio, mes, dias):
    """Medidores, CMg, Subastas, FD y FMA de una central para esos dias."""

    med, cmg, sub, csf, cpf, fma_cpf, fma_csf = [], [], [], [], [], [], []
    for dia in dias:
        for hora in range(1, 25):
            hm = (dia - 1) * 24 + hora
            # Carga de 10 a 13, descarga de 18 a 21 (cada dia).
            gen = -800.0 if 10 <= hora <= 13 else 600.0 if 18 <= hora <= 21 else 0.0
            for q in range(4):
                cuarto = (hm - 1) * 4 + q + 1
                ventana = dia if hora >= 10 else dia - 1
                med.append({
                    "Mes": mes, "Dia": dia, "Hora": hora, "Minutos": q * 15,
                    "Hora Mes": hm, "Cuarto de Hora": cuarto, "clave": CENTRAL,
                    "intervalo": 15, "Gen_Unidad": gen, "SoC": 0.5,
                    "Ventana": ventana,
                    "Clave_Dia_HoraMes": f"{dia}|{hm}", "Indicador_SoC": 0,
                })
                cmg.append(["", "", "", BARRA, "", 50.0 + hora, "", cuarto, 45.0 + hora])
            fecha = f"{anio}-{mes:02d}-{dia:02d}"
            sub.append({
                "Concepto": "CPF(+)", "Control": "CPF", "Sub_Baj": "SUBIDA",
                "Fecha": fecha, "Año": anio, "Mes": mes, "Dia": dia,
                "Hora_dia": hora, "Hora_mes": hm, "Configuración": CENTRAL,
                "Propietario": "EMPRESA UNO", "Clave horaria": f"{CENTRAL}{dia}{hora}",
                "Ciclo": 1, "Energía SSCC": 1.0, "FD": 1.0, "FMA": 1.0,
            })
            csf.append([f"{hm}{CENTRAL}", hm, dia, fecha, hora, CENTRAL,
                        1.0, 1.0, 1.0, 1.0, 1.0, 1.0, hm])
            cpf.append([f"{hm}{CENTRAL}", hm, dia, fecha, hora, CENTRAL,
                        1.0, 1.0, 1.0, 1.0, 1.0, "si", 1.0, 1.0, hm])
            fma_cpf.append({"Central": CENTRAL, "Año": anio, "Mes": mes, "Dia": dia,
                            "Hora": hora, "FMA_CPF_mas": 1.0, "FMA_CPF_menos": 1.0})
            fma_csf.append({"Año": anio, "Mes": mes, "Dia": dia, "Hora": hora,
                            "FMA_CSF_mas_base": 1.0, "FMA_CSF_menos_base": 1.0})
    return (
        pd.DataFrame(med),
        pd.DataFrame(cmg, columns=["A", "B", "C", "D_Barra", "E", "F_CMg", "G", "H_Cuarto", "I_CMgProm"]),
        pd.DataFrame(sub),
        pd.DataFrame(csf).set_axis(list(nucleo.NOMBRES_FD_CSF.values()), axis=1),
        pd.DataFrame(cpf).set_axis(list(nucleo.NOMBRES_FD_CPF.values()), axis=1),
        pd.DataFrame(fma_cpf), pd.DataFrame(fma_csf),
    )


def escribir_11(ruta, anio, mes, dias, ofertas_dia, completa_ventana, prorrata=None):
    """Un 11_ con las hojas de entrada (y PRORRATA_RETIROS si se da)."""

    med, cmg, sub, csf, cpf, fma_cpf, fma_csf = _filas_mes(anio, mes, dias)
    med["Copia_Ventana"] = med["Ventana"]
    ofertas = pd.DataFrame({
        "Nombre": [CENTRAL] * len(dias), "Central": [CENTRAL] * len(dias),
        "Dia": dias, "Oferta completa": [ofertas_dia.get(d, 1) for d in dias],
    })
    ventanas = sorted(set(med["Ventana"]))
    resumen = pd.DataFrame({
        "Central": [CENTRAL] * len(ventanas), "Ventana T": ventanas,
        "Oferta": [96] * len(ventanas),
        "Completa": [completa_ventana.get(v, 1) for v in ventanas],
    })
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(ruta) as w:
        med.to_excel(w, sheet_name="Medidores", index=False)
        cmg.to_excel(w, sheet_name="CMg", index=False)
        sub.to_excel(w, sheet_name="Subastas", index=False)
        csf.to_excel(w, sheet_name="FD", index=False, startcol=0)
        cpf.to_excel(w, sheet_name="FD", index=False, startcol=nucleo._COLUMNA_Q_INDICE)
        escribir_tabla(w, nucleo.TITULO_OFERTAS_POR_DIA, ofertas, 0)
        escribir_tabla(w, nucleo.TITULO_RESUMEN_VENTANA, resumen, len(ofertas.columns) + 2)
        escribir_tabla(w, nucleo.TITULOS_FMA["cpf"], fma_cpf, 0, hoja=nucleo.HOJA_FMA)
        escribir_tabla(w, nucleo.TITULOS_FMA["csf"], fma_csf, len(fma_cpf.columns) + 2,
                       hoja=nucleo.HOJA_FMA)
        if prorrata is not None:
            # Cuadro N° 2 de PRORRATA_RETIROS: titulo en la fila 2, columna E.
            pd.DataFrame([[ventana_anterior.TITULO_PRORRATA_DETALLE]]).to_excel(
                w, sheet_name=nucleo.HOJA_PRORRATA_RETIROS, index=False,
                header=False, startrow=1, startcol=4,
            )
            prorrata.to_excel(
                w, sheet_name=nucleo.HOJA_PRORRATA_RETIROS, index=False,
                startrow=2, startcol=4,
            )
    return ruta


def armar_centrales(base):
    centrales = pd.DataFrame({
        "Nombre activo": [CENTRAL], "Pmax (MW)": [10.0],
        "Horas para descarga forzada": [1], "Capacidad (MWh)": [40.0],
        "Energía mínima": [0], "Barra inyección": [BARRA],
        "% Energía sobre mínima (indicador nuevo ciclo)": [0.06],
        "Ciclos max diarios": [2], "Eficiencia": [0.9],
    })
    diccionario = pd.DataFrame([
        ["Balance_BESS", "FD", "Subastas", "Ofertas", "FMA_CPF"],
        [CENTRAL] * 5,
    ])
    (base / "Auxiliares").mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(base / "Auxiliares" / "Centrales.xlsx") as w:
        centrales.to_excel(w, sheet_name="Resumen BESS", index=False)
        diccionario.to_excel(w, sheet_name="Diccionario", index=False, header=False)


def prorrata_octubre():
    """La prorrata de octubre (cuartos 2881..2976 del dia 31): dos empresas."""

    cuartos = list(range(2881, 2977))
    return pd.DataFrame({
        "Cuarto de Hora": cuartos * 2,
        "Suministrador": ["OCTUBRE A"] * 96 + ["OCTUBRE B"] * 96,
        "Prorrata": [0.25] * 96 + [0.75] * 96,
        "Monto a pagar [$]": [0.0] * 192,
    })


def escribir_retiros(ruta, aamm="2610", cuartos=range(2881, 2977)):
    """El parquet de retiros por medidor de octubre: A pesa 1, B pesa 3 (dos medidores)."""

    filas = []
    for q in cuartos:
        for sumi, retiro, clave, medida, prorrata in (
            ("OCTUBRE A", "RET A", "A1", 10.0, 0.25),
            ("OCTUBRE B", "RET B", "B1", 20.0, 0.50),
            ("OCTUBRE B", "RET B", "B2", 10.0, 0.25),
        ):
            filas.append({
                "Clave_Anio_Mes": int(aamm), "nombre_barra": "BARRA", "tension": 220,
                "nombre_barra_cmg": "BARRA_220", "Suministrador": sumi, "Retiro": retiro,
                "clave": clave, "Cuarto de Hora": q, "Medida_kWh": medida,
                "Prorrata": prorrata, "Tipo": "L",
            })
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(filas).to_parquet(ruta, index=False)
    return Path(ruta)


class Caso(unittest.TestCase):
    """Un caso de noviembre (caso antiguo: todo en la raiz) con octubre al lado."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "nov"
        self.base.mkdir()
        (self.base / "Cmg").mkdir()
        armar_centrales(self.base)
        self.oct = escribir_11(
            Path(self.tmp.name) / "oct" / nucleo.nombre_salida("2610"),
            2026, 10, [31], {}, {}, prorrata=prorrata_octubre(),
        )
        self.nov = escribir_11(
            self.base / nucleo.nombre_salida("2611"), 2026, 11, [1, 2], {}, {},
        )
        self.dir_antes = nucleo.resolver_rutas(self.base, "2611")["mes_anterior_dir"]

    def tearDown(self):
        self.tmp.cleanup()

    def traer(self):
        return nucleo.traer_11_anterior(self.base, "2611", self.oct.parent, registrar=silencio)


class TraerYArbol(Caso):

    def test_traer_el_parquet_de_retiros_y_el_arbol_lo_muestra(self):
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2611")[1]}
        self.assertEqual(filas[nucleo.ID_FILA_RETIROS_ANTERIOR]["estado"], "pendiente")
        copiado = CalculoConElMesAnterior.traer_retiros(self)
        self.assertEqual(copiado.name, "retiros_y_prorrata_por_medidor_2610.parquet")
        self.assertEqual(copiado.parent, self.dir_antes)
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2611")[1]}
        self.assertEqual(filas[nucleo.ID_FILA_RETIROS_ANTERIOR]["estado"], "ok")
        # "Origen: ..." como en CMg y FD, con link a la carpeta de T:.
        self.assertEqual(filas[nucleo.ID_FILA_RETIROS_ANTERIOR]["origen"]["id"], "retiros_anterior")
        self.assertEqual(filas[nucleo.ID_FILA_MES_ANTERIOR]["origen"]["id"], "once_anterior")
        self.assertEqual(nucleo.ruta_origen("retiros_anterior", "2611"),
                         nucleo.carpeta_pago_lateral(2026, 11))
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2610")[1]}
        self.assertNotIn(nucleo.ID_FILA_RETIROS_ANTERIOR, filas)

    def test_no_acepta_retiros_de_otro_mes(self):
        otro = escribir_retiros(self.base.parent / "otro" / "retiros_y_prorrata_por_medidor.parquet", "2609")
        with self.assertRaises(nucleo.ErrorEntrada):
            nucleo.traer_retiros_anterior(self.base, "2611", otro, registrar=silencio)

    def test_la_carpeta_del_definitivo_del_mes_anterior(self):
        ruta = str(nucleo.carpeta_pago_lateral(2027, 1)).replace("/", "\\")
        self.assertTrue(ruta.endswith(
            "Plabacom\\2026\\2612\\02 Definitivo\\01 PAGO LATERAL POR MEDIDOR"), ruta)

    def test_traer_copia_el_11_de_octubre_y_el_arbol_lo_muestra(self):
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2611")[1]}
        self.assertEqual(filas[nucleo.ID_FILA_MES_ANTERIOR]["estado"], "pendiente")
        copiado = self.traer()
        self.assertEqual(copiado.parent, self.dir_antes)
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2611")[1]}
        self.assertEqual(filas[nucleo.ID_FILA_MES_ANTERIOR]["estado"], "ok")
        # Octubre no lo pide.
        filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2610")[1]}
        self.assertNotIn(nucleo.ID_FILA_MES_ANTERIOR, filas)

    def test_no_acepta_un_11_de_otro_mes(self):
        with self.assertRaises(nucleo.ErrorEntrada):
            nucleo.traer_11_anterior(self.base, "2611", self.nov, registrar=silencio)


class OfertasDesdeEl11(Caso):

    def _resumen(self, con_octubre=True):
        med, *_ = _filas_mes(2026, 11, range(1, 31))
        ofertas = escribir_ofertas_sscc(Path(self.tmp.name) / "OfertasSSCC_nov.xlsx")
        if con_octubre:
            self.traer()
        ruta = rutas_mod.buscar_11_anterior(self.dir_antes, 2026, 11)
        diccionario = pd.DataFrame([
            [None] * 5, ["Balance_BESS", "FD", "Subastas", "Ofertas", "FMA_CPF"],
            [CENTRAL] * 5,
        ])
        df_wxy, resumen, avisos = construir_ofertas_sscc(
            med, ofertas, diccionario, 2026, 11, registrar=silencio,
            ruta_11_anterior=ruta,
        )
        fila = resumen[resumen["Ventana T"] == 0].iloc[0]
        return df_wxy, (int(fila["Completa"]), float(fila["Oferta"])), avisos

    def test_la_ventana_0_suma_el_31_de_octubre(self):
        df_wxy, ventana_0, _ = self._resumen()
        self.assertEqual(ventana_0, (1, 96.0))
        por_hora = df_wxy.attrs["por_hora"]
        del_31 = por_hora[(por_hora["Dia"] == 31) & (por_hora["Ventana"] == 0)]
        self.assertEqual(list(del_31["Hora"]), list(range(10, 25)))

    def test_el_31_incompleto_deja_la_ventana_0_incompleta(self):
        escribir_11(self.oct, 2026, 10, [31], {31: 0}, {}, prorrata=prorrata_octubre())
        _, ventana_0, _ = self._resumen()
        self.assertEqual(ventana_0, (0, 36.0))

    def test_sin_el_11_avisa_y_queda_como_antes(self):
        _, ventana_0, avisos = self._resumen(con_octubre=False)
        self.assertEqual(ventana_0, (1, 36.0))
        self.assertTrue(any("Mes anterior" in a for a in avisos))


def escribir_ofertas_sscc(ruta):
    filas = [["Nombre", "Año", "Mes", "Día", "Hora", "x", "y", "Servicio", "Ofertado"]]
    for dia in range(1, 31):
        for hora in range(1, 25):
            filas.append([CENTRAL, 2026, 11, dia, hora, None, None, "CPF_RS", "Sí"])
    pd.DataFrame(filas).to_excel(ruta, index=False, header=False)
    # El Diccionario de la prueba mapea el nombre de ofertas tal cual.
    return ruta


class CalculoConElMesAnterior(Caso):

    def _pagos(self, secciones):
        lineas = []
        nucleo.generar_pagos_bess(self.base, set(secciones), registrar=lineas.append, aamm="2611")
        return lineas

    def _hoja(self, nombre):
        libro = self.base / nucleo.nombre_salida("2611")
        arriba = pd.read_excel(libro, sheet_name=nombre, header=None, nrows=4)
        fila = fila_de_encabezado(arriba) or 1
        return sin_unidades(
            sin_margen_izquierdo(pd.read_excel(libro, sheet_name=nombre, header=fila)),
            nombre,
        )

    def test_sin_el_11_la_ventana_0_es_solo_de_noviembre(self):
        lineas = self._pagos({"ecostos", "re545"})
        self.assertTrue(any("Mes anterior" in str(l) for l in lineas))
        ec = self._hoja(nucleo.HOJA_CALCULO_ECOSTOS)
        self.assertFalse((pd.to_numeric(ec["Bloque horario"]) <= 0).any())

    def test_la_ventana_0_trae_las_filas_del_31_de_octubre(self):
        self.traer()
        self._pagos({"ecostos", "re545"})
        for hoja in (nucleo.HOJA_CALCULO_ECOSTOS, nucleo.HOJA_CALCULO_RE545):
            df = self._hoja(hoja)
            bloque = pd.to_numeric(df["Bloque horario"])
            antes = df[bloque <= 0]
            self.assertEqual(len(antes), 60, hoja)
            self.assertEqual(set(pd.to_numeric(antes["Dia"])), {31}, hoja)
            self.assertEqual(set(pd.to_numeric(antes["Mes"])), {10}, hoja)
            # Espejo del mes: de -1 para atras, sin cero.
            self.assertEqual(sorted(bloque[bloque <= 0])[0], -60, hoja)
            self.assertEqual(sorted(bloque[bloque <= 0])[-1], -1, hoja)
            self.assertFalse((bloque == 0).any(), hoja)
            # Van al principio, antes del 1 de noviembre.
            self.assertEqual(list(bloque.index[bloque <= 0]), list(range(60)), hoja)
            # Con su CMg de octubre (Q = 50 + hora en la prueba).
            self.assertTrue(pd.to_numeric(antes["CMg"]).gt(0).all(), hoja)

    def test_el_reporte_no_cuenta_el_adj_sscc_de_octubre(self):
        # Pedido 2026-12-10: "Las horas con Adj SSCC no coinciden con las
        # adjudicadas" en muchas centrales: se contaban las 15 horas del
        # 31-10, que no estan en las Subastas de noviembre.
        from Script.nucleo import reporte as r

        self.traer()
        self._pagos({"ecostos", "re545"})
        resumen = nucleo.resumen_por_central(
            self.base / nucleo.nombre_salida("2611"), registrar=silencio)
        fila = resumen.iloc[0]
        self.assertGreater(fila[r.C_HORAS_SUB], 0)
        self.assertEqual(fila[r.C_HORAS_ADJ], fila[r.C_HORAS_SUB])
        self.assertEqual(r._alerta(r.C_HORAS_SUB, fila.to_dict()), "")

    def test_comparar_meses_dice_cuanto_es_del_mes_anterior(self):
        from Script.nucleo import reporte as r

        self.traer()
        self._pagos({"ecostos", "re545"})
        actual = self.base / nucleo.nombre_salida("2611")
        destino, lineas, tabla = r.comparar_planillas(actual, self.oct, registrar=silencio)
        self.assertTrue(destino.is_file())
        aviso = [l for l in lineas if "del mes anterior (ventana 0" in l]
        self.assertEqual(len(aviso), 1)
        self.assertIn("60 cuarto(s)", aviso[0])
        self.assertIn("-60 a -1", aviso[0])
        # Octubre no trae ventana del mes anterior: sin aviso para el.
        self.assertNotIn(self.oct.name, aviso[0])

    def traer_retiros(self):
        carpeta = self.base.parent / "T" / "01 PAGO LATERAL POR MEDIDOR"
        escribir_retiros(carpeta / "retiros_y_prorrata_por_medidor.parquet")
        return nucleo.traer_retiros_anterior(self.base, "2611", carpeta, registrar=silencio)

    def test_el_csv_sae_pide_el_parquet_de_retiros(self):
        self.traer()
        self._pagos({"ecostos", "re545"})
        with self.assertRaises(nucleo.ErrorEntrada) as error:
            nucleo.generar_csv_sae(self.base, "2611", registrar=silencio)
        self.assertIn("retiros_y_prorrata_por_medidor_2610.parquet", str(error.exception))
        # Sin el, tampoco queda un SAE_AAMM.csv que parezca listo.
        self.assertFalse((self.base / nucleo.nombre_csv_sae("2611")).exists())

    def test_si_cambia_el_parquet_el_csv_sae_queda_viejo(self):
        self.traer()
        parquet = self.traer_retiros()
        self._pagos({"ecostos", "re545"})
        principal = nucleo.generar_csv_sae(self.base, "2611", registrar=silencio)

        def estado():
            filas = {f["id"]: f for f in nucleo.revisar_estructura(self.base, "2611")[1]}
            return filas["sae_csv"]

        self.assertEqual(estado()["estado"], "ok")
        despues = principal.stat().st_mtime + 60
        os.utime(parquet, (despues, despues))
        fila = estado()
        self.assertEqual(fila["estado"], "pendiente")
        self.assertTrue(fila.get("desactualizada"))
        self.assertIn(parquet.name, fila["detalle"])

    def test_traer_lee_solo_el_ultimo_dia(self):
        carpeta = self.base.parent / "T2"
        escribir_retiros(carpeta / "retiros_y_prorrata_por_medidor.parquet",
                         cuartos=range(1, 2977))
        copia = nucleo.traer_retiros_anterior(self.base, "2611", carpeta, registrar=silencio)
        cuartos = pd.read_parquet(copia)["Cuarto de Hora"]
        # El 31-10 (2881..2976) y 4 horas de margen del 30.
        self.assertEqual((cuartos.min(), cuartos.max()), (2976 - 111, 2976))

    def test_el_csv_sae_lleva_el_31_y_aparte_su_prorrata(self):
        from Script.nucleo.csv_sae import nombre_csv_prorrata_anterior

        self.traer()
        self.traer_retiros()
        self._pagos({"ecostos", "re545"})
        principal = nucleo.generar_csv_sae(self.base, "2611", registrar=silencio)
        sae = pd.read_csv(principal, encoding="utf-8-sig")
        antes = sae[sae["Bloque_15min"] <= 0]
        # El SAE lleva todo: el 31-10 desde las 10:00 con su fecha real.
        self.assertGreater(len(antes), 0)
        self.assertTrue(antes["Fecha_Hora"].str.startswith("31-10-2026").all())
        self.assertEqual(antes["Bloque_15min"].min(), -60)
        self.assertEqual(antes["Bloque_15min"].max(), -1)
        # Ordenado de -60 en adelante, sin saltos de orden.
        self.assertTrue(sae["Bloque_15min"].is_monotonic_increasing)
        self.assertEqual(sae["Bloque_15min"].iloc[0], -60)
        df = pd.read_csv(principal.with_name(nombre_csv_prorrata_anterior("2611")),
                         encoding="utf-8-sig")
        self.assertEqual(set(df["Clave_Anio_Mes"]), {2610})
        # Los mismos cuartos que el SAE, y ninguno del mes (no se confunden).
        self.assertTrue(set(antes["Bloque_15min"]) <= set(df["Cuarto de Hora"]))
        self.assertTrue((df["Cuarto de Hora"] <= 0).all())
        self.assertEqual(df["Cuarto de Hora mes anterior"].min(), 2917)
        self.assertEqual(df["Cuarto de Hora mes anterior"].max(), 2976)
        self.assertEqual(sorted(set(df["clave"])), ["A1", "B1", "B2"])

    def test_hojas_con_la_numeracion_de_antes_se_renumeran_solas(self):
        vieja = pd.DataFrame({"Bloque horario": [-59, -1, 0, 1, 2]})
        (nueva,) = ventana_anterior.renumerar_de_antes(vieja, registrar=silencio)
        self.assertEqual(list(nueva["Bloque horario"]), [-60, -2, -1, 1, 2])
        self.assertEqual(list(vieja["Bloque horario"]), [-59, -1, 0, 1, 2])
        # Las de ahora no se tocan.
        actual = pd.DataFrame({"Bloque horario": [-60, -1, 1]})
        (igual,) = ventana_anterior.renumerar_de_antes(actual, registrar=silencio)
        self.assertEqual(list(igual["Bloque horario"]), [-60, -1, 1])

    def test_el_csv_sae_sale_igual_desde_hojas_de_antes(self):
        from unittest import mock
        from Script.nucleo import csv_sae
        from Script.nucleo.csv_sae import nombre_csv_prorrata_anterior

        self.traer()
        self.traer_retiros()
        self._pagos({"ecostos", "re545"})
        principal = nucleo.generar_csv_sae(self.base, "2611", registrar=silencio)
        esperado = pd.read_csv(principal, encoding="utf-8-sig")
        prorrata = principal.with_name(nombre_csv_prorrata_anterior("2611"))
        esperada = pd.read_csv(prorrata, encoding="utf-8-sig")

        original = csv_sae.leer_hoja_calculo

        def de_antes(*args, **kwargs):
            df = original(*args, **kwargs).copy()
            q = pd.to_numeric(df["Bloque horario"], errors="coerce")
            df["Bloque horario"] = q.where(~(q <= 0), q + 1)
            return df

        avisos = []
        with mock.patch.object(csv_sae, "leer_hoja_calculo", de_antes):
            nucleo.generar_csv_sae(self.base, "2611", registrar=avisos.append)
        self.assertTrue(any("numeracion de antes" in a for a in avisos))
        pd.testing.assert_frame_equal(
            pd.read_csv(principal, encoding="utf-8-sig"), esperado)
        pd.testing.assert_frame_equal(
            pd.read_csv(prorrata, encoding="utf-8-sig"), esperada)

    def test_la_energia_del_31_concilia_y_no_se_pierde(self):
        self.traer()
        lineas = self._pagos({"ecostos", "re545"})
        texto = "\n".join(str(l) for l in lineas)
        self.assertNotIn("TRA-010", texto)
        self.assertNotIn("VAN-001", texto)
        self.assertIn("entran como ventana 0", texto)

    def test_la_plata_del_31_se_reparte_con_la_prorrata_de_octubre(self):
        self.traer()
        self._pagos({"ecostos", "re545"})
        # Prorrata de noviembre: una empresa para todos sus cuartos.
        carpeta = self.base / "Prorrata retiros"
        carpeta.mkdir()
        pd.DataFrame({
            "Cuarto de Hora": list(range(1, 193)),
            "Suministrador": ["NOVIEMBRE"] * 192,
            "Prorrata": [1.0] * 192,
        }).to_excel(carpeta / "Prorrata_Retiros_2611_def.xlsx",
                    sheet_name="Prorrata 15min", index=False)
        lineas = self._pagos({"prorrata_retiros"})
        texto = "\n".join(str(l) for l in lineas)
        self.assertNotIn("quedan sin repartir", texto)
        libro = self.base / nucleo.nombre_salida("2611")
        crudo = pd.read_excel(libro, sheet_name=nucleo.HOJA_PRORRATA_RETIROS, header=None)
        detalle = crudo.iloc[3:, 4:8].set_axis(
            ["Cuarto", "Suministrador", "Prorrata", "Monto"], axis=1
        ).dropna(how="all")
        antes = detalle[pd.to_numeric(detalle["Cuarto"]) <= 0]
        self.assertEqual(set(antes["Suministrador"]), {"OCTUBRE A", "OCTUBRE B"})
        self.assertFalse((detalle[pd.to_numeric(detalle["Cuarto"]) > 0]["Suministrador"]
                          != "NOVIEMBRE").any())


class MismoNumeroDeDia(unittest.TestCase):
    """
    El caso que vio el usuario: el 11_ de agosto ya trae al principio SU
    ventana 0, con el 31 de julio (mismo numero de dia que el 31 de
    agosto). Septiembre tiene que tomar solo el 31 de agosto, en las
    ofertas por hora y en la prorrata.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        cuartos_agosto = list(range(2881, 2977))
        prorrata = pd.DataFrame({
            # Los cuartos <= 0 son los del 31 de julio (ventana 0 de agosto).
            "Cuarto de Hora": list(range(-60, 0)) + cuartos_agosto,
            "Suministrador": ["JULIO"] * 60 + ["AGOSTO"] * 96,
            "Prorrata": [1.0] * 156,
            "Monto a pagar [$]": [0.0] * 156,
        })
        self.ruta = escribir_11(
            Path(self.tmp.name) / nucleo.nombre_salida("2708"), 2027, 8, [31],
            {}, {}, prorrata=prorrata,
        )
        # Cuadro N° 1 de Ofertas SSCC: el 31-07 sin oferta, el 31-08 con.
        por_hora = pd.DataFrame(
            [(CENTRAL, 7, 31, 0, h, 0) for h in range(10, 25)]
            + [(CENTRAL, 8, 31, 30 if h < 10 else 31, h, 1) for h in range(1, 25)],
            columns=list(nucleo.ofertas_sscc.COLUMNAS_POR_HORA),
        )
        with pd.ExcelWriter(self.ruta, engine="openpyxl", mode="a", if_sheet_exists="overlay") as w:
            escribir_tabla(w, nucleo.ofertas_sscc.TITULO_OFERTAS_POR_HORA, por_hora, 12)

    def tearDown(self):
        self.tmp.cleanup()

    def test_las_horas_son_solo_las_del_31_de_agosto(self):
        ofertas, por_hora = ventana_anterior.leer_ofertas_anterior(self.ruta, 2027, 9, silencio)
        self.assertEqual(ofertas, {CENTRAL.upper(): 1})
        self.assertEqual(len(por_hora), 15)
        self.assertEqual(set(por_hora["Mes"]), {8})
        self.assertEqual(set(por_hora["Oferta completa"]), {1})

    def test_la_prorrata_es_solo_la_de_agosto(self):
        df = ventana_anterior.leer_prorrata_anterior(self.ruta, range(-60, 0), silencio)
        self.assertEqual(len(df), 60)
        self.assertEqual(set(df["Suministrador"]), {"AGOSTO"})


class CsvDeEnero(unittest.TestCase):

    def test_las_filas_de_diciembre_van_con_el_anio_anterior(self):
        from Script.nucleo.csv_sae import construir_csv_sae

        fila = {"Mes": 12, "Dia": 31, "Hora": 10, "Minuto": 0, "Bloque horario": -60,
                "Configuracion": CENTRAL, "Monto a compensar": 100.0}
        df = pd.DataFrame([fila, dict(fila, Mes=1, Dia=1, Hora=1, **{"Bloque horario": 1})])
        texto, _, _ = construir_csv_sae(df, df.iloc[:0], "2701")
        self.assertIn("31-12-2026 09:00", texto)
        self.assertIn("01-01-2027 00:00", texto)


class ProrrataMesAnterior(unittest.TestCase):
    """Pedido 2026-12-10: la prorrata de esos cuartos va aparte, corrida."""

    def test_corre_el_cuarto_y_pone_la_clave_del_mes(self):
        from Script.nucleo.csv_sae import construir_prorrata_anterior

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ruta = escribir_retiros(Path(tmp.name) / "r.parquet", cuartos=[2917, 2976])
        df_ret = ventana_anterior.leer_retiros_anterior(ruta, [2917, 2976])
        df = construir_prorrata_anterior(df_ret, 2976)
        self.assertEqual(sorted(set(df["Cuarto de Hora"])), [-60, -1])
        self.assertEqual(sorted(set(df["Cuarto de Hora mes anterior"])), [2917, 2976])
        # Su mes real: el prorrateo le pone el del mes al sumarla.
        self.assertEqual(set(df["Clave_Anio_Mes"]), {2610})
        self.assertEqual(set(df["Tipo"]), {"L"})
        self.assertEqual(len(df), 6)


class AlertaDeCalendario(unittest.TestCase):
    """VAN-001: el ultimo cuarto del 11_ anterior contra el calendario."""

    def test_cuartos_del_mes_con_y_sin_cambio_de_hora(self):
        self.assertEqual(ventana_anterior.cuartos_del_calendario(2026, 10), 2976)
        abril = ventana_anterior.cuartos_del_calendario(2027, 4)
        septiembre = ventana_anterior.cuartos_del_calendario(2027, 9)
        self.assertEqual(abril, 30 * 96 + 4)        # dia de 25 horas
        self.assertEqual(septiembre, 30 * 96 - 4)   # dia de 23 horas

    def test_cuadra_sin_alerta(self):
        registro = nucleo.Registro(salida=None)
        self.assertTrue(ventana_anterior.revisar_calendario(
            "11_PAGOS_BESS_2610.xlsx", 2026, 10, 2976, registro))
        self.assertEqual(registro.alertas, [])

    def test_le_faltan_cuartos_y_avisa(self):
        registro = nucleo.Registro(salida=None)
        self.assertFalse(ventana_anterior.revisar_calendario(
            "11_PAGOS_BESS_2610.xlsx", 2026, 10, 2972, registro))
        (alerta,) = registro.alertas
        self.assertEqual(alerta.id_alerta, "VAN-001")
        self.assertEqual(alerta.severidad, "ALTA")
        self.assertEqual((alerta.valor_encontrado, alerta.valor_esperado), (2972, 2976))
        self.assertTrue(ventana_anterior._ya_avisado(registro, "x/11_PAGOS_BESS_2610.xlsx"))


class Desfase(unittest.TestCase):

    def test_enero_mira_diciembre(self):
        self.assertTrue(ventana_anterior.aplica(2027, 1))
        self.assertFalse(ventana_anterior.aplica(2026, 10))
        self.assertEqual(ventana_anterior.ultimo_dia_anterior(2027, 1), 31)
        self.assertEqual(rutas_mod.mes_anterior(2027, 1), (2026, 12))

    def test_buscar_el_mas_nuevo_del_mes_anterior(self):
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            viejo = carpeta / "11_PAGOS_BESS_2610.xlsx"
            nuevo = carpeta / "11_PAGOS_BESS_2610_R01D.xlsx"
            otro = carpeta / "11_PAGOS_BESS_2609.xlsx"
            for i, ruta in enumerate((viejo, nuevo, otro)):
                pd.DataFrame({"a": [1]}).to_excel(ruta, index=False)
                os.utime(ruta, (time.time() - 100 + i, time.time() - 100 + i))
            self.assertEqual(rutas_mod.buscar_11_anterior(carpeta, 2026, 11), nuevo)


if __name__ == "__main__":
    unittest.main()
