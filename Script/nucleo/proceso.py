# -*- coding: utf-8 -*-
"""
Los dos procesos completos, de punta a punta.
"""

import pandas as pd
from pathlib import Path

from .externos import ofertas_adj

from .alertas import CRITICA, Alerta, Registro, anotar
from .conciliacion import conciliar_energia
from .diccionarios import (
    construir_dic_cmg, construir_dic_resumen_capacidad,
    construir_dic_resumen_eficiencia, construir_dic_resumen_factor,
    construir_mapa_barra,
)
from .ecostos import (
    completar_calculo_e_costos_grupos, construir_calculo_e_costos,
    renombrar_calculo_e_costos,
)
from . import hoja_mes_anterior, ventana_anterior
from .manifiesto import construir_manifiesto
from .ecostos_prorratas import agregar_central_fd, mapa_unidad_fd_a_central
from .factores_subastas import leer_fma_consolidado, subastas_con_fd_y_fma
from .escritura import escribir_control, escribir_pagos_bess, escribir_salida
from .estructura import SECCIONES_CONSOLIDADO, SECCIONES_PAGOS
from .fma import cargar_tablas_fma
from .impacto_fd import impacto_fd_e_costos, impacto_fd_re545
from .hojas_entrada import (
    construir_fd, leer_cmg, leer_cmg_consolidado, leer_fd_consolidado,
    reponer_auxiliares_subastas, subastas_con_nombre_balance_bess,
)
from .lectura import (
    construir_homologacion, leer_centrales, leer_centrales_planilla,
    leer_hoja_con_fila_vacia, leer_medidas_sae, obtener_centrales,
    fila_de_encabezado, sin_margen_izquierdo,
)
from .lector import abrir_excel, leer_excel
from .matriz_centrales import construir_matriz_centrales
from .unidades import sin_unidades
from .verificaciones import verificar_medidores, verificar_soc_vs_energia
from .medidores import (
    completar_ofertas_en_medidores, construir_medidores,
    construir_ofertas_sscc, reponer_auxiliares_medidores,
)
from .ofertas_sscc import (
    construir_resumen_ofertas_sscc, leer_ofertas_sscc_consolidado,
)
from .parametros import (
    ARCHIVO_CENTRALES, ARCHIVO_CMG, ARCHIVO_MEDIDAS_SAE,
    CARPETA_DB_SUBASTAS, CARPETA_FD_FMA, COLUMNA_CENTRAL, HOJA_CENTRALES,
    HOJA_CALCULO_ECOSTOS, HOJA_CALCULO_RE545,
    HOJA_CMG, HOJA_FD, HOJA_FMA, HOJA_MEDIDORES, HOJA_MES_ANTERIOR,
    HOJA_OFERTAS_SSCC, HOJA_PRORRATA_RETIROS, HOJA_RESUMEN_BESS, HOJA_SUBASTAS,
    VENTANA_FINAL_PENDIENTE, ventana_final_pendiente,
)
from .prorrata_retiros import (
    buscar_archivo_prorrata, construir_prorrata_retiros,
    hoja_prorrata_al_dia, leer_prorrata_hoja, leer_prorrata_retiros,
)
from .compensacion import (
    construir_compensacion_central, construir_resumen, detalle_combinado,
    por_central_combinado,
)
from .re545 import (
    completar_calculo_re545, completar_checks_resumen_re545,
    construir_calculo_re545, renombrar_calculo_re545,
)
from .re545_componentes import calcular_componentes_re545
from .re545_resumen import construir_resumen_ventanas_re545
from .rutas import (
    buscar_11_anterior, buscar_archivo_ofertas,
    buscar_archivo_sscc_desempeno,
    buscar_soc, periodo_desde_aamm, resolver_rutas, validar_aamm,
)
from .soc import extraer_soc
from .subastas_accdb import construir_subastas_desde_consolidado
from .reasignaciones import (
    buscar_archivo_reasignaciones, leer_subastas_consolidado,
    marcar_reemplazadas, reemplazos_desde_archivo, subastas_para_calculo,
)
from .utiles import ErrorEntrada, _texto_seguro


def generar_consolidado(
    carpeta_base, aamm, secciones_activas, registrar=print, progreso=None
):
    """
    Genera/actualiza las hojas de ENTRADA de la planilla de salida
    (ARCHIVO_SALIDA), recalculando solo las
    hojas de las secciones pedidas (ids de SECCIONES_CONSOLIDADO) y
    preservando el resto tal cual estaba en el archivo existente (ver
    escribir_salida). Si el archivo no existe, se crea. La usan los
    botones "Actualizar" de las filas-hoja del diagrama (y el
    "Actualizar" de la fila del archivo, que manda todas).

    secciones_activas: iterable de ids de SECCIONES_CONSOLIDADO
    ("medidores", "ofertas_sscc", "cmg", "fd", "subastas") a
    recalcular esta vez.

    La dependencia entre "medidores" y "ofertas_sscc" se dio vuelta a
    pedido del usuario: ahora es "Ofertas SSCC" la que necesita
    Medidores (de ahi salen las centrales y las ventanas), y no al
    reves. Consecuencia practica: actualizar SOLO "Medidores" no abre
    el archivo *OfertasSSCC* ni lo exige; actualizar "Ofertas SSCC" si
    recalcula Medidores en memoria, pero no lo reescribe si no se
    pidio.
    """

    def avanzar(valor):
        if progreso:
            progreso(valor)

    secciones_activas = set(secciones_activas)
    ids_validos = {seccion[0] for seccion in SECCIONES_CONSOLIDADO}
    desconocidas = secciones_activas - ids_validos

    if desconocidas:
        raise ErrorEntrada(
            f"Seccion(es) desconocida(s): {sorted(desconocidas)}"
        )

    if not secciones_activas:
        raise ErrorEntrada(
            "No se tildo ninguna entrada para generar/actualizar."
        )

    hojas_regenerar = set()
    for id_seccion, _, _, hojas in SECCIONES_CONSOLIDADO:
        if id_seccion in secciones_activas:
            hojas_regenerar.update(hojas)

    rutas = resolver_rutas(carpeta_base, aamm)

    # El maestro de centrales sale de la hoja "Centrales" de la planilla
    # (pedido del usuario: copiar Centrales.xlsx una vez y que cada
    # paso lo lea de ahi). Centrales.xlsx solo se abre si se pidio
    # actualizar esa hoja, o si la planilla todavia no la tiene -- y en
    # ese caso se aprovecha la lectura para dejarla escrita. Se obtiene
    # UNA vez por corrida, la pidan una o tres secciones.
    centrales_leidas = {}
    centrales_a_escribir = None

    if "centrales" in secciones_activas:
        if not rutas["centrales"].is_file():
            raise ErrorEntrada(f"No se encontro {rutas['centrales']}")
        registrar(f"Leyendo {ARCHIVO_CENTRALES}...")
        resumen_bess, diccionario_maestro = leer_centrales(rutas["centrales"])
        registrar(
            f"  {len(resumen_bess):,} central(es) en '{HOJA_RESUMEN_BESS}'; "
            f"se copian a la hoja '{HOJA_CENTRALES}'."
        )
        centrales_leidas["datos"] = (resumen_bess, diccionario_maestro)
        centrales_a_escribir = centrales_leidas["datos"]

    def leer_centrales_una_vez():
        nonlocal centrales_a_escribir
        if "datos" not in centrales_leidas:
            resumen_bess, diccionario_maestro, origen = obtener_centrales(
                rutas, registrar=registrar
            )
            centrales_leidas["datos"] = (resumen_bess, diccionario_maestro)
            if origen == "archivo":
                # La planilla no tenia la foto: queda escrita ahora,
                # para que el proximo paso ya no abra Centrales.xlsx.
                centrales_a_escribir = centrales_leidas["datos"]
                hojas_regenerar.add(HOJA_CENTRALES)
        return centrales_leidas["datos"]

    # La ultima ventana del mes anterior entra a la planilla aca, una vez.
    cuadros_mes_anterior = None
    if "mes_anterior" in secciones_activas:
        ventana_antes = _importar_mes_anterior(
            rutas, aamm, registrar, exigir=len(secciones_activas) == 1
        )
        if ventana_antes is not None:
            cuadros_mes_anterior = hoja_mes_anterior.cuadros(ventana_antes)

    df_medidores = None
    avisos, incidencias = [], []
    df_wxy = df_resumen_ventana = None
    df_cmg = df_fd_csf = df_fd_cpf = df_subastas = None
    df_reemplazos = None

    avanzar(5)

    quiere_medidores = "medidores" in secciones_activas
    quiere_ofertas = "ofertas_sscc" in secciones_activas

    # Los dos archivos de entrada mas pesados de leer (SSCC_Desempeño y
    # Ofertas) no dependen de nada: se leen en otros procesos mientras
    # aca se leen el SoC y Medidas_SAE (pedido del usuario: "si es
    # posible hacer cosas en paralelo que se hagan").
    lectura_fd = None
    if "fd" in secciones_activas:
        archivo_sscc_temprano = buscar_archivo_sscc_desempeno(
            rutas["sscc_desempeno_dir"]
        )
        if archivo_sscc_temprano:
            lectura_fd = (
                archivo_sscc_temprano,
                _lectura_aparte(construir_fd, archivo_sscc_temprano),
            )
    lectura_ofertas = None

    if quiere_medidores or quiere_ofertas:

        aamm_val = validar_aamm(aamm)
        anio, mes = periodo_desde_aamm(aamm_val)

        # El archivo de ofertas SOLO hace falta para la hoja "Ofertas
        # SSCC": Medidores ya no depende de el (pedido del usuario de
        # independizar una hoja de la otra).
        archivo_ofertas = None

        if quiere_ofertas:
            archivo_ofertas = buscar_archivo_ofertas(rutas["ofertas_dir"], anio, mes)
            archivo_11_anterior = buscar_11_anterior(
                rutas["mes_anterior_dir"], anio, mes
            )
            if not archivo_ofertas:
                raise ErrorEntrada(
                    f"No se encontro ningun archivo *OfertasSSCC* en "
                    f"{rutas['ofertas_dir']}"
                )
            lectura_ofertas = _lectura_aparte(
                construir_resumen_ofertas_sscc, archivo_ofertas
            )

        registrar(f"Periodo indicado: {anio}-{mes:02d} ({aamm_val})")

        _, diccionario = leer_centrales_una_vez()

    if quiere_medidores:

        if not rutas["medidas_sae"].is_file():
            raise ErrorEntrada(
                f"No se encontro {rutas['medidas_sae']}"
            )

        archivo_soc = buscar_soc(rutas["medidas_dir"], aamm_val)

        mapa = construir_homologacion(diccionario)
        registrar(f"  homologaciones cargadas: {len(mapa):,}")
        avanzar(20)

        registrar(f"Leyendo {archivo_soc.name}...")
        df_soc, incidencias = extraer_soc(archivo_soc, mapa)
        registrar(
            f"  bloques leidos: "
            f"{df_soc['central'].nunique()}   "
            f"registros: {len(df_soc):,}"
        )

        for incidencia in incidencias:
            registrar(f"  [SOC] {incidencia}")

        avanzar(35)

        registrar(f"Leyendo {ARCHIVO_MEDIDAS_SAE}...")
        df_sae = leer_medidas_sae(rutas["medidas_sae"])
        registrar(f"  filas: {len(df_sae):,}")
        avanzar(50)

        registrar("Construyendo Medidores...")
        df_medidores, avisos = construir_medidores(
            df_sae, df_soc, mes, registrar=registrar
        )

        # El signo de carga/descarga contra el SoC, apenas se juntan
        # (pedido del usuario: que se vea al armar Medidores y no recien
        # al pagar). Se repite en el pago para que la corrida no quede
        # APROBADA con el signo mal. Va al Log como [AVISO].
        try:
            for alerta in verificar_soc_vs_energia(
                df_medidores, registrar=lambda *_: None
            ):
                avisos.append(
                    f"{alerta.id_alerta} ({alerta.severidad}) "
                    f"{alerta.central}: {alerta.mensaje}"
                )
        except Exception as error:  # noqa: BLE001 - es solo un control
            avisos.append(f"no se pudo verificar el signo vs SoC: {error}")

    elif quiere_ofertas:
        # Solo 'Ofertas SSCC': las centrales y ventanas salen de la
        # hoja 'Medidores' ya escrita. Antes se la reconstruia en
        # memoria, lo que abria Medidas_SAE.xlsx y el SoC para nada
        # (y fallaba si ese dia no estaban a mano).
        df_medidores = _leer_medidores_del_libro(rutas["salida"], registrar)

    if quiere_ofertas:
        registrar("Construyendo Ofertas SSCC...")
        df_wxy, df_resumen_ventana, avisos_ofertas = (
            construir_ofertas_sscc(
                df_medidores, archivo_ofertas, diccionario, anio, mes,
                registrar=registrar,
                ruta_11_anterior=archivo_11_anterior,
                **({"resumen_ofertas": (
                    lambda: _resultado_aparte(lectura_ofertas, registrar)
                )} if lectura_ofertas is not None else {}),
            )
        )
        avisos.extend(avisos_ofertas)

    if quiere_medidores or quiere_ofertas:
        for aviso in avisos:
            registrar(f"  [AVISO] {aviso}")

    avanzar(60)

    if "cmg" in secciones_activas:
        if not rutas["cmg"].is_file():
            raise ErrorEntrada(f"No se encontro {rutas['cmg']}")
        registrar(f"Leyendo {ARCHIVO_CMG}...")
        df_cmg = leer_cmg(rutas["cmg"], registrar=registrar)

    avanzar(72)

    if "fd" in secciones_activas:
        archivo_sscc = buscar_archivo_sscc_desempeno(
            rutas["sscc_desempeno_dir"]
        )
        if not archivo_sscc:
            raise ErrorEntrada(
                f"No se encontro ningun archivo SSCC_Desempeño_* en "
                f"{rutas['sscc_desempeno_dir']}"
            )
        registrar(f"Leyendo {archivo_sscc.name}...")
        if lectura_fd is not None and lectura_fd[1] is not None and (
            lectura_fd[0] == archivo_sscc
        ):
            df_fd_csf, df_fd_cpf = _resultado_aparte(lectura_fd[1], registrar)
        else:
            df_fd_csf, df_fd_cpf = construir_fd(
                archivo_sscc, registrar=registrar
            )

        # La columna 'Central' (el nombre Balance_BESS de cada unidad):
        # se homologa aca, una vez, y E Costos la usa tal cual. Si no
        # hay maestro de centrales, la hoja sale igual, sin la columna.
        try:
            _, diccionario_fd = leer_centrales_una_vez()
        except ErrorEntrada as error:
            registrar(
                f"  [AVISO] la hoja FD queda sin la columna "
                f"'{COLUMNA_CENTRAL}': {error}"
            )
        else:
            mapa_central = mapa_unidad_fd_a_central(diccionario_fd)
            df_fd_csf = agregar_central_fd(df_fd_csf, mapa_central)
            df_fd_cpf = agregar_central_fd(df_fd_cpf, mapa_central)

            # Una unidad que no esta en la columna FD del Diccionario
            # pero si en otra de sus columnas (Subastas, Balance_BESS...)
            # se reconoce igual, avisando (DIC-002).
            from .equivalencias import Equivalencias
            from .lectura import ROL_FD

            equivalencias = Equivalencias(diccionario_fd)
            if equivalencias:
                for df_fd in (df_fd_csf, df_fd_cpf):
                    vacias = df_fd[COLUMNA_CENTRAL].eq("")
                    df_fd.loc[vacias, COLUMNA_CENTRAL] = [
                        equivalencias.central_de(
                            unidad, ROL_FD, "la unidad del archivo de FD"
                        ) or ""
                        for unidad in df_fd.loc[vacias, "Unidad"]
                    ]
                equivalencias.informar(registrar)

            sin_central = sorted({
                unidad
                for df_fd in (df_fd_csf, df_fd_cpf)
                for unidad, central in zip(
                    df_fd["Unidad"], df_fd[COLUMNA_CENTRAL]
                )
                if not central and _texto_seguro(unidad)
            })
            # Solo las unidades de las centrales de la hoja 'Centrales'
            # (pedido del usuario): las demas no se traen a la hoja.
            if sin_central:
                df_fd_csf = df_fd_csf[df_fd_csf[COLUMNA_CENTRAL].ne("")]
                df_fd_cpf = df_fd_cpf[df_fd_cpf[COLUMNA_CENTRAL].ne("")]
                registrar(
                    f"  FD: {len(sin_central)} unidad(es) sin central en "
                    f"el Diccionario quedan fuera de la hoja: "
                    f"{', '.join(sin_central[:10])}"
                    + (" ..." if len(sin_central) > 10 else "")
                )

    avanzar(80)

    tablas_fma = None

    if "fma" in secciones_activas:
        # Las tres salidas de FMA, tal cual las normaliza
        # Script/Subastas/Fma.py: no se aplican aca (ver
        # factores_subastas.py). Lo que falte queda sin tabla y se avisa.
        aamm_val = validar_aamm(aamm)
        registrar(f"Leyendo las salidas de FMA de {CARPETA_FD_FMA}/...")
        tablas_fma = cargar_tablas_fma(
            rutas["sscc_desempeno_dir"], aamm_val, registrar=registrar
        )

    avanzar(84)

    if "subastas" in secciones_activas:

        aamm_val = validar_aamm(aamm)
        consolidado_subastas = ofertas_adj.ruta_consolidado(
            rutas["subastas_dir"], aamm_val
        )

        if consolidado_subastas.is_file():
            # La hoja se lleva del consolidado Subastas/subastas_AAMM.xlsx
            # (boton "Consolidar"): no se abren los Access. Ya no se
            # calculan ni FD ni FMA aca (se aplican en Calculo RE545).
            df_subastas = construir_subastas_desde_consolidado(
                rutas["subastas_dir"],
                aamm_val,
                registrar=registrar,
            )

            # Reemplazos de SSCC (asignaciones directas): el
            # 7_Reasignaciones_SSCC_AAMM de la misma carpeta. Marca lo
            # adjudicado que fue reemplazado y arma el Cuadro N° 2 con
            # los reemplazos que involucran una BESS (reasignaciones.py).
            ruta_7 = buscar_archivo_reasignaciones(
                rutas["subastas_dir"], aamm_val
            )
            if ruta_7 is None:
                registrar(
                    f"  [AVISO] No esta el 7_Reasignaciones_SSCC_"
                    f"{aamm_val} en {rutas['subastas_dir']}: Subastas va "
                    f"sin reemplazos (sin columna 'Reemplazado' ni "
                    f"Cuadro N° 2)."
                )
            else:
                try:
                    _, diccionario_7 = leer_centrales_una_vez()
                except ErrorEntrada:
                    diccionario_7 = None
                df_reemplazos = reemplazos_desde_archivo(
                    ruta_7, aamm_val, diccionario_7, df_subastas,
                    registrar=registrar,
                )
                df_subastas = marcar_reemplazadas(
                    df_subastas, df_reemplazos, registrar=registrar
                )

        else:
            raise ErrorEntrada(
                f"No esta {consolidado_subastas.name} en "
                f"{rutas['subastas_dir']}: consolidalo primero con el "
                f"boton 'Consolidar' de su fila (junta los Access de "
                f"{CARPETA_DB_SUBASTAS}/)."
            )

    avanzar(92)

    registrar(f"Escribiendo {rutas['salida'].name}...")
    escribir_salida(
        df_medidores,
        rutas["salida"],
        avisos,
        incidencias,
        df_wxy,
        df_resumen_ventana,
        df_cmg,
        df_fd_csf,
        df_fd_cpf,
        df_subastas,
        ruta_existente=rutas["salida"],
        hojas_regenerar=hojas_regenerar,
        registrar=registrar,
        ruta_control=rutas["control"],
        centrales=centrales_a_escribir,
        tablas_fma=tablas_fma,
        df_reemplazos=df_reemplazos,
        cuadros_mes_anterior=cuadros_mes_anterior,
    )

    # El control "Centrales por origen" con lo que haya ya en la
    # planilla, aunque falten hojas (corrida parcial).
    actualizar_matriz_en_control(rutas, registrar)

    avanzar(100)
    registrar(f"Listo: {rutas['salida']}")

    return rutas["salida"]


def _importar_mes_anterior(rutas, aamm, registrar, exigir):
    """
    La VentanaAnterior del 11_ de 'Mes anterior/' para la hoja 'Mes
    anterior', o None si no corresponde o falta el archivo (con exigir,
    eso es un error: se pidio solo esa hoja).
    """

    anio, mes = periodo_desde_aamm(validar_aamm(aamm))
    if not ventana_anterior.aplica(anio, mes):
        motivo = (
            f"{aamm} no lleva la ultima ventana del mes anterior: la hoja "
            f"'{HOJA_MES_ANTERIOR}' no hace falta."
        )
    else:
        ruta = buscar_11_anterior(rutas["mes_anterior_dir"], anio, mes)
        if ruta is not None:
            return hoja_mes_anterior.importar(ruta, anio, mes, registrar)
        motivo = (
            f"No esta el 11_PAGOS_BESS del mes anterior en "
            f"{rutas['mes_anterior_dir']} (boton Traer de su fila): la hoja "
            f"'{HOJA_MES_ANTERIOR}' queda como estaba."
        )
    if exigir:
        raise ErrorEntrada(motivo)
    registrar(f"  {motivo}")
    return None


def _leer_medidores_del_libro(ruta_salida, registrar):
    """
    La hoja 'Medidores' ya escrita en la planilla, para los pasos que
    la necesitan sin recalcularla (hoy, 'Ofertas SSCC' sola).
    """

    ruta_salida = Path(ruta_salida)

    if not ruta_salida.is_file():
        raise ErrorEntrada(
            f"No se encontro {ruta_salida}. Primero hay que generar la "
            f"hoja 'Medidores' con su boton 'Actualizar'."
        )

    registrar(f"Leyendo hoja 'Medidores' de {ruta_salida.name}...")

    try:
        df_medidores = leer_hoja_con_fila_vacia(ruta_salida, HOJA_MEDIDORES)
    except ValueError as error:
        raise ErrorEntrada(
            f"{ruta_salida.name} no tiene la hoja 'Medidores' todavia: "
            f"generala primero con su boton 'Actualizar' (la hoja "
            f"'Ofertas SSCC' saca de ahi las centrales y las ventanas)."
        ) from error

    if df_medidores.empty:
        raise ErrorEntrada(
            f"La hoja 'Medidores' de {ruta_salida.name} esta vacia: "
            f"generala primero con su boton 'Actualizar'."
        )

    registrar(f"  filas: {len(df_medidores):,}")

    return df_medidores


def matriz_desde_consolidado(ruta_salida, registrar=print, **ya_leidos):
    """
    La matriz de centrales (matriz_centrales.py) con lo que HAYA en las
    hojas de entrada de Balance_BESS.xlsx, aunque falten algunas
    (pedido del usuario: que salga tambien en una corrida parcial, por
    ejemplo Subastas antes que FD). Una hoja que no esta o esta vacia
    queda como "Aún no se corre".

    ya_leidos: los argumentos de construir_matriz_centrales que quien
    llama ya tiene en memoria (resumen, diccionario, df_medidores, ...):
    esos no se vuelven a leer. None si el libro no existe.
    """

    ruta_salida = Path(ruta_salida)
    if not ruta_salida.is_file():
        return None

    callado = lambda *_: None  # noqa: E731 - los lectores anotan de mas
    datos = dict(ya_leidos)

    def leer(clave, hoja, funcion):
        if clave in datos:
            return
        valor = None
        if hoja in libro.sheet_names:
            try:
                valor = funcion()
            except Exception:  # noqa: BLE001 - hoja vacia o de antes
                valor = None
        datos[clave] = valor

    def _no_vacia(df):
        return None if df is None or df.empty else df

    def tabla(hoja):
        return _no_vacia(leer_hoja_con_fila_vacia(libro, hoja))

    registrar("Armando la matriz de centrales por origen...")
    with abrir_excel(ruta_salida) as libro:
        if "resumen" not in datos or "diccionario" not in datos:
            centrales = None
            try:
                centrales = leer_centrales_planilla(ruta_salida, libro=libro)
            except Exception:  # noqa: BLE001
                centrales = None
            resumen, diccionario = centrales or (None, None)
            datos.setdefault("resumen", resumen)
            datos.setdefault("diccionario", diccionario)
        leer("df_medidores", HOJA_MEDIDORES, lambda: tabla(HOJA_MEDIDORES))
        leer("df_wxy", HOJA_OFERTAS_SSCC, lambda: leer_ofertas_sscc_consolidado(
            ruta_salida, registrar=callado, libro=libro)[0])
        leer("df_cmg", HOJA_CMG, lambda: leer_cmg_consolidado(
            ruta_salida, registrar=callado, libro=libro))
        leer("df_subastas", HOJA_SUBASTAS, lambda: _no_vacia(
            leer_subastas_consolidado(libro, HOJA_SUBASTAS)[0]))
        if "df_fd_csf" not in datos or "df_fd_cpf" not in datos:
            fd = (None, None)
            if HOJA_FD in libro.sheet_names:
                try:
                    fd = leer_fd_consolidado(
                        ruta_salida, registrar=callado, libro=libro
                    )
                except Exception:  # noqa: BLE001
                    fd = (None, None)
            datos.setdefault("df_fd_csf", fd[0])
            datos.setdefault("df_fd_cpf", fd[1])
        leer("tablas_fma", HOJA_FMA, lambda: leer_fma_consolidado(
            ruta_salida, registrar=callado, libro=libro))

    return construir_matriz_centrales(**datos)


def actualizar_matriz_en_control(rutas, registrar=print, **ya_leidos):
    """
    Escribe la matriz de centrales en Control_corrida.xlsx (el resto del
    control se preserva). Es solo un control: si algo falla, se avisa y
    la corrida sigue.
    """

    try:
        matriz = matriz_desde_consolidado(
            rutas["salida"], registrar, **ya_leidos
        )
        if matriz is not None and len(matriz):
            escribir_control(rutas["control"], df_matriz_centrales=matriz)
        return matriz
    except Exception as error:  # noqa: BLE001 - es solo un control
        registrar(f"  [AVISO] no se pudo armar la matriz de centrales: {error}")
        return None


def _leer_entradas_del_consolidado(
    ruta_salida, quiere_fd, registrar, quiere_fma=False
):
    """
    Las hojas de entrada de la planilla que necesitan las dos
    hojas de calculo, leidas con UNA sola apertura del archivo.

    Devuelve (df_medidores, df_wxy, df_resumen_ventana, df_cmg,
    df_subastas, df_fd_csf, df_fd_cpf, centrales, tablas_fma); los dos
    FD son None si quiere_fd es falso, tablas_fma es None si quiere_fma
    es falso, y centrales es (resumen, diccionario) de la hoja
    "Centrales" o None si el libro no la tiene.

    Existe para dos cosas que pidio el usuario:
      - que no se abran planillas innecesarias: un
        pd.read_excel(ruta, sheet_name=...) por hoja volvia a parsear
        el libro entero cinco veces, y es el archivo mas grande del
        caso;
      - que lo que ya esta en el consolidado salga de ahi: ninguna de
        estas cinco hojas se vuelve a calcular ni se lee de su origen.
    """

    ruta_salida = Path(ruta_salida)

    with abrir_excel(ruta_salida) as libro:

        registrar(f"Leyendo hoja 'Medidores' de {ruta_salida.name}...")

        try:
            df_medidores = leer_hoja_con_fila_vacia(libro, "Medidores")
        except ValueError as error:
            raise ErrorEntrada(
                f"{ruta_salida.name} no tiene la hoja 'Medidores' "
                f"todavia. Genera esa hoja primero "
                f"(tildando 'Medidores + Ofertas SSCC')."
            ) from error

        if df_medidores.empty:
            raise ErrorEntrada(
                f"La hoja 'Medidores' de {ruta_salida.name} esta "
                f"vacia. Genera esa hoja primero "
                f"(tildando 'Medidores + Ofertas SSCC')."
            )

        registrar(f"  filas: {len(df_medidores):,}")

        # La hoja ya no trae Copia_Ventana ("Ciclo de Carga del mes"):
        # es copia de Ventana y se repone aca, sin recalcular nada.
        # Ver COLUMNAS_AUXILIARES_MEDIDORES.
        df_medidores = reponer_auxiliares_medidores(df_medidores)

        # Las tres columnas que salen de Ofertas SSCC (R, S, T) ya no
        # viven en la hoja Medidores: se reconstruyen a partir de las
        # dos tablas de la hoja "Ofertas SSCC". T es la que decide,
        # fila por fila, si la energia va a "Calculo E Costos" o a
        # "Calculo RE545", asi que sin esto no hay calculo posible.
        registrar(f"Leyendo hoja 'Ofertas SSCC' de {ruta_salida.name}...")
        df_wxy, df_resumen_ventana = leer_ofertas_sscc_consolidado(
            ruta_salida, registrar=registrar, libro=libro
        )

        registrar(f"Leyendo hoja 'CMg' de {ruta_salida.name}...")
        df_cmg = leer_cmg_consolidado(
            ruta_salida, registrar=registrar, libro=libro
        )

        registrar(f"Leyendo hoja 'Subastas' de {ruta_salida.name}...")

        try:
            df_subastas, df_reemplazos = leer_subastas_consolidado(
                libro, HOJA_SUBASTAS
            )
        except ValueError as error:
            raise ErrorEntrada(
                f"{ruta_salida.name} no tiene la hoja 'Subastas' "
                f"todavia. Genera esa hoja primero "
                f"(tildando 'Subastas')."
            ) from error

        if df_subastas.empty:
            raise ErrorEntrada(
                f"La hoja 'Subastas' de {ruta_salida.name} esta "
                f"vacia. Genera esa hoja primero "
                f"(tildando 'Subastas')."
            )

        # Los reemplazos (columna 'Reemplazado' y Cuadro N° 2): el
        # calculo usa lo adjudicado sin lo reemplazado, mas lo que una
        # BESS presto como reemplazante (reasignaciones.py). Una hoja de
        # antes, sin los dos, queda igual.
        df_subastas = subastas_para_calculo(
            df_subastas, df_reemplazos, registrar=registrar
        )

        # La hoja no trae Control, Sub_Baj, Clave horaria ni Ciclo (se
        # arman de las demas): se reponen para el calculo.
        df_subastas = reponer_auxiliares_subastas(df_subastas)

        df_fd_csf = df_fd_cpf = None

        if quiere_fd:
            # AM:AR salen de la hoja 'FD' del consolidado, no de
            # releer el SSCC_Desempeño_*: el consolidado es la foto de
            # las entradas con la que se calcula todo.
            registrar(f"Leyendo hoja 'FD' de {ruta_salida.name}...")
            df_fd_csf, df_fd_cpf = leer_fd_consolidado(
                ruta_salida, registrar=registrar, libro=libro
            )

        # El FMA solo lo usa RE545, que es donde se aplica (ver
        # factores_subastas.py).
        tablas_fma = None
        if quiere_fma:
            registrar(f"Leyendo hoja '{HOJA_FMA}' de {ruta_salida.name}...")
            tablas_fma = leer_fma_consolidado(
                ruta_salida, registrar=registrar, libro=libro
            )

        # El maestro de centrales, de la hoja "Centrales" del mismo
        # libro ya abierto. None si es un libro de antes de esa hoja
        # (ahi se cae a Centrales.xlsx, ver obtener_centrales).
        centrales = leer_centrales_planilla(ruta_salida, libro=libro)
        if centrales is not None:
            registrar(f"Leyendo hoja '{HOJA_CENTRALES}' de {ruta_salida.name}...")

    return (
        df_medidores, df_wxy, df_resumen_ventana, df_cmg, df_subastas,
        df_fd_csf, df_fd_cpf, centrales, tablas_fma,
    )



class Bitacora:
    """
    Un registrar que se puede mandar a otro proceso: guarda lo que se
    escribe (y las alertas) en orden, para repetirlo despues en el
    registrar de verdad (ver Bitacora.repetir).
    """

    def __init__(self):
        self.eventos = []

    def __call__(self, mensaje):
        self.eventos.append(("linea", mensaje))

    def anotar(self, alerta):
        self.eventos.append(("alerta", alerta))

    @staticmethod
    def repetir(eventos, registrar):
        for tipo, contenido in eventos:
            if tipo == "alerta":
                if hasattr(registrar, "anotar"):
                    registrar.anotar(contenido)
            else:
                registrar(contenido)


def calcular_hoja_re545(
    df_medidores, mapa_barra, dic_cmg, df_subastas, df_fd_csf, df_fd_cpf,
    tablas_fma, diccionario, dic_capacidad,
    dic_eficiencia, df_resumen_ventana, dic_factor, registrar=print,
    final_pendiente=None,
):
    """
    Calculo RE545 entero, de las entradas ya leidas: (hoja renombrada,
    hoja con nombres internos, tabla resumen por central + ventana).
    Funcion de modulo para poder correrla en otro proceso, en paralelo
    con E Costos (ver _re545_en_otro_proceso).
    """

    registrar(
        "Construyendo Calculo RE545 (etapa base: traspaso de "
        "Medidores + L, N, O, S, U, V)..."
    )
    df_re545 = construir_calculo_re545(
        df_medidores, mapa_barra, dic_cmg, registrar=registrar
    )
    # El FD y el FMA de cada fila de Subastas se calculan aca, que
    # es el unico lugar donde se aplican (AI:AT y AU). La hoja
    # Subastas ya no los trae: asi no hay un FD aplicado dos veces.
    df_subastas_re545 = subastas_con_fd_y_fma(
        df_subastas, df_fd_csf, df_fd_cpf, tablas_fma, diccionario,
        registrar=registrar,
    )
    # L y las reservas cruzan con la central de la hoja (nombre
    # Balance_BESS); el FD y el FMA de arriba necesitan el de Subastas.
    df_subastas_re545 = subastas_con_nombre_balance_bess(
        df_subastas_re545, diccionario, registrar=registrar
    )
    df_re545_base = completar_calculo_re545(
        df_re545, df_subastas_re545, dic_capacidad,
        dic_eficiencia, registrar=registrar,
    )

    # AY ("Oferta Completa") del resumen por central+ventana sale
    # de la misma tabla que alimenta Medidores!T: la tabla
    # "Resumen ventana oferta" de la hoja 'Ofertas SSCC' del
    # consolidado, leida arriba. Antes se recalculaba aca a partir
    # de la hoja Medidores; ahora se usa directamente la generada,
    # que es el mismo dato y una cuenta menos.
    df_resumen_re545 = construir_resumen_ventanas_re545(
        df_re545_base, df_resumen_ventana, dic_capacidad,
        registrar=registrar, final_pendiente=final_pendiente,
    )

    registrar("  Calculo RE545: Componente 1 y Componente 2 (BI:CE)...")
    for interno, serie in calcular_componentes_re545(
        df_re545_base, df_resumen_re545, dic_factor,
        registrar=registrar,
    ).items():
        df_re545_base[interno] = serie

    df_resumen_re545 = completar_checks_resumen_re545(
        df_resumen_re545, df_re545_base
    )

    # Cuadro de Impacto FD (obs. O2026-0053465): el mismo calculo con
    # FD = 1, para mostrar por central + ventana lo que descuenta el FD.
    registrar("  Calculo RE545: Impacto FD (mismo calculo con FD = 1)...")
    df_impacto_re545 = impacto_fd_re545(
        df_re545_base, df_subastas_re545, df_resumen_ventana,
        dic_capacidad, dic_factor, final_pendiente=final_pendiente,
    )

    df_re545 = renombrar_calculo_re545(df_re545_base)

    return df_re545, df_re545_base, df_resumen_re545, df_impacto_re545


def _con_bitacora(funcion, argumentos):
    """Lo que corre otro proceso: funcion(*argumentos) con una Bitacora."""

    bitacora = Bitacora()
    return funcion(*argumentos, registrar=bitacora), bitacora.eventos


# Desde este tamaño un archivo de entrada se lee en otro proceso: mas
# chico, arrancarlo cuesta mas de lo que se gana.
BYTES_PARA_LECTURA_APARTE = 500_000


class _Aparte:
    """Un trabajo lanzado en otro proceso, con lo necesario para rehacerlo aca."""

    def __init__(self, futuro, funcion, argumentos):
        self.futuro = futuro
        self.funcion = funcion
        self.argumentos = argumentos


def _lanzar_aparte(funcion, argumentos):
    """_Aparte con funcion(*argumentos) corriendo en otro proceso, o None."""

    try:
        from concurrent.futures import ProcessPoolExecutor

        ejecutor = ProcessPoolExecutor(max_workers=1)
        futuro = ejecutor.submit(_con_bitacora, funcion, argumentos)
        ejecutor.shutdown(wait=False)
        return _Aparte(futuro, funcion, argumentos)
    except Exception:  # noqa: BLE001 - se hace aca, en serie
        return None


def _lectura_aparte(funcion, ruta):
    """
    Lanza funcion(ruta, registrar=...) en otro proceso, o None si no
    corresponde (archivo chico) o no se pudo: entonces quien llama la
    corre aca, como siempre.
    """

    try:
        if not CALCULO_EN_PARALELO or Path(ruta).stat().st_size < BYTES_PARA_LECTURA_APARTE:
            return None
    except OSError:
        return None
    return _lanzar_aparte(funcion, (ruta,))


def _resultado_aparte(aparte, registrar):
    """
    El resultado del trabajo lanzado aparte, repitiendo su registro aca.
    Si el otro proceso no pudo correr (no arranco, se cayo, no se pudo
    pasar algo entre procesos), se hace aca, en serie, como antes: el
    paralelo nunca puede ser la razon de que una corrida falle. Un error
    de los datos (ErrorEntrada, etc.) se levanta igual que en serie.
    """

    from concurrent.futures.process import BrokenProcessPool
    import pickle

    try:
        resultado, eventos = aparte.futuro.result()
    except (BrokenProcessPool, pickle.PicklingError, EOFError, OSError):
        return aparte.funcion(*aparte.argumentos, registrar=registrar)
    Bitacora.repetir(eventos, registrar)
    return resultado


class _MesAnterior:
    """
    Lo del mes anterior para esta corrida: la hoja 'Mes anterior' de la
    planilla, leida una sola vez y solo si hace falta. Si la planilla no
    la tiene pero esta el 11_, se importa y queda en a_escribir.
    """

    def __init__(self, rutas, aamm, registrar):
        self.rutas = rutas
        self.registrar = registrar
        self.anio, self.mes = (
            periodo_desde_aamm(validar_aamm(aamm)) if aamm else (None, None)
        )
        self.aplica = ventana_anterior.aplica(self.anio, self.mes)
        self.a_escribir = None
        self.archivo = None
        self._leido = False
        self._ventana = None

    def ventana(self):
        if not self._leido:
            self._leido = True
            if self.aplica:
                self._ventana, origen = hoja_mes_anterior.obtener(
                    self.rutas, self.anio, self.mes, self.registrar
                )
                if origen == "archivo":
                    self.a_escribir = hoja_mes_anterior.cuadros(self._ventana)
                    self.archivo = self._ventana.ruta
                elif origen == "hoja":
                    # Al importar ya se reviso; aca se repite para que la
                    # alerta quede en el control de esta corrida.
                    ventana_anterior.revisar_calendario(
                        self._ventana.ruta,
                        *ventana_anterior.anterior(self.anio, self.mes),
                        self._ventana.desfase_cuartos, self.registrar,
                    )
        return self._ventana


def _con_ventana_anterior(
    mes_anterior, df_medidores, df_resumen_ventana, diccionario,
    df_cmg, df_subastas, df_fd_csf, df_fd_cpf, tablas_fma, registrar,
):
    """
    Las entradas del calculo con la ultima ventana del mes anterior como
    ventana 0 (ver ventana_anterior.py), o tal cual si no corresponde. Sale
    de la hoja 'Mes anterior'; sin ella (ni el 11_ para importarla) se avisa
    y la ventana 0 queda solo con las horas del mes.
    """

    from .ofertas_sscc import calcular_s

    sin_cambio = (
        df_medidores, df_cmg, df_subastas, df_fd_csf, df_fd_cpf, tablas_fma,
    )
    if not mes_anterior.aplica:
        return sin_cambio

    ventana = mes_anterior.ventana()
    if ventana is None:
        registrar(
            f"  [AVISO] La ventana 0 es la ultima ventana del mes anterior, "
            f"pero la planilla no tiene la hoja '{HOJA_MES_ANTERIOR}' (trae el "
            f"11_ a 'Mes anterior/' e importala con su boton): se calcula solo "
            f"con las horas de este mes."
        )
        return sin_cambio

    if tablas_fma is not None and ventana.tablas_fma is None:
        raise ErrorEntrada(
            f"La hoja '{HOJA_MES_ANTERIOR}' no trae el FMA (el 11_ del que se "
            f"importo no tenia la hoja {HOJA_FMA}) y Calculo RE545 lo necesita. "
            f"Trae un 11_ completo del mes anterior y vuelve a importarla."
        )
    antes, _ = completar_ofertas_en_medidores(
        ventana.medidores, ventana.wxy, df_resumen_ventana, diccionario,
        registrar=registrar,
    )
    unido = ventana_anterior.unir_medidores(df_medidores, antes, registrar=registrar)
    unido["Indicador_Ventana_Oferta"] = calcular_s(
        unido["Ventana"], unido["Oferta_Completa_Dia"]
    ).to_numpy()
    return (unido, *ventana_anterior.unir_entradas(
        ventana, df_cmg, df_subastas, df_fd_csf, df_fd_cpf, tablas_fma,
    ))


def _con_prorrata_anterior(
    mes_anterior, fuente_prorrata, df_ecostos, df_re545, registrar,
):
    """
    La prorrata del mes mas la del mes anterior (hoja 'Mes anterior') para
    los cuartos de la ventana 0 que son de ese mes (Bloque horario <= 0) y
    que fuente_prorrata no traiga ya.
    """

    pedidos = set()
    for df in (df_ecostos, df_re545):
        if df is not None and "Bloque horario" in df.columns:
            q = pd.to_numeric(df["Bloque horario"], errors="coerce")
            pedidos.update(int(v) for v in q[q <= 0].dropna().unique())
    pedidos -= set(fuente_prorrata["Cuarto de Hora"])
    if not pedidos or not mes_anterior.aplica:
        return fuente_prorrata

    ventana = mes_anterior.ventana()
    if ventana is None:
        registrar(
            f"  [AVISO] {len(pedidos)} cuarto(s) de la ventana 0 son del mes "
            f"anterior y su prorrata sale de la hoja '{HOJA_MES_ANTERIOR}', que "
            f"no esta en la planilla: quedan sin repartir."
        )
        return fuente_prorrata

    antes = hoja_mes_anterior.prorrata_de(ventana, pedidos)
    registrar(
        f"  Prorrata de la ventana 0 desde la hoja '{HOJA_MES_ANTERIOR}': "
        f"{antes['Cuarto de Hora'].nunique()} de {len(pedidos)} cuarto(s)."
    )
    return pd.concat([antes, fuente_prorrata], ignore_index=True)


def _calcular_re545_desde(entradas, registrar=print):
    """calcular_hoja_re545 con las entradas en un dict (para _lanzar_aparte)."""

    return calcular_hoja_re545(registrar=registrar, **entradas)


# RE545 en paralelo con E Costos (pedido del usuario: "si se corren hojas
# independientes que se puedan hacer en paralelo que se haga"). Solo
# desde este tamaño: arrancar el otro proceso cuesta un par de segundos.
FILAS_PARA_PARALELO = 5000
CALCULO_EN_PARALELO = True


def _re545_en_otro_proceso(entradas, registrar):
    """
    Lanza RE545 en otro proceso y devuelve su _Aparte, o None si no
    corresponde (caso chico) o no se pudo (entonces se calcula aca).
    """

    if not CALCULO_EN_PARALELO or len(entradas["df_medidores"]) < FILAS_PARA_PARALELO:
        return None
    return _lanzar_aparte(_calcular_re545_desde, (entradas,))


def generar_pagos_bess(
    carpeta_base, secciones_activas, registrar=print, progreso=None, aamm=None
):
    """
    Genera/actualiza Pagos_BESS.xlsx, recalculando solo las hojas de
    las secciones pedidas (ids de SECCIONES_PAGOS: "ecostos",
    "re545") y preservando el resto tal cual estaba en el archivo
    existente (ver escribir_pagos_bess/hojas_regenerar) -- mismo
    criterio que generar_consolidado()/SECCIONES_CONSOLIDADO. Si el
    archivo no existe, se crea. La usan los botones "Actualizar" de
    las filas-hoja del diagrama.

    No abre ningun archivo de entrada: Medidores, Ofertas SSCC, CMg,
    FD, FMA, Subastas y el maestro de centrales salen de las hojas de
    la misma planilla, cada una generada antes con su propio boton
    "Actualizar" (la hoja FD la usan "ecostos" y "re545"; la hoja FMA,
    solo "re545", que es donde se aplica). La unica excepcion es un
    libro de antes de la hoja "Centrales": ahi se lee Centrales.xlsx y se avisa. Cada
    seccion se puede correr sola, en el orden y el dia que se quiera,
    mientras las hojas que necesita ya esten escritas.
    """

    def avanzar(valor):
        if progreso:
            progreso(valor)

    # Todo lo que el calculo escriba al log pasa por este Registro: las
    # alertas quedan guardadas con su id y severidad, no solo impresas.
    registro = Registro(salida=registrar)
    registrar = registro

    secciones_activas = set(secciones_activas)
    ids_validos = {seccion[0] for seccion in SECCIONES_PAGOS}
    desconocidas = secciones_activas - ids_validos

    if desconocidas:
        raise ErrorEntrada(
            f"Seccion(es) desconocida(s): {sorted(desconocidas)}"
        )

    if not secciones_activas:
        raise ErrorEntrada(
            "No se tildo ninguna seccion para generar/actualizar."
        )

    quiere_ecostos = "ecostos" in secciones_activas
    quiere_re545 = "re545" in secciones_activas
    quiere_compensacion = "compensacion_central" in secciones_activas
    quiere_prorrata = "prorrata_retiros" in secciones_activas
    quiere_resumen = "resumen" in secciones_activas

    hojas_regenerar = set()
    for id_seccion, _, _, hojas in SECCIONES_PAGOS:
        if id_seccion in secciones_activas:
            hojas_regenerar.update(hojas)

    rutas = resolver_rutas(carpeta_base, aamm)

    # ----------------------------------------------------------
    # LECTURA DE ENTRADAS: SOLO LO QUE PIDEN LAS SECCIONES TILDADAS
    #
    # Pedido del usuario ("que no se abran planillas innecesarias"):
    # antes esta funcion abria Medidores, Ofertas SSCC, Subastas,
    # Centrales.xlsx y cmg.xlsx SIEMPRE, incluso para recalcular solo
    # PRORRATA_RETIROS o el Resumen -- dos hojas que no miran ninguna
    # de esas entradas, sino las dos hojas de calculo ya escritas.
    #
    #   Medidores / Ofertas SSCC / Subastas / CMg  -> solo si hay que
    #     recalcular alguna de las dos hojas de calculo;
    #   la hoja 'Centrales' -> ademas para COMPENSACION_CENTRAL y el
    #     Resumen (el Propietario de cada central). Centrales.xlsx ya
    #     no se abre aca (salvo un libro de antes de esa hoja);
    #   la hoja 'FD' del consolidado -> solo para E Costos (RE545 no
    #     usa FD), como ya era.
    # ----------------------------------------------------------

    quiere_calculo = quiere_ecostos or quiere_re545

    df_medidores = None
    mes_anterior = _MesAnterior(rutas, aamm, registrar)
    df_wxy = df_resumen_ventana = None
    df_matriz_centrales = None
    df_cmg = df_subastas = None
    df_fd_csf = df_fd_cpf = None
    centrales_del_libro = tablas_fma = None
    resumen = diccionario = None
    mapa_barra = dic_cmg = dic_factor = None
    dic_eficiencia = dic_capacidad = None
    periodo_medidores = validar_aamm(aamm) if aamm else ""

    if quiere_calculo:

        # El consolidado solo hace falta para las dos hojas de
        # calculo: PRORRATA_RETIROS y el Resumen salen de las hojas ya
        # escritas en Pagos_BESS.xlsx, asi que ni se abre.
        if not rutas["salida"].is_file():
            raise ErrorEntrada(
                f"No se encontro {rutas['salida']}. Primero hay que "
                f"generar las hojas de entrada de la planilla "
                f"(Medidores, Ofertas SSCC, CMg, FD y Subastas) con sus "
                f"botones 'Actualizar'."
            )

        (
            df_medidores, df_wxy, df_resumen_ventana, df_cmg, df_subastas,
            df_fd_csf, df_fd_cpf, centrales_del_libro, tablas_fma,
        ) = _leer_entradas_del_consolidado(
            rutas["salida"], quiere_ecostos or quiere_re545, registrar,
            quiere_fma=quiere_re545,
        )

        # La hoja Medidores de la que salen los dos calculos tiene que
        # ser de un solo mes: si trae dos, el libro quedo mezclado
        # entre corridas de periodos distintos y todo lo que siga paga
        # mal.
        meses = sorted(
            int(m) for m in pd.to_numeric(
                df_medidores["Mes"], errors="coerce"
            ).dropna().unique()
        )
        periodo_medidores = "-".join(f"{m:02d}" for m in meses)

        if len(meses) > 1:
            anotar(registrar, Alerta(
                "PER-001", CRITICA, "Traspaso",
                f"La hoja 'Medidores' de {rutas['salida'].name} tiene "
                f"{len(meses)} meses distintos ({periodo_medidores}): el "
                f"libro quedo mezclado entre corridas de periodos distintos.",
                valor_encontrado=periodo_medidores,
                valor_esperado="un unico mes",
                accion="corrida NO APROBADA",
                archivo=rutas["salida"].name, hoja="Medidores",
                origen_control="CATALOGO PER-001",
            ))

    avanzar(10)

    origen_centrales = None

    if quiere_calculo or quiere_resumen or quiere_compensacion:

        # Hoja "Centrales" de la planilla; Centrales.xlsx solo si el
        # libro es de antes de que existiera esa hoja.
        if centrales_del_libro is not None:
            resumen, diccionario = centrales_del_libro
            origen_centrales = "hoja"
        else:
            resumen, diccionario, origen_centrales = obtener_centrales(
                rutas, registrar=registrar
            )

    # La ultima ventana del mes: pendiente, o parcial dentro del mes si
    # se reliquida uno anterior a esa regla.
    final_pendiente = ventana_final_pendiente(mes_anterior.anio, mes_anterior.mes)

    if quiere_calculo:

        if VENTANA_FINAL_PENDIENTE and not final_pendiente:
            registrar(
                "  Mes anterior a octubre de 2026: su ultima ventana se paga "
                "parcial dentro del mes, no queda pendiente."
            )

        df_medidores, _ = completar_ofertas_en_medidores(
            df_medidores, df_wxy, df_resumen_ventana, diccionario,
            registrar=registrar, final_pendiente=final_pendiente,
        )

        # Ventana 0 completa (desde PRIMER_MES_VENTANA_0_COMPLETA): las
        # filas de la ultima ventana del mes anterior (hoja 'Mes
        # anterior', importada de su 11_) entran
        # al principio de cada central, y lo que se busca para ellas
        # (CMg, Subastas, FD, FMA) se suma a esas tablas. Ver
        # ventana_anterior.py.
        (
            df_medidores, df_cmg, df_subastas, df_fd_csf, df_fd_cpf,
            tablas_fma,
        ) = _con_ventana_anterior(
            mes_anterior, df_medidores, df_resumen_ventana, diccionario,
            df_cmg, df_subastas, df_fd_csf, df_fd_cpf, tablas_fma,
            registrar=registrar,
        )

        mapa_barra = construir_mapa_barra(resumen)
        dic_factor = construir_dic_resumen_factor(resumen)

        # Eficiencia y Capacidad solo las usa RE545 (V y U/BC/BN).
        if quiere_re545:
            dic_eficiencia = construir_dic_resumen_eficiencia(resumen)
            dic_capacidad = construir_dic_resumen_capacidad(resumen)

        dic_cmg = construir_dic_cmg(df_cmg)

        # SOC-019 / CMG-007: carga y descarga contra el SoC, y barras
        # sin CMg, por central. Solo avisan: no cambian ningun numero.
        try:
            verificar_medidores(
                df_medidores, mapa_barra, dic_cmg, registrar=registrar,
                hoja_centrales=(
                    "Centrales" if origen_centrales == "hoja"
                    else f"{HOJA_RESUMEN_BESS}' de '{ARCHIVO_CENTRALES}"
                ),
            )
        except Exception as error:  # noqa: BLE001 - es solo un control
            registrar(f"  [AVISO] no se pudo verificar Medidores: {error}")

        # Control: cada central y si se encontro en cada origen (va a
        # Control_corrida.xlsx). Con lo ya leido: no abre nada.
        ya = dict(
            resumen=resumen, diccionario=diccionario,
            df_medidores=df_medidores, df_wxy=df_wxy, df_cmg=df_cmg,
            df_subastas=df_subastas,
        )
        # El FD solo se lee para E Costos y el FMA para RE545: si no se
        # leyeron, salen de la planilla (no "aun no se corre").
        if df_fd_csf is not None or df_fd_cpf is not None:
            ya.update(df_fd_csf=df_fd_csf, df_fd_cpf=df_fd_cpf)
        if tablas_fma is not None:
            ya["tablas_fma"] = tablas_fma
        try:
            df_matriz_centrales = matriz_desde_consolidado(
                rutas["salida"], registrar, **ya
            )
        except Exception as error:  # noqa: BLE001 - es solo un control
            registrar(f"  [AVISO] no se pudo armar la matriz de centrales: {error}")

    avanzar(40)

    df_ecostos = None
    df_re545 = None
    df_resumen_re545 = None
    df_impacto_ecostos = None
    df_impacto_re545 = None
    df_prorrata_retiros = None
    df_compensacion_cuarto = None
    df_pagos_suministrador = None
    df_compensacion_ecostos = None
    df_compensacion_re545 = None
    df_compensacion_detalle = None
    df_compensacion_central = None
    df_compensacion_empresa = None
    df_resumen = None

    # Las dos hojas, con los nombres INTERNOS de columna. Las que se
    # escriben (df_ecostos/df_re545) ya pasaron por su renombrar_*(), y
    # ahi "Energia_Positiva" se llama "Descarga kWh": la conciliacion
    # tiene que mirar estas, no aquellas.
    df_ecostos_base = None
    df_re545_base = None

    # RE545 no depende de E Costos: si van las dos, RE545 arranca en otro
    # proceso y corre mientras se calcula E Costos aca.
    en_paralelo = None
    if quiere_re545:
        entradas_re545 = dict(
            df_medidores=df_medidores, mapa_barra=mapa_barra,
            dic_cmg=dic_cmg, df_subastas=df_subastas, df_fd_csf=df_fd_csf,
            df_fd_cpf=df_fd_cpf, tablas_fma=tablas_fma,
            diccionario=diccionario,
            dic_capacidad=dic_capacidad, dic_eficiencia=dic_eficiencia,
            df_resumen_ventana=df_resumen_ventana, dic_factor=dic_factor,
            final_pendiente=final_pendiente,
        )
        if quiere_ecostos:
            en_paralelo = _re545_en_otro_proceso(entradas_re545, registrar)

    if quiere_ecostos:

        registrar(
            "Construyendo Calculo E Costos (etapa base: H + CMg + "
            "traspaso de Medidores)..."
        )
        df_ecostos = construir_calculo_e_costos(
            df_medidores, mapa_barra, dic_cmg, registrar=registrar
        )
        avanzar(50)

        # df_fd_csf/df_fd_cpf ya vienen leidos de la hoja 'FD' del
        # consolidado (_leer_entradas_del_consolidado), no de releer
        # el SSCC_Desempeño_*: el consolidado es la foto de las
        # entradas con la que se calcula todo. Si la hoja FD esta
        # vieja, se regenera con su propio boton 'Actualizar'.
        avanzar(60)

        registrar(
            "Completando L:AF (calculo historico) y AG:BC (prorrata y FD "
            "de la hora aplicados a la energia, asignacion, valorizacion "
            "y monto a compensar)..."
        )
        df_ecostos_base = completar_calculo_e_costos_grupos(
            df_ecostos, df_subastas, dic_factor,
            diccionario, df_fd_csf, df_fd_cpf,
            registrar=registrar, final_pendiente=final_pendiente,
        )
        # Cuadro N° 5, Impacto FD (obs. O2026-0053465): el mismo calculo
        # con FD = 1, para mostrar por central + ventana lo que descuenta.
        registrar("  Calculo E Costos: Impacto FD (mismo calculo con FD = 1)...")
        df_impacto_ecostos = impacto_fd_e_costos(
            df_ecostos_base, dic_factor, final_pendiente=final_pendiente
        )
        df_ecostos = renombrar_calculo_e_costos(df_ecostos_base)

    avanzar(70)

    if quiere_re545:
        if en_paralelo is not None:
            # Se calculo en otro proceso mientras corria E Costos: se
            # repite su registro (mensajes y alertas) en el mismo orden
            # en que habria salido aqui.
            (
                df_re545, df_re545_base, df_resumen_re545, df_impacto_re545,
            ) = _resultado_aparte(en_paralelo, registrar)
        else:
            (
                df_re545, df_re545_base, df_resumen_re545, df_impacto_re545,
            ) = calcular_hoja_re545(
                registrar=registrar, **entradas_re545
            )

    avanzar(90)

    archivo_prorrata = None
    if quiere_prorrata or quiere_resumen or quiere_compensacion:
        # Estas hojas tienen botones independientes. Si las hojas de calculo
        # no se recalcularon en esta misma accion, se consumen las versiones
        # ya guardadas en la planilla.
        def calculo_existente(nombre):
            try:
                # Calculo E Costos: fila 1 vacia, "Cuadro N°" en la 2 y
                # nombres en la 3. Calculo RE545 (y un E Costos de
                # antes): grupos en la 1 y nombres en la 2.
                arriba = leer_excel(
                    rutas["salida"], sheet_name=nombre, header=None, nrows=4
                )
                fila = fila_de_encabezado(arriba) or 1
                return sin_unidades(sin_margen_izquierdo(leer_excel(
                    rutas["salida"], sheet_name=nombre, header=fila
                )), nombre)
            except (FileNotFoundError, ValueError) as error:
                raise ErrorEntrada(
                    f"Primero calcula la hoja '{nombre}' de "
                    f"{rutas['salida'].name}."
                ) from error

        df_ecostos_asignacion = (
            df_ecostos if df_ecostos is not None
            else calculo_existente(HOJA_CALCULO_ECOSTOS)
        )
        df_re545_asignacion = (
            df_re545 if df_re545 is not None
            else calculo_existente(HOJA_CALCULO_RE545)
        )
        # Hojas guardadas con la numeracion de antes (-59..0): se renumeran
        # al vuelo, no hay que recalcularlas.
        df_ecostos_asignacion, df_re545_asignacion = ventana_anterior.renumerar_de_antes(
            df_ecostos_asignacion, df_re545_asignacion, registrar=registrar,
        )
        # Quien RECIBE. El Resumen tambien lo necesita (es su columna
        # RECIBE), asi que se calcula una sola vez para las dos hojas.
        if quiere_compensacion or quiere_resumen:
            registrar("Compensacion por central y ciclo/ventana...")
            (
                df_compensacion_ecostos,
                df_compensacion_re545,
                df_compensacion_empresa,
            ) = construir_compensacion_central(
                df_ecostos_asignacion, df_re545_asignacion, resumen,
                registrar=registrar,
            )
            # En la hoja van lado a lado: una columna E Costos y otra
            # RE545 (cuadros 1+3 y 2+4 de antes, juntos).
            df_compensacion_detalle = detalle_combinado(
                df_compensacion_ecostos, df_compensacion_re545
            )
            df_compensacion_central = por_central_combinado(
                df_compensacion_ecostos, df_compensacion_re545
            )
            registrar(
                f"  E Costos: {len(df_compensacion_ecostos):,} grupos; "
                f"RE545: {len(df_compensacion_re545):,} grupos; "
                f"{len(df_compensacion_empresa):,} empresas reciben."
            )

        # Quien PAGA. El Excel de la prorrata solo se abre al importar
        # PRORRATA_RETIROS; el Resumen solo usa la que ya esta en esa hoja
        # (pedido del usuario 2026-12-22: "una vez importado se trabaja
        # con lo que esta dentro del mismo Excel").
        if quiere_prorrata or quiere_resumen:
            cuadro_1 = totales_hoja = None
            if quiere_prorrata:
                archivo_prorrata = buscar_archivo_prorrata(
                    rutas["prorrata_retiros_dir"], aamm
                )
            if archivo_prorrata is not None:
                registrar(f"Leyendo {archivo_prorrata.name}/Prorrata 15min...")
                fuente_prorrata = leer_prorrata_retiros(
                    archivo_prorrata, registrar=registrar
                )
            else:
                registrar(
                    f"Leyendo la prorrata de la hoja '{HOJA_PRORRATA_RETIROS}'..."
                )
                try:
                    fuente_prorrata, cuadro_1, totales_hoja = (
                        leer_prorrata_hoja(rutas["salida"], registrar=registrar)
                    )
                except ErrorEntrada as error:
                    if not quiere_prorrata:
                        raise
                    raise ErrorEntrada(
                        f"No se encontro Prorrata_Retiros_AAMM_pre/def.xlsx en "
                        f"{rutas['prorrata_retiros_dir']}, y la planilla "
                        f"todavia no tiene la prorrata importada."
                    ) from error
            # Los cuartos de la ventana 0 que son del mes anterior se
            # reparten con la prorrata de ese mes (hoja 'Mes anterior').
            fuente_prorrata = _con_prorrata_anterior(
                mes_anterior, fuente_prorrata, df_ecostos_asignacion,
                df_re545_asignacion, registrar,
            )
            (
                df_compensacion_cuarto,
                df_prorrata_retiros,
                df_pagos_suministrador,
            ) = construir_prorrata_retiros(
                fuente_prorrata, df_ecostos_asignacion, df_re545_asignacion,
                registrar=registrar,
            )
            registrar(
                f"  {len(df_compensacion_cuarto):,} cuartos de hora con monto; "
                f"{len(df_prorrata_retiros):,} asignaciones; "
                f"{len(df_pagos_suministrador):,} suministradores."
            )
            # El Resumen solo: si la hoja quedo atras (se recalculo E
            # Costos o RE545, o se corrigio algo en el Cuadro N° 2),
            # se rehace con su misma prorrata para que cuadre con el.
            if not quiere_prorrata:
                if hoja_prorrata_al_dia(
                    cuadro_1, totales_hoja, df_compensacion_cuarto,
                    df_pagos_suministrador,
                ):
                    df_prorrata_retiros = None
                    df_compensacion_cuarto = None
                else:
                    hojas_regenerar.add(HOJA_PRORRATA_RETIROS)
                    registrar(
                        f"  '{HOJA_PRORRATA_RETIROS}' no cuadraba con el calculo "
                        f"o con su Cuadro N° 2: se actualiza "
                        f"tambien, con su misma prorrata."
                    )

        if quiere_resumen:
            registrar("Resumen: RECIBE, PAGA y NETO por empresa...")
            df_resumen = construir_resumen(
                df_compensacion_empresa, df_pagos_suministrador,
                registrar=registrar,
            )

    registrar(f"Escribiendo {rutas['salida'].name}...")
    # TRA: la energia de Medidores tiene que repartirse entera entre
    # las dos hojas. Va antes de escribir: si no cuadra, la corrida
    # queda NO APROBADA y eso se escribe en el libro.
    # Solo se concilia si en esta corrida se recalculo alguna de las
    # dos hojas de calculo: si se pidio solo COMPENSACION_CENTRAL,
    # PRORRATA_RETIROS o el Resumen, Medidores ni se lee y no hay nada
    # nuevo que conciliar (antes eso terminaba en un TRA-010 falso).
    conciliacion = None
    if quiere_calculo:
        registrar("Conciliando energia Medidores -> E Costos + RE545...")
        # Y va dentro de un try: si la conciliacion revienta por algo
        # inesperado, lo unico que se pierde tiene que ser la conciliacion
        # -no todo lo calculado-. Antes un error aca dejaba la corrida sin
        # archivo y sin nada que revisar (el KeyError 'Energia_Positiva'
        # que reporto el usuario).
        try:
            conciliacion = conciliar_energia(
                df_medidores, df_ecostos_base, df_re545_base,
                registrar=registrar,
            )
        except Exception as error:  # noqa: BLE001 - se informa, no se tapa
            anotar(registrar, Alerta(
                "TRA-010", CRITICA, "Traspaso",
                f"No se pudo conciliar la energia: {type(error).__name__}: "
                f"{error}.",
                accion="se escribe igual el archivo, sin conciliacion",
                origen_control="CATALOGO TRA-010",
            ))
            conciliacion = {
                "conciliacion_completa": False,
                "error": f"{type(error).__name__}: {error}",
            }

    # cmg.xlsx ya no es una entrada de esta etapa: el CMg sale de la
    # hoja 'CMg' del consolidado, que si esta en el manifiesto.
    manifiesto = construir_manifiesto([
        ("Planilla de entradas", rutas["salida"]),
        # Centrales.xlsx solo si de verdad se abrio: lo normal es que
        # el maestro salga de la hoja "Centrales" de la misma planilla.
        ("Centrales",
         rutas["centrales"] if origen_centrales == "archivo" else None),
        ("Prorrata retiros", archivo_prorrata),
        ("11_ del mes anterior (ventana 0)", mes_anterior.archivo),
    ])

    # Todo por nombre: son trece tablas y el orden posicional ya se
    # presto una vez a confusion.
    escribir_pagos_bess(
        rutas["salida"],
        df_ecostos=df_ecostos,
        df_re545=df_re545,
        df_resumen_re545=df_resumen_re545,
        df_impacto_ecostos=df_impacto_ecostos,
        df_impacto_re545=df_impacto_re545,
        df_compensacion_detalle=df_compensacion_detalle,
        df_compensacion_central=df_compensacion_central,
        df_compensacion_empresa=df_compensacion_empresa,
        df_prorrata_retiros=df_prorrata_retiros,
        df_compensacion_cuarto=df_compensacion_cuarto,
        df_pagos_suministrador=df_pagos_suministrador,
        df_resumen=df_resumen,
        df_matriz_centrales=df_matriz_centrales,
        ruta_existente=rutas["salida"],
        hojas_regenerar=hojas_regenerar,
        registrar=registrar,
        registro=registro,
        manifiesto=manifiesto,
        conciliacion=conciliacion,
        periodo=periodo_medidores,
        ruta_control=rutas["control"],
        cuadros_mes_anterior=mes_anterior.a_escribir,
    )

    avanzar(100)
    registrar(f"Listo: {rutas['salida']}")

    for linea in registro.resumen(
        periodo=periodo_medidores,
        hojas_regeneradas=sorted(hojas_regenerar),
    ).split("\n"):
        registrar(linea)

    return rutas["salida"]
