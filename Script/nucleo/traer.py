# -*- coding: utf-8 -*-
"""
Botones 'Traer'/'Generar': lo que el programa baja o arma.
"""

from pathlib import Path

from .externos import (
    extrae_cmg, indicadores_dco, indices_fma, ofertas_adj,
)
from .cambio_hora import cambios_del_periodo
from .diccionarios import construir_mapa_barra
from .lectura import obtener_centrales
from .parametros import (
    ARCHIVO_CENTRALES, CARPETA_FD_FMA, HOJA_CMG_ORIGEN,
    HOJA_RESUMEN_BESS,
)
from .rutas import resolver_rutas, validar_aamm
from .utiles import ErrorEntrada


# ============================================================
# cmg.xlsx: TRAER EL CSV Y GENERARLO
#
# La logica en si vive en Script/Cmg/Extrae_CMG_barras.py (que no
# conoce la estructura del caso: recibe rutas y barras). Aca queda
# solo lo que SI es del caso: resolver las rutas, sacar las barras de
# Centrales.xlsx y escribir el Excel.
# ============================================================

def traer_csv_cmg(carpeta_base, aamm, registrar=print, progreso=None):
    """
    Copia el CSV 15-minutal del periodo desde la unidad de red a
    <CARPETA_BASE>/Cmg/ (boton "Traer cmg_15min"). Devuelve la ruta
    local del CSV.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["base"].is_dir():
        raise ErrorEntrada(f"No se encontro la carpeta base {rutas['base']}")

    if progreso:
        progreso(10)

    try:
        destino = extrae_cmg.traer_csv_15min(
            rutas["cmg_dir"], aamm, registrar=registrar
        )
    except extrae_cmg.ErrorCmg as error:
        raise ErrorEntrada(str(error)) from error
    except OSError as error:
        raise ErrorEntrada(
            f"No se pudo copiar el CSV de CMg: {error}"
        ) from error

    if progreso:
        progreso(100)

    registrar(f"Listo: {destino}")

    return destino


def traer_subastas(carpeta_base, aamm, registrar=print, progreso=None):
    """
    Copia los Access de subastas del periodo (OfertasSSCCAdj*.accdb)
    desde la unidad de red a <CARPETA_BASE>/Subastas/DB subastas/
    (boton "Traer subastas"). Crea la carpeta si no existe. Devuelve
    la ruta de esa carpeta.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["base"].is_dir():
        raise ErrorEntrada(f"No se encontro la carpeta base {rutas['base']}")

    if not rutas["subastas_dir"].is_dir():
        raise ErrorEntrada(
            f"No se encontro la carpeta {rutas['subastas_dir']}"
        )

    if progreso:
        progreso(5)

    registrar(
        f"Trayendo subastas de {ofertas_adj.ruta_origen()} "
        f"(periodo {aamm})..."
    )

    try:
        copiados, salteados, _ = ofertas_adj.traer_accdb(
            rutas["subastas_dir"], aamm, registrar=registrar
        )
    except ofertas_adj.ErrorSubastas as error:
        raise ErrorEntrada(str(error)) from error
    except OSError as error:
        raise ErrorEntrada(
            f"No se pudieron copiar los Access de subastas: {error}"
        ) from error

    if progreso:
        progreso(100)

    registrar(
        f"Listo: {len(copiados)} copiado(s) y {len(salteados)} ya al dia "
        f"en {rutas['db_subastas_dir']}"
    )

    return rutas["db_subastas_dir"]


def consolidar_subastas(carpeta_base, aamm, registrar=print, progreso=None):
    """
    Junta los Access de subastas del periodo (los de Subastas/DB
    subastas/) en Subastas/subastas_AAMM.xlsx (boton "Consolidar"). Es
    el mismo archivo que dejaba entradas_sscc.py: por cada dia el PO y,
    desde la hora de cada PID, lo que dice el PID (Hora_PID), sin las
    filas de CANTIDAD MW = 0. La hoja 'Subastas' del libro se lleva de
    aca. Devuelve la ruta del archivo.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["subastas_dir"].is_dir():
        raise ErrorEntrada(
            f"No se encontro la carpeta {rutas['subastas_dir']}"
        )

    if progreso:
        progreso(5)

    registrar(
        f"Consolidando los Access de {ofertas_adj.CARPETA_DB_SUBASTAS}/ "
        f"(periodo {aamm})..."
    )
    try:
        df_crudo, resumen = ofertas_adj.construir_crudo(
            rutas["subastas_dir"], aamm, registrar=registrar
        )
    except ofertas_adj.ErrorSubastas as error:
        raise ErrorEntrada(str(error)) from error

    if resumen["dias_sin_archivo"]:
        registrar(
            f"  [AVISO] sin Access de subastas para el/los dia(s): "
            f"{', '.join(str(d) for d in resumen['dias_sin_archivo'])}"
        )

    if progreso:
        progreso(85)

    destino = ofertas_adj.ruta_consolidado(rutas["subastas_dir"], aamm)
    registrar(f"Escribiendo {destino.name}...")
    from .escritura import escribir_tabla_rapida

    escribir_tabla_rapida(df_crudo, destino, ofertas_adj.HOJA_CONSOLIDADO)

    if progreso:
        progreso(100)

    registrar(f"Listo: {len(df_crudo):,} fila(s) en {destino}")

    return destino


def traer_fd(carpeta_base, aamm, version=None, registrar=print, progreso=None):
    """
    Copia el FD del periodo (lo que el DCO publica como
    SSCC_Disponibilidad_CSF_* / SSCC_Desempeño_*) desde el arbol de
    indicadores del DCO a <CARPETA_BASE>/FD y FMA/, y descomprime el
    zip si lo que vino es un zip (boton "Traer FD"). Devuelve la ruta
    de esa carpeta.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["base"].is_dir():
        raise ErrorEntrada(f"No se encontro la carpeta base {rutas['base']}")

    destino = rutas["sscc_desempeno_dir"]

    if not destino.is_dir():
        raise ErrorEntrada(
            f"No se encontro la carpeta {CARPETA_FD_FMA}/ en "
            f"{rutas['base']}"
        )

    if progreso:
        progreso(5)

    registrar(
        f"Trayendo el FD de {indicadores_dco.RAIZ_DCO_INDICADORES} "
        f"(periodo {aamm})..."
    )

    try:
        copiados, extraidos, carpeta_version = indicadores_dco.traer_fd(
            destino, aamm, version=version, registrar=registrar
        )
    except indicadores_dco.ErrorFd as error:
        raise ErrorEntrada(str(error)) from error
    except OSError as error:
        raise ErrorEntrada(f"No se pudo traer el FD: {error}") from error

    if progreso:
        progreso(100)

    registrar(
        f"Listo: {len(copiados)} archivo(s) desde {carpeta_version.name}"
        + (f" y {len(extraidos)} descomprimido(s)" if extraidos else "")
        + f" en {destino}"
    )

    return destino


def generar_fma(
    carpeta_base, aamm, tipos=None, version=None, registrar=print,
    progreso=None
):
    """
    Arma la(s) salida(s) de FMA pedidas y las deja en
    <CARPETA_BASE>/FD y FMA/, que es de donde las lee despues la hoja
    Subastas. Cada una tiene su propio boton "Generar" en la ventana,
    asi que lo normal es que venga un solo tipo.

    tipos: subconjunto de indices_fma.TIPOS_FMA ("cpf", "csf", "ctf");
    None = las tres.

    OJO: el FMA no se copia ya hecho, se CONSTRUYE -- el CPF desde los
    reportes diarios del DCO, el CSF desde los reportes del AGC (que se
    copian antes a 'FD y FMA/agcface/') y el CTF desde el CTF_AAMM.csv
    del propio DCO. Ver Script/Fd/Indices_FMA.py.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["base"].is_dir():
        raise ErrorEntrada(f"No se encontro la carpeta base {rutas['base']}")

    destino = rutas["sscc_desempeno_dir"]

    if not destino.is_dir():
        raise ErrorEntrada(
            f"No se encontro la carpeta {CARPETA_FD_FMA}/ en "
            f"{rutas['base']}"
        )

    if progreso:
        progreso(5)

    etiquetas = ", ".join(sorted(t.upper() for t in (tipos or indices_fma.TIPOS_FMA)))
    registrar(f"Generando FMA {etiquetas} del periodo {aamm}...")

    try:
        escritos, faltantes, versiones = indices_fma.generar_fma(
            destino, aamm, tipos=tipos, version=version, registrar=registrar
        )
    except (indices_fma.ErrorIndicesFma, indicadores_dco.ErrorFd) as error:
        raise ErrorEntrada(str(error)) from error
    except OSError as error:
        raise ErrorEntrada(f"No se pudo generar el FMA: {error}") from error

    for faltante in faltantes:
        registrar(f"  [AVISO] no se pudo armar el FMA de {faltante}")

    if progreso:
        progreso(100)

    detalle_version = ", ".join(
        f"{tipo.upper()} desde {nombre}" for tipo, nombre in sorted(versiones.items())
    )

    registrar(
        f"Listo: {', '.join(escritos.values())} en {destino}"
        + (f" ({detalle_version})" if detalle_version else "")
    )

    return destino


def generar_cmg(
    carpeta_base, aamm, ruta_csv=None, registrar=print, progreso=None
):
    """
    Genera/actualiza <CARPETA_BASE>/Cmg/cmg.xlsx a partir del CSV
    15-minutal que ya esta en esa misma carpeta (se trae con
    traer_csv_cmg / boton "Traer cmg_15min").

    Las barras a filtrar salen de "Resumen BESS" de Centrales.xlsx,
    via construir_mapa_barra(): la MISMA fuente que alimenta
    Calculo E Costos!Barra, asi que las dos puntas no se pueden
    desincronizar.

    ruta_csv: opcional, para forzar otro CSV.
    """

    def avanzar(valor):
        if progreso:
            progreso(valor)

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)

    if not rutas["base"].is_dir():
        raise ErrorEntrada(f"No se encontro la carpeta base {rutas['base']}")

    ruta_csv = (
        Path(ruta_csv) if ruta_csv
        else extrae_cmg.ruta_csv_local(rutas["cmg_dir"], aamm)
    )

    if not ruta_csv.is_file():
        raise ErrorEntrada(
            f"No esta el CSV 15-minutal del periodo {aamm} en la "
            f"carpeta del caso:\n{ruta_csv}\n\n"
            f"Usa primero el boton 'Traer cmg_15min' de esa fila."
        )

    avanzar(10)

    # Las barras salen de 'Resumen BESS': de la hoja "Centrales" de la
    # planilla si ya esta, o de Centrales.xlsx si todavia no.
    resumen, _, _ = obtener_centrales(rutas, registrar=registrar)
    barras = barras_desde_resumen_bess(resumen)
    registrar(f"  barras a filtrar: {len(barras)}")
    for barra in barras:
        registrar(f"    {barra}")

    avanzar(25)

    # Cambio de hora del mes (cambio_hora): la hora que el reloj se
    # salta viene en el CSV y no en Medidores; se saca para que el
    # Cuarto de Hora de los dos calce.
    cambios = cambios_del_periodo(aamm)
    horas_inexistentes = [
        (cambio.fecha, periodo)
        for cambio in cambios
        for periodo in cambio.periodos_inexistentes
    ]
    for cambio in cambios:
        registrar(f"  Cambio de hora {cambio.descripcion()}")

    registrar(f"Leyendo {ruta_csv.name}...")

    try:
        df_salida, resumen_dias = extrae_cmg.construir_cmg_desde_csv(
            ruta_csv, barras, registrar=registrar,
            horas_inexistentes=horas_inexistentes,
        )
        avanzar(70)
        extrae_cmg.validar_layout(df_salida, registrar=registrar)
    except extrae_cmg.ErrorCmg as error:
        raise ErrorEntrada(str(error)) from error

    rutas["cmg_dir"].mkdir(parents=True, exist_ok=True)

    registrar(f"Escribiendo {rutas['cmg']}...")
    from .escritura import escribir_tabla_rapida

    escribir_tabla_rapida(df_salida, rutas["cmg"], HOJA_CMG_ORIGEN)

    avanzar(95)

    registrar(f"  registros exportados: {len(df_salida):,}")
    registrar(
        f"  maximo Cuarto de Hora: "
        f"{int(df_salida[extrae_cmg.COLUMNA_CUARTO].max())}"
    )
    registrar(f"  dias en el archivo: {len(resumen_dias)}")

    anomalos = extrae_cmg.resumen_dias_anomalos(resumen_dias)

    if anomalos:
        registrar("  dias que NO tienen 24 horas (cambio de hora):")
        for linea in anomalos:
            registrar(f"    {linea}")

    # Lo que el CSV trae el dia del cambio tiene que ser lo que tiene
    # ese dia de verdad (23 o 25 horas): si no, el Cuarto de Hora no
    # calza con el de Medidores desde ahi en adelante.
    cuartos_por_dia = dict(zip(
        resumen_dias["FECHA_DT"].dt.date, resumen_dias["QH_DEL_DIA"]
    ))
    for cambio in cambios:
        trae = cuartos_por_dia.get(cambio.fecha)
        esperado = cambio.horas_del_dia * 4
        if trae is not None and int(trae) != esperado:
            registrar(
                f"  AVISO: el {cambio.fecha:%d-%m-%Y} el CSV trae "
                f"{int(trae)} cuartos de hora y ese dia tiene {esperado}: "
                f"el Cuarto de Hora del CMg no va a calzar con el de "
                f"Medidores desde ese dia. Revisar el CSV."
            )

    avanzar(100)
    registrar(f"Listo: {rutas['cmg']}")

    return rutas["cmg"]


def barras_desde_resumen_bess(resumen_bess):
    """
    Lista de barras de inyeccion (sin repetir, en el orden en que
    aparecen) de la hoja "Resumen BESS" de Centrales.xlsx. Reusa
    construir_mapa_barra() -- misma deteccion de columna por nombre
    normalizado, mismo .strip() -- para que el filtro de cmg.xlsx y la
    homologacion de Calculo E Costos!Barra miren exactamente el mismo
    dato.
    """

    barras = []
    vistas = set()

    for barra in construir_mapa_barra(resumen_bess).values():

        if not barra:
            continue

        clave = barra.upper()

        if clave in vistas:
            continue

        vistas.add(clave)
        barras.append(barra)

    if not barras:
        raise ErrorEntrada(
            f"La columna 'Barra inyección' de la hoja "
            f"'{HOJA_RESUMEN_BESS}' de {ARCHIVO_CENTRALES} no tiene "
            f"ninguna barra cargada: sin barras no se puede filtrar el "
            f"CSV de CMg."
        )

    return barras


# ============================================================
# EL 11_ DEL MES ANTERIOR (ventana 0 completa)
# ============================================================

def traer_11_anterior(carpeta_base, aamm, origen, registrar=print, progreso=None):
    """
    Copia el 11_PAGOS_BESS del mes anterior a <BESS>/Mes anterior/ (boton
    "Traer" de su fila). 'origen' es la carpeta del balance Definitivo de
    ese mes (se toma su 11_) o el archivo mismo. Reemplaza lo que hubiera
    en la carpeta: queda uno solo. Devuelve la ruta copiada.
    """

    import shutil

    from .rutas import (
        buscar_11_anterior, mes_anterior, nombre_salida, periodo_desde_aamm,
        raiz_bess,
    )

    aamm = validar_aamm(aamm)
    anio, mes = periodo_desde_aamm(aamm)
    anio_a, mes_a = mes_anterior(anio, mes)
    aamm_a = f"{anio_a % 100:02d}{mes_a:02d}"
    rutas = resolver_rutas(carpeta_base, aamm)

    origen = Path(origen)
    if origen.is_dir():
        # Sin resolver_rutas: no hay que tocar nada en la carpeta de otro
        # balance (resolver_rutas renombra archivos de antes).
        archivo = raiz_bess(origen) / nombre_salida(aamm_a)
        if not archivo.is_file():
            archivo = buscar_11_anterior(raiz_bess(origen), anio, mes) or archivo
    else:
        archivo = origen
    if not archivo.is_file():
        raise ErrorEntrada(
            f"No se encontro el 11_PAGOS_BESS_{aamm_a} en {origen}."
        )
    if aamm_a not in archivo.stem:
        raise ErrorEntrada(
            f"{archivo.name} no es del mes anterior ({aamm_a})."
        )

    destino_dir = rutas["mes_anterior_dir"]
    destino_dir.mkdir(parents=True, exist_ok=True)
    if progreso:
        progreso(10)

    viejo = buscar_11_anterior(destino_dir, anio, mes)
    destino = destino_dir / archivo.name
    registrar(f"Copiando {archivo} a {destino_dir}...")
    try:
        shutil.copy2(archivo, destino)
    except OSError as error:
        raise ErrorEntrada(f"No se pudo copiar {archivo.name}: {error}") from error
    if viejo is not None and viejo != destino:
        try:
            viejo.unlink()
        except OSError:
            registrar(f"  [AVISO] no se pudo borrar {viejo.name}: queda el mas nuevo.")

    if progreso:
        progreso(100)
    registrar(f"Listo: {destino}")
    return destino


def traer_retiros_anterior(carpeta_base, aamm, origen=None, registrar=print, progreso=None):
    """
    Trae a <BESS>/Mes anterior/retiros_y_prorrata_por_medidor_<AAMM
    anterior>.parquet SOLO el ultimo dia (con margen) del parquet de retiros
    y prorrata por medidor del mes anterior (el del Definitivo): es lo unico
    que usa el SAE (la ventana 0) y el archivo entero pesa cientos de MB
    (pedido 2026-12-10: "se demora mucho en traer"). 'origen' es el archivo
    o su carpeta; sin origen, la carpeta CARPETA_PAGO_LATERAL_MEDIDOR.
    Revisa que su Clave_Anio_Mes sea la del mes anterior. Devuelve la ruta.
    """

    import pyarrow.parquet as pq

    from .parametros import NOMBRE_RETIROS_PARQUET
    from .rutas import (
        carpeta_pago_lateral, mes_anterior, nombre_retiros_anterior,
        periodo_desde_aamm,
    )
    from .ventana_anterior import columnas_retiros, cuartos_del_calendario

    aamm = validar_aamm(aamm)
    anio, mes = periodo_desde_aamm(aamm)
    anio_a, mes_a = mes_anterior(anio, mes)
    aamm_a = f"{anio_a % 100:02d}{mes_a:02d}"
    rutas = resolver_rutas(carpeta_base, aamm)

    origen = Path(origen) if origen else carpeta_pago_lateral(anio, mes)
    if origen.is_dir():
        candidatos = [
            a for a in origen.iterdir()
            if a.is_file() and a.suffix.lower() == ".parquet"
            and NOMBRE_RETIROS_PARQUET.replace("_", "") in a.stem.lower().replace("_", "").replace(" ", "")
        ]
        if not candidatos:
            raise ErrorEntrada(
                f"No hay un {NOMBRE_RETIROS_PARQUET}*.parquet en {origen}."
            )
        archivo = max(candidatos, key=lambda a: a.stat().st_mtime)
    else:
        archivo = origen
    if not archivo.is_file():
        raise ErrorEntrada(f"No se encontro {archivo}.")

    # El ultimo dia del mes desde las 00:00, con 4 horas de margen por si
    # la numeracion de cuartos del parquet no calza con el calendario.
    ultimo = cuartos_del_calendario(anio_a, mes_a)
    desde = ultimo - 4 * 28 + 1
    try:
        columnas = columnas_retiros(archivo)
        registrar(
            f"Leyendo de {archivo} solo los cuartos {desde} a {ultimo} "
            f"(el ultimo dia de {aamm_a})..."
        )
        if progreso:
            progreso(10)
        tabla = pq.read_table(archivo, columns=columnas,
                              filters=[("Cuarto de Hora", ">=", desde)])
    except ErrorEntrada:
        raise
    except Exception as error:  # noqa: BLE001
        raise ErrorEntrada(f"No se pudo leer {archivo.name}: {error}") from error
    if progreso:
        progreso(70)
    if tabla.num_rows == 0:
        raise ErrorEntrada(
            f"{archivo.name} no trae cuartos desde el {desde}: no es de {aamm_a} "
            "o esta incompleto."
        )
    claves = {str(v).strip() for v in tabla.column("Clave_Anio_Mes").unique().to_pylist()}
    if claves != {aamm_a}:
        raise ErrorEntrada(
            f"{archivo.name} no es de {aamm_a}: su Clave_Anio_Mes trae {sorted(claves)}."
        )

    destino_dir = rutas["mes_anterior_dir"]
    destino_dir.mkdir(parents=True, exist_ok=True)
    destino = destino_dir / nombre_retiros_anterior(anio, mes)
    temporal = destino.with_suffix(".parquet.tmp")
    try:
        pq.write_table(tabla, temporal, compression="zstd")
        temporal.replace(destino)
    except OSError as error:
        raise ErrorEntrada(f"No se pudo escribir {destino.name}: {error}") from error
    if progreso:
        progreso(100)
    registrar(
        f"Listo: {destino} ({tabla.num_rows:,} filas del ultimo dia, "
        f"{destino.stat().st_size / 1e6:,.1f} MB)"
    )
    return destino
