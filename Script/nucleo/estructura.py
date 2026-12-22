# -*- coding: utf-8 -*-
"""
El arbol de carpetas y archivos que dibuja la ventana.
"""

import openpyxl
import pandas as pd
from pathlib import Path

from .externos import (
    Homologacion, extrae_cmg, fma_subastas, ofertas_adj,
)
from .carpetas import relativa
from .parametros import (
    ARCHIVO_CENTRALES, ARCHIVO_CMG, ARCHIVO_CONTROL, ARCHIVO_MEDIDAS_SAE,
    ARCHIVO_PUNTOS_FALLIDOS, ARCHIVO_REGISTRO, ARCHIVO_SALIDA,
    CARPETA_AUXILIARES, CARPETA_CMG, CARPETA_MES_ANTERIOR,
    CARPETA_DB_SUBASTAS, CARPETA_FD_FMA, FMA_CON_CTF,
    CARPETA_OFERTAS, CARPETA_PRORRATA_RETIROS, CARPETA_SUBASTAS,
    HOJA_CALCULO_ECOSTOS, HOJA_CALCULO_RE545, HOJA_CENTRALES, HOJA_CMG,
    HOJA_COMPENSACION_CENTRAL, HOJA_DICCIONARIO, HOJA_FD, HOJA_FMA,
    HOJA_MEDIDORES, HOJA_MES_ANTERIOR, HOJA_OFERTAS_SSCC, HOJA_PRORRATA_RETIROS,
    HOJA_RESUMEN, HOJA_RESUMEN_BESS, HOJA_SUBASTAS, ORDEN_HOJAS_SALIDA,
    PRIMER_MES_VENTANA_0_COMPLETA,
    PROBLEMA_NO_ENCONTRADO, PROBLEMA_SIN_INFORMACION,
)
from .origenes import origen as origen_de
from .prorrata_retiros import buscar_archivo_prorrata
from .reasignaciones import ID_FILA_REASIGNACIONES, buscar_archivo_reasignaciones
from .rutas import (
    ID_FILA_MES_ANTERIOR, buscar_11_anterior, buscar_archivo_ofertas,
    ID_FILA_RETIROS_ANTERIOR, buscar_retiros_anterior, nombre_retiros_anterior,
    buscar_archivo_sscc_desempeno,
    buscar_soc, mes_anterior, periodo_desde_aamm, resolver_rutas, validar_aamm,
)
from .utiles import ErrorEntrada, normalizar


# ============================================================
# VALIDACION DE ESTRUCTURA
# ============================================================

# Lo que ya se leyo de cada archivo, por (ruta, fecha de
# modificacion, tamaño): la ventana llama a revisar_estructura() en
# cada repintado (al elegir carpeta, al cambiar el AAMM, al terminar
# cualquier boton), y sin esto cada repintado volvia a ABRIR
# Centrales.xlsx, el archivo de homologacion y las dos salidas -que
# son las planillas grandes- solo para preguntarles que hojas tienen.
# Pedido del usuario: "que no se abran planillas innecesarias".
#
# La clave incluye mtime y tamaño: si el archivo cambia (lo regenero
# el programa, o el usuario lo edito en Excel), la entrada vieja deja
# de servir sola.
_CACHE_HOJAS = {}
_CACHE_MAXIMO = 64


def _firma(ruta):
    """(ruta, mtime, tamaño) o None si el archivo no esta."""

    try:
        est = ruta.stat()
    except OSError:
        return None

    return (str(ruta), est.st_mtime_ns, est.st_size)


def _con_cache(ruta, etiqueta, leer):
    """
    leer(ruta) una sola vez por version del archivo. 'etiqueta'
    separa dos lecturas distintas del mismo archivo (los nombres de
    hoja vs. que hojas tienen datos).
    """

    firma = _firma(ruta)

    if firma is None:
        return None

    clave = (etiqueta,) + firma

    if clave not in _CACHE_HOJAS:
        if len(_CACHE_HOJAS) >= _CACHE_MAXIMO:
            _CACHE_HOJAS.clear()
        _CACHE_HOJAS[clave] = leer(ruta)

    return _CACHE_HOJAS[clave]


def hojas_de(ruta):
    """
    Nombres de hoja de un Excel, o None si no se puede abrir (no
    existe, esta abierto por Excel, corrupto). Se usa para mostrar el
    estado hoja por hoja de las dos SALIDAS, que se generan por
    partes: cada hoja puede estar o no estar.

    Se cachea por version del archivo (ver _con_cache).
    """

    ruta = Path(ruta)

    if not ruta.is_file():
        return None

    def _leer(ruta):
        try:
            with pd.ExcelFile(ruta) as libro:
                return list(libro.sheet_names)
        except Exception:
            return None

    return _con_cache(ruta, "hojas", _leer)


def _fila(id_fila, etiqueta, nivel, estado, detalle="", ruta=None,
          es_carpeta=False, origen=None, aviso=None):
    """
    Una fila del diagrama de la ventana.

    id_fila: identificador estable (la ventana lo usa para saber que
    boton va en que fila; nucleo no sabe nada de botones).
    nivel: 0 = raiz del caso, 1 = adentro de una carpeta/archivo,
    2 = adentro de un archivo que esta adentro de una carpeta. Lo
    decide nucleo porque es estructura, no presentacion: como
    dibujarlo (prefijos, colores) es cosa de la ventana.
    ruta: la ruta de ESA fila en el disco; la ventana la usa para que
    el nombre sea un link. Siempre se abre una CARPETA (la propia si la
    fila es una carpeta, la que contiene al archivo si es un archivo):
    nunca se abre el archivo, para no arrancar Excel sin que se lo
    pidan.
    es_carpeta: si la fila es una carpeta (y no un archivo).
    origen: id de Script/nucleo/origenes.py cuando lo que hay en esa
    fila viene de afuera del caso (o se arma con insumos que vienen de
    afuera). La ventana lo muestra como "Origen: <etiqueta>" en el
    detalle, con la etiqueta como link.
    aviso: {"titulo", "mensaje", "ruta"} cuando la fila tiene algo que
    avisar (hoy: Medidas_SAE.xlsx generado con informacion incompleta).
    La ventana pone un simbolo al lado que abre el mensaje, con un
    boton para abrir 'ruta' (el archivo con el detalle).
    """

    return {
        "id": id_fila,
        "etiqueta": etiqueta,
        "nivel": nivel,
        "estado": estado,
        "detalle": detalle,
        "ruta": str(ruta) if ruta else "",
        "es_carpeta": bool(es_carpeta),
        "origen": origen_de(origen) if origen else None,
        "aviso": aviso,
    }


def _fecha_corta(valor):
    try:
        return pd.Timestamp(valor).strftime("%d-%m-%Y %H:%M")
    except (TypeError, ValueError):
        return str(valor)


def aviso_puntos_fallidos(ruta):
    """
    El aviso de la fila de Medidas_SAE.xlsx a partir de
    Puntos_fallidos.xlsx: None si el archivo no esta, no se puede leer
    o esta vacio (la corrida no tuvo problemas). El estado sale del
    disco, asi que el aviso sigue ahi al cerrar y abrir la ventana.

    Se cachea por version del archivo (ver _con_cache).
    """

    ruta = Path(ruta)

    if not ruta.is_file():
        return None

    def _leer(ruta):
        try:
            df = pd.read_excel(ruta)
        except Exception:
            return None

        if df.empty or "Problema" not in df or "Punto de Medida" not in df:
            return None

        lineas = [
            f"{ARCHIVO_MEDIDAS_SAE} se genero con la informacion que "
            f"habia, pero:",
            "",
        ]

        no_encontrados = df[df["Problema"] == PROBLEMA_NO_ENCONTRADO]
        if not no_encontrados.empty:
            puntos = list(pd.unique(no_encontrados["Punto de Medida"]))
            lineas.append(
                f"- Hay {len(puntos)} punto(s) de medida no encontrados "
                f"en la API:"
            )
            lineas += [f"     {p}" for p in puntos[:8]]
            if len(puntos) > 8:
                lineas.append(f"     ... y {len(puntos) - 8} mas")
            lineas.append("")

        huecos = df[df["Problema"] == PROBLEMA_SIN_INFORMACION]
        if not huecos.empty:
            puntos = list(pd.unique(huecos["Punto de Medida"]))
            lineas.append(
                f"- Hay {len(puntos)} punto(s) de medida incompletos "
                f"(cuartos de hora sin informacion):"
            )
            for _, h in huecos.head(8).iterrows():
                lineas.append(
                    f"     {h['Punto de Medida']} ({h.get('Canal', '')}): "
                    f"de {_fecha_corta(h['Desde'])} a "
                    f"{_fecha_corta(h['Hasta'])}"
                )
            if len(huecos) > 8:
                lineas.append(f"     ... y {len(huecos) - 8} tramo(s) mas")
            lineas.append("")

        lineas.append(f"El detalle completo esta en {ARCHIVO_PUNTOS_FALLIDOS}.")

        return {
            "titulo": f"{ARCHIVO_MEDIDAS_SAE} incompleto",
            "mensaje": "\n".join(lineas),
            "ruta": str(ruta),
        }

    return _con_cache(ruta, "aviso_puntos_fallidos", _leer)


def hojas_con_datos(ruta):
    """
    {nombre de hoja: tiene datos} de un Excel, o None si no se puede
    abrir. "Tiene datos" = mas de una fila usada: una hoja preservada
    que nunca se genero queda con una sola celda vacia (ver
    _preservar_o_avisar en escribir_salida), y en el diagrama tiene
    que verse como PENDIENTE, no como generada.
    """

    ruta = Path(ruta)

    if not ruta.is_file():
        return None

    def _leer(ruta):
        try:
            libro = openpyxl.load_workbook(ruta, read_only=True)
        except Exception:
            return None

        try:
            return {
                hoja.title: (hoja.max_row or 0) > 1
                for hoja in libro.worksheets
            }
        finally:
            libro.close()

    return _con_cache(ruta, "hojas_con_datos", _leer)


def _filas_de_hojas(ruta_archivo, secciones, nivel):
    """
    Una fila por hoja de la planilla de salida: 'ok' si la hoja ya
    existe en el archivo, 'pendiente' si todavia no se genero.

    secciones: SECCIONES_SALIDA, o sea las dos mitades (entradas y
    calculo) ya en el orden en que quedan las hojas del libro -de fin
    a inicio-, cada una con el prefijo de id que dice que boton la
    genera ("consolidado" / "pagos").

    La salida se desglosa como el resto del arbol -el archivo como
    "carpeta", sus hojas adentro- y cada hoja trae su propio boton en
    la ventana: por eso no hace falta ninguna ventana intermedia para
    elegir que recalcular.
    """

    hojas = hojas_con_datos(ruta_archivo)
    con_datos = (
        {normalizar(nombre) for nombre, tiene in hojas.items() if tiene}
        if hojas is not None else set()
    )

    filas = []

    for prefijo_id, (id_seccion, etiqueta, _, nombres_hoja) in secciones:

        presentes = [
            nombre for nombre in nombres_hoja
            if normalizar(nombre) in con_datos
        ]

        if hojas is None:
            estado, detalle = "pendiente", "todavia no generada"
        elif len(presentes) == len(nombres_hoja):
            estado, detalle = "ok", "generada"
        elif presentes:
            estado, detalle = "pendiente", "generada a medias"
        else:
            estado, detalle = "pendiente", "todavia no generada"

        filas.append(
            _fila(
                f"{prefijo_id}:{id_seccion}",
                f"hoja '{etiqueta}'",
                nivel,
                estado,
                detalle,
            )
        )

    return filas


def _carpeta(rutas, clave):
    """
    Como se muestra una carpeta del caso en el arbol: relativa a la
    carpeta del mes ("BESS/Medidas/", "FD y FMA/"), asi se ve cuales son
    del BESS y cuales comunes con el CRA. En un caso de antes de la
    division (todo suelto en la raiz) queda "Medidas/" como siempre.
    """

    return f"{relativa(rutas[clave], rutas['base'])}/"


def revisar_estructura(carpeta_base, aamm=None):
    """
    Revisa la carpeta base y devuelve (rutas, filas), donde cada fila
    es el dict que arma _fila(): id, etiqueta, nivel, estado
    ('ok'/'falta'/'pendiente') y detalle.

    aamm: periodo ingresado por el usuario en la ventana (4 digitos,
    ej. '2607'). Sin un AAMM valido no se pueden buscar ni el SoC ni
    el CSV de CMg; eso se dice en el detalle de ESAS filas, no en una
    fila propia del periodo (el AAMM se ingresa arriba, en su campo,
    y no es parte de la estructura de carpetas).
    """

    rutas = resolver_rutas(carpeta_base, aamm)
    filas = []

    def agregar(id_fila, etiqueta, nivel, existe, detalle="", ruta=None,
                es_carpeta=False, origen=None):
        filas.append(
            _fila(
                id_fila, etiqueta, nivel, "ok" if existe else "falta",
                detalle, ruta=ruta, es_carpeta=es_carpeta, origen=origen,
            )
        )

    try:
        aamm_valido = validar_aamm(aamm)
    except ErrorEntrada:
        aamm_valido = None

    rutas["aamm"] = aamm_valido

    agregar(
        "base", "Carpeta base", 0, rutas["base"].is_dir(),
        str(rutas["base"]), ruta=rutas["base"], es_carpeta=True,
    )

    # ---- Medidas/ -------------------------------------------------
    agregar(
        "medidas_dir", _carpeta(rutas, "medidas_dir"), 0,
        rutas["medidas_dir"].is_dir(),
        ruta=rutas["medidas_dir"], es_carpeta=True,
    )

    # Medidas_SAE.xlsx ya no se deja a mano: lo arma el programa desde
    # las dos APIs del Coordinador (ver generar_medidas_sae).
    hay_medidas_sae = rutas["medidas_sae"].is_file()
    filas.append(
        _fila(
            "medidas_sae",
            ARCHIVO_MEDIDAS_SAE,
            1,
            "ok" if hay_medidas_sae else "falta",
            (
                "se regenera con el boton ->"
                if hay_medidas_sae
                else "se genera con el boton -> (baja las medidas del mes)"
            ),
            ruta=rutas["medidas_sae"],
            aviso=(
                aviso_puntos_fallidos(rutas["puntos_fallidos"])
                if hay_medidas_sae else None
            ),
        )
    )

    # Lo deja el mismo boton, al lado: solo se muestra cuando existe
    # (es una salida informativa, no algo que "falte").
    if rutas["puntos_fallidos"].is_file():
        filas.append(
            _fila(
                "puntos_fallidos", ARCHIVO_PUNTOS_FALLIDOS, 1, "ok",
                "detalle de lo que falto en la ultima descarga",
                ruta=rutas["puntos_fallidos"],
            )
        )

    # El SoC del periodo vive aca adentro (nivel 1). Lo trae desde PI
    # el boton de la fila (SOC_AAMM.xlsx); uno puesto a mano sigue
    # sirviendo si su nombre contiene "SOC" y el AAMM.
    if aamm_valido:
        try:
            archivo_soc = buscar_soc(rutas["medidas_dir"], aamm_valido)
            filas.append(
                _fila(
                    "soc", archivo_soc.name, 1, "ok",
                    f"periodo {aamm_valido} - se vuelve a traer de PI "
                    f"con el boton ->",
                    ruta=archivo_soc,
                )
            )
            rutas["soc"] = archivo_soc
        except ErrorEntrada as error:
            filas.append(
                _fila(
                    "soc",
                    f"SoC del periodo {aamm_valido}",
                    1,
                    "falta",
                    (
                        "se trae de PI con el boton ->"
                        if str(error).startswith("No se encontro")
                        else str(error).split("\n")[0]
                    ),
                    ruta=rutas["medidas_dir"],
                    es_carpeta=True,
                )
            )
            rutas["soc"] = None
    else:
        filas.append(
            _fila(
                "soc",
                "SoC del periodo",
                1,
                "falta",
                "ingresa el periodo (AAMM) arriba para poder buscarlo",
                ruta=rutas["medidas_dir"],
                es_carpeta=True,
            )
        )
        rutas["soc"] = None

    # ---- Auxiliares/ ----------------------------------------------
    agregar(
        "auxiliares_dir", _carpeta(rutas, "auxiliares_dir"), 0,
        rutas["auxiliares_dir"].is_dir(),
        ruta=rutas["auxiliares_dir"], es_carpeta=True,
    )
    agregar(
        "centrales", ARCHIVO_CENTRALES, 1, rutas["centrales"].is_file(),
        ruta=rutas["centrales"],
    )

    if rutas["centrales"].is_file():

        hojas = hojas_de(rutas["centrales"])

        if hojas is None:
            filas.append(
                _fila(
                    "centrales:hojas",
                    "hojas de Centrales.xlsx",
                    2,
                    "falta",
                    "no se pudo abrir el archivo",
                )
            )
        else:
            hojas_norm = {normalizar(hoja) for hoja in hojas}
            for hoja in (HOJA_RESUMEN_BESS, HOJA_DICCIONARIO):
                agregar(
                    f"centrales:{hoja}", f"hoja '{hoja}'", 2,
                    normalizar(hoja) in hojas_norm,
                )

    # Archivo de homologacion (punto de medida + canal -> clave), que
    # alimenta la descarga de Medidas_SAE.xlsx.
    archivo_homol = Homologacion.buscar_archivo_homologacion(
        rutas["auxiliares_dir"]
    )
    rutas["homologacion"] = archivo_homol

    if archivo_homol:
        filas.append(
            _fila(
                "homologacion", archivo_homol.name, 1, "ok",
                f"en {CARPETA_AUXILIARES}/", ruta=archivo_homol,
            )
        )

        hojas_homol = hojas_de(archivo_homol)
        hojas_homol_norm = (
            {normalizar(h) for h in hojas_homol} if hojas_homol else set()
        )

        agregar(
            f"homologacion:{Homologacion.HOJA_HOMOL}",
            f"hoja '{Homologacion.HOJA_HOMOL}'", 2,
            normalizar(Homologacion.HOJA_HOMOL) in hojas_homol_norm,
            "punto de medida + canal -> clave",
        )

        # "Gen real" es opcional: un caso donde ninguna central venga
        # de la API de operacion real es valido.
        tiene_gen_real = (
            normalizar(Homologacion.HOJA_GEN_REAL) in hojas_homol_norm
        )
        filas.append(
            _fila(
                f"homologacion:{Homologacion.HOJA_GEN_REAL}",
                f"hoja '{Homologacion.HOJA_GEN_REAL}'", 2,
                "ok" if tiene_gen_real else "pendiente",
                (
                    "centrales que se agregan desde la API de "
                    "operacion real"
                    if tiene_gen_real
                    else "opcional: sin ella no se agrega ninguna "
                         "central de operacion real"
                ),
            )
        )

    else:
        filas.append(
            _fila(
                "homologacion", "Archivo *Homologacion*", 1, "falta",
                f"ningun Excel de {CARPETA_AUXILIARES}/ tiene "
                f"'homologacion' en el nombre",
                ruta=rutas["auxiliares_dir"], es_carpeta=True,
            )
        )

    # ---- Ofertas/ -------------------------------------------------
    agregar(
        "ofertas_dir", _carpeta(rutas, "ofertas_dir"), 0,
        rutas["ofertas_dir"].is_dir(),
        ruta=rutas["ofertas_dir"], es_carpeta=True,
    )

    periodo = periodo_desde_aamm(aamm_valido) if aamm_valido else (None, None)
    archivo_ofertas = buscar_archivo_ofertas(rutas["ofertas_dir"], *periodo)
    rutas["ofertas"] = archivo_ofertas

    if archivo_ofertas:
        filas.append(
            _fila(
                "ofertas", archivo_ofertas.name, 1, "ok",
                f"en {CARPETA_OFERTAS}/", ruta=archivo_ofertas,
            )
        )
    else:
        filas.append(
            _fila(
                "ofertas", "Archivo *OfertasSSCC*", 1, "falta",
                f"ningun archivo en {CARPETA_OFERTAS}/ contiene "
                f"'OfertasSSCC' en el nombre",
                ruta=rutas["ofertas_dir"], es_carpeta=True,
            )
        )

    # ---- Mes anterior/ --------------------------------------------
    # El 11_ (Definitivo) del mes anterior: de el sale toda la ultima
    # ventana de ese mes, que aqui es la ventana 0 (ver ventana_anterior.py).
    # No bloquea: sin el, la ventana 0 va solo con las horas del mes y se
    # avisa. Lo trae el boton "Traer" de la fila.
    rutas["once_anterior"] = None
    rutas["retiros_anterior"] = None
    if periodo[0] and periodo >= PRIMER_MES_VENTANA_0_COMPLETA:
        anio_antes, mes_antes = mes_anterior(*periodo)
        aamm_antes = f"{anio_antes % 100:02d}{mes_antes:02d}"
        carpeta_antes = rutas["mes_anterior_dir"]
        filas.append(_fila(
            "mes_anterior_dir", _carpeta(rutas, "mes_anterior_dir"), 0,
            "ok" if carpeta_antes.is_dir() else "pendiente",
            "" if carpeta_antes.is_dir() else "la crea el boton Traer",
            ruta=carpeta_antes if carpeta_antes.is_dir() else rutas["raiz_bess"],
            es_carpeta=True,
        ))
        archivo_antes = buscar_11_anterior(carpeta_antes, *periodo)
        rutas["once_anterior"] = archivo_antes
        if archivo_antes:
            filas.append(_fila(
                ID_FILA_MES_ANTERIOR, archivo_antes.name, 1, "ok",
                f"de aqui sale la ultima ventana de {anio_antes}-{mes_antes:02d} "
                f"(ventana 0 de este mes)",
                ruta=archivo_antes, origen="once_anterior",
            ))
        else:
            filas.append(_fila(
                ID_FILA_MES_ANTERIOR, f"11_PAGOS_BESS_{aamm_antes}.xlsx", 1,
                "pendiente",
                "Traer: el Definitivo del mes anterior; la ventana 0 es su "
                "ultima ventana",
                ruta=carpeta_antes, es_carpeta=True, origen="once_anterior",
            ))
        # El parquet de retiros por medidor del mes anterior: para repartir
        # por medidor, en el SAE, los pagos de la ventana 0 de ese mes.
        retiros_antes = buscar_retiros_anterior(carpeta_antes, *periodo)
        rutas["retiros_anterior"] = retiros_antes
        if retiros_antes:
            filas.append(_fila(
                ID_FILA_RETIROS_ANTERIOR, retiros_antes.name, 1, "ok",
                "reparte por medidor, en el SAE, la ventana 0 del mes anterior",
                ruta=retiros_antes, origen="retiros_anterior",
            ))
        else:
            filas.append(_fila(
                ID_FILA_RETIROS_ANTERIOR, nombre_retiros_anterior(*periodo), 1,
                "pendiente",
                "Traer: el parquet del Definitivo del mes anterior (01 PAGO "
                "LATERAL POR MEDIDOR); lo pide el SAE",
                ruta=carpeta_antes, es_carpeta=True, origen="retiros_anterior",
            ))

    # ---- Cmg/ -----------------------------------------------------
    # Dos archivos, en orden de uso: primero se trae el CSV 15-minutal
    # de la unidad de red (boton "Traer"), y con ese CSV ya al
    # lado se genera cmg.xlsx ("Generar").
    agregar(
        "cmg_dir", _carpeta(rutas, "cmg_dir"), 0, rutas["cmg_dir"].is_dir(),
        ruta=rutas["cmg_dir"], es_carpeta=True,
    )

    rutas["cmg_csv"] = (
        extrae_cmg.ruta_csv_local(rutas["cmg_dir"], aamm_valido)
        if aamm_valido else None
    )

    if rutas["cmg_csv"] is None:
        filas.append(
            _fila(
                "cmg_csv", "cmg<AAMM>_def_15minutal.csv", 1, "falta",
                "ingresa el periodo (AAMM) arriba para poder traerlo",
                ruta=rutas["cmg_dir"], es_carpeta=True,
                origen="cmg_csv",
            )
        )
    else:
        hay_cmg_csv = rutas["cmg_csv"].is_file()
        filas.append(
            _fila(
                "cmg_csv",
                rutas["cmg_csv"].name,
                1,
                "ok" if hay_cmg_csv else "falta",
                (
                    f"en {CARPETA_CMG}/"
                    if hay_cmg_csv
                    else "se baja de la unidad de red con el boton ->"
                ),
                ruta=rutas["cmg_csv"],
                origen="cmg_csv",
            )
        )

    hay_cmg = rutas["cmg"].is_file()
    filas.append(
        _fila(
            "cmg_xlsx",
            ARCHIVO_CMG,
            1,
            "ok" if hay_cmg else "pendiente",
            (
                "se regenera desde el CSV de arriba ->"
                if hay_cmg
                else "se genera desde el CSV de arriba ->"
            ),
            ruta=rutas["cmg"],
            origen="cmg_xlsx",
        )
    )

    # ---- FD y FMA/ ------------------------------------------------
    # Se muestra el nombre de la carpeta que REALMENTE se esta usando
    # (puede ser la vieja si el caso todavia no se renombro).
    agregar(
        "sscc_dir", _carpeta(rutas, "sscc_desempeno_dir"), 0,
        rutas["sscc_desempeno_dir"].is_dir(),
        ruta=rutas["sscc_desempeno_dir"], es_carpeta=True,
    )

    archivo_sscc = buscar_archivo_sscc_desempeno(rutas["sscc_desempeno_dir"])
    rutas["sscc_desempeno"] = archivo_sscc

    if archivo_sscc:
        filas.append(
            _fila(
                "sscc", archivo_sscc.name, 1, "ok",
                f"en {CARPETA_FD_FMA}/", ruta=archivo_sscc,
                origen="fd",
            )
        )
    else:
        filas.append(
            _fila(
                "sscc", "Archivo SSCC_Desempeño_*", 1, "falta",
                f"no esta en {CARPETA_FD_FMA}/: se baja del DCO con el "
                f"boton 'Traer' de esta fila",
                ruta=rutas["sscc_desempeno_dir"], es_carpeta=True,
                origen="fd",
            )
        )

    # Las tres salidas de FMA viven en la misma carpeta (pedido del
    # usuario). No bloquean: si falta alguna, el FMA de ese tipo de
    # servicio queda en 0, igual que la formula original.
    archivos_fma = (
        fma_subastas.buscar_archivos_fma(
            rutas["sscc_desempeno_dir"], aamm_valido
        )
        if aamm_valido else {"cpf": None, "csf": None, "ctf": None}
    )
    rutas["fma"] = archivos_fma

    # El CTF no se usa (FMA_CON_CTF): su fila no aparece en la ventana.
    tipos_fma = (
        ("cpf", "fma_cpf"), ("csf", "fma_csf"), ("ctf", "fma_cft"),
    )
    for tipo, etiqueta in tipos_fma:
        if tipo == "ctf" and not FMA_CON_CTF:
            continue
        archivo = archivos_fma.get(tipo)

        if archivo:
            filas.append(
                _fila(
                    f"fma_{tipo}", archivo.name, 1, "ok",
                    f"alimenta la hoja FMA ({tipo.upper()}); se rehace "
                    f"con el boton ->",
                    ruta=archivo,
                    origen=f"fma_{tipo}",
                )
            )
        elif not aamm_valido:
            filas.append(
                _fila(
                    f"fma_{tipo}", f"{etiqueta}<AAMM>.xlsx", 1, "pendiente",
                    "ingresa el periodo (AAMM) arriba para buscarlo",
                    ruta=rutas["sscc_desempeno_dir"], es_carpeta=True,
                    origen=f"fma_{tipo}",
                )
            )
        else:
            filas.append(
                _fila(
                    f"fma_{tipo}", f"{etiqueta}_{aamm_valido}.xlsx", 1,
                    "pendiente",
                    (
                        "se arma con el boton -> desde los reportes "
                        "diarios del DCO"
                        if tipo == "cpf" else
                        "se arma con el boton -> desde los reportes del "
                        "AGC (se copian a agcface/)"
                        if tipo == "csf" else
                        "se arma con el boton -> desde el CTF_AAMM.csv "
                        "del DCO"
                    ),
                    ruta=rutas["sscc_desempeno_dir"] / f"{etiqueta}_{aamm_valido}.xlsx",
                    origen=f"fma_{tipo}",
                )
            )

    # ---- Subastas/ ------------------------------------------------
    agregar(
        "subastas_dir", _carpeta(rutas, "subastas_dir"), 0,
        rutas["subastas_dir"].is_dir(),
        ruta=rutas["subastas_dir"], es_carpeta=True,
    )

    # Los Access son AHORA el origen de la hoja Subastas. La carpeta la
    # crea el programa (pedido del usuario), no la persona.
    if rutas["subastas_dir"].is_dir():
        ofertas_adj.asegurar_carpeta_db(rutas["subastas_dir"])

    hay_db_subastas = rutas["db_subastas_dir"].is_dir()
    accdb, accdb_mtime = (
        ofertas_adj.accdb_presentes_con_fecha(rutas["subastas_dir"], aamm_valido)
        if aamm_valido and hay_db_subastas
        else ([], None)
    )
    rutas["accdb_subastas"] = [ruta for _, _, ruta in accdb]
    # La fecha del Access mas nuevo sale de la misma lectura de la
    # carpeta: vigencia.py la usa sin volver a preguntarle al disco.
    rutas["accdb_subastas_mtime"] = accdb_mtime

    if not hay_db_subastas:
        detalle_db = "no se pudo crear; revisa permisos"
        estado_db = "falta"
    elif accdb:
        dias = len({dia for dia, _, _ in accdb})
        detalle_db = (
            f"{len(accdb)} Access del periodo, {dias} dia(s) - "
            f"se refrescan con el boton ->"
        )
        estado_db = "ok"
    elif not aamm_valido:
        detalle_db = "ingresa el periodo (AAMM) para revisar que hay"
        estado_db = "pendiente"
    else:
        detalle_db = (
            "vacia para el periodo: se traen de la unidad de red con "
            "el boton ->"
        )
        estado_db = "pendiente"

    filas.append(
        _fila(
            "db_subastas", f"{CARPETA_DB_SUBASTAS}/", 1, estado_db,
            detalle_db, ruta=rutas["db_subastas_dir"], es_carpeta=True,
            origen="subastas",
        )
    )

    # El consolidado de los Access (boton "Consolidar"): la hoja
    # 'Subastas' del libro se lleva de aca.
    if aamm_valido:
        consolidado = ofertas_adj.ruta_consolidado(
            rutas["subastas_dir"], aamm_valido
        )
        rutas["subastas_xlsx"] = consolidado
        hay_consolidado = consolidado.is_file()
        if hay_consolidado:
            estado_consolidado = "ok"
            detalle_consolidado = (
                f"consolidado de los Access de {CARPETA_DB_SUBASTAS}/ - "
                f"se rehace con el boton ->"
            )
        elif accdb:
            estado_consolidado = "pendiente"
            detalle_consolidado = (
                f"se arma con el boton -> juntando los Access de "
                f"{CARPETA_DB_SUBASTAS}/"
            )
        else:
            estado_consolidado = "pendiente"
            detalle_consolidado = (
                f"primero hay que traer los Access a {CARPETA_DB_SUBASTAS}/"
            )
        filas.append(
            _fila(
                "subastas_xlsx", consolidado.name, 1, estado_consolidado,
                detalle_consolidado,
                ruta=consolidado if hay_consolidado else rutas["subastas_dir"],
                es_carpeta=not hay_consolidado,
            )
        )
    else:
        rutas["subastas_xlsx"] = None
        filas.append(
            _fila(
                "subastas_xlsx", "subastas_AAMM.xlsx", 1, "pendiente",
                "ingresa el periodo (AAMM) arriba para buscarlo",
                ruta=rutas["subastas_dir"], es_carpeta=True,
            )
        )

    # El 7_Reasignaciones_SSCC_AAMM del Coordinador (reemplazos de SSCC,
    # ver reasignaciones.py). Opcional: sin el, la hoja Subastas va sin
    # la columna 'Reemplazado' ni el Cuadro N° 2. No bloquea nada; si
    # cambia despues de armar la hoja, la deja desactualizada (vigencia).
    archivo_7 = (
        buscar_archivo_reasignaciones(rutas["subastas_dir"], aamm_valido)
        if aamm_valido else None
    )
    rutas["reasignaciones"] = archivo_7
    if archivo_7:
        filas.append(_fila(
            ID_FILA_REASIGNACIONES, archivo_7.name, 1, "ok",
            "reemplazos de SSCC: marca 'Reemplazado' y arma el Cuadro N° 2 "
            "de la hoja Subastas",
            ruta=archivo_7,
        ))
    else:
        filas.append(_fila(
            ID_FILA_REASIGNACIONES,
            f"7_Reasignaciones_SSCC_{aamm_valido or 'AAMM'}.xlsm", 1,
            "pendiente",
            "opcional: déjalo aquí (reporte del Coordinador); sin él, "
            "Subastas va sin reemplazos",
            ruta=rutas["subastas_dir"], es_carpeta=True,
        ))

    # ---- Prorrata de retiros --------------------------------------
    agregar(
        "prorrata_dir", _carpeta(rutas, "prorrata_retiros_dir"), 0,
        rutas["prorrata_retiros_dir"].is_dir(),
        ruta=rutas["prorrata_retiros_dir"], es_carpeta=True,
    )
    try:
        archivo_prorrata = buscar_archivo_prorrata(
            rutas["prorrata_retiros_dir"], aamm_valido
        )
        rutas["prorrata_retiros"] = archivo_prorrata
        filas.append(_fila(
            "prorrata_archivo",
            archivo_prorrata.name if archivo_prorrata else "Prorrata_Retiros_AAMM_pre/def.xlsx",
            1, "ok" if archivo_prorrata else "falta",
            "fuente: hoja 'Prorrata 15min'" if archivo_prorrata else "deja aqui el Excel del periodo",
            ruta=archivo_prorrata or rutas["prorrata_retiros_dir"],
            es_carpeta=not archivo_prorrata,
        ))
    except ErrorEntrada as error:
        rutas["prorrata_retiros"] = None
        filas.append(_fila(
            "prorrata_archivo", "Prorrata_Retiros_AAMM_pre/def.xlsx", 1,
            "falta", str(error).split("\n")[0],
            ruta=rutas["prorrata_retiros_dir"], es_carpeta=True,
        ))

    # ---- Salida ---------------------------------------------------
    # UNA sola planilla (el usuario pidio combinar las dos que habia),
    # desglosada igual que Centrales.xlsx: el archivo y, adentro, una
    # fila por hoja, en el mismo orden en que quedan las hojas del
    # libro -de fin a inicio: el Resumen arriba y las entradas abajo-.
    # Cada hoja se actualiza por separado desde su propio boton; si el
    # archivo todavia no existe, se crea al actualizar la primera hoja.
    filas_hojas = _filas_de_hojas(rutas["salida"], SECCIONES_SALIDA, 1)
    if not (periodo[0] and periodo >= PRIMER_MES_VENTANA_0_COMPLETA):
        # Sin ventana del mes anterior esa hoja no existe.
        filas_hojas = [
            f for f in filas_hojas if f["id"] != "consolidado:mes_anterior"
        ]

    # El archivo esta "ok" solo si TODAS sus hojas tienen datos: que el
    # .xlsx exista no dice nada (se crea entero, con las hojas que
    # todavia no se generaron vacias).
    completas = all(fila["estado"] == "ok" for fila in filas_hojas)

    hay_salida = rutas["salida"].is_file()
    if not hay_salida:
        detalle_salida = "salida: se crea al actualizar la primera hoja ->"
    elif completas:
        detalle_salida = "salida: se actualiza hoja por hoja ->"
    else:
        detalle_salida = "salida: le faltan hojas por generar ->"

    filas.append(
        _fila(
            "salida", rutas["salida"].name, 0,
            "ok" if (hay_salida and completas) else "pendiente",
            detalle_salida,
            ruta=rutas["salida"],
        )
    )
    filas.extend(filas_hojas)

    # El CSV de pagos que se sube (macro Generar_CSV_SAE), el ultimo
    # paso: sale de Calculo E Costos y Calculo RE545.
    filas.append(
        _fila(
            "sae_csv", rutas["csv_sae"].name, 0,
            "ok" if rutas["csv_sae"].is_file() else "pendiente",
            "CSV de pagos para subir (Calculo E Costos + Calculo RE545)",
            ruta=rutas["csv_sae"],
        )
    )

    # Lo de cada corrida va en Log/ (pedido del usuario): el control
    # (Alertas, Ejecucion, Log) y el registro de la ultima corrida.
    filas.append(
        _fila(
            "log_dir", _carpeta(rutas, "log_dir"), 0,
            "ok" if rutas["log_dir"].is_dir() else "pendiente",
            "lo deja cada corrida",
            ruta=rutas["log_dir"], es_carpeta=True,
        )
    )
    filas.append(
        _fila(
            "control", ARCHIVO_CONTROL, 1,
            "ok" if rutas["control"].is_file() else "pendiente",
            "control de la corrida: Alertas, Ejecucion y Log",
            ruta=rutas["control"],
        )
    )
    filas.append(
        _fila(
            "registro", ARCHIVO_REGISTRO, 1,
            "ok" if rutas["registro"].is_file() else "pendiente",
            "el registro de la ultima corrida",
            ruta=rutas["registro"],
        )
    )

    # Lo que quedo viejo porque cambio algo de lo que usa: de "ok" a
    # "pendiente", en cadena (ver vigencia.py).
    from .vigencia import aplicar_vigencia
    aplicar_vigencia(rutas, filas)

    return rutas, filas


# ============================================================
# PROCESO COMPLETO
#
# UNA salida (ARCHIVO_SALIDA), escrita por dos mitades independientes:
#
#   - generar_consolidado(): las hojas de ENTRADA (Medidores, Ofertas
#     SSCC, CMg, FD, Subastas).
#   - generar_pagos_bess(): las hojas de CALCULO -- lee Medidores y
#     Subastas ya escritas en la misma planilla, no las recalcula.
#
# Las dos reciben un set de "secciones activas": lo que entra se
# recalcula y lo que queda afuera se preserva tal cual estaba en el
# archivo (ver escribir_salida/hojas_regenerar). En la ventana, cada
# seccion es una fila-hoja del diagrama con su boton "Actualizar", y
# el boton del archivo manda todas juntas.
#
# SECCIONES_CONSOLIDADO agrupa cada seccion con las hojas que produce.
# "medidores" junta Medidas_SAE, SoC, Centrales (Diccionario) y
# OfertasSSCC porque construir_medidores() necesita los 4 juntos: no
# se pueden actualizar por separado a ese nivel de detalle sin
# recalcular con datos parcialmente viejos.
#
# El tercer elemento de cada tupla (la descripcion de que lee esa
# seccion) ya no se muestra en la ventana -antes era el texto debajo
# de cada casilla-: queda como documentacion del contrato de cada
# seccion, que es donde hay que mirarlo al tocar una.
# ============================================================

SECCIONES_CONSOLIDADO = (
    (
        "centrales",
        HOJA_CENTRALES,
        f"Copia '{HOJA_RESUMEN_BESS}' y '{HOJA_DICCIONARIO}' de "
        f"{ARCHIVO_CENTRALES}. Es la UNICA seccion que abre ese archivo: "
        f"todas las demas leen esta hoja.",
        (HOJA_CENTRALES,),
    ),
    (
        "mes_anterior",
        HOJA_MES_ANTERIOR,
        f"Importa del 11_PAGOS_BESS de {CARPETA_MES_ANTERIOR}/ la ultima "
        f"ventana de ese mes y su prorrata: el calculo de la ventana 0 lee "
        f"esta hoja, no el archivo.",
        (HOJA_MES_ANTERIOR,),
    ),
    (
        "medidores",
        "Medidores",
        f"Usa {ARCHIVO_MEDIDAS_SAE}, el SoC del periodo y la hoja "
        f"'{HOJA_CENTRALES}' (Diccionario). Ya NO usa OfertasSSCC: las "
        f"columnas que salian de ahi viven en la hoja 'Ofertas SSCC'.",
        (HOJA_MEDIDORES,),
    ),
    (
        "ofertas_sscc",
        "Ofertas SSCC",
        f"Usa el archivo *OfertasSSCC* de {CARPETA_OFERTAS}/ y la hoja "
        f"'Medidores' ya escrita (centrales y ventanas). Guarda las dos "
        f"tablas de las que salen las columnas R, S y T de la planilla "
        f"original, con la columna 'Central' (el nombre Balance_BESS) ya "
        f"homologada.",
        (HOJA_OFERTAS_SSCC,),
    ),
    (
        "cmg",
        "CMg",
        f"Usa {ARCHIVO_CMG}.",
        (HOJA_CMG,),
    ),
    (
        "fd",
        "FD",
        f"Usa el archivo {CARPETA_FD_FMA}/ (hojas CPF/CSF "
        f"Horario) y agrega a cada bloque la columna 'Central' (el "
        f"nombre Balance_BESS, desde la hoja '{HOJA_CENTRALES}').",
        (HOJA_FD,),
    ),
    (
        "fma",
        HOJA_FMA,
        f"Usa las salidas de FMA de {CARPETA_FD_FMA}/ (fma_cpf"
        + (", fma_csf y fma_cft" if FMA_CON_CTF else " y fma_csf")
        + "). No se aplica aca: Calculo RE545 lo multiplica en el "
        f"momento.",
        (HOJA_FMA,),
    ),
    (
        "subastas",
        "Subastas",
        f"Usa {CARPETA_SUBASTAS}/subastas_AAMM.xlsx (el consolidado de "
        f"los Access, boton 'Consolidar') y la hoja '{HOJA_CENTRALES}' "
        f"(Propietario). "
        f"Llega hasta 'Energía SSCC': ya no lleva FD ni FMA, que se "
        f"aplican recien en Calculo RE545. Si en {CARPETA_SUBASTAS}/ "
        f"esta el 7_Reasignaciones_SSCC_AAMM, marca lo reemplazado "
        f"(columna 'Reemplazado') y agrega el Cuadro N° 2 con los "
        f"reemplazos que involucran una BESS.",
        (HOJA_SUBASTAS,),
    ),
)


SECCIONES_PAGOS = (
    (
        "ecostos",
        "Calculo E Costos",
        f"Usa las hojas 'Medidores', 'Ofertas SSCC', 'CMg', 'FD', "
        f"'Subastas' y '{HOJA_CENTRALES}' de esta misma planilla: no abre "
        f"ningun archivo de entrada.",
        (HOJA_CALCULO_ECOSTOS,),
    ),
    (
        "re545",
        "Calculo RE545",
        f"Usa las hojas 'Medidores', 'Ofertas SSCC', 'CMg', 'Subastas', "
        f"'FD', '{HOJA_FMA}' y '{HOJA_CENTRALES}' de esta misma planilla: "
        f"el FD y el FMA de cada fila de Subastas se calculan y se "
        f"aplican aca (AI:AT y AU).",
        (HOJA_CALCULO_RE545,),
    ),
    (
        "compensacion_central",
        HOJA_COMPENSACION_CENTRAL,
        "Resume la compensacion de las dos hojas de calculo por central y "
        "ciclo/ventana, y el total que recibe cada empresa (el Propietario "
        f"de la hoja '{HOJA_CENTRALES}').",
        (HOJA_COMPENSACION_CENTRAL,),
    ),
    (
        "prorrata_retiros",
        HOJA_PRORRATA_RETIROS,
        f"Importa la hoja 'Prorrata 15min' del Excel de {CARPETA_PRORRATA_RETIROS}/ y la reparte con las dos hojas de calculo. Si el Excel ya no esta, usa la prorrata de la propia hoja.",
        (HOJA_PRORRATA_RETIROS,),
    ),
    (
        "resumen",
        HOJA_RESUMEN,
        f"Consolida por empresa cuanto RECIBE, PAGA y su NETO. La prorrata sale "
        f"de la hoja '{HOJA_PRORRATA_RETIROS}', no del Excel de origen.",
        (HOJA_RESUMEN,),
    ),
)


# Las hojas de la planilla, en el orden en que quedan en el libro (de
# FIN A INICIO: el Resumen primero, las entradas al final) y con el
# prefijo de id que dice quien las genera: "consolidado" para las
# entradas, "pagos" para el calculo. Es lo que recorre el diagrama de
# la ventana, y sale de dar vuelta las dos tuplas de arriba -- que
# estan escritas en el orden en que se CALCULAN, que es justo el
# inverso del orden en que se LEEN.
SECCIONES_SALIDA = (
    tuple(("pagos", seccion) for seccion in reversed(SECCIONES_PAGOS))
    + tuple(
        ("consolidado", seccion)
        for seccion in reversed(SECCIONES_CONSOLIDADO)
    )
)

# Control de coherencia: el orden de las filas del diagrama y el de
# las hojas del libro tienen que ser el mismo. Si alguien agrega una
# hoja en un lado y se olvida del otro, revienta al importar, no en la
# ventana del usuario.
_HOJAS_DE_LAS_SECCIONES = tuple(
    hoja
    for _, (_, _, _, hojas) in SECCIONES_SALIDA
    for hoja in hojas
)

assert _HOJAS_DE_LAS_SECCIONES == ORDEN_HOJAS_SALIDA, (
    "El orden de las hojas del diagrama no coincide con "
    "ORDEN_HOJAS_SALIDA: " + str(_HOJAS_DE_LAS_SECCIONES)
)
