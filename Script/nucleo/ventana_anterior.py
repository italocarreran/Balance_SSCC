# -*- coding: utf-8 -*-
"""
La ventana 0 completa, con la ultima ventana del mes anterior.

Pedido del usuario (2026-12-09): "para noviembre tiene que tomar la
ultima ventana de octubre y dejar pendiente la ultima ventana de
noviembre", y despues: "sacar el FMA, el FD, el SoC y todo lo demas del
otro lado [...] que lo unico que tenga que tomar el codigo sea el ultimo
archivo 11". Desde PRIMER_MES_VENTANA_0_COMPLETA, la ultima ventana del
mes anterior (que alla quedo pendiente, VENTANA_FINAL_PENDIENTE) se paga
completa como ventana 0 del mes.

Todo sale del 11_PAGOS_BESS del mes anterior (su Definitivo), copiado en
<BESS>/Mes anterior/ (boton "Traer"). Ese libro ya trae todo lo de esa
ventana aunque alla no se pagara: Medidores (energia y SoC) con sus filas,
la oferta completa por dia (Cuadro N° 2 de Ofertas SSCC, con el ultimo
dia), CMg, Subastas, FD y FMA del mes entero, y la prorrata de retiros
(Cuadro N° 2 de PRORRATA_RETIROS) de todos sus cuartos.

COMO ENTRA EN EL CALCULO: esas filas se agregan al principio de cada
central como ventana 0, y lo que se busca en las demas hojas se agrega a
esas hojas. Para que nada choque con las horas del mes, sus horas y
cuartos del mes se corren hacia atras: la ultima hora del mes anterior
queda en Hora Mes 0, la anterior en -1, ..., y lo mismo con los cuartos
(Cuarto de Hora / Bloque horario: el ultimo en 0). Año, Mes, Dia y Hora
quedan los de verdad (31-10 de 10 a 24 en noviembre). Asi se cruzan
solas con el CMg (barra + cuarto), las Subastas (central + Hora_mes), el
FD (Hora Mes + unidad), el FMA (fecha y hora) y la prorrata (cuarto).

La plata de esos cuartos se reparte con la prorrata del mes anterior
(decision del usuario, 2026-12-09).
"""

from pathlib import Path

import calendar

import pandas as pd

from .parametros import (
    HOJA_PRORRATA_RETIROS, INICIO_VENTANA, PRIMER_MES_VENTANA_0_COMPLETA,
)
from .utiles import ErrorEntrada, _texto_seguro

ID_ALERTA_CALENDARIO = "VAN-001"


TITULO_PRORRATA_DETALLE = "Cuadro N° 2 — reparto del monto del cuarto según la prorrata"

# Holgura para quedarse con el ultimo dia en las tablas que se buscan
# (25 horas: el dia del cambio de hora de abril).
_HORAS_ULTIMO_DIA = 25


def aplica(anio, mes):
    """True si la ventana 0 del mes es la ultima ventana del mes anterior."""

    return anio is not None and mes is not None and (anio, mes) >= PRIMER_MES_VENTANA_0_COMPLETA


def anterior(anio, mes):
    return (anio - 1, 12) if mes == 1 else (anio, mes - 1)


def ultimo_dia_anterior(anio, mes):
    return calendar.monthrange(*anterior(anio, mes))[1]


# ============================================================
# OFERTAS (para la hoja Ofertas SSCC)
# ============================================================

def leer_ofertas_anterior(ruta_11, anio, mes, registrar=print):
    """
    De la hoja Ofertas SSCC del 11_ anterior: (ofertas_dia, por_hora).

      ofertas_dia {central en mayusculas: 0/1} oferta completa del
                  ultimo dia del mes anterior (Cuadro N° 2);
      por_hora    las filas del Cuadro N° 1 de ese dia desde
                  INICIO_VENTANA, con Ventana 0 (None si el libro no
                  trae el Cuadro N° 1).
    """

    from .ofertas_sscc import (
        COLUMNAS_POR_HORA, leer_ofertas_sscc_consolidado,
        leer_ofertas_por_hora_consolidado,
    )
    from .parametros import COLUMNA_CENTRAL

    ruta_11 = Path(ruta_11)
    ultimo = ultimo_dia_anterior(anio, mes)
    df_wxy, _ = leer_ofertas_sscc_consolidado(
        ruta_11, registrar=lambda *_a, **_k: None
    )
    # La central ya homologada (columna Central); un libro de antes sin
    # ella, por el nombre de ofertas tal cual.
    centrales = (
        df_wxy[COLUMNA_CENTRAL] if COLUMNA_CENTRAL in df_wxy.columns else df_wxy["Nombre"]
    ).map(_texto_seguro)
    ofertas = {}
    for central, dia, oferta in zip(
        centrales, df_wxy["Dia"], df_wxy["Oferta completa"],
    ):
        if central and pd.notna(dia) and int(dia) == ultimo:
            ofertas.setdefault(
                central.strip().upper(), 1 if pd.notna(oferta) and int(oferta) == 1 else 0
            )
    if not ofertas:
        raise ErrorEntrada(
            f"La hoja Ofertas SSCC de {ruta_11.name} no trae el dia {ultimo} "
            f"(el ultimo del mes anterior)."
        )

    a, m = anterior(anio, mes)
    por_hora = leer_ofertas_por_hora_consolidado(ruta_11)
    if por_hora is not None:
        # Ese libro trae al principio SU ventana 0, con el ultimo dia de su
        # mes anterior: el 31-07 en el de agosto, con el mismo numero de
        # dia que el 31-08. Se queda con las de su propio mes (por el Mes;
        # en un libro de antes del Mes, las que no son de la ventana 0).
        dia = pd.to_numeric(por_hora["Dia"], errors="coerce")
        hora = pd.to_numeric(por_hora["Hora"], errors="coerce")
        mes_fila = pd.to_numeric(por_hora["Mes"], errors="coerce")
        propio = mes_fila.eq(m) | (
            mes_fila.isna() & pd.to_numeric(por_hora["Ventana"], errors="coerce").ne(0)
        )
        por_hora = por_hora[propio & (dia == ultimo) & (hora >= INICIO_VENTANA)].copy()
        por_hora["Mes"] = m
        por_hora["Ventana"] = 0
        por_hora = por_hora[list(COLUMNAS_POR_HORA)].reset_index(drop=True)

    registrar(
        f"  Ventana 0 = ultima ventana de {a}-{m:02d} ({ruta_11.name}): oferta "
        f"completa el dia {ultimo} en {sum(ofertas.values())} de "
        f"{len(ofertas)} central(es)."
    )
    return ofertas, por_hora


# ============================================================
# EL CALCULO (Calculo E Costos y Calculo RE545)
# ============================================================

class VentanaAnterior:
    """
    Lo del 11_ anterior que entra en el calculo del mes, ya corrido al
    "dia 0" (ver el docstring del modulo).
    """

    def __init__(self, ruta, desfase_horas, desfase_cuartos, medidores,
                 wxy, cmg, subastas, fd_csf, fd_cpf, tablas_fma):
        self.ruta = Path(ruta)
        self.desfase_horas = desfase_horas
        self.desfase_cuartos = desfase_cuartos
        self.medidores = medidores
        self.wxy = wxy
        self.cmg = cmg
        self.subastas = subastas
        self.fd_csf = fd_csf
        self.fd_cpf = fd_cpf
        self.tablas_fma = tablas_fma


def _desfases(df_medidores):
    """(horas, cuartos) del mes anterior: su ultima Hora Mes y su ultimo cuarto."""

    horas = pd.to_numeric(df_medidores["Hora Mes"], errors="coerce").max()
    cuartos = pd.to_numeric(df_medidores["Cuarto de Hora"], errors="coerce").max()
    if pd.isna(horas) or pd.isna(cuartos):
        raise ErrorEntrada("La hoja Medidores del 11_ anterior no trae Hora Mes / Cuarto de Hora.")
    return int(horas), int(cuartos)


def cuartos_del_calendario(anio, mes):
    """Cuartos que tiene el mes segun el calendario (con cambio de hora)."""

    from .cambio_hora import horas_del_dia

    ultimo = calendar.monthrange(anio, mes)[1]
    return 4 * sum(len(horas_del_dia(anio, mes, d)) for d in range(1, ultimo + 1))


def revisar_calendario(ruta_11, anio, mes, cuartos, registrar=print, etapa="Ventana 0"):
    """
    VAN-001: el ultimo cuarto de Medidores del 11_ anterior (anio, mes)
    tiene que ser el numero de cuartos del mes segun el calendario. Si
    no, los cuartos corridos (CMg, prorrata) y las horas (Subastas, FD)
    pueden quedar mal alineados. Devuelve True si cuadra.
    """

    from .alertas import ALTA, Alerta, anotar

    esperado = cuartos_del_calendario(anio, mes)
    if int(cuartos) == esperado:
        return True
    anotar(registrar, Alerta(
        ID_ALERTA_CALENDARIO, ALTA, etapa,
        f"El 11_ anterior ({Path(ruta_11).name}) termina en el cuarto "
        f"{int(cuartos)} y {anio}-{mes:02d} tiene {esperado} cuartos: la "
        f"ventana 0 se corre con {int(cuartos)} y CMg, Subastas, FD y "
        f"prorrata pueden quedar desalineados.",
        valor_encontrado=int(cuartos), valor_esperado=esperado,
        accion="Revisar que el 11_ del mes anterior sea el Definitivo completo "
               "(hoja Medidores hasta el ultimo cuarto del mes).",
        archivo=Path(ruta_11).name, hoja="Medidores",
        origen_control="Control nuevo VAN-001",
    ))
    return False


def corrido(valor, desfase):
    """
    El numero (hora o cuarto) de una fila del mes anterior en este mes:
    espejo de los del mes, que van de 1 en adelante, los del mes anterior
    van de -1 para atras, sin cero (pedido del usuario 2026-12-10: "si
    toma el cero es dificil saber si ese bloque cero es de nov o oct").
    'desfase' es el ultimo numero del mes anterior: ese queda en -1.
    """

    return valor - (desfase + 1)


def renumerar_de_antes(*hojas, registrar=print, que="Calculo E Costos / Calculo RE545"):
    """
    Hojas calculadas antes del 2026-12-10 (6) numeraban el mes anterior de
    -59 a 0; ahora va de -60 a -1, sin cero. El calculo de cada cuarto es el
    mismo (solo cambia la etiqueta), asi que no hay que recalcularlas: si
    traen el bloque 0, sus Bloque horario <= 0 se corren en 1 (copias; las
    hojas originales no se tocan). Devuelve las hojas en el mismo orden.
    """

    con_bloque = [df for df in hojas if df is not None and "Bloque horario" in df.columns]
    previos = set()
    for df in con_bloque:
        q = pd.to_numeric(df["Bloque horario"], errors="coerce")
        previos.update(int(v) for v in q[q <= 0].dropna().unique())
    if 0 not in previos:
        return hojas
    registrar(
        f"  {que}: el mes anterior viene con la numeracion de antes "
        f"({min(previos)} a 0); se toma como {min(previos) - 1} a -1."
    )
    salida = []
    for df in hojas:
        if df is None or "Bloque horario" not in df.columns:
            salida.append(df)
            continue
        df = df.copy()
        q = pd.to_numeric(df["Bloque horario"], errors="coerce")
        df["Bloque horario"] = q.where(~(q <= 0), q - 1)
        salida.append(df)
    return tuple(salida)


def sin_correr(valor, desfase):
    """El numero de esa fila en el mes anterior (lo contrario de corrido)."""

    return valor + desfase + 1


def _correr(serie, desfase):
    return corrido(pd.to_numeric(serie, errors="coerce"), desfase)


def _correr_fd(df_fd, desfase):
    """Las dos columnas 'Hora Mes' del bloque (se repite el nombre) y el id."""

    from .hojas_entrada import _id_fd

    if df_fd is None or df_fd.empty:
        return df_fd
    df = df_fd.copy()
    posiciones = [i for i, c in enumerate(df.columns) if c == "Hora Mes"]
    if not posiciones:
        return df
    hora = _correr(df.iloc[:, posiciones[0]], desfase)
    for i in posiciones:
        df.iloc[:, i] = _correr(df.iloc[:, i], desfase)
    if "id" in df.columns and "Unidad" in df.columns:
        df["id"] = _id_fd(hora, df["Unidad"])
    return df[hora >= -_HORAS_ULTIMO_DIA].reset_index(drop=True)


def leer_ventana_anterior(ruta_11, anio, mes, registrar=print,
                          quiere_fd=True, quiere_fma=True):
    """
    Lee del 11_ anterior las filas de su ultima ventana y lo que el
    calculo busca para ellas. Devuelve una VentanaAnterior.
    """

    from .proceso import _leer_entradas_del_consolidado

    ruta_11 = Path(ruta_11)
    a, m = anterior(anio, mes)
    ultimo = ultimo_dia_anterior(anio, mes)
    registrar(
        f"Ventana 0 completa: leyendo la ultima ventana de {a}-{m:02d} "
        f"de {ruta_11.name}..."
    )
    silencio = lambda *_a, **_k: None  # noqa: E731
    (
        df_medidores, df_wxy, _, df_cmg, df_subastas,
        df_fd_csf, df_fd_cpf, _, tablas_fma,
    ) = _leer_entradas_del_consolidado(
        ruta_11, quiere_fd, silencio, quiere_fma=quiere_fma,
    )

    meses = set(pd.to_numeric(df_medidores["Mes"], errors="coerce").dropna().astype(int))
    if meses and meses != {m}:
        raise ErrorEntrada(
            f"{ruta_11.name} no es de {a}-{m:02d}: su hoja Medidores trae "
            f"el/los mes(es) {sorted(meses)}."
        )

    horas, cuartos = _desfases(df_medidores)
    revisar_calendario(ruta_11, a, m, cuartos, registrar)
    # La ultima ventana: el ultimo dia desde la hora de inicio (de cada
    # central). Su numero (30 o 31) solo se informa.
    dia = pd.to_numeric(df_medidores["Dia"], errors="coerce")
    hora = pd.to_numeric(df_medidores["Hora"], errors="coerce")
    del_mes = pd.to_numeric(df_medidores["Mes"], errors="coerce") == m
    filas = df_medidores[del_mes & (dia == ultimo) & (hora >= INICIO_VENTANA)].copy()
    if filas.empty:
        raise ErrorEntrada(
            f"La hoja Medidores de {ruta_11.name} no trae el dia {ultimo} "
            f"desde las {INICIO_VENTANA}:00 (la ultima ventana del mes)."
        )
    ultima = pd.to_numeric(filas["Ventana"], errors="coerce").max()
    filas["Hora Mes"] = _correr(filas["Hora Mes"], horas)
    filas["Cuarto de Hora"] = _correr(filas["Cuarto de Hora"], cuartos)
    filas["Ventana"] = 0
    filas["Copia_Ventana"] = 0
    filas = filas.reset_index(drop=True)

    dia_wxy = pd.to_numeric(df_wxy["Dia"], errors="coerce")
    wxy = df_wxy[dia_wxy == ultimo].reset_index(drop=True)

    cmg = df_cmg.copy()
    columna_cuarto = cmg.columns[7]
    cmg[columna_cuarto] = _correr(cmg[columna_cuarto], cuartos)
    cmg = cmg[cmg[columna_cuarto] >= -4 * _HORAS_ULTIMO_DIA].reset_index(drop=True)

    subastas = df_subastas.copy()
    subastas["Hora_mes"] = _correr(subastas["Hora_mes"], horas)
    subastas = subastas[subastas["Hora_mes"] >= -_HORAS_ULTIMO_DIA].reset_index(drop=True)

    fma = None
    if tablas_fma is not None:
        fma = {}
        for clave, tabla in tablas_fma.items():
            if tabla is None or not {"Mes", "Dia"} <= set(tabla.columns):
                fma[clave] = None
                continue
            fma[clave] = tabla[
                (pd.to_numeric(tabla["Mes"], errors="coerce") == m)
                & (pd.to_numeric(tabla["Dia"], errors="coerce") == ultimo)
            ].reset_index(drop=True)

    registrar(
        f"  {len(filas):,} fila(s) de Medidores ({filas['clave'].nunique()} "
        f"central(es)), ventana {ultima:g} del {ultimo}-{m:02d}: entran como "
        f"ventana 0 (Hora Mes {int(filas['Hora Mes'].min())} a "
        f"{int(filas['Hora Mes'].max())})."
    )
    return VentanaAnterior(
        ruta_11, horas, cuartos, filas, wxy, cmg, subastas,
        _correr_fd(df_fd_csf, horas), _correr_fd(df_fd_cpf, horas), fma,
    )


def _juntar(antes, actual):
    if antes is None or len(antes) == 0:
        return actual
    if actual is None:
        return antes
    return pd.concat([antes, actual], ignore_index=True)


def unir_medidores(df_actual, df_antes, registrar=print):
    """
    Medidores del mes con las filas de la ventana anterior al principio de
    cada central (orden central + cuarto, como siempre). Las centrales que
    no estan en el mes no entran (se avisa).
    """

    claves = set(df_actual["clave"])
    fuera = sorted(set(df_antes["clave"]) - claves)
    if fuera:
        registrar(
            f"  [AVISO] {len(fuera)} central(es) del mes anterior no estan en "
            f"Medidores de este mes; su ultima ventana no entra: {', '.join(map(str, fuera))}"
        )
    antes = df_antes[df_antes["clave"].isin(claves)]
    columnas = list(df_actual.columns)
    antes = antes.reindex(columns=columnas)
    unido = pd.concat([antes, df_actual], ignore_index=True)
    orden = pd.to_numeric(unido["Cuarto de Hora"], errors="coerce")
    unido = (
        unido.assign(_orden=orden)
        .sort_values(["clave", "_orden"], kind="stable")
        .drop(columns="_orden")
        .reset_index(drop=True)
    )
    return unido


def unir_entradas(ventana, df_cmg, df_subastas, df_fd_csf, df_fd_cpf, tablas_fma):
    """Las tablas que se buscan, con lo del ultimo dia del mes anterior."""

    fma = tablas_fma
    if tablas_fma is not None and ventana.tablas_fma is not None:
        fma = {
            clave: _juntar(ventana.tablas_fma.get(clave), tabla)
            for clave, tabla in tablas_fma.items()
        }
    return (
        _juntar(ventana.cmg, df_cmg),
        _juntar(ventana.subastas, df_subastas),
        _juntar(ventana.fd_csf, df_fd_csf) if df_fd_csf is not None else None,
        _juntar(ventana.fd_cpf, df_fd_cpf) if df_fd_cpf is not None else None,
        fma,
    )


# ============================================================
# PRORRATA DE RETIROS
# ============================================================

_DESFASES = {}


def desfase_cuartos(ruta_11):
    """El ultimo Cuarto de Hora de Medidores del 11_ anterior (con memoria)."""

    from .lector import leer_excel  # noqa: F401
    from .lectura import leer_hoja_con_fila_vacia

    ruta_11 = Path(ruta_11)
    estado = ruta_11.stat()
    clave = (str(ruta_11), estado.st_mtime, estado.st_size)
    if clave not in _DESFASES:
        df = leer_hoja_con_fila_vacia(ruta_11, "Medidores")
        _DESFASES[clave] = _desfases(df)[1]
    return _DESFASES[clave]


def _ya_avisado(registrar, ruta_11):
    alertas = getattr(registrar, "alertas", None) or []
    return any(
        a.id_alerta == ID_ALERTA_CALENDARIO and a.archivo == Path(ruta_11).name
        for a in alertas
    )


def leer_prorrata_anterior(ruta_11, cuartos_pedidos, registrar=print,
                           anio=None, mes=None):
    """
    La prorrata (cuarto, suministrador, peso) del 11_ anterior para los
    cuartos 'cuartos_pedidos' (ya corridos: <= 0), con el cuarto corrido.
    Sale del Cuadro N° 2 de su hoja PRORRATA_RETIROS.
    """

    from .lector import leer_excel
    from .lectura import leer_tabla_bajo_titulo
    from .prorrata_retiros import COL_CUARTO, COL_PRORRATA, COL_SUMINISTRADOR

    ruta_11 = Path(ruta_11)
    try:
        crudo = leer_excel(ruta_11, sheet_name=HOJA_PRORRATA_RETIROS, header=None)
    except ValueError as error:
        raise ErrorEntrada(
            f"{ruta_11.name} no tiene la hoja {HOJA_PRORRATA_RETIROS}: sin ella "
            f"no se puede repartir la ventana 0."
        ) from error

    posicion = None
    for fila in range(min(5, crudo.shape[0])):
        for col in range(crudo.shape[1]):
            if _texto_seguro(crudo.iloc[fila, col]) == TITULO_PRORRATA_DETALLE:
                posicion = (fila, col)
                break
        if posicion:
            break
    if posicion is None:
        raise ErrorEntrada(
            f"La hoja {HOJA_PRORRATA_RETIROS} de {ruta_11.name} no trae el "
            f"'{TITULO_PRORRATA_DETALLE}'."
        )
    fila, col = posicion
    ancho = 0
    while col + ancho < crudo.shape[1] and _texto_seguro(crudo.iloc[fila + 1, col + ancho]):
        ancho += 1
    tabla = leer_tabla_bajo_titulo(
        ruta_11, HOJA_PRORRATA_RETIROS, crudo, col, ancho, fila_titulo=fila
    )

    desfase = desfase_cuartos(ruta_11)
    if anio is not None and mes is not None and not _ya_avisado(registrar, ruta_11):
        revisar_calendario(ruta_11, *anterior(anio, mes), desfase, registrar,
                           etapa="Prorrata ventana 0")
    propio = pd.to_numeric(tabla[COL_CUARTO], errors="coerce")
    # Ese libro trae tambien los cuartos <= 0 de SU ventana 0 (del mes de
    # antes): solo cuentan los de su propio mes (> 0).
    cuarto = corrido(propio.where(propio > 0), desfase)
    pedidos = set(int(q) for q in cuartos_pedidos)
    elegidas = cuarto.isin(pedidos)
    df = pd.DataFrame({
        COL_CUARTO: cuarto[elegidas].astype(int),
        COL_SUMINISTRADOR: tabla.loc[elegidas, COL_SUMINISTRADOR].fillna("").astype(str).str.strip(),
        COL_PRORRATA: pd.to_numeric(tabla.loc[elegidas, COL_PRORRATA], errors="coerce").fillna(0.0),
    }).reset_index(drop=True)
    faltan = pedidos - set(df[COL_CUARTO])
    registrar(
        f"  Prorrata de la ventana 0 desde {ruta_11.name}: {df[COL_CUARTO].nunique()} "
        f"cuarto(s) del mes anterior"
        + (f"; {len(faltan)} sin prorrata alla." if faltan else ".")
    )
    return df


# ============================================================
# RETIROS Y PRORRATA POR MEDIDOR (PARQUET DEL PRORRATEO)
# ============================================================
#
# El parquet que usa el programa de prorrateo de sobrecostos
# (retiros_y_prorrata_por_medidor.parquet, del Definitivo del mes
# anterior). Con el se reparten los pagos de la ventana 0 que son del mes
# anterior igual que ese programa reparte los del mes (pedido 2026-12-10):
#   - por suministrador: Medida_kWh del suministrador / la del cuarto;
#   - por medidor: Prorrata de la fila (su columna "Prorrata").

COLUMNAS_RETIROS = (
    "Clave_Anio_Mes", "nombre_barra", "tension", "nombre_barra_cmg",
    "Suministrador", "Retiro", "Cuarto de Hora", "Medida_kWh", "Prorrata",
)


def _columnas_parquet(ruta):
    import pyarrow.parquet as pq

    return list(pq.ParquetFile(ruta).schema_arrow.names)


def columnas_retiros(ruta):
    """Las columnas del parquet que usa el SAE (las que trae Traer)."""

    nombres = _columnas_parquet(ruta)
    faltan = [c for c in COLUMNAS_RETIROS if c not in nombres]
    if faltan:
        raise ErrorEntrada(f"{Path(ruta).name} no trae las columnas {faltan}.")
    clave = "clave" if "clave" in nombres else "medidor" if "medidor" in nombres else None
    if clave is None:
        raise ErrorEntrada(f"{Path(ruta).name} no trae 'clave' ni 'medidor'.")
    tipo = "Tipo" if "Tipo" in nombres else "tipo" if "tipo" in nombres else None
    return list(COLUMNAS_RETIROS) + [clave] + ([tipo] if tipo else [])


def leer_retiros_anterior(ruta, cuartos_del_mes_anterior):
    """
    Las filas del parquet de los cuartos pedidos (numerados como en ese
    mes: 2917..2976 para el 31-10 desde las 10:00), con las columnas
    'clave' (o 'medidor') y 'Tipo_ret' (de 'Tipo'/'tipo') normalizadas.
    """

    import pyarrow.parquet as pq

    ruta = Path(ruta)
    columnas = columnas_retiros(ruta)
    nombres = set(columnas)
    clave = "clave" if "clave" in nombres else "medidor"
    tipo = "Tipo" if "Tipo" in nombres else "tipo" if "tipo" in nombres else None
    pedidos = sorted(int(q) for q in cuartos_del_mes_anterior)
    tabla = pq.read_table(ruta, columns=columnas,
                          filters=[("Cuarto de Hora", "in", pedidos)])
    df = tabla.to_pandas()
    df = df.rename(columns={clave: "clave"})
    df["Tipo_ret"] = df.pop(tipo) if tipo else pd.NA
    df["Cuarto de Hora"] = pd.to_numeric(df["Cuarto de Hora"], errors="coerce")
    df["Medida_kWh"] = pd.to_numeric(df["Medida_kWh"], errors="coerce").fillna(0.0)
    df["Prorrata"] = pd.to_numeric(df["Prorrata"], errors="coerce").fillna(0.0)
    df["Suministrador"] = df["Suministrador"].astype("string").str.strip()
    return df
