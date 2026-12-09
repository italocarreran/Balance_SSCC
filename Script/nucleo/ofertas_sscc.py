# -*- coding: utf-8 -*-
"""
Ofertas SSCC y las columnas R, S, T, V de Medidores.
"""

import calendar
import pandas as pd
from pathlib import Path

from .cambio_hora import cambios_de_hora, horas_del_dia
from .lectura import (
    ROL_BALANCE_BESS, ROL_OFERTAS, ROL_SUBASTAS, filas_diccionario,
    fila_de_titulos,
)
from .lector import leer_excel
from .parametros import (
    COLUMNA_CENTRAL, HOJA_OFERTAS_SSCC, INICIO_VENTANA, VENTANA_FINAL_PENDIENTE,
)
from .utiles import (
    ErrorEntrada, _es_numero, _texto_seguro, _tiene_valor, _valor_clave,
)


def _limpiar_nombre_mostrar(valor):
    """Replica OSSCC_LimpiarNombreMostrar: NBSP->espacio, trim, espacios colapsados."""

    if not _tiene_valor(valor):
        return ""

    texto = str(valor).replace("\xa0", " ").strip()

    while "  " in texto:
        texto = texto.replace("  ", " ")

    return texto


def _normalizar_nombre_clave(valor):
    """Replica OSSCC_NormalizarNombreClave: LimpiarNombreMostrar + mayusculas."""

    return _limpiar_nombre_mostrar(valor).upper()


def _contiene_bess_o_sae(texto):
    """Replica OSSCC_ContieneBESSoSAE."""

    texto = texto.upper()
    return "BESS" in texto or "SAE" in texto or "BAT" in texto


def _servicio_termina_en_rs(servicio):
    """Replica OSSCC_ServicioTerminaEnRS."""

    return servicio.strip().upper().endswith("_RS")


def _es_respuesta_si(valor):
    """Replica OSSCC_EsRespuestaSi: normaliza y compara contra 'SI'."""

    if not _tiene_valor(valor):
        return False

    texto = str(valor).strip().upper()
    texto = texto.replace("\xa0", "").replace(" ", "").replace("\t", "")

    for con_tilde, sin_tilde in (
        ("Í", "I"), ("Ì", "I"), ("Ï", "I"), ("Î", "I"),
    ):
        texto = texto.replace(con_tilde, sin_tilde)

    for signo in ".,;:":
        texto = texto.replace(signo, "")

    return texto == "SI"


def _normalizar_periodo(valor):
    """
    Replica OSSCC_NormalizarPeriodo: interpreta 'valor' como un
    periodo horario 1..24. Acepta enteros 1..24, fracciones de dia
    estilo Excel, '24:00' y texto de hora/fecha reconocible. None si
    no se puede interpretar.

    Tambien acepta 25: el sabado del cambio de hora de abril el archivo
    trae la columna E de 1 a 25 (la 25 es la segunda pasada de las
    23:00). Si el dia no la tiene, no molesta: se exigen las horas del
    dia (ver _horas_exigidas), no que sean exactamente esas.
    """

    if not _tiene_valor(valor):
        return None

    if _es_numero(valor):
        numero = float(valor)

        if numero == int(numero) and 1 <= numero <= 25:
            return int(numero)

        if 0 <= numero < 1:
            total_segundos = round(numero * 86400)
            hora = (total_segundos // 3600) % 24
            return int(hora) + 1

        return None

    texto = str(valor).strip()

    if texto in ("24:00", "24:00:00"):
        return 24

    try:
        marca = pd.to_datetime(texto)
        return int(marca.hour) + 1
    except (ValueError, TypeError):
        return None


def _valor_oferta_binario(valor):
    """Replica OSSCC_ValorOfertaBinario: 1 solo si el valor es exactamente 1."""

    if not _tiene_valor(valor):
        return 0

    if _es_numero(valor):
        return 1 if float(valor) == 1 else 0

    return 1 if str(valor).strip() == "1" else 0


def _horas_exigidas(anio, mes, dia):
    """Las horas que tiene que traer un servicio para estar completo."""

    try:
        return horas_del_dia(anio, mes, dia)
    except (TypeError, ValueError):
        return frozenset(range(1, 25))


def construir_resumen_ofertas_sscc(ruta_ofertas, registrar=print):
    """
    Replica Generar_Resumen_Ofertas_SSCC.

    Lee TODAS las hojas de ruta_ofertas (columnas A:I, desde la fila
    2), filtra filas cuyo nombre (A) contenga BESS/SAE/BAT y cuyo
    servicio (H) termine en "_RS", y agrupa por (Nombre, Año, Mes,
    Día). Para cada grupo, una columna por cada servicio _RS
    encontrado en TODO el archivo (1 si en ese grupo el servicio tiene
    ofertado ("Sí") todas las horas del dia, 0 si no; el dia del cambio
    a horario de verano son 23 y el del cambio de abril 25, ver
    cambio_hora.horas_del_dia) y una columna final "Oferta
    completa" (1 solo si todos los servicios del grupo estan
    completos).

    Devuelve un DataFrame ordenado por Nombre, Año, Mes, Día.
    """

    hojas = leer_excel(ruta_ofertas, sheet_name=None, header=None)

    grupos = {}
    datos_grupo = {}
    servicios_globales = set()

    for df_hoja in hojas.values():

        if df_hoja.shape[0] < 2 or df_hoja.shape[1] < 9:
            continue

        # El archivo trae todas las centrales del sistema: se filtra de
        # una vez (mismas funciones que abajo, una vez por valor
        # distinto) y se recorre fila por fila solo lo que queda. Antes
        # se recorrian todas con iterrows.
        datos = df_hoja.iloc[1:, 0:9]
        memoria = {}

        def pasa(valor, prueba):
            clave = (prueba, type(valor), valor)
            try:
                return memoria[clave]
            except KeyError:
                resultado = memoria[clave] = prueba(_texto_seguro(valor))
                return resultado
            except TypeError:
                return prueba(_texto_seguro(valor))

        candidatas = (
            datos.iloc[:, 0].map(lambda v: pasa(v, _contiene_bess_o_sae))
            & datos.iloc[:, 7].map(lambda v: pasa(v, _servicio_termina_en_rs))
        ).astype(bool)

        for _, fila in datos[candidatas].iterrows():

            nombre = _texto_seguro(fila.iloc[0])
            anio, mes, dia = fila.iloc[1], fila.iloc[2], fila.iloc[3]
            servicio = _texto_seguro(fila.iloc[7])
            indicador = fila.iloc[8]

            if not _contiene_bess_o_sae(nombre):
                continue

            if not _servicio_termina_en_rs(servicio):
                continue

            if not (
                _tiene_valor(anio)
                and _tiene_valor(mes)
                and _tiene_valor(dia)
            ):
                continue

            clave_grupo = (
                nombre,
                _valor_clave(anio),
                _valor_clave(mes),
                _valor_clave(dia),
            )

            if clave_grupo not in grupos:
                grupos[clave_grupo] = {}
                datos_grupo[clave_grupo] = (nombre, anio, mes, dia)

            servicios_globales.add(servicio)

            horas_servicio = grupos[clave_grupo].setdefault(
                servicio, set()
            )

            if _es_respuesta_si(indicador):
                periodo = _normalizar_periodo(fila.iloc[4])
                if periodo is not None:
                    horas_servicio.add(periodo)

    if not grupos:
        raise ErrorEntrada(
            "No se encontraron registros que cumplan las condiciones "
            "BESS/SAE/BAT y servicio terminado en _RS en "
            f"{Path(ruta_ofertas).name}"
        )

    lista_servicios = sorted(servicios_globales, key=str.upper)

    # Cambio de hora: se detecta solo por los meses que traen las
    # ofertas y se deja dicho en el log que hora no se exige.
    meses = {
        (int(anio), int(mes))
        for _, anio, mes, _ in datos_grupo.values()
        if _es_numero(anio) and _es_numero(mes)
    }
    for anio_mes in sorted(meses):
        for cambio in cambios_de_hora(*anio_mes):
            detalle = cambio.descripcion()
            if cambio.periodos_inexistentes:
                detalle += " Esa hora no se exige para la oferta completa."
            if cambio.periodos_repetidos:
                detalle += (
                    " Para la oferta completa se exigen las 25 (la 25 es "
                    "la segunda pasada)."
                )
            registrar(f"  Cambio de hora {detalle}")

    filas_salida = []
    # Las horas que le faltan a cada servicio incompleto (para el detalle
    # horario de la hoja, ver listado_horario).
    faltantes = []

    for clave_grupo, servicios_grupo in grupos.items():

        nombre, anio, mes, dia = datos_grupo[clave_grupo]
        fila_salida = {
            "Nombre": nombre,
            "Año": anio,
            "Mes": mes,
            "Día": dia,
        }

        todos_completos = True
        exigidas = _horas_exigidas(anio, mes, dia)

        for servicio in lista_servicios:
            ofertadas = servicios_grupo.get(servicio, set())
            completo = exigidas <= ofertadas
            fila_salida[servicio] = 1 if completo else 0
            if not completo:
                todos_completos = False
                faltantes.append({
                    "Nombre": _normalizar_nombre_clave(nombre),
                    "Dia": int(dia) if _es_numero(dia) else dia,
                    "Servicio": servicio,
                    "Horas": sorted(exigidas - ofertadas),
                })

        fila_salida["Oferta completa"] = (
            1 if todos_completos and lista_servicios else 0
        )

        filas_salida.append(fila_salida)

    columnas = (
        ["Nombre", "Año", "Mes", "Día"]
        + lista_servicios
        + ["Oferta completa"]
    )

    df_resumen = pd.DataFrame(filas_salida, columns=columnas)

    df_resumen["_orden_nombre"] = df_resumen["Nombre"].str.upper()
    df_resumen = (
        df_resumen
        .sort_values(by=["_orden_nombre", "Año", "Mes", "Día"])
        .drop(columns="_orden_nombre")
        .reset_index(drop=True)
    )

    df_resumen.attrs["faltantes"] = faltantes

    registrar(
        f"  Resumen Ofertas SSCC: {len(df_resumen):,} registros, "
        f"{len(lista_servicios)} servicio(s) _RS: "
        f"{', '.join(lista_servicios)}"
    )

    return df_resumen


def cargar_resumen_en_medidores(
    df_resumen, claves_medidores, diccionario, registrar=print
):
    """
    Replica OSSCC_CargarResumenEnMedidores.

    Arma la tabla equivalente a Medidores!W:Y (Nombre, Dia, Oferta
    completa) con una fila por central x dia del mes: toma los
    nombres y ofertas de df_resumen, y agrega ademas -con oferta 0
    para todos sus dias- cualquier central de Medidores!clave que no
    este representada ahi ni mediante una equivalencia de
    Diccionario!E:F:G.

    claves_medidores: valores unicos de la columna 'clave' de Medidores.

    Devuelve (df_wxy, (anio, mes), avisos).
    """

    if "Oferta completa" not in df_resumen.columns:
        raise ErrorEntrada(
            "El resumen de Ofertas SSCC no tiene la columna "
            "'Oferta completa'."
        )

    dic_nombres = {}
    dic_ofertas = {}
    periodos = set()

    for _, fila in df_resumen.iterrows():

        nombre_mostrar = _limpiar_nombre_mostrar(fila["Nombre"])
        if not nombre_mostrar:
            continue

        anio, mes, dia = fila["Año"], fila["Mes"], fila["Día"]

        if not (_es_numero(anio) and _es_numero(mes) and _es_numero(dia)):
            continue

        anio_i, mes_i, dia_i = int(anio), int(mes), int(dia)

        if not 1 <= mes_i <= 12:
            continue

        periodos.add((anio_i, mes_i))

        clave_nombre = _normalizar_nombre_clave(nombre_mostrar)
        dic_nombres.setdefault(clave_nombre, nombre_mostrar)

        oferta = _valor_oferta_binario(fila["Oferta completa"])
        dic_ofertas[(clave_nombre, dia_i)] = oferta

    if len(periodos) == 0:
        raise ErrorEntrada(
            "No fue posible determinar el año y mes del resumen de "
            "Ofertas SSCC."
        )

    if len(periodos) > 1:
        raise ErrorEntrada(
            "El resumen de Ofertas SSCC contiene mas de un año o "
            f"mes: {sorted(periodos)}. No es posible construir "
            "Medidores!W:Y porque el destino solo admite un periodo "
            "por vez."
        )

    anio, mes = next(iter(periodos))
    dias_del_mes = calendar.monthrange(anio, mes)[1]

    filas_dic = filas_diccionario(diccionario)
    if filas_dic:
        return _ofertas_por_central(
            df_resumen, claves_medidores, filas_dic, anio, mes, dias_del_mes,
            registrar,
        )

    # Equivalencias Diccionario!E:F:G (columnas 5,6,7 -> indices 4,5,6)
    dic_equivalencias = {}

    if diccionario.shape[1] > 6:
        for _, fila in diccionario.iterrows():
            alias = []
            for indice in (4, 5, 6):
                valor = _normalizar_nombre_clave(fila.iloc[indice])
                if valor and valor not in alias:
                    alias.append(valor)
            for valor in alias:
                dic_equivalencias[valor] = set(alias)

    dic_no_encontrados = {}

    for nombre_crudo in claves_medidores:

        nombre_mostrar = _limpiar_nombre_mostrar(nombre_crudo)
        if not nombre_mostrar:
            continue

        clave_nombre = _normalizar_nombre_clave(nombre_mostrar)

        if clave_nombre in dic_nombres:
            continue

        equivalentes = dic_equivalencias.get(clave_nombre)
        ya_representado = False

        if equivalentes:
            ya_representado = any(
                alias in dic_nombres for alias in equivalentes
            )
        else:
            dic_no_encontrados.setdefault(clave_nombre, nombre_mostrar)

        if not ya_representado:
            dic_nombres.setdefault(clave_nombre, nombre_mostrar)

    if not dic_nombres:
        raise ErrorEntrada(
            "No se encontraron nombres en el resumen de Ofertas SSCC "
            "ni en Medidores (columna clave)."
        )

    avisos = []

    if dic_no_encontrados:
        nombres_avisados = sorted(
            dic_no_encontrados.values(), key=str.upper
        )
        cola = (
            f" ... y {len(nombres_avisados) - 30} mas."
            if len(nombres_avisados) > 30 else ""
        )
        avisos.append(
            f"{len(nombres_avisados)} nombre(s) de Medidores!clave no "
            "se encontraron en Diccionario!E:F:G. Se incorporaron con "
            "oferta 0: " + ", ".join(nombres_avisados[:30]) + cola
        )

    nombres_ordenados = sorted(
        dic_nombres.items(), key=lambda kv: kv[1].upper()
    )

    filas_salida = []
    for clave_nombre, nombre in nombres_ordenados:
        for dia in range(1, dias_del_mes + 1):
            oferta = dic_ofertas.get((clave_nombre, dia), 0)
            filas_salida.append((nombre, dia, oferta))

    df_wxy = pd.DataFrame(
        filas_salida, columns=["Nombre", "Dia", "Oferta completa"]
    )

    registrar(
        f"  Ofertas SSCC por dia (equivalente a Medidores!W:Y): "
        f"{len(df_wxy):,} filas ({len(nombres_ordenados)} "
        f"central(es) x {dias_del_mes} dias)"
    )

    return df_wxy, (anio, mes), avisos


def _ofertas_por_central(
    df_resumen, claves_medidores, filas_dic, anio, mes, dias_del_mes, registrar,
):
    """
    La tabla "Ofertas SSCC por dia" con el Diccionario en el formato
    nuevo (columnas con nombre), una fila por CENTRAL y dia.

    Pedido del usuario (2026-11-03): cada nombre del archivo de ofertas
    se busca primero en la columna Ofertas del Diccionario y, si no
    esta, en la de Subastas; si no esta en ninguna, NO se agrega (antes
    entraba igual, sin central). Antes las equivalencias se tomaban por
    posicion (Diccionario!E:F:G del formato viejo), que en el formato
    nuevo son otras columnas: una central de Medidores no se reconocia
    como ya presente con su nombre de ofertas y salia dos veces.

    Las centrales de Medidores sin ofertas se agregan con oferta 0 (como
    siempre), una vez. Trae la columna Central ya puesta (el nombre
    Balance_BESS). Devuelve (df_wxy, (anio, mes), avisos).
    """

    por_ofertas, por_subastas = {}, {}
    for fila in filas_dic:
        central = _texto_seguro(fila.get(ROL_BALANCE_BESS))
        if not central:
            continue
        for mapa, rol in ((por_ofertas, ROL_OFERTAS), (por_subastas, ROL_SUBASTAS)):
            clave = _normalizar_nombre_clave(fila.get(rol))
            if clave:
                mapa.setdefault(clave, central)

    nombre_de = {}      # central normalizada -> (nombre en ofertas, central)
    ofertas = {}        # (central normalizada, dia) -> oferta
    descartados = {}
    otros_nombres = {}

    for _, fila in df_resumen.iterrows():
        nombre_mostrar = _limpiar_nombre_mostrar(fila["Nombre"])
        if not nombre_mostrar:
            continue
        dia = fila["Día"]
        if not (_es_numero(fila["Año"]) and _es_numero(fila["Mes"]) and _es_numero(dia)):
            continue
        clave = _normalizar_nombre_clave(nombre_mostrar)
        central = por_ofertas.get(clave) or por_subastas.get(clave)
        if not central:
            descartados.setdefault(clave, nombre_mostrar)
            continue
        clave_central = _normalizar_nombre_clave(central)
        nombre_de.setdefault(clave_central, (nombre_mostrar, central))
        if nombre_de[clave_central][0] != nombre_mostrar:
            # Dos nombres de ofertas para la misma central: manda el
            # primero (se avisa).
            otros_nombres.setdefault(central, set()).add(nombre_mostrar)
            continue
        ofertas[(clave_central, int(dia))] = _valor_oferta_binario(
            fila["Oferta completa"]
        )

    sin_ofertas = []
    for nombre_crudo in claves_medidores:
        nombre_mostrar = _limpiar_nombre_mostrar(nombre_crudo)
        if not nombre_mostrar:
            continue
        clave_central = _normalizar_nombre_clave(nombre_mostrar)
        if clave_central not in nombre_de:
            nombre_de[clave_central] = (nombre_mostrar, nombre_mostrar)
            sin_ofertas.append(nombre_mostrar)

    if not nombre_de:
        raise ErrorEntrada(
            "No se encontraron nombres en el resumen de Ofertas SSCC "
            "ni en Medidores (columna clave)."
        )

    avisos = []
    if descartados:
        nombres = sorted(descartados.values(), key=str.upper)
        avisos.append(
            f"{len(nombres)} nombre(s) del archivo de ofertas no estan en "
            "el Diccionario (ni en su columna Ofertas ni en Subastas): no "
            "se agregan. " + ", ".join(nombres[:30])
            + (f" ... y {len(nombres) - 30} mas." if len(nombres) > 30 else "")
        )
    if sin_ofertas:
        nombres = sorted(sin_ofertas, key=str.upper)
        avisos.append(
            f"{len(nombres)} central(es) de Medidores sin ofertas en el "
            "archivo: se incorporaron con oferta 0: " + ", ".join(nombres)
        )
    for central, nombres in sorted(otros_nombres.items()):
        avisos.append(
            f"La central {central} aparece en el archivo de ofertas con mas "
            f"de un nombre; se usa '{nombre_de[_normalizar_nombre_clave(central)][0]}' "
            f"y no {sorted(nombres)}."
        )

    filas_salida = []
    for clave_central, (nombre, central) in sorted(
        nombre_de.items(), key=lambda kv: kv[1][0].upper()
    ):
        for dia in range(1, dias_del_mes + 1):
            filas_salida.append(
                (nombre, central, dia, ofertas.get((clave_central, dia), 0))
            )

    df_wxy = pd.DataFrame(
        filas_salida, columns=["Nombre", COLUMNA_CENTRAL, "Dia", "Oferta completa"]
    )
    registrar(
        f"  Ofertas SSCC por dia: {len(df_wxy):,} filas ({len(nombre_de)} "
        f"central(es) x {dias_del_mes} dias)"
    )
    return df_wxy, (anio, mes), avisos


def _mapas_homologacion_fge(diccionario):
    """
    Precalcula los dos mapas "nombre de un origen -> nombre canonico"
    que usa la formula de Medidores!V. Ante nombres repetidos se
    conserva el primero, igual que XLOOKUP con la primera coincidencia.

    FORMATO NUEVO de la hoja Diccionario (tabla unica con encabezados,
    ver lectura.py): mapa_f sale de la columna "Subastas" y mapa_g de
    la columna "Ofertas", las dos hacia "Balance_BESS". Es exactamente
    el mismo par de mapas que daba el formato viejo, solo que las
    columnas ahora se encuentran por su nombre en vez de por su
    posicion.

    FORMATO VIEJO (bloques lado a lado): Diccionario!F y Diccionario!G
    (columnas 6 y 7, indices 5 y 6) hacia Diccionario!E (indice 4).
    """

    filas = filas_diccionario(diccionario)

    if filas:

        mapa_f = {}
        mapa_g = {}

        for fila in filas:

            valor_e = _texto_seguro(fila.get(ROL_BALANCE_BESS))

            for mapa, rol in ((mapa_f, ROL_SUBASTAS), (mapa_g, ROL_OFERTAS)):
                clave = _normalizar_nombre_clave(fila.get(rol))
                if clave and clave not in mapa:
                    mapa[clave] = valor_e

        return mapa_f, mapa_g

    mapa_f = {}
    mapa_g = {}

    if diccionario.shape[1] > 6:
        for _, fila in diccionario.iterrows():
            valor_e = _texto_seguro(fila.iloc[4])
            clave_f = _normalizar_nombre_clave(fila.iloc[5])
            clave_g = _normalizar_nombre_clave(fila.iloc[6])

            if clave_f and clave_f not in mapa_f:
                mapa_f[clave_f] = valor_e

            if clave_g and clave_g not in mapa_g:
                mapa_g[clave_g] = valor_e

    return mapa_f, mapa_g


def _homologar_fge(nombre, mapa_f, mapa_g):
    """
    Replica el homologador de Medidores!V:
    XLOOKUP(nombre, Diccionario!F, Diccionario!E,
        XLOOKUP(nombre, Diccionario!G, Diccionario!E, 0, 0), 0)
    """

    clave = _normalizar_nombre_clave(nombre)

    if clave in mapa_f:
        return mapa_f[clave]

    if clave in mapa_g:
        return mapa_g[clave]

    return "0"


def agregar_central_ofertas(df_wxy, diccionario, registrar=None):
    """
    Copia de la tabla "Ofertas SSCC por dia" con la columna
    COLUMNA_CENTRAL al lado de "Nombre": el nombre Balance_BESS de esa
    central, homologado UNA vez al importar (Diccionario: Subastas u
    Ofertas -> Balance_BESS, la misma regla de Medidores!V). Vacia si
    el Diccionario no la conoce.
    """

    if COLUMNA_CENTRAL in df_wxy.columns:
        # Ya viene con la central (Diccionario en el formato nuevo, ver
        # _ofertas_por_central).
        return df_wxy

    mapa_f, mapa_g = _mapas_homologacion_fge(diccionario)

    centrales = [
        _homologar_fge(nombre, mapa_f, mapa_g) for nombre in df_wxy["Nombre"]
    ]

    # Lo que no cruza por Subastas ni por Ofertas se prueba con los
    # demas nombres del Diccionario (Balance_BESS, FD, FMA_CPF), con
    # aviso (DIC-002).
    from .equivalencias import Equivalencias

    equivalencias = Equivalencias(
        diccionario, normalizar_fn=_normalizar_nombre_clave
    )
    if equivalencias:
        centrales = [
            central if central != "0" else (
                equivalencias.central_de(
                    nombre, ROL_OFERTAS, "el nombre de Ofertas SSCC"
                ) or "0"
            )
            for nombre, central in zip(df_wxy["Nombre"], centrales)
        ]
        equivalencias.informar(registrar or (lambda _m: None))

    df = df_wxy.copy()
    df.insert(
        df.columns.get_loc("Nombre") + 1,
        COLUMNA_CENTRAL,
        ["" if central == "0" else central for central in centrales],
    )

    return df


def centrales_ofertas(df_wxy, diccionario=None):
    """
    El nombre Balance_BESS de cada fila de df_wxy, para la columna V:
    la columna COLUMNA_CENTRAL si la tabla ya la trae (el caso normal,
    ver agregar_central_ofertas) o, en un libro de antes, homologando
    "Nombre" con el Diccionario. "0" donde no hay central (lo mismo
    que devuelve la formula original cuando no encuentra).
    """

    if COLUMNA_CENTRAL in df_wxy.columns:
        return [
            _texto_seguro(central) or "0"
            for central in df_wxy[COLUMNA_CENTRAL]
        ]

    if diccionario is None:
        raise ErrorEntrada(
            f"La tabla de Ofertas SSCC no trae la columna "
            f"'{COLUMNA_CENTRAL}' y no se paso el Diccionario para "
            f"homologar los nombres. Actualiza la hoja 'Ofertas SSCC'."
        )

    mapa_f, mapa_g = _mapas_homologacion_fge(diccionario)

    return [
        _homologar_fge(nombre, mapa_f, mapa_g) for nombre in df_wxy["Nombre"]
    ]


def calcular_r(df_medidores, df_wxy, diccionario, registrar=print):
    """
    Replica Medidores!R = VLOOKUP(B&G, V:Y, 4, FALSE).

    V (la tabla auxiliar, aca solo en memoria) es Dia & homologado(W)
    via Diccionario!F/G->E, construida a partir de df_wxy (equivalente
    a Medidores!W:Y). El cruce se hace por Dia + nombre homologado en
    mayusculas, separados por '|' (Excel concatena sin separador; acá
    se agrega uno para no confundir, p.ej., dia=1+'0ABC' con
    dia=10+'ABC' - un caso limite que en Excel tampoco se distingue).

    Devuelve (serie_r, avisos).
    """

    tabla_v = {}
    for homologado, dia, oferta in zip(
        centrales_ofertas(df_wxy, diccionario),
        df_wxy["Dia"], df_wxy["Oferta completa"],
    ):
        clave_v = f"{int(dia)}|{homologado.upper()}"
        tabla_v.setdefault(clave_v, oferta)

    claves_medidores = (
        df_medidores["Dia"].astype("Int64").astype(str)
        + "|"
        + df_medidores["clave"].astype(str).str.strip().str.upper()
    )

    r = claves_medidores.map(tabla_v).astype("Int64")

    avisos = []
    no_encontrados = int(r.isna().sum())

    if no_encontrados:
        avisos.append(
            f"{no_encontrados:,} fila(s) de Medidores no encontraron "
            "coincidencia (Dia + central homologada) en la tabla de "
            "Ofertas SSCC al calcular la columna R. Revisar que todas "
            "las centrales de Medidores!clave esten en la hoja "
            "Diccionario de Centrales.xlsx (columnas Subastas y "
            "Ofertas hacia Balance_BESS; en el formato viejo, E:F:G)."
        )

    registrar(f"  Columna R (Oferta_Completa_Dia): {no_encontrados:,} sin match")

    return r, avisos


def calcular_s(ventana, r_valor):
    """
    Replica Medidores!S:
        =IF(L3=L2, S2, IF(R3=1, 1, 2))

    S se mantiene igual a la fila anterior mientras la Ventana (L) no
    cambie; al cambiar, se recalcula segun si R vale 1. No se reinicia
    aparte por central: en la planilla original tampoco lo hace, se
    apoya en que L ya cambia al cambiar de central.
    """

    ventana = pd.Series(ventana).reset_index(drop=True)
    r_valor = pd.Series(r_valor).reset_index(drop=True)

    cambia_ventana = ventana.ne(ventana.shift())

    # R sin match (ver calcular_r) se trata como "no es 1", igual que
    # cualquier valor de R distinto de 1 en la formula de Excel.
    es_uno = r_valor.fillna(-1).eq(1)
    valor_si_cambia = es_uno.map({True: 1, False: 2})

    s = valor_si_cambia.where(cambia_ventana)

    return s.ffill().astype("Int64")


def _ajuste_ventanas_cambio_hora(anio, mes, inicio_ventana):
    """
    Cuartos de hora de mas (+) o de menos (-) de cada ventana por el
    cambio de hora del mes: {ventana: ajuste}.

    La ventana k va del dia k a la hora de inicio hasta el dia k+1 justo
    antes (la 0, del dia 1 hasta la hora de inicio). Un periodo p del dia
    d cae en la ventana d si p >= inicio, si no en la d-1. Ej.: el 6-09-2026
    no existe el periodo 1 -> la ventana 5 tiene 92 cuartos, no 96; el
    4-04-2026 se repite el 24 -> la ventana 4 tiene 100.
    """

    if anio is None or mes is None:
        return {}

    ajuste = {}

    for cambio in cambios_de_hora(anio, mes):
        for periodos, signo in (
            (cambio.periodos_inexistentes, -4),
            (cambio.periodos_repetidos, 4),
        ):
            for periodo in periodos:
                dia = cambio.fecha.day
                ventana = dia if periodo >= inicio_ventana else dia - 1
                ajuste[ventana] = ajuste.get(ventana, 0) + signo

    return ajuste


def cuartos_dia_anterior(anio, mes, inicio_ventana=INICIO_VENTANA):
    """
    Cuartos de hora del ultimo dia del mes anterior que caen en la ventana
    0 del mes (los periodos desde inicio_ventana): 60 un dia normal.
    """

    anterior = (anio - 1, 12) if mes == 1 else (anio, mes - 1)
    ultimo = calendar.monthrange(*anterior)[1]
    horas = _horas_exigidas(anterior[0], anterior[1], ultimo)
    return 4 * sum(1 for h in horas if h >= inicio_ventana)


def ofertas_ultimo_dia_anterior(
    df_resumen_anterior, claves_medidores, diccionario, anio, mes, registrar=print,
):
    """
    La oferta completa (0/1) del ultimo dia del mes anterior por central
    de Medidores: {central en mayusculas: 0/1}, desde el resumen del
    archivo *OfertasSSCC* de ese mes (construir_resumen_ofertas_sscc). Se
    homologa igual que el del mes; una central que no esta ese dia queda
    con 0. Devuelve (dict, avisos).
    """

    anterior = (anio - 1, 12) if mes == 1 else (anio, mes - 1)
    ultimo = calendar.monthrange(*anterior)[1]

    df_wxy, periodo, avisos = cargar_resumen_en_medidores(
        df_resumen_anterior, claves_medidores, diccionario,
        registrar=lambda *_a, **_k: None,
    )
    if periodo != anterior:
        raise ErrorEntrada(
            f"El archivo de ofertas del mes anterior trae el periodo "
            f"{periodo[0]}-{periodo[1]:02d}, no {anterior[0]}-{anterior[1]:02d}."
        )
    df_wxy = agregar_central_ofertas(df_wxy, diccionario)
    ofertas = {}
    for central, dia, oferta in zip(
        centrales_ofertas(df_wxy, diccionario), df_wxy["Dia"],
        df_wxy["Oferta completa"],
    ):
        if central != "0" and int(dia) == ultimo:
            ofertas.setdefault(central.strip().upper(), int(oferta))

    completas = sum(ofertas.values())
    registrar(
        f"  Ventana 0 = ultima ventana de {anterior[0]}-{anterior[1]:02d}: "
        f"oferta completa el dia {ultimo} en {completas} de "
        f"{len(ofertas)} central(es)."
    )
    return ofertas, [f"(mes anterior) {a}" for a in avisos]


def construir_resumen_ventana_oferta(
    clave, ventana, oferta_r, inicio_ventana=INICIO_VENTANA, registrar=print,
    anio=None, mes=None, ofertas_dia_anterior=None,
):
    """
    Replica Resumir_Medidores_Central_Ventana_Oferta_Completa.

    Agrupa Medidores por (clave=Central, Ventana=L), suma R, y marca
    "Completa" segun la oferta esperada para esa ventana: 96 en las
    ventanas normales, (inicio_ventana-1)*4 en la ventana 0, y
    (25-inicio_ventana)*4 en la ultima ventana del mes (la de mayor
    valor numerico encontrado en L).

    Con anio y mes, la ventana del cambio de hora espera los cuartos que
    de verdad tiene (ver _ajuste_ventanas_cambio_hora). Sin el ajuste,
    en septiembre la ventana del 5 al 6 (23 horas) nunca llegaba a 96 y
    ninguna central quedaba completa: su energia se iba entera a Calculo
    E Costos y RE545 quedaba sin energia almacenada en esa ventana.

    ofertas_dia_anterior ({central en mayusculas: 0/1}, ver
    ofertas_ultimo_dia_anterior; desde PRIMER_MES_VENTANA_0_COMPLETA): la
    ventana 0 es la ultima ventana del mes anterior, completa. Espera
    tambien los cuartos del ultimo dia del mes anterior desde
    inicio_ventana (60), que se suman a su Oferta si ese dia la central
    tuvo oferta completa: queda Completa solo con los dos dias.

    Devuelve un DataFrame con columnas Central, Ventana T, Oferta,
    Completa.
    """

    if not 1 <= inicio_ventana <= 24:
        raise ErrorEntrada(
            "INICIO_VENTANA debe ser una hora entre 1 y 24."
        )

    oferta_esperada_inicial = (inicio_ventana - 1) * 4
    oferta_esperada_final = (25 - inicio_ventana) * 4

    ventana_numerica = pd.to_numeric(pd.Series(ventana), errors="coerce")
    ultima_ventana = ventana_numerica.max()

    if pd.isna(ultima_ventana):
        raise ErrorEntrada(
            "No se encontraron valores numericos en la columna "
            "Ventana (L) para resumir Ofertas SSCC."
        )

    df = pd.DataFrame(
        {
            "Central": pd.Series(clave).reset_index(drop=True),
            "Ventana T": ventana_numerica.reset_index(drop=True),
            "Oferta": pd.to_numeric(
                pd.Series(oferta_r), errors="coerce"
            ).reset_index(drop=True),
        }
    )
    df = df.dropna(subset=["Central", "Ventana T"])

    resumen = (
        df.groupby(["Central", "Ventana T"], as_index=False)["Oferta"]
        .sum()
    )

    ajuste = _ajuste_ventanas_cambio_hora(anio, mes, inicio_ventana)
    for numero, cuartos in sorted(ajuste.items()):
        registrar(
            f"  Cambio de hora: la ventana {numero} espera "
            f"{cuartos:+d} cuartos de hora ofertados."
        )

    if ofertas_dia_anterior is not None and anio and mes:
        # La ventana 0 trae tambien el ultimo dia del mes anterior.
        cuartos_antes = cuartos_dia_anterior(anio, mes, inicio_ventana)
        oferta_esperada_inicial += cuartos_antes
        cero = resumen["Ventana T"].abs() < 1e-6
        antes = resumen.loc[cero, "Central"].map(
            lambda c: ofertas_dia_anterior.get(str(c).strip().upper(), 0)
        )
        resumen.loc[cero, "Oferta"] = resumen.loc[cero, "Oferta"] + antes * cuartos_antes
        registrar(
            f"  Ventana 0 completa: espera {oferta_esperada_inicial} cuartos "
            f"({cuartos_antes} del ultimo dia del mes anterior)."
        )

    def oferta_esperada(v):
        if abs(v) < 1e-6:
            base = oferta_esperada_inicial
        elif abs(v - ultima_ventana) < 1e-6:
            base = oferta_esperada_final
        else:
            base = 96
        return base + ajuste.get(int(round(v)), 0)

    esperada = resumen["Ventana T"].map(oferta_esperada)
    resumen["Completa"] = (
        (resumen["Oferta"] - esperada).abs() < 1e-6
    ).astype("int64")

    resumen = (
        resumen
        .sort_values(by=["Central", "Ventana T"])
        .reset_index(drop=True)
    )

    registrar(
        f"  Resumen Ventana Oferta: {len(resumen):,} grupo(s) "
        f"central x ventana; ultima ventana detectada "
        f"{ultima_ventana:g}"
    )

    # Los meses se pagan por separado (VENTANA_FINAL_PENDIENTE, obs.
    # O2026-0052718): la ultima ventana del mes, parcial, se paga el mes
    # siguiente junto con su ventana 0, y ahi queda completa. Pedido del
    # usuario (2026-11-19): que no aparezca en la hoja; queda hasta la
    # 30 en un mes de 31 dias, hasta la 29 en uno de 30. Sus filas de
    # Medidores quedan con T = 0 (ver completar_ofertas_en_medidores).
    if VENTANA_FINAL_PENDIENTE:
        ultima = (resumen["Ventana T"] - ultima_ventana).abs() < 1e-6
        if ultima.any():
            resumen = resumen[~ultima].reset_index(drop=True)
            registrar(
                f"  Ventana {ultima_ventana:g} (ultima del mes, parcial): "
                f"fuera del resumen, se paga el mes siguiente."
            )

    return resumen


def calcular_t(clave, ventana, resumen_ventana_oferta):
    """
    Replica Medidores!T = 1 - Completa(central=G, ventana=L), buscando
    en el resumen central+ventana+oferta completa (AB:AE).

    Devuelve (serie_t, cantidad_sin_match).
    """

    df = pd.DataFrame(
        {
            "Central": pd.Series(clave).reset_index(drop=True),
            "Ventana T": pd.Series(ventana).reset_index(drop=True),
        }
    )

    cruzado = df.merge(
        resumen_ventana_oferta[["Central", "Ventana T", "Completa"]],
        on=["Central", "Ventana T"],
        how="left",
    )

    t = (1 - cruzado["Completa"]).astype("Int64")

    return t, int(t.isna().sum())


# ============================================================
# LA HOJA "Ofertas SSCC" DEL CONSOLIDADO
# ============================================================

# Titulo de cada una de las dos tablas de la hoja. Los usa escritura.py
# para escribirlas y leer_ofertas_sscc_consolidado() para encontrarlas:
# si alguien cambia uno, las dos puntas se mueven juntas. El nombre
# de la hoja sale de parametros.py (ORDEN_HOJAS_SALIDA), y se
# reexporta aca porque medio modulo la busca por este nombre.
# Desde 2026-11-20 el Cuadro N° 1 es el listado horario (lo pidio el
# usuario primero); los otros dos se corrieron un numero.
TITULO_OFERTAS_POR_HORA = "Cuadro N° 1 — Ofertas SSCC por hora"
TITULO_OFERTAS_POR_DIA = "Cuadro N° 2 — Ofertas SSCC por dia"
TITULO_RESUMEN_VENTANA = "Cuadro N° 3 — Resumen ventana oferta"

# Los de antes (en la fila 1, con el parentesis): un libro viejo se
# sigue leyendo.
_TITULOS_ANTERIORES = {
    TITULO_OFERTAS_POR_DIA: (
        "Ofertas SSCC por dia (equivalente a Medidores!W:Y)",
        "Cuadro N° 1 — Ofertas SSCC por dia",
    ),
    TITULO_RESUMEN_VENTANA: (
        "Resumen ventana oferta (equivalente a Medidores!AB:AE)",
        "Cuadro N° 2 — Resumen ventana oferta",
    ),
}


def leer_ofertas_sscc_consolidado(ruta_consolidado, registrar=print, libro=None):
    """
    Las dos tablas de la hoja "Ofertas SSCC" de
    la planilla de salida: (df_wxy, df_resumen_ventana).

    libro: un pd.ExcelFile ya abierto del consolidado. Se pasa cuando
    hay que leer VARIAS hojas del mismo archivo (generar_pagos_bess
    lee cuatro): sin esto, cada pd.read_excel vuelve a parsear el
    libro entero, que es el archivo mas grande del caso.

    La hoja las guarda una al lado de la otra, cada una con su titulo
    arriba y su propia fila de encabezados debajo (ver
    _escribir_tabla_con_titulo). Se las ubica por ese titulo, no por
    una posicion fija de columna: si maniana se agrega una tabla mas o
    cambia el ancho de la primera, esto sigue andando.
    """

    ruta_consolidado = Path(ruta_consolidado)
    fuente = ruta_consolidado if libro is None else libro

    try:
        crudo = leer_excel(
            fuente, sheet_name=HOJA_OFERTAS_SSCC, header=None
        )
    except ValueError as error:
        raise ErrorEntrada(
            f"{ruta_consolidado.name} no tiene la hoja "
            f"'{HOJA_OFERTAS_SSCC}' todavia. Genera "
            f"esa hoja primero (tildando "
            f"'Ofertas SSCC')."
        ) from error

    if crudo.empty:
        raise ErrorEntrada(
            f"La hoja '{HOJA_OFERTAS_SSCC}' de {ruta_consolidado.name} "
            f"esta vacia. Actualizala con su boton en la ventana."
        )

    # Titulos en la fila 2 (la 1 vacia); en un libro de antes, en la 1.
    fila = fila_de_titulos(crudo)

    def _tabla(titulo):

        columna = None
        buscados = (titulo, *_TITULOS_ANTERIORES[titulo])

        for col in range(crudo.shape[1]):
            if _texto_seguro(crudo.iloc[fila, col]) in buscados:
                columna = col
                break

        if columna is None:
            raise ErrorEntrada(
                f"La hoja '{HOJA_OFERTAS_SSCC}' de "
                f"{ruta_consolidado.name} no tiene la tabla "
                f"'{titulo}'. Actualizala con su boton en la ventana."
            )

        # El ancho es el bloque de encabezados no vacios que arranca en
        # esa columna (las tablas quedan separadas por columnas vacias).
        ancho = 0
        while (
            columna + ancho < crudo.shape[1]
            and _texto_seguro(crudo.iloc[fila + 1, columna + ancho])
        ):
            ancho += 1

        encabezados = [
            _texto_seguro(crudo.iloc[fila + 1, columna + i])
            for i in range(ancho)
        ]

        datos = crudo.iloc[fila + 2:, columna:columna + ancho].reset_index(
            drop=True
        )
        datos = datos.set_axis(encabezados, axis=1)

        # La tabla mas corta viene con filas de relleno vacias abajo
        # (las que ocupa la otra): se cortan.
        con_datos = datos.map(lambda v: bool(_texto_seguro(v))).any(axis=1)
        ultima = con_datos[con_datos].index.max()

        if pd.isna(ultima):
            return datos.iloc[:0]

        return datos.iloc[: int(ultima) + 1]

    df_wxy = _tabla(TITULO_OFERTAS_POR_DIA)
    df_resumen_ventana = _tabla(TITULO_RESUMEN_VENTANA)

    # Vuelven de Excel como texto/object: las columnas con las que se
    # cruza contra Medidores tienen que ser numeros otra vez.
    for columna in ("Dia", "Oferta completa"):
        if columna in df_wxy.columns:
            df_wxy[columna] = pd.to_numeric(df_wxy[columna], errors="coerce")

    for columna in ("Ventana T", "Oferta", "Completa"):
        if columna in df_resumen_ventana.columns:
            df_resumen_ventana[columna] = pd.to_numeric(
                df_resumen_ventana[columna], errors="coerce"
            )

    registrar(
        f"  Ofertas SSCC desde el consolidado: {len(df_wxy):,} fila(s) "
        f"central x dia, {len(df_resumen_ventana):,} grupo(s) "
        f"central x ventana."
    )

    return df_wxy, df_resumen_ventana


# ============================================================
# LISTADO HORARIO (Cuadro N° 1 de la hoja)
# ============================================================

COLUMNAS_POR_HORA = (COLUMNA_CENTRAL, "Dia", "Ventana", "Hora", "Oferta completa")


def listado_horario(
    df_wxy, df_resumen_ofertas, anio, mes, inicio_ventana=INICIO_VENTANA,
    df_resumen_anterior=None, ofertas_dia_anterior=None,
):
    """
    Una fila por central, dia y hora del mes: Central, Dia, Ventana, Hora
    (periodo 1..24) y Oferta completa (1 si esa hora tiene ofertados TODOS
    los servicios _RS, 0 si a alguno le falta o la central no esta en el
    archivo ese dia). Pedido del usuario (2026-11-20): "solo el listado
    horario por central, para que los coordinados vean el detalle".

    La ventana de la hora: la del dia si el periodo es >= INICIO_VENTANA, la
    del dia anterior si no. Se ve asi que la oferta completa del dia (que
    pide todas sus horas en 1) afecta a las dos ventanas que usan ese dia.
    Solo informa: el calculo no lo lee.

    Con el mes anterior (ventana 0 completa, ver
    construir_resumen_ventana_oferta) cada central parte con las horas de
    su ultimo dia desde inicio_ventana: Dia = ese dia (31 de octubre en
    noviembre), Ventana 0.
    """

    filas = []
    if df_resumen_anterior is not None and ofertas_dia_anterior is not None:
        filas_antes = _horas_dia_anterior(
            df_wxy, df_resumen_anterior, ofertas_dia_anterior, anio, mes,
            inicio_ventana,
        )
    else:
        filas_antes = {}

    faltan = {}
    for f in df_resumen_ofertas.attrs.get("faltantes") or []:
        faltan.setdefault((f["Nombre"], f["Dia"]), set()).update(f["Horas"])
    en_archivo = {
        (_normalizar_nombre_clave(n), int(d))
        for n, d in zip(df_resumen_ofertas["Nombre"], df_resumen_ofertas["Día"])
        if _es_numero(d)
    }
    centrales = (
        df_wxy[COLUMNA_CENTRAL] if COLUMNA_CENTRAL in df_wxy else df_wxy["Nombre"]
    )
    for nombre, central, dia in zip(df_wxy["Nombre"], centrales, df_wxy["Dia"]):
        if pd.isna(dia):
            continue
        dia = int(dia)
        if dia == 1:
            filas.extend(filas_antes.get(_texto_seguro(central) or _texto_seguro(nombre), ()))
        clave = (_normalizar_nombre_clave(nombre), dia)
        sin = faltan.get(clave, set())
        esta = clave in en_archivo
        for hora in sorted(_horas_exigidas(anio, mes, dia)):
            filas.append((
                _texto_seguro(central) or _texto_seguro(nombre), dia,
                dia if hora >= inicio_ventana else dia - 1, hora,
                1 if esta and hora not in sin else 0,
            ))
    return pd.DataFrame(filas, columns=list(COLUMNAS_POR_HORA))


def _horas_dia_anterior(
    df_wxy, df_resumen_anterior, ofertas_dia_anterior, anio, mes, inicio_ventana,
):
    """
    {central: filas del listado horario} con las horas del ultimo dia del
    mes anterior desde inicio_ventana (las de la ventana 0). Oferta
    completa 1 si ese dia la central tuvo todos los servicios en esa hora.
    """

    anterior = (anio - 1, 12) if mes == 1 else (anio, mes - 1)
    ultimo = calendar.monthrange(*anterior)[1]
    horas = sorted(
        h for h in _horas_exigidas(anterior[0], anterior[1], ultimo)
        if h >= inicio_ventana
    )

    # Las horas que faltan ese dia, por nombre del archivo anterior.
    faltan = {}
    for f in df_resumen_anterior.attrs.get("faltantes") or []:
        if f["Dia"] == ultimo:
            faltan.setdefault(f["Nombre"], set()).update(f["Horas"])
    nombres_dia = {
        _normalizar_nombre_clave(n)
        for n, d in zip(df_resumen_anterior["Nombre"], df_resumen_anterior["Día"])
        if _es_numero(d) and int(d) == ultimo
    }

    centrales = (
        df_wxy[COLUMNA_CENTRAL] if COLUMNA_CENTRAL in df_wxy else df_wxy["Nombre"]
    )
    salida = {}
    for nombre, central in zip(df_wxy["Nombre"], centrales):
        central = _texto_seguro(central) or _texto_seguro(nombre)
        if central in salida:
            continue
        completa = ofertas_dia_anterior.get(central.strip().upper(), 0)
        if completa:
            salida[central] = [(central, ultimo, 0, h, 1) for h in horas]
            continue
        # Incompleta: si se sabe que horas faltan (mismo nombre en el
        # archivo anterior), se marcan solo esas; si no, todas en 0.
        sin = None
        clave = _normalizar_nombre_clave(nombre)
        if clave in nombres_dia:
            sin = faltan.get(clave, set())
        salida[central] = [
            (central, ultimo, 0, h, 0 if sin is None or h in sin or not sin else 1)
            for h in horas
        ]
    return salida
