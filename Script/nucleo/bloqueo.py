# -*- coding: utf-8 -*-
"""
Caso bloqueado: un archivo en la carpeta del BESS del caso.

Pedido del usuario (2026-11-18): "un boton de Bloquear/Desbloquear caso,
para no correr un caso anterior por error". El bloqueo es un archivo
en <mes>/BESS/ (o en la carpeta del caso si es de antes de BESS/), asi
viaja con la carpeta: lo ve cualquiera que la abra, en cualquier PC, y
no depende de config.json. Adentro dice quien y cuando lo bloqueo
(texto, para que se entienda si alguien lo abre).

Lo respeta la ventana del BESS: con el caso bloqueado no corre ningun
proceso (botones del arbol, Ejecutar todo, antecedentes SAE). Desbloquear
es borrar el archivo.

El CRA usa el mismo mecanismo con su propio archivo en <mes>/CRA/ (pedido
del usuario 2026-11-26, la ventana del CRA igual a la del BESS): cada
funcion recibe `raiz`, la carpeta donde va el archivo (por defecto la del
BESS), y la ventana del CRA pasa la suya (cra.raiz_cra). Bloquear uno no
bloquea al otro.

POR BALANCE, NO SOLO POR MES (pedido del usuario 2026-12-21: "al bloquear
un caso debe diferenciar entre def, pre o lo que sea. No solo por clave
AAMM, yo ahora bloqueo el pre, pero quiero trabajar en el def"). Cada
bloqueo es del balance que estaba abierto (clave '2603_Preliminar') y
va en su propio archivo, CASO_BLOQUEADO_<clave>.txt. Asi:

- Bloquear el Preliminar no bloquea el Definitivo, aunque la carpeta del
  Definitivo se haya armado copiando la del Preliminar (el archivo del
  Preliminar viaja en la copia, pero no le aplica al Definitivo).
- Lo que SI se cuida es no pisar el Preliminar: el archivo anota tambien
  la carpeta en que se bloqueo. Si se abre OTRO balance en esa MISMA
  carpeta (no una copia), correrlo pisaria lo del balance bloqueado, asi
  que tambien queda bloqueado.
- El archivo de antes, CASO_BLOQUEADO.txt (sin balance), sigue
  bloqueando todo lo que se abra en esa carpeta, como antes: no se sabe
  de que balance era. Desbloquear lo borra; se vuelve a bloquear y queda
  con su balance.

Las funciones reciben `balance` (la clave). Sin balance (None) se
comportan como antes: cualquier archivo de bloqueo de la carpeta cuenta.
"""

import os
import re
import time
from pathlib import Path

from .rutas import raiz_bess

# El archivo de antes (sin balance). Se sigue leyendo; ya no se escribe.
ARCHIVO_BLOQUEO = "CASO_BLOQUEADO.txt"
PREFIJO_BLOQUEO = "CASO_BLOQUEADO"


def _raiz(carpeta_base, raiz):
    return Path(raiz) if raiz is not None else raiz_bess(Path(carpeta_base))


def _nombre_seguro(balance):
    """La clave como parte de un nombre de archivo ('2603_R01P')."""

    return re.sub(r'[<>:"/\\|?*\s]+', "_", str(balance)).strip("_")


def nombre_archivo_bloqueo(balance=None):
    """'CASO_BLOQUEADO_2603_Preliminar.txt' (sin balance: el de antes)."""

    if not balance:
        return ARCHIVO_BLOQUEO
    return f"{PREFIJO_BLOQUEO}_{_nombre_seguro(balance)}.txt"


def ruta_bloqueo(carpeta_base, raiz=None, balance=None):
    return _raiz(carpeta_base, raiz) / nombre_archivo_bloqueo(balance)


def _leer(ruta):
    try:
        texto = ruta.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    datos = {"quien": "", "cuando": "", "motivo": "", "balance": "", "carpeta": ""}
    for linea in texto.splitlines():
        clave, _, valor = linea.partition(":")
        clave = clave.strip().lower()
        if clave in datos and not datos[clave]:
            datos[clave] = valor.strip()
    datos["archivo"] = ruta
    return datos


def _archivos(raiz):
    """Los archivos de bloqueo que hay en la carpeta (de cualquier balance)."""

    try:
        return sorted(
            p for p in raiz.glob(f"{PREFIJO_BLOQUEO}*.txt")
            if p.is_file() and (
                p.name == ARCHIVO_BLOQUEO
                or p.name.startswith(f"{PREFIJO_BLOQUEO}_")
            )
        )
    except OSError:
        return []


def _misma_carpeta(una, otra):
    if not una or not otra:
        return False
    try:
        return os.path.normcase(str(Path(una).resolve())) == \
            os.path.normcase(str(Path(otra).resolve()))
    except OSError:
        return os.path.normcase(str(una)) == os.path.normcase(str(otra))


def bloqueos_que_aplican(carpeta_base, raiz=None, balance=None):
    """
    Los bloqueos de la carpeta que frenan al balance abierto (lista de
    dicts como info_bloqueo), el del mismo balance primero.
    """

    if not carpeta_base:
        return []
    try:
        if not Path(carpeta_base).is_dir():
            return []
    except OSError:
        return []
    propio = nombre_archivo_bloqueo(balance) if balance else None
    aplican = []
    for ruta in _archivos(_raiz(carpeta_base, raiz)):
        datos = _leer(ruta)
        if datos is None:
            continue
        if (
            balance is None                      # como antes: cualquiera
            or ruta.name == propio               # el de este balance
            or ruta.name == ARCHIVO_BLOQUEO      # el de antes: sin balance
            # el de otro balance bloqueado en ESTA misma carpeta (no en
            # una copia): correr este pisaria lo de ese.
            or _misma_carpeta(datos["carpeta"], carpeta_base)
        ):
            aplican.append(datos)
    aplican.sort(key=lambda d: d["archivo"].name != propio)
    return aplican


def info_bloqueo(carpeta_base, raiz=None, balance=None):
    """
    {"quien", "cuando", "motivo", "balance", "carpeta", "archivo"} si el
    balance abierto esta bloqueado en esa carpeta; None si no (o si no
    hay carpeta). "balance" es el del bloqueo ('' en uno de antes): puede
    ser otro balance que usa esta misma carpeta.
    """

    aplican = bloqueos_que_aplican(carpeta_base, raiz, balance)
    return aplican[0] if aplican else None


def esta_bloqueado(carpeta_base, raiz=None, balance=None):
    return info_bloqueo(carpeta_base, raiz, balance) is not None


def bloquear(carpeta_base, quien, motivo="", raiz=None, herramienta="Balance BESS",
             balance=None):
    """Deja el archivo de bloqueo del balance. Devuelve su ruta."""

    ruta = ruta_bloqueo(carpeta_base, raiz, balance)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    de_que = f"el balance {balance}" if balance else "este caso"
    ruta.write_text(
        f"Bloqueado {de_que}: la ventana del {herramienta} no corre ningun "
        "proceso de ese balance.\n"
        "Para desbloquearlo, usar el boton 'Desbloquear caso' (o borrar este archivo).\n"
        f"balance: {balance or ''}\n"
        f"carpeta: {Path(carpeta_base).resolve()}\n"
        f"quien: {quien}\n"
        f"cuando: {time.strftime('%d-%m-%Y %H:%M')}\n"
        f"motivo: {motivo}\n",
        encoding="utf-8",
    )
    return ruta


def desbloquear(carpeta_base, raiz=None, balance=None):
    """
    Borra los archivos de bloqueo que frenan al balance abierto (ver
    bloqueos_que_aplican). True si habia alguno.
    """

    borro = False
    for datos in bloqueos_que_aplican(carpeta_base, raiz, balance):
        try:
            datos["archivo"].unlink()
            borro = True
        except FileNotFoundError:
            pass
    return borro
