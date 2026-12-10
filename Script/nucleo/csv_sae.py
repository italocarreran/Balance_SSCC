# -*- coding: utf-8 -*-
"""
El CSV de pagos que se sube: SAE_AAMM.csv.

Pedido del usuario (2026-11-04): "debe haber un boton final que genere
el siguiente documento" (SAE_2609.csv). Lo armaba la macro
C_Exporta_pagos.Generar_CSV_SAE de 11_PAGOS_BESS (ver
docs/Trazabilidad_11_PAGOS_BESS_2607_Definitivo.md); aca se replica:

  - lee 'Calculo E Costos' y 'Calculo RE545' (la macro: A Mes, B Dia,
    C Hora, E Minuto, F Bloque, G Configuracion y el pago en AZ de E
    Costos y CE de RE545; aca son las mismas columnas por su nombre:
    Mes, Dia, Hora, Minuto, Bloque horario, Configuracion y "Monto a
    compensar" de las dos hojas);
  - descarta los pagos en cero (|pago| <= 1e-7) y suma los dos pagos de
    un mismo Bloque + Configuracion;
  - Fecha_Hora = dia + (Hora - 1) horas + Minuto, como "dd-mm-aaaa hh:mm"
    (en la hoja la hora va 1..24; en el CSV, 00..23);
  - columnas Fecha_Hora, CONFIGURACION, Central (vacia), Pago (dos
    decimales con punto), Tipo_pago ("BESS"), Bloque_15min; ordenado por
    bloque y configuracion;
  - UTF-8 con BOM y fin de linea CRLF, igual que el archivo de la macro.

Lo que la macro anotaba en su hoja 'Verificacion_CSV' (fecha distinta
para un mismo bloque, saltos de hora y el total por configuracion) va
al registro de la corrida.
"""

from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

from .lector import abrir_excel, leer_excel
from .lectura import fila_de_encabezado
from .parametros import HOJA_CALCULO_ECOSTOS, HOJA_CALCULO_RE545
from .rutas import resolver_rutas, validar_aamm
from .unidades import sin_unidades
from .utiles import ErrorEntrada

ENCABEZADO_CSV = "Fecha_Hora,CONFIGURACION,Central,Pago,Tipo_pago,Bloque_15min"
TIPO_PAGO_SALIDA = "BESS"
EPS_CERO = 0.0000001

COLUMNA_PAGO = "Monto a compensar"
COLUMNAS_NECESARIAS = (
    "Mes", "Dia", "Hora", "Minuto", "Bloque horario", "Configuracion",
    COLUMNA_PAGO,
)

# Saltos entre cuartos seguidos de una configuracion, en minutos.
_SALTOS = {
    75: "Cambio hora +1 detectado",
    -45: "Cambio hora -1 detectado",
    0: "Fecha/hora duplicada",
}


def leer_hoja_calculo(ruta, nombre, libro=None):
    """
    Las columnas que usa el CSV de una hoja de calculo de la planilla,
    con sus nombres internos. La hoja se lee UNA vez (con su fila de
    encabezado buscada en las primeras filas, como el resto del programa).
    """

    try:
        crudo = leer_excel(libro if libro is not None else ruta,
                           sheet_name=nombre, header=None)
    except (FileNotFoundError, ValueError) as error:
        raise ErrorEntrada(
            f"Primero calcula la hoja '{nombre}' de {Path(ruta).name}."
        ) from error

    fila = fila_de_encabezado(crudo.head(4)) or 1
    nombres = [
        f"Unnamed: {i}" if pd.isna(v) else str(v)
        for i, v in enumerate(crudo.iloc[fila])
    ]
    df = sin_unidades(
        crudo.iloc[fila + 1:].set_axis(nombres, axis=1).reset_index(drop=True),
        nombre,
    )
    df = df.loc[:, ~df.columns.duplicated()]

    faltan = [c for c in COLUMNAS_NECESARIAS if c not in df.columns]
    if faltan:
        raise ErrorEntrada(
            f"La hoja '{nombre}' de {Path(ruta).name} no trae {faltan}: "
            f"vuelve a calcularla."
        )
    return df[list(COLUMNAS_NECESARIAS)]


def _pago_csv(valor):
    """Format$(valor, "0.00") con punto decimal."""

    return str(Decimal(repr(float(valor))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ))


def _valor_csv(texto):
    """CSVValue de la macro: entre comillas si trae coma, comilla o salto."""

    texto = str(texto).replace('"', '""')
    if any(c in texto for c in (",", '"', "\r", "\n")):
        return f'"{texto}"'
    return texto


def _acumular(df, nombre, anio, datos, verificaciones, mes_caso=None, antes=None):
    """
    AcumularHojaCSV: suma los pagos de la hoja en datos. Los cuartos del
    mes anterior (Bloque horario <= 0, ventana 0 completa) van a 'antes'
    si se da: no entran al CSV principal.
    """

    vacio_mes = df["Mes"].map(
        lambda v: str(v).strip() in ("", "nan", "None", "NaT")
    ).astype(bool)
    df = df.loc[~vacio_mes.to_numpy()]

    # ValorNumerico de la macro: vacio o texto que no es numero -> 0.
    pagos = pd.to_numeric(df[COLUMNA_PAGO], errors="coerce").fillna(0.0)

    filas = []
    for mes, dia, hora, minuto, bloque, config, pago in zip(
        df["Mes"], df["Dia"], df["Hora"], df["Minuto"],
        df["Bloque horario"], df["Configuracion"], pagos.tolist(),
    ):
        # Las filas del mes anterior (ventana 0 completa) traen su mes: en
        # enero, las de diciembre son del año anterior.
        anio_fila = anio - 1 if mes_caso == 1 and int(mes) == 12 else anio
        fecha = datetime(anio_fila, int(mes), int(dia)) + timedelta(
            hours=int(hora) - 1, minutes=int(minuto)
        )
        config = str(config).strip()
        bloque = int(bloque)
        filas.append((config, bloque, fecha))
        if abs(pago) <= EPS_CERO:
            continue
        texto_fecha = fecha.strftime("%d-%m-%Y %H:%M")
        clave = (bloque, config)
        destino = antes if (antes is not None and bloque <= 0) else datos
        if clave not in destino:
            destino[clave] = [texto_fecha, pago]
        else:
            destino[clave][1] += pago
            if destino[clave][0] != texto_fecha:
                verificaciones.append(
                    f"{nombre}: {config} bloque {bloque}: fecha distinta "
                    f"para el mismo bloque ({destino[clave][0]} / {texto_fecha})"
                )

    # Saltos de hora por configuracion, en el orden de los bloques.
    por_config = {}
    for config, bloque, fecha in filas:
        por_config.setdefault(config, []).append((bloque, fecha))
    for config in sorted(por_config):
        anterior = None
        for bloque, fecha in sorted(por_config[config]):
            if anterior is not None:
                minutos = int((fecha - anterior).total_seconds() // 60)
                if minutos != 15:
                    motivo = _SALTOS.get(minutos, "Salto inesperado")
                    verificaciones.append(
                        f"{nombre}: {config} bloque {bloque}: {motivo} "
                        f"({anterior:%d-%m-%Y %H:%M} -> {fecha:%d-%m-%Y %H:%M})"
                    )
            anterior = fecha


def construir_csv_sae(df_ecostos, df_re545, aamm, antes=None):
    """
    (texto del CSV, totales {configuracion: pago}, verificaciones).
    texto es None si todos los pagos quedan en cero.

    Con 'antes' (un dict), los cuartos del mes anterior de la ventana 0
    (Bloque horario <= 0) no van al CSV: quedan en 'antes' como
    {(bloque, configuracion): [fecha, pago]} para el CSV de la ventana
    del mes anterior (ver construir_csv_mes_anterior).
    """

    aamm = validar_aamm(aamm)
    anio = 2000 + int(aamm[:2])
    mes_caso = int(aamm[2:])
    datos, verificaciones = {}, []
    _acumular(df_ecostos, HOJA_CALCULO_ECOSTOS, anio, datos, verificaciones, mes_caso, antes)
    _acumular(df_re545, HOJA_CALCULO_RE545, anio, datos, verificaciones, mes_caso, antes)

    claves = sorted(
        datos,
        key=lambda c: f"{c[0]:06d}|{c[1]}|{TIPO_PAGO_SALIDA}".casefold(),
    )
    lineas = [ENCABEZADO_CSV]
    totales = {}
    for bloque, config in claves:
        texto_fecha, pago = datos[(bloque, config)]
        if abs(pago) <= EPS_CERO:
            continue
        lineas.append(",".join((
            _valor_csv(texto_fecha), _valor_csv(config), "",
            _pago_csv(pago), _valor_csv(TIPO_PAGO_SALIDA), str(bloque),
        )))
        totales[config] = totales.get(config, 0.0) + pago

    if len(lineas) == 1:
        return None, totales, verificaciones
    return "\r\n".join(lineas) + "\r\n", totales, verificaciones


# ============================================================
# VENTANA 0: LOS CUARTOS DEL MES ANTERIOR, YA PRORRATEADOS
# ============================================================
#
# Pedido del usuario (2026-12-10): el pago de los cuartos del mes anterior
# (el 31-10 desde las 10:00 en noviembre) no va en SAE_AAMM.csv: el
# programa de prorrateo cruza por cuarto con la prorrata de retiros del
# mes y esos cuartos no estan ahi. Van en otro archivo, ya repartidos
# entre los suministradores con la prorrata del mes anterior (la del
# Cuadro N° 2 de PRORRATA_RETIROS del 11_ anterior), y con la clave del
# mes de facturacion (Clave_Anio_Mes = AAMM del caso).

ENCABEZADO_CSV_ANTERIOR = (
    "Clave_Anio_Mes,Fecha_Hora,Bloque_15min,Bloque_15min_mes_anterior,"
    "CONFIGURACION,Suministrador,Prorrata,Pago,Tipo_pago"
)
DECIMALES_ANTERIOR = 6


def nombre_csv_mes_anterior(aamm):
    return f"SAE_{aamm}_ventana_mes_anterior.csv"


def construir_csv_mes_anterior(antes, df_prorrata, aamm, desfase):
    """
    Reparte cada (bloque, configuracion) de 'antes' entre los
    suministradores de su cuarto segun la prorrata (por peso: se divide
    por la suma del cuarto, como en PRORRATA_RETIROS).

    df_prorrata: Cuarto de Hora (corrido, <= 0), Suministrador, Prorrata.
    desfase: el ultimo cuarto del mes anterior (Bloque_15min + desfase es
    su numero en ese mes).

    Devuelve (texto, totales {configuracion: pago repartido},
    sin_prorrata {(bloque, configuracion): pago que no se pudo repartir}).
    """

    from .prorrata_retiros import COL_CUARTO, COL_PRORRATA, COL_SUMINISTRADOR

    aamm = validar_aamm(aamm)
    pesos = {}
    if df_prorrata is not None and len(df_prorrata):
        tabla = df_prorrata.copy()
        tabla[COL_PRORRATA] = pd.to_numeric(tabla[COL_PRORRATA], errors="coerce").fillna(0.0)
        tabla = tabla.groupby([COL_CUARTO, COL_SUMINISTRADOR], as_index=False)[COL_PRORRATA].sum()
        suma = tabla.groupby(COL_CUARTO)[COL_PRORRATA].transform("sum")
        tabla = tabla[(suma != 0) & (tabla[COL_PRORRATA] != 0)]
        tabla["peso"] = tabla[COL_PRORRATA] / suma[tabla.index]
        for cuarto, grupo in tabla.groupby(COL_CUARTO):
            pesos[int(cuarto)] = list(zip(grupo[COL_SUMINISTRADOR], grupo[COL_PRORRATA], grupo["peso"]))

    lineas = [ENCABEZADO_CSV_ANTERIOR]
    totales, sin_prorrata = {}, {}
    for bloque, config in sorted(antes, key=lambda c: (c[0], c[1].casefold())):
        texto_fecha, pago = antes[(bloque, config)]
        if abs(pago) <= EPS_CERO:
            continue
        if bloque not in pesos:
            sin_prorrata[(bloque, config)] = pago
            continue
        for suministrador, prorrata, peso in pesos[bloque]:
            parte = pago * peso
            lineas.append(",".join((
                aamm, _valor_csv(texto_fecha), str(bloque), str(bloque + desfase),
                _valor_csv(config), _valor_csv(suministrador),
                repr(float(prorrata)), f"{parte:.{DECIMALES_ANTERIOR}f}",
                _valor_csv(TIPO_PAGO_SALIDA),
            )))
            totales[config] = totales.get(config, 0.0) + parte

    texto = "\r\n".join(lineas) + "\r\n" if len(lineas) > 1 else None
    return texto, totales, sin_prorrata


ENCABEZADO_CSV_RETIROS = (
    "Clave_Anio_Mes,nombre_barra,tension,nombre_barra_cmg,Suministrador,"
    "Retiro,clave,Tipo_pago,Tipo_ret,pago"
)
_CLAVES_RETIRO = ("nombre_barra", "tension", "nombre_barra_cmg",
                  "Suministrador", "Retiro", "clave", "Tipo_ret")


def nombre_csv_retiros_anterior(aamm):
    return f"SAE_{aamm}_ventana_mes_anterior_retiros.csv"


def prorrata_por_suministrador(df_retiros, desfase):
    """
    (Cuarto de Hora corrido, Suministrador, Prorrata) desde el parquet:
    Medida_kWh del suministrador / la del cuarto, como el paso 01 del
    prorrateo (su prorrata_sum).
    """

    from .prorrata_retiros import COL_CUARTO, COL_PRORRATA, COL_SUMINISTRADOR

    suma = df_retiros.groupby(["Cuarto de Hora", "Suministrador"], as_index=False)["Medida_kWh"].sum()
    total = suma.groupby("Cuarto de Hora")["Medida_kWh"].transform("sum")
    return pd.DataFrame({
        COL_CUARTO: suma["Cuarto de Hora"].astype(int) - int(desfase),
        COL_SUMINISTRADOR: suma["Suministrador"].astype(str),
        COL_PRORRATA: (suma["Medida_kWh"] / total.where(total != 0)).fillna(0.0),
    })


def construir_csv_retiros_anterior(antes, df_retiros, aamm, desfase):
    """
    PAGO_RETIRO de los cuartos del mes anterior, como el paso 01 del
    prorrateo: pago(retiro) = suma por cuarto de Prorrata(fila) x pago del
    cuarto (todas las configuraciones), con Clave_Anio_Mes = AAMM.
    Devuelve (texto, total).
    """

    aamm = validar_aamm(aamm)
    por_cuarto = {}
    for (bloque, _config), (_fecha, pago) in antes.items():
        por_cuarto[bloque + int(desfase)] = por_cuarto.get(bloque + int(desfase), 0.0) + pago
    df = df_retiros[df_retiros["Cuarto de Hora"].isin(list(por_cuarto))].copy()
    df["pago"] = df["Prorrata"] * df["Cuarto de Hora"].map(por_cuarto)
    claves = list(_CLAVES_RETIRO)
    for c in claves:
        df[c] = df[c].astype("string").fillna("")
    agrupado = df.groupby(claves, as_index=False, sort=True)["pago"].sum()
    agrupado = agrupado[agrupado["pago"].abs() > EPS_CERO]
    lineas = [ENCABEZADO_CSV_RETIROS]
    for fila in agrupado.itertuples(index=False):
        lineas.append(",".join((
            aamm, _valor_csv(fila.nombre_barra), _valor_csv(fila.tension),
            _valor_csv(fila.nombre_barra_cmg), _valor_csv(fila.Suministrador),
            _valor_csv(fila.Retiro), _valor_csv(fila.clave),
            _valor_csv(TIPO_PAGO_SALIDA), _valor_csv(fila.Tipo_ret),
            f"{fila.pago:.{DECIMALES_ANTERIOR}f}",
        )))
    texto = "\r\n".join(lineas) + "\r\n" if len(lineas) > 1 else None
    return texto, float(agrupado["pago"].sum())


def _escribir_mes_anterior(rutas, aamm, antes, registrar):
    """
    Los dos CSV de la ventana del mes anterior (por suministrador y por
    medidor), desde el parquet de retiros de ese mes en 'Mes anterior/'.
    Devuelve sus rutas (o () si no hay pagos del mes anterior).
    """

    from . import ventana_anterior
    from .rutas import (
        buscar_11_anterior, buscar_retiros_anterior, nombre_retiros_anterior,
        periodo_desde_aamm,
    )

    destino = rutas["csv_sae"].with_name(nombre_csv_mes_anterior(aamm))
    destino_ret = rutas["csv_sae"].with_name(nombre_csv_retiros_anterior(aamm))
    con_pago = {k: v for k, v in antes.items() if abs(v[1]) > EPS_CERO}
    if not con_pago:
        for viejo in (destino, destino_ret):
            if viejo.exists():
                viejo.unlink()
        return ()

    total = sum(v[1] for v in con_pago.values())
    anio, mes = periodo_desde_aamm(aamm)
    ruta_ret = buscar_retiros_anterior(rutas["mes_anterior_dir"], anio, mes)
    if ruta_ret is None:
        raise ErrorEntrada(
            f"La ventana 0 tiene {len(con_pago):,} pago(s) del mes anterior "
            f"(total {total:,.2f}) y para repartirlos por medidor hace falta "
            f"{nombre_retiros_anterior(anio, mes)} en 'Mes anterior/' (boton "
            "Traer de su fila). Traelo y vuelve a generar el CSV."
        )
    # El numero de los cuartos en ese mes: el ultimo cuarto del 11_
    # anterior; sin el, el del calendario.
    ruta_11 = buscar_11_anterior(rutas["mes_anterior_dir"], anio, mes)
    a, m = ventana_anterior.anterior(anio, mes)
    desfase = (ventana_anterior.desfase_cuartos(ruta_11) if ruta_11
               else ventana_anterior.cuartos_del_calendario(a, m))
    if ruta_11:
        ventana_anterior.revisar_calendario(ruta_11, a, m, desfase, registrar, etapa="CSV SAE")

    registrar(f"  leyendo {ruta_ret.name} (cuartos de la ventana 0)...")
    pedidos = {bloque + desfase for bloque, _ in con_pago}
    df_ret = ventana_anterior.leer_retiros_anterior(ruta_ret, pedidos)
    claves = set(df_ret["Clave_Anio_Mes"].astype(str).str.strip())
    aamm_a = f"{a % 100:02d}{m:02d}"
    if claves - {aamm_a}:
        raise ErrorEntrada(f"{ruta_ret.name} no es de {aamm_a}: trae {sorted(claves)}.")

    df_prorrata = prorrata_por_suministrador(df_ret, desfase)
    texto, totales, sin_prorrata = construir_csv_mes_anterior(
        con_pago, df_prorrata, aamm, desfase,
    )
    if sin_prorrata:
        perdido = sum(sin_prorrata.values())
        muestra = ", ".join(f"{c} bloque {b}" for b, c in sorted(sin_prorrata)[:5])
        raise ErrorEntrada(
            f"{len(sin_prorrata):,} pago(s) del mes anterior (total "
            f"{perdido:,.2f}) no tienen retiros en {ruta_ret.name} "
            f"({muestra}{'...' if len(sin_prorrata) > 5 else ''})."
        )
    texto_ret, total_ret = construir_csv_retiros_anterior(con_pago, df_ret, aamm, desfase)
    if texto_ret is None:
        raise ErrorEntrada(
            f"{ruta_ret.name} no reparte por medidor los pagos del mes anterior "
            "(su columna Prorrata da 0 en esos cuartos)."
        )
    for ruta, contenido in ((destino, texto), (destino_ret, texto_ret)):
        with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
            archivo.write(contenido)
    repartido = sum(totales.values())
    registrar(
        f"  ventana 0, cuartos del mes anterior: {total:,.2f} repartido(s) con "
        f"{ruta_ret.name}: por suministrador {repartido:,.2f} -> {destino.name}; "
        f"por medidor {total_ret:,.2f} -> {destino_ret.name}"
    )
    if abs(total_ret - total) > max(1.0, abs(total)) * 1e-6:
        registrar(
            f"  [AVISO] por medidor suma {total_ret:,.2f} y no {total:,.2f}: la "
            "columna Prorrata del parquet no suma 1 en algun cuarto (el prorrateo "
            "del mes hace lo mismo)."
        )
    return destino, destino_ret


def generar_csv_sae(carpeta_base, aamm, registrar=print, progreso=None):
    """
    Escribe <caso>/SAE_AAMM.csv desde las hojas de calculo de
    11_PAGOS_BESS_AAMM.xlsx. Devuelve la ruta.
    """

    aamm = validar_aamm(aamm)
    rutas = resolver_rutas(carpeta_base, aamm)
    if not rutas["salida"].is_file():
        raise ErrorEntrada(
            f"No esta {rutas['salida'].name}: primero calcula la planilla."
        )

    registrar(f"Leyendo las hojas de calculo de {rutas['salida'].name}...")
    with abrir_excel(rutas["salida"]) as libro:
        df_ecostos = leer_hoja_calculo(rutas["salida"], HOJA_CALCULO_ECOSTOS, libro)
        df_re545 = leer_hoja_calculo(rutas["salida"], HOJA_CALCULO_RE545, libro)
    if progreso:
        progreso(50)

    antes = {}
    texto, totales, verificaciones = construir_csv_sae(
        df_ecostos, df_re545, aamm, antes=antes,
    )

    saltos = [v for v in verificaciones if "Cambio hora" in v]
    otros = [v for v in verificaciones if "Cambio hora" not in v]
    if saltos:
        registrar(
            f"  cambio de hora: {len(saltos)} salto(s) de hora esperados "
            f"(uno por configuracion y hoja)"
        )
    for aviso in otros[:20]:
        registrar(f"  [AVISO] {aviso}")
    if len(otros) > 20:
        registrar(f"  [AVISO] ... y {len(otros) - 20} mas")

    if texto is None:
        raise ErrorEntrada(
            "Luego de consolidar, todos los pagos quedaron en cero: no se "
            "genero el CSV."
        )

    # Antes que el principal: si el del mes anterior no se puede armar, no
    # queda un SAE_AAMM.csv sin esos pagos que parezca completo.
    _escribir_mes_anterior(rutas, aamm, antes, registrar)

    destino = rutas["csv_sae"]
    with open(destino, "w", encoding="utf-8-sig", newline="") as archivo:
        archivo.write(texto)

    registrar("  total pagado por configuracion:")
    for config in sorted(totales, key=str.casefold):
        registrar(f"    {config}: {totales[config]:,.2f}")
    registrar(f"    TOTAL GENERAL: {sum(totales.values()):,.2f}")
    registrar(f"Listo: {texto.count(chr(10)) - 1:,} fila(s) en {destino}")
    if progreso:
        progreso(100)
    return destino
