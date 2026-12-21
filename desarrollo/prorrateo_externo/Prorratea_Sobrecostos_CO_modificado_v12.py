# -*- coding: utf-8 -*-
"""
Pipeline único para prorrateo de sobrecostos
--------------------------------------------
Este archivo junta en un solo script los pasos:

  00 formatea pagos
  01 genera pagos por clave DuckDB
  02 genera pagos por empresa
  03 genera planilla 4 y Sob

Cómo usar:
1) Deja este .py en la misma carpeta donde están los archivos de entrada.
2) Ajusta los parámetros de la sección "1) PARÁMETROS".
3) Ejecuta este archivo. No requiere tener los scripts 00/01/02/03 por separado.

Notas:
- v11 (2026-12): ventana 0 del mes anterior. Desde 2611, SAE_AAMM.csv trae
  también los cuartos del último día del mes anterior (desde las 10:00) con
  su fecha real y Bloque_15min negativo: espejo del mes, que va de 1 en
  adelante, el mes anterior va de -1 para atrás, sin cero. Su prorrata viene
  aparte en SAE_AAMM_prorrata_mes_anterior.csv (Balance_BESS la saca del
  parquet de retiros del Definitivo del mes anterior, con el cuarto corrido):
  se suma a la prorrata del mes (RET_PARQUET) con Clave_Anio_Mes = AAMM, y
  el cruce de siempre reparte esos bloques. Ver CSV_PRORRATA_MES_ANTERIOR.
- v12 (2026-12): igual que v11, más esto. En la 9 (y PAGO_RETIRO), un medidor
  (clave + Suministrador) del mes anterior que no está en el mes no aparece;
  su plata se reparte según kWh del mes:
    a) si su Suministrador sigue en el mes: entre los medidores de ese
       Suministrador;
    b) si el Suministrador ya no está pero la clave sigue con otro(s): a esa
       clave, entre sus Suministradores actuales según sus kWh en esa clave;
    c) si no están ni el Suministrador ni la clave: entre todos los medidores
       del mes.
  Lo que paga cada Suministrador (PAGO_EMPRESAS) no cambia. Detalle:
  02 Salida/9_..._reparto_mes_anterior.csv e informe
  logs_pipeline/reparto_mes_anterior_AAMM_fecha.xlsx (plata del mes, del mes
  anterior, medidores que no están, cuánto es y cómo se reparte).
  Salen DOS 9 (2026-12-21):
    - 9_Pagos_Retiros_PLABACOM_AAMM.csv: la de arriba (todo con Clave_Anio_Mes
      = AAMM y el reparto de los medidores que no están).
    - 9_Pagos_Retiros_AAMM.csv (la que va al zip y a la hoja PAGO_RETIRO de
      la 4 / pago_retiro.parquet): lo real, sin reparto. La
      plata de la ventana del mes anterior queda en sus medidores con
      Clave_Anio_Mes del mes anterior (ej. 2610) y la del mes con AAMM (2611).
- Los bloques de código originales quedan embebidos dentro de este archivo.
- Los parámetros se pasan a cada bloque mediante variables de entorno temporales,
  igual que hacía el orquestador 05.
- Se genera un log consolidado en la carpeta logs_pipeline.
"""

from __future__ import annotations

import os
import sys
import time
import shutil
import traceback
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional, Dict


# =============================================================================
# 1) PARÁMETROS (EDITAR AQUÍ)
# =============================================================================
# Mes a procesar (YYMM)
AAMM = "2611"                 # ej: "2410", "2501", "2604"
# Estado para nombres de salida
XXXX = "pre"                  # "pre" | "def" | "rpre" | "rdef"

# Retiros: "Cuarto de Hora" mensual consecutivo, sin la hora inexistente.
# Día de septiembre que comienza a las 01:00 (día corto, no la noche anterior).
# Para 2609 corresponde al día 6. Al cambiar de año, actualizarlo o usar None
# para solicitarlo por consola. Este parámetro solo se aplica en septiembre.
DIA_CAMBIO_HORA_SEPTIEMBRE = 6

# --- Entradas del paso 00 -----------------------------------------------------
CSV_PAGOS_CFREC = f"Pagos_SC_Cfrec_{AAMM}.csv"
CSV_PAGOS_SOBRE = f"Sobrecostos_energia_{AAMM}.csv"
CSV_CO          = f"Remuneracion_CO_{AAMM}_{XXXX}.csv"

# Nuevo cálculo a prorratear: CSV generado previamente con Fecha_Hora, Pago, Tipo_pago y Bloque_15min
# Dejar en "" para omitir esta entrada.
# Nota: CO_ERNC ya viene incluido en pagos_varios_{AAMM}.csv, por eso esta entrada queda omitida.
CSV_NUEVO_CALCULO_PRORRATA = ""

# Nuevo cálculo SAE a prorratear. Parametrizado por AAMM.
# Ejemplo: si AAMM = "2604", lee "SAE_2604.csv".
# Dejar en "" para omitir esta entrada.
#CSV_SAE_PRORRATA=""
CSV_SAE_PRORRATA = f"SAE_{AAMM}.csv"

# v11: prorrata de los cuartos del mes anterior que trae el SAE (Bloque_15min
# -1, -2, ...; el 0 no existe). La genera Balance_BESS junto con SAE_{AAMM}.csv. Trae su
# Clave_Anio_Mes real (el mes anterior); al sumarse queda con AAMM.
# Si no existe (p. ej. 2610, sin bloques negativos) se omite.
CSV_PRORRATA_MES_ANTERIOR = f"SAE_{AAMM}_prorrata_mes_anterior.csv"

# Pagos varios a prorratear. Puede contener varios Tipo_pago en el mismo archivo.
# Ejemplo: si AAMM = "2605", lee "pagos_varios_2605.csv".
# Dejar en "" para omitir esta entrada.
#CSV_PAGOS_VARIOS_PRORRATA = ""
CSV_PAGOS_VARIOS_PRORRATA = f"pagos_varios_{AAMM}.csv"

# --- Entradas del paso 01 -----------------------------------------------------
RET_PARQUET   = "retiros_y_prorrata_por_medidor.parquet"
COORD_XLSX    = "coordinados_export_1794528839754.xlsx"
COORD_SHEET   = "data"
COORD_USECOLS = "A:D"

# --- Entrada usada en pasos 02 y 03 ------------------------------------------
CENTRALES_XLSX     = "Central Empresa.xlsx"
CENTRALES_SHEET_IN = "Configuracion Empresa"

# --- Salidas intermedias ------------------------------------------------------
PAGOS_PARQUET = "pagos.parquet"

OUT_PAGO_RETIRO = "pago_retiro.parquet"
OUT_PAGO_RETIROS_CSV = f"02 Salida/9_Pagos_Retiros_{AAMM}.csv"   # lo real (va al zip)
OUT_PAGO_RETIROS_PLABACOM_CSV = f"02 Salida/9_Pagos_Retiros_PLABACOM_{AAMM}.csv"
OUT_PRORRATA    = "pagos_prorrateados.parquet"

OUT_PRORRATA_JOIN = "pagos_prorrateados_completo.parquet"
OUT_PAGO_EMP      = "pago_empresas.parquet"

# --- Salida final Excel -------------------------------------------------------
OUT_DIR_EXCEL = "02 Salida"

# --- Performance --------------------------------------------------------------
DUCKDB_THREADS = 8
COUNT_ROWS_EACH_STEP = True
SHOW_TOP = 20

# Detener pipeline si falla un paso
STOP_ON_ERROR = True


# =============================================================================
# 2) RUTAS Y LOG
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
WORK_DIR = BASE_DIR

LOG_DIR = WORK_DIR / "logs_pipeline"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / f"pipeline_unico_{datetime.now():%Y%m%d_%H%M%S}.log"


def _try_reconfigure_stdio_utf8():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

_try_reconfigure_stdio_utf8()


def ts() -> str:
    return f"{datetime.now():%Y-%m-%d %H:%M:%S}"


def hr(char: str = "=", n: int = 90) -> str:
    return char * n


def safe_text(s: str) -> str:
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        b = str(s).encode(enc, errors="replace")
        return b.decode(enc, errors="replace")
    except Exception:
        return str(s).encode("utf-8", errors="replace").decode("utf-8", errors="replace")


def safe_print(s: str):
    try:
        print(s, flush=True)
    except UnicodeEncodeError:
        print(safe_text(s), flush=True)


def log(msg: str, *, fp=None, also_print: bool = True):
    line = f"[{ts()}] {msg}"
    if also_print:
        safe_print(line)
    if fp is not None:
        fp.write(safe_text(line) + "\n")
        fp.flush()


class Tee:
    """Duplica stdout/stderr hacia consola y archivo de log."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            try:
                s.write(data)
                s.flush()
            except Exception:
                pass

    def flush(self):
        for s in self.streams:
            try:
                s.flush()
            except Exception:
                pass


@contextmanager
def temporary_env(overrides: Dict[str, str]):
    """Aplica variables de entorno solo durante un paso."""
    old = {k: os.environ.get(k) for k in overrides}
    try:
        for k, v in overrides.items():
            os.environ[k] = str(v)
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@dataclass
class Step:
    code: str
    name: str
    desc: str
    source_code: str
    env: Dict[str, str]
    post_check: Optional[Callable[[Path], None]] = None


def _rename_if_exists(work_dir: Path, src: str, dst: str):
    p_src = work_dir / src
    p_dst = work_dir / dst
    if p_dst.exists():
        return
    if p_src.exists():
        shutil.move(str(p_src), str(p_dst))


def _ensure_exists(work_dir: Path, path: str):
    p = work_dir / path
    if not p.exists():
        raise FileNotFoundError(f"No se encontró el archivo esperado: {p}")
    return p


def post_00(work_dir: Path):
    _rename_if_exists(work_dir, "Pagos.parquet", PAGOS_PARQUET)
    _ensure_exists(work_dir, PAGOS_PARQUET)


def post_01(work_dir: Path):
    _ensure_exists(work_dir, OUT_PAGO_RETIRO)
    _ensure_exists(work_dir, OUT_PAGO_RETIROS_CSV)
    _ensure_exists(work_dir, OUT_PAGO_RETIROS_PLABACOM_CSV)
    _ensure_exists(work_dir, OUT_PRORRATA)


def post_02(work_dir: Path):
    _ensure_exists(work_dir, OUT_PRORRATA_JOIN)
    _ensure_exists(work_dir, OUT_PAGO_EMP)


def post_03(work_dir: Path):
    out_dir = work_dir / OUT_DIR_EXCEL
    if not out_dir.exists():
        raise FileNotFoundError(f"No se encontró la carpeta de salida: {out_dir}")
    xlsx = list(out_dir.glob("*.xlsx"))
    if not xlsx:
        raise FileNotFoundError(f"No se encontraron .xlsx en: {out_dir}")


def run_embedded_step(step: Step, i: int, n: int, fp_log):
    pct = int((i / n) * 100)
    log(hr("-", 90), fp=fp_log)
    log(f"Paso {i}/{n} ({pct}%)  ▶ {step.code} - {step.desc}", fp=fp_log)
    log(f"Bloque : {step.name}", fp=fp_log)
    log(f"WorkDir: {WORK_DIR}", fp=fp_log)
    log(f"Params : AAMM={AAMM} | XXXX={XXXX}", fp=fp_log)
    log(hr("-", 90), fp=fp_log)

    t0 = time.perf_counter()

    # Cada bloque corre en su propio namespace para evitar choques de variables.
    # __file__ simula el nombre original para que Path(__file__).parent siga apuntando a WORK_DIR.
    ns = {
        "__name__": f"__embedded_step_{step.code}__",
        "__file__": str(WORK_DIR / step.name),
        "__package__": None,
    }

    try:
        with temporary_env(step.env):
            compiled = compile(step.source_code, str(WORK_DIR / step.name), "exec")
            exec(compiled, ns, ns)

        dt = time.perf_counter() - t0
        log(f"✔ {step.code} OK | {dt:.2f}s", fp=fp_log)

        if step.post_check:
            log(f"   ↳ Post-check {step.code} ...", fp=fp_log)
            step.post_check(WORK_DIR)
            log(f"   ↳ Post-check {step.code} OK", fp=fp_log)

    except SystemExit:
        dt = time.perf_counter() - t0
        log(f"✖ {step.code} detenido por SystemExit | {dt:.2f}s", fp=fp_log)
        if STOP_ON_ERROR:
            raise

    except Exception as e:
        dt = time.perf_counter() - t0
        log(f"✖ {step.code} falló | {dt:.2f}s | ERROR: {repr(e)}", fp=fp_log)
        fp_log.write(traceback.format_exc() + "\n")
        fp_log.flush()
        if STOP_ON_ERROR:
            raise


# =============================================================================
# 3) CÓDIGO EMBEBIDO DE LOS PASOS
# =============================================================================


# -----------------------------------------------------------------------------
# SCRIPT 00: 00 formatea pagos.py
# -----------------------------------------------------------------------------
SCRIPT_00 = r'''
# -*- coding: utf-8 -*-
"""
Created on Mon Apr 14 11:22:20 2025

@author: Freddy.Arriagada
"""

# -*- coding: utf-8 -*-
"""
Created on Mon Apr 14 11:22:20 2025

@author: Freddy.Arriagada
"""

import re
import pandas as pd
import os
import sys

# --- UTF-8 safe stdout/stderr (evita UnicodeEncodeError por emojis) ---
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def env(name: str, default, cast=str):
    """
    Lee variable de entorno.
    Si no existe / viene vacía, retorna default.
    """
    v = os.getenv(name)
    if v is None or str(v).strip() == "":
        return default
    try:
        return cast(v)
    except Exception:
        return default


# =========================
# CONFIG
# =========================
CSV_PAGOS_CFREC = env("CSV_PAGOS_CFREC", "Pagos_SC_Cfrec_2508.csv")
CSV_PAGOS_SOBRE = env("CSV_PAGOS_SOBRE", "Sobrecostos_energia_2508.csv")
CSV_CO          = env("CSV_CO", "Remuneracion_CO_2508_pre.csv")
CSV_NUEVO_CALCULO_PRORRATA = env("CSV_NUEVO_CALCULO_PRORRATA", "")
CSV_SAE_PRORRATA = env("CSV_SAE_PRORRATA", "")
CSV_PAGOS_VARIOS_PRORRATA = env("CSV_PAGOS_VARIOS_PRORRATA", "")
OUT_PARQUET     = env("OUT_PARQUET", "pagos.parquet")

TOL_REL = env("TOL_REL", 1e-9, float)

COLS_BASE = [
    "FECHA_HORA",
    "Bloque_15min",
    "CONFIGURACION",
    "UNIDAD GENERADORA",
    "CONSIGNAS",
    "GENERACION",
    "CV",
    "CMg[USD/MWh]",
    "Embalse",
    "Barra Cmg",
    "MT Bloque",
    "Dolar",
    "Regla especial",
    "Sobrecosto",
    "Tipo",
]

COLS_OPTIONAL = [
    "CPF(+)",
    "CPF(-)",
    "CSF(+)",
    "CSF(-)",
    "CTF(+)",
    "CTF(-)",
    "CMg-CV",
]

COLS_OUT = COLS_BASE + COLS_OPTIONAL


# =========================
# Helpers
# =========================
def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [re.sub(r"\s+", " ", str(c).strip()) for c in df.columns]
    return df


def require_cols(df: pd.DataFrame, required: list[str], df_name: str):
    missing = [c for c in required if c not in df.columns]
    if missing:
        cols = ", ".join(df.columns.tolist())
        raise ValueError(
            f"[{df_name}] Faltan columnas requeridas:\n"
            + "\n".join(f" - {c}" for c in missing)
            + f"\n\nColumnas disponibles:\n{cols}"
        )

def ensure_optional_cols(df: pd.DataFrame, optional_cols: list[str]) -> pd.DataFrame:
    df = df.copy()
    for c in optional_cols:
        if c not in df.columns:
            if c in {"CPF(+)", "CPF(-)", "CSF(+)", "CSF(-)", "CTF(+)", "CTF(-)"}:
                df[c] = 0.0
            else:
                df[c] = pd.NA
    return df

def to_number_series(s: pd.Series) -> pd.Series:
    raw = s.astype(str).str.strip()
    txt = raw.str.replace(r"[^\d,.\-]", "", regex=True)

    has_comma = txt.str.contains(",", na=False)
    has_dot   = txt.str.contains(r"\.", na=False)

    both = has_comma & has_dot
    txt.loc[both] = (
        txt.loc[both]
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )

    only_comma = has_comma & ~has_dot
    txt.loc[only_comma] = txt.loc[only_comma].str.replace(",", ".", regex=False)

    return pd.to_numeric(txt, errors="coerce")


def fmt_money(x: float) -> str:
    return f"{x:,.2f}"


def read_and_prepare_csv(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"El archivo no existe: {path}")

    df = pd.read_csv(path, sep=",", encoding="UTF-8", low_memory=False)
    df = normalize_columns(df)

    require_cols(df, COLS_BASE, path)
    df = ensure_optional_cols(df, COLS_OPTIONAL)

    return df[COLS_OUT].copy()


def parsear_fechas_pagos(serie):
    """Acepta ISO y día-mes-año por fila, sin confundir día con mes."""
    texto = serie.astype("string").str.strip().str.replace("T", " ", regex=False)
    fechas = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    for base in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        for sufijo in (" %H:%M:%S.%f", " %H:%M:%S", " %H:%M", ""):
            pendientes = fechas.isna() & texto.notna()
            if not pendientes.any():
                break
            fechas.loc[pendientes] = pd.to_datetime(
                texto.loc[pendientes], format=base + sufijo, errors="coerce"
            )
    return fechas


def read_nuevo_calculo_prorrata_csv(path: str) -> pd.DataFrame:
    """
    Lee el CSV generado previamente para prorrateo de retiros.

    Formato esperado:
      - Fecha_Hora
      - Bloque_15min
      - Pago
      - Tipo_pago
      - Central y/o CONFIGURACION

    Lo convierte al mismo formato interno usado por pagos.parquet:
      - Sobrecosto = Pago
      - Tipo = Tipo_pago
      - CONFIGURACION = CONFIGURACION si existe; si no, Central
    """
    if not path or str(path).strip() == "":
        return pd.DataFrame(columns=COLS_OUT)

    if not os.path.exists(path):
        raise FileNotFoundError(f"El archivo nuevo cálculo a prorratear no existe: {path}")

    df = pd.read_csv(path, sep=",", encoding="utf-8-sig", low_memory=False)
    df = normalize_columns(df)

    require_cols(df, ["Fecha_Hora", "Bloque_15min", "Pago", "Tipo_pago"], path)

    if "CONFIGURACION" not in df.columns and "Central" not in df.columns:
        raise ValueError(f"[{path}] Debe existir al menos una columna 'CONFIGURACION' o 'Central'. Columnas: {list(df.columns)}")

    cfg = df["CONFIGURACION"] if "CONFIGURACION" in df.columns else pd.Series(pd.NA, index=df.index)
    central = df["Central"] if "Central" in df.columns else pd.Series(pd.NA, index=df.index)

    cfg_txt = cfg.astype("string").str.strip()
    central_txt = central.astype("string").str.strip()
    cfg_final = cfg_txt.mask(cfg_txt.isna() | (cfg_txt == "") | (cfg_txt.str.lower() == "nan"), central_txt)

    out = pd.DataFrame(index=df.index)
    fechas = parsear_fechas_pagos(df["Fecha_Hora"])
    if fechas.isna().any():
        ejemplos = df.loc[fechas.isna(), ["Fecha_Hora", "Bloque_15min"]].head(10)
        raise ValueError(
            f"[{path}] {int(fechas.isna().sum())} fechas vacías o inválidas. "
            "Se admite ISO o día-mes-año. Ejemplos:\n" + ejemplos.to_string(index=False)
        )
    out["FECHA_HORA"] = fechas.dt.strftime("%Y-%m-%d %H:%M:%S")
    out["Bloque_15min"] = pd.to_numeric(df["Bloque_15min"], errors="coerce").astype("Int64")
    out["CONFIGURACION"] = cfg_final
    out["UNIDAD GENERADORA"] = cfg_final
    out["CONSIGNAS"] = pd.NA
    out["GENERACION"] = 0.0
    out["CV"] = pd.NA
    out["CMg[USD/MWh]"] = pd.NA
    out["Embalse"] = pd.NA
    out["Barra Cmg"] = pd.NA
    out["MT Bloque"] = pd.NA
    out["Dolar"] = pd.NA
    out["Regla especial"] = "Nuevo cálculo prorrata retiros"
    out["Sobrecosto"] = to_number_series(df["Pago"])
    out["Tipo"] = df["Tipo_pago"].astype("string").str.strip()

    out = ensure_optional_cols(out, COLS_OPTIONAL)
    out = out[COLS_OUT].copy()

    n_bloque_na = out["Bloque_15min"].isna().sum()
    n_monto_na = out["Sobrecosto"].isna().sum()
    n_cfg_na = out["CONFIGURACION"].isna().sum()

    print("\n" + "=" * 70)
    print(f"NUEVO CÁLCULO A PRORRATEAR | Archivo: {path}")
    print("=" * 70)
    print(f"Registros leídos                         : {len(out):,}")
    print(f"Bloque_15min nulos/inválidos             : {n_bloque_na:,}")
    print(f"Pago nulo/inválido                       : {n_monto_na:,}")
    print(f"CONFIGURACION/Central nulos              : {n_cfg_na:,}")
    print(f"Total Pago                               : {fmt_money(out['Sobrecosto'].fillna(0).sum())}")
    print("Tipos detectados:")
    print(out["Tipo"].value_counts(dropna=False).to_string())
    print("=" * 70)

    return out


# =========================
# 1) Leer CSVs de pagos separados
# =========================
# Sobrecostos es obligatorio porque permite generar Pago_Sobrecostos aunque falten
# archivos del grupo 4_REMUNERACIÓN_.
df_sobre = read_and_prepare_csv(CSV_PAGOS_SOBRE)

# Archivos que alimentan el Excel 4_REMUNERACIÓN_SC_CO_Y_Pagos_Retiros.
# Si alguno de los configurados falta, se omite todo este grupo para evitar
# resultados parciales y se continúa solo con Pago_Sobrecostos.
archivos_grupo_4 = [
    CSV_PAGOS_CFREC,
    CSV_CO,
    CSV_NUEVO_CALCULO_PRORRATA,
    CSV_SAE_PRORRATA,
    CSV_PAGOS_VARIOS_PRORRATA,
]
archivos_grupo_4 = [p for p in archivos_grupo_4 if str(p).strip() != ""]
archivos_faltantes_grupo_4 = [p for p in archivos_grupo_4 if not os.path.exists(p)]

if archivos_faltantes_grupo_4:
    print("\n" + "=" * 90)
    print("⚠️  FALTAN ARCHIVOS DEL GRUPO 4_REMUNERACIÓN_")
    print("=" * 90)
    print("Se omitirá el cálculo de 4_REMUNERACIÓN_SC_CO_Y_Pagos_Retiros y se continuará solo con Pago_Sobrecostos.")
    print("Archivos faltantes:")
    for p in archivos_faltantes_grupo_4:
        print(f" - {p}")
    print("=" * 90 + "\n")

    df_cfrec = pd.DataFrame(columns=COLS_OUT)
    df_co = pd.DataFrame(columns=COLS_OUT)
    df_nuevo_calculo = pd.DataFrame(columns=COLS_OUT)
    df_sae = pd.DataFrame(columns=COLS_OUT)
    df_pagos_varios = pd.DataFrame(columns=COLS_OUT)
else:
    df_cfrec = read_and_prepare_csv(CSV_PAGOS_CFREC)
    df_nuevo_calculo = read_nuevo_calculo_prorrata_csv(CSV_NUEVO_CALCULO_PRORRATA)
    df_sae = read_nuevo_calculo_prorrata_csv(CSV_SAE_PRORRATA)
    df_pagos_varios = read_nuevo_calculo_prorrata_csv(CSV_PAGOS_VARIOS_PRORRATA)

    df_co = pd.read_csv(CSV_CO, sep=",", encoding="UTF-8", low_memory=False)
    df_co = normalize_columns(df_co)

    # =========================
    # 2) Crear columnas faltantes en CO
    # =========================
    df_co["Tipo"] = "CO"

    if "RCO" not in df_co.columns:
        cols = ", ".join(df_co.columns.tolist())
        raise ValueError(
            f"[{CSV_CO}] No existe la columna 'RCO' para construir 'Sobrecosto'.\n"
            f"Columnas: {cols}"
        )

    df_co["Sobrecosto"] = df_co["RCO"]

    require_cols(df_co, COLS_BASE, CSV_CO)
    df_co = ensure_optional_cols(df_co, COLS_OPTIONAL)
    df_co = df_co[COLS_OUT].copy()

# =========================
# 3) Unir en un único entregable
# =========================
# Excluir entradas vacías y columnas totalmente nulas de la inferencia de tipos.
# Se conservan todas las filas, incluso las totalmente nulas, y se restituye
# el esquema completo al final para no perder columnas opcionales.
partes_pagos = [
    df.dropna(axis=1, how="all")
    for df in [df_cfrec, df_sobre, df_co, df_nuevo_calculo, df_sae, df_pagos_varios]
    if len(df.index) > 0
]
df_all = (
    pd.concat(partes_pagos, ignore_index=True).reindex(columns=COLS_OUT)
    if partes_pagos else pd.DataFrame(columns=COLS_OUT)
)

# =========================
# 4) Validaciones + Limpieza
# =========================
sob = to_number_series(df_all["Sobrecosto"])
df_all["Sobrecosto"] = sob

n_total   = len(df_all)
n_nan     = sob.isna().sum()
n_validos = n_total - n_nan
pct_nan   = (n_nan / n_total * 100) if n_total else 0
pct_val   = (n_validos / n_total * 100) if n_total else 0

total_bruto = sob.fillna(0).sum()

df_sin_nan = df_all.dropna(subset=["Sobrecosto"]).copy()

n_ceros = (df_sin_nan["Sobrecosto"] == 0).sum()
df_final = df_sin_nan.loc[df_sin_nan["Sobrecosto"] != 0].copy()

total_final = df_final["Sobrecosto"].sum()

print("\n" + "=" * 70)
print(
    "REPORTE SOBRECOSTO+CO | Archivos: "
    f"{CSV_PAGOS_CFREC} + {CSV_PAGOS_SOBRE} + {CSV_CO} + {CSV_NUEVO_CALCULO_PRORRATA} + {CSV_SAE_PRORRATA} + {CSV_PAGOS_VARIOS_PRORRATA}"
)
print("=" * 70)
print(f"Registros totales                        : {n_total:,}")
print(f"Registros con Sobrecosto+CO = NaN        : {n_nan:,}  ({pct_nan:.2f}%)")
print(f"Registros válidos (no-NaN)               : {n_validos:,}  ({pct_val:.2f}%)")
print("-" * 70)
print(f"Total Sobrecosto+CO (ANTES de limpiar)   : {fmt_money(total_bruto)}")
print(f"Filas eliminadas por NaN                 : {n_nan:,}")
print(f"Filas con Sobrecosto+CO == 0 detectadas  : {n_ceros:,}")
print(f"Filas eliminadas por 0                   : {n_ceros:,}")
print(f"Registros finales (no-NaN y != 0)        : {len(df_final):,}")
print(f"Total Sobrecosto+CO (DESPUÉS de limpiar) : {fmt_money(total_final)}")
print("=" * 70)

tol = max(1.0, abs(total_bruto)) * TOL_REL
diff = abs(total_bruto - total_final)

if diff > tol:
    print("\n⚠️ ALERTA: Los totales NO coinciden.")
    print(f"   Diferencia absoluta: {fmt_money(diff)}")
    resp = input("¿Quieres continuar igual? [s/N]: ").strip().lower()
    if resp != "s":
        print("⛔ Proceso detenido por el usuario.")
        raise SystemExit
else:
    print("\n✅ OK: Los totales coinciden (dentro de la tolerancia).")

df_final = df_final[COLS_OUT].reset_index(drop=True)

# =========================
# 5) Exportar
# =========================
try:
    df_final.to_parquet(OUT_PARQUET, index=False, engine="pyarrow", compression="snappy")
    print(f"✅ Guardado OK: {OUT_PARQUET}")
except Exception as e:
    print("⚠️ No pude guardar con engine='pyarrow'. Error:", e)
    print("👉 Si no tienes pyarrow, instala con: pip install pyarrow")
'''

# -----------------------------------------------------------------------------
# SCRIPT 01: 01 genera pagos por clave duckDB.py
# -----------------------------------------------------------------------------
SCRIPT_01 = r'''
# -*- coding: utf-8 -*-
"""
Created on Fri Feb  6 18:55:25 2026

@author: Freddy.Arriagada
"""

import calendar
import duckdb
import pandas as pd
from datetime import datetime
from pathlib import Path

import os
import sys

# --- UTF-8 safe stdout/stderr (evita UnicodeEncodeError por emojis) ---
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def env(name: str, default, cast=str):
    """
    Lee variable de entorno.
    Si no existe / viene vacía, retorna default.
    """
    v = os.getenv(name)
    if v is None or str(v).strip() == "":
        return default
    try:
        return cast(v)
    except Exception:
        return default
# =============================================================================
# 0) CONFIG
# =============================================================================
RET_PARQUET    = env("RET_PARQUET", "retiros y prorrata por medidor.parquet")
PAGOS_PARQUET  = env("PAGOS_PARQUET", "pagos.parquet")
AAMM          = env("AAMM", "")
DIA_CAMBIO_HORA_SEPTIEMBRE = env("DIA_CAMBIO_HORA_SEPTIEMBRE", "")

COORD_XLSX     = env("COORD_XLSX", "coordinados_export_1758685752550.xlsx")
COORD_SHEET    = env("COORD_SHEET", "data")
COORD_USECOLS  = env("COORD_USECOLS", "A:D")

OUT_FILE       = env("OUT_FILE", "pago_retiro.parquet")
CSV_PRORRATA_MES_ANTERIOR = env("CSV_PRORRATA_MES_ANTERIOR", "")
OUT_PAGO_RETIROS_CSV = env("OUT_PAGO_RETIROS_CSV", "02 Salida/9_Pagos_Retiros_0000.csv")
OUT_PAGO_RETIROS_PLABACOM_CSV = env("OUT_PAGO_RETIROS_PLABACOM_CSV", "02 Salida/9_Pagos_Retiros_PLABACOM_0000.csv")

# =============================================================================
# 1) HELPERS (logs, validaciones, checks)
# =============================================================================
def log(msg: str):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}")

def pago_sum(df: pd.DataFrame, col="pago") -> float:
    """Suma segura: convierte a número, NaN->0, y suma."""
    return float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum())

def require_cols(cols_set, required_list, name):
    """Valida que existan columnas requeridas."""
    missing = [c for c in required_list if c not in cols_set]
    if missing:
        raise ValueError(f"Faltan columnas en {name}: {missing}")


def parsear_fechas_pagos(serie):
    """Acepta ISO y día-mes-año por fila, sin confundir día con mes."""
    texto = serie.astype("string").str.strip().str.replace("T", " ", regex=False)
    fechas = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    for base in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        for sufijo in (" %H:%M:%S.%f", " %H:%M:%S", " %H:%M", ""):
            pendientes = fechas.isna() & texto.notna()
            if not pendientes.any():
                break
            fechas.loc[pendientes] = pd.to_datetime(
                texto.loc[pendientes], format=base + sufijo, errors="coerce"
            )
    return fechas


def preparar_bloque_retiros(df: pd.DataFrame, aamm: str, dia_cambio=None):
    """Crea la llave mensual consecutiva sin alterar Bloque_15min ni FECHA_HORA.

    Septiembre: el día corto usa reloj 5..96; la llave de retiros omite esos
    cuatro intervalos inexistentes. Se calcula desde el calendario completo,
    no desde las filas presentes (los CSV de pagos pueden tener intervalos
    sin pagos). También admite entradas que ya tengan el índice corregido.
    Otros meses conservan la numeración recibida.
    """
    df = df.copy()
    aamm = str(aamm).strip()
    if len(aamm) != 4 or not aamm.isdigit() or not 1 <= int(aamm[2:]) <= 12:
        raise ValueError(f"AAMM inválido para el cruce temporal: {aamm!r}")
    anio, mes = 2000 + int(aamm[:2]), int(aamm[2:])
    original = pd.to_numeric(df["Bloque_15min"], errors="coerce")
    if mes != 9:
        df["Bloque_15min_retiros"] = original.astype("Int32")
        return df

    dias_mes = calendar.monthrange(anio, mes)[1]
    if dia_cambio is None or str(dia_cambio).strip() == "":
        while True:
            respuesta = input(f"Día de septiembre de {anio} con 23 horas (1-{dias_mes}): ").strip()
            if respuesta.isdigit() and 1 <= int(respuesta) <= dias_mes:
                dia_cambio = int(respuesta)
                break
            print("Ingrese el día corto que comienza a las 01:00.")
    try:
        dia_num = float(dia_cambio)
    except (TypeError, ValueError):
        raise ValueError("DIA_CAMBIO_HORA_SEPTIEMBRE debe ser un día entero válido.")
    if not dia_num.is_integer() or not 1 <= dia_num <= dias_mes:
        raise ValueError("DIA_CAMBIO_HORA_SEPTIEMBRE debe ser un día entero válido.")
    dia_cambio = int(dia_num)

    require_cols(set(df.columns), ["FECHA_HORA"], "PAGOS (calendario septiembre)")
    # v11: los Bloque_15min < 0 son del mes anterior (ventana 0): se
    # conservan tal cual y no entran a las validaciones de septiembre.
    previos = original.lt(0).fillna(False)
    if previos.any():
        df_prev = df.loc[previos].copy()
        df_prev["Bloque_15min_retiros"] = original.loc[previos].astype("Int32")
        df_sep = preparar_bloque_retiros(df.loc[~previos], aamm, dia_cambio)
        return pd.concat([df_prev, df_sep]).loc[df.index]
    fechas = parsear_fechas_pagos(df["FECHA_HORA"])
    if fechas.isna().any():
        raise ValueError("PAGOS contiene FECHA_HORA vacía o inválida; no se puede homologar el bloque.")
    if fechas.dt.tz is not None:
        raise ValueError("FECHA_HORA debe representar el reloj local sin zona horaria, como los CSV de pagos.")
    fuera_periodo = fechas.dt.year.ne(anio) | fechas.dt.month.ne(mes)
    if fuera_periodo.any():
        raise ValueError(f"PAGOS contiene fechas fuera de {aamm}; revise AAMM y los CSV de entrada.")
    if fechas.ne(fechas.dt.floor("15min")).any():
        raise ValueError("FECHA_HORA contiene instantes que no son inicio de un cuarto de hora.")

    hora_inexistente = fechas.dt.day.eq(dia_cambio) & fechas.dt.hour.eq(0)
    if hora_inexistente.any():
        raise ValueError(
            f"PAGOS contiene {int(hora_inexistente.sum())} filas de la hora inexistente "
            f"del {dia_cambio:02d}/09/{anio}. Revise los archivos de origen y el día configurado."
        )

    bloque_reloj = ((fechas.dt.day - 1) * 96 + fechas.dt.hour * 4
                    + fechas.dt.minute // 15 + 1)
    desde_cambio = fechas.ge(pd.Timestamp(anio, mes, dia_cambio, 1))
    bloque_real = bloque_reloj - desde_cambio.astype(int) * 4
    valido = (original.eq(bloque_reloj) | original.eq(bloque_real)).fillna(False)
    if not valido.all():
        ejemplos = df.loc[~valido, ["FECHA_HORA", "Bloque_15min"]].head(10)
        raise ValueError(
            "Bloque_15min no coincide con el calendario de reloj ni con el mensual consecutivo. "
            "Revise el día del cambio y los archivos de origen. Ejemplos:\n"
            + ejemplos.to_string(index=False)
        )

    df["Bloque_15min_retiros"] = bloque_real.astype("Int32")
    n_ajustadas = int(original.ne(bloque_real).sum())
    log(f"Calendario septiembre: día corto={dia_cambio}; "
        f"{n_ajustadas:,} filas homologadas para retiros (resta de 4 bloques). "
        f"Índice mensual válido: 1..{dias_mes * 96 - 4}. Bloque_15min original conservado.")
    return df

def check_unique(df: pd.DataFrame, key: str, name: str, n_show=20):
    """Valida que 'key' sea única."""
    if key not in df.columns:
        raise ValueError(f"[CHECK {name}] ❌ No existe la columna '{key}'.")
    dup = df[df[key].duplicated(keep=False)]
    if not dup.empty:
        vc = dup[key].value_counts(dropna=False).head(n_show)
        raise ValueError(
            f"[CHECK {name}] ❌ '{key}' NO es único. Duplicados (top {n_show}):\n{vc}"
        )
    log(f"[CHECK {name}] ✅ '{key}' es único (n_unicos={df[key].nunique(dropna=True):,}).")

def check_unique_triplet_if_clave_repeats(
    df: pd.DataFrame,
    name: str,
    clave_col="clave",
    sum_col="Suministrador",
    tipo_col="Tipo_pago",
    n_show=20
):
    """
    Regla:
    - Idealmente 'clave' debería ser única
    - Si no lo es, al menos (clave, Suministrador, Tipo_pago) debe ser único
    """
    for c in (clave_col, sum_col, tipo_col):
        if c not in df.columns:
            raise ValueError(f"[CHECK {name}] ❌ Falta columna '{c}' para validar triplete.")

    dup_clave = df[df[clave_col].duplicated(keep=False)]
    if dup_clave.empty:
        log(f"[CHECK {name}] ✅ '{clave_col}' es único (n_unicos={df[clave_col].nunique(dropna=True):,}).")
        return

    n_claves_dup = dup_clave[clave_col].nunique(dropna=True)
    log(
        f"[CHECK {name}] ⚠️ '{clave_col}' NO es único. Claves duplicadas={n_claves_dup:,}. "
        f"Verificando triplete ({clave_col},{sum_col},{tipo_col})..."
    )

    trip = [clave_col, sum_col, tipo_col]
    dup_trip = df[df.duplicated(subset=trip, keep=False)]
    if not dup_trip.empty:
        vc = dup_trip.groupby(trip).size().sort_values(ascending=False).head(n_show)
        raise ValueError(
            f"[CHECK {name}] ❌ El triplete ({clave_col},{sum_col},{tipo_col}) NO es único. Top duplicados:\n{vc}"
        )

    log(f"[CHECK {name}] ✅ Triplete ({clave_col},{sum_col},{tipo_col}) es único.")

def check_pago_preserved(df_before, df_after, name, col="pago", tol_rel=1e-9):
    """Chequea que la suma total de 'col' se conserve tras un merge."""
    s0 = pago_sum(df_before, col)
    s1 = pago_sum(df_after, col)
    diff = s1 - s0
    rel = 0.0 if s0 == 0 else abs(diff) / abs(s0)
    log(f"[CHECK {name}] pago_before={s0:,.6f} | pago_after={s1:,.6f} | diff={diff:,.6f} | rel={rel:.2e}")
    if rel > tol_rel:
        raise ValueError(f"[CHECK {name}] ❌ El total de '{col}' cambió (rel={rel:.2e}).")

# =============================================================================
# 2) CONEXIÓN DuckDB
# =============================================================================
con = duckdb.connect()
con.execute("PRAGMA threads=4;")
con.execute("PRAGMA enable_progress_bar=false;")
log("Conectado a DuckDB.")

# =============================================================================
# 2.1) v11: RET = prorrata del mes + prorrata de los cuartos del mes anterior
#      (ventana 0). Los del mes anterior vienen con Cuarto de Hora -1, -2, ...
#      (el mismo Bloque_15min del SAE): no se cruzan con los del mes (1..N).
#      Su Clave_Anio_Mes (el mes anterior) se reemplaza por AAMM.
# =============================================================================
def _aamm_anterior(aamm: str) -> str:
    a, m = 2000 + int(aamm[:2]), int(aamm[2:])
    a, m = (a - 1, 12) if m == 1 else (a, m - 1)
    return f"{a % 100:02d}{m:02d}"

HAY_PRORRATA_ANTERIOR = (
    str(CSV_PRORRATA_MES_ANTERIOR).strip() != "" and Path(CSV_PRORRATA_MES_ANTERIOR).exists()
)
if HAY_PRORRATA_ANTERIOR:
    ruta_csv_ant = str(CSV_PRORRATA_MES_ANTERIOR).replace("'", "''")
    con.execute(f"""
    CREATE OR REPLACE TEMP VIEW ret_mes_anterior_csv AS
    SELECT * FROM read_csv_auto('{ruta_csv_ant}', header=true, all_varchar=true)
    """)
    cols_ant = set(con.execute("DESCRIBE SELECT * FROM ret_mes_anterior_csv").fetchdf()["column_name"])
    require_cols(cols_ant, ["Clave_Anio_Mes", "Suministrador", "Cuarto de Hora", "Medida_kWh", "Prorrata"],
                 CSV_PRORRATA_MES_ANTERIOR)
    claves_ant = set(
        con.execute("SELECT DISTINCT trim(Clave_Anio_Mes) FROM ret_mes_anterior_csv").fetchdf().iloc[:, 0]
    )
    if claves_ant != {_aamm_anterior(AAMM)}:
        raise ValueError(
            f"[{CSV_PRORRATA_MES_ANTERIOR}] Clave_Anio_Mes debe ser {_aamm_anterior(AAMM)} "
            f"(el mes anterior) y trae {sorted(claves_ant)}."
        )
    q_ant = con.execute(
        'SELECT MIN(TRY_CAST("Cuarto de Hora" AS INTEGER)), MAX(TRY_CAST("Cuarto de Hora" AS INTEGER)), '
        'COUNT(*) FILTER (WHERE TRY_CAST("Cuarto de Hora" AS INTEGER) IS NULL), COUNT(*) '
        "FROM ret_mes_anterior_csv"
    ).fetchone()
    if q_ant[2] or q_ant[1] is None or q_ant[1] >= 0:
        raise ValueError(
            f"[{CSV_PRORRATA_MES_ANTERIOR}] Cuarto de Hora debe ser negativo (-1, -2, ...: "
            f"cuartos del mes anterior) y trae de {q_ant[0]} a {q_ant[1]} ({q_ant[2]} inválidos)."
        )
    q_mes = con.execute(
        f"SELECT MIN(CAST(\"Cuarto de Hora\" AS INTEGER)) FROM read_parquet('{RET_PARQUET}')"
    ).fetchone()[0]
    if q_mes is not None and q_mes <= 0:
        raise ValueError(
            f"{RET_PARQUET} ya trae Cuarto de Hora <= 0: se confundiría con los del mes anterior."
        )

    # Tipos del parquet del mes: el CSV se lee como texto y se convierte a ellos.
    # Las columnas se buscan sin mayúsculas/minúsculas ("Tipo" o "tipo") y
    # "clave" sirve para "medidor" (y al revés). Los textos van tal cual,
    # sin recortar espacios: tienen que quedar iguales a los del parquet.
    ret_schema = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{RET_PARQUET}')").fetchdf()
    tipos = dict(zip(ret_schema["column_name"], ret_schema["column_type"]))
    por_nombre = {c.lower(): c for c in cols_ant}

    def _q(nombre):
        return '"' + str(nombre).replace('"', '""') + '"'

    def _columna_csv(col):
        otras = {"clave": ("medidor",), "medidor": ("clave",)}.get(col.lower(), ())
        for candidata in (col, *otras):
            if candidata.lower() in por_nombre:
                return por_nombre[candidata.lower()]
        return None

    partes = []
    for col, tipo in tipos.items():
        origen = _columna_csv(col)
        if col == "Clave_Anio_Mes":
            partes.append(f"CAST('{AAMM}' AS {tipo}) AS {_q(col)}")
        elif origen is None:
            partes.append(f"CAST(NULL AS {tipo}) AS {_q(col)}")
        elif str(tipo).upper().startswith("VARCHAR"):
            partes.append(f"CAST(NULLIF({_q(origen)}, '') AS {tipo}) AS {_q(col)}")
        else:
            partes.append(f"TRY_CAST(NULLIF(trim({_q(origen)}), '') AS {tipo}) AS {_q(col)}")
    con.execute(f"""
    CREATE OR REPLACE TEMP VIEW ret_ant AS
    SELECT {", ".join(partes)} FROM ret_mes_anterior_csv
    """)

    # Un medidor del mes anterior que también está en el mes (misma clave y
    # Suministrador) va con los datos descriptivos del mes (barra, tensión,
    # Retiro, Tipo): si no, por una diferencia de escritura entre los dos
    # parquet (un espacio, L vs L_D) sale en dos filas de la 9 y se cae el
    # check del triplete (clave, Suministrador, Tipo_pago). La prorrata y el
    # pago no cambian. Las diferencias se informan en el log.
    llave = next((c for c in ("clave", "medidor") if c in tipos), None)
    atributos = [c for c in ("nombre_barra", "tension", "nombre_barra_cmg", "Retiro", "Tipo", "tipo")
                 if c in tipos]
    if llave and "Suministrador" in tipos and atributos:
        ql = _q(llave)
        con.execute(f"""
        CREATE OR REPLACE TEMP TABLE atrib_mes AS
        SELECT r.{ql} AS _llave, r.Suministrador AS _sum,
               {", ".join(f"ANY_VALUE(r.{_q(c)}) AS {_q(c)}" for c in atributos)}
        FROM read_parquet('{RET_PARQUET}') r
        SEMI JOIN (SELECT DISTINCT {ql}, Suministrador FROM ret_ant) k
          ON r.{ql} = k.{ql} AND r.Suministrador = k.Suministrador
        GROUP BY 1, 2
        """)
        n_pares, n_en_mes = con.execute(f"""
        SELECT COUNT(*), COUNT(m._llave)
        FROM (SELECT DISTINCT {ql}, Suministrador FROM ret_ant) a
        LEFT JOIN atrib_mes m ON a.{ql} = m._llave AND a.Suministrador = m._sum
        """).fetchone()
        distinto = " OR ".join(f"a.{_q(c)} IS DISTINCT FROM m.{_q(c)}" for c in atributos)
        difs = con.execute(f"""
        SELECT DISTINCT a.{ql} AS clave, a.Suministrador,
               {", ".join(f"a.{_q(c)} AS {_q(c + ' mes anterior')}, m.{_q(c)} AS {_q(c + ' mes')}" for c in atributos)}
        FROM ret_ant a JOIN atrib_mes m ON a.{ql} = m._llave AND a.Suministrador = m._sum
        WHERE {distinto}
        ORDER BY 1, 2
        """).fetchdf()
        log(
            f"Prorrata mes anterior: {n_pares:,} medidor(es) (clave + Suministrador); "
            f"{n_en_mes:,} también están en {RET_PARQUET} y van con sus datos de ese mes; "
            f"{n_pares - n_en_mes:,} solo del mes anterior, con los suyos."
        )
        if len(difs):
            log(f"Prorrata mes anterior: {len(difs):,} medidor(es) con datos descriptivos distintos "
                f"entre los dos meses (se usan los del mes). Ejemplos:")
            for fila in difs.head(15).to_dict("records"):
                cambios = "; ".join(
                    f"{c}: {fila[c + ' mes anterior']!r} -> {fila[c + ' mes']!r}"
                    for c in atributos
                    if not (pd.isna(fila[c + ' mes anterior']) and pd.isna(fila[c + ' mes']))
                    and fila[c + ' mes anterior'] != fila[c + ' mes']
                )
                log(f"    {fila['clave']} / {fila['Suministrador']}: {cambios}")
        reemplazo = ", ".join(
            f"CASE WHEN m._llave IS NULL THEN a.{_q(c)} ELSE m.{_q(c)} END AS {_q(c)}"
            for c in atributos
        )
        fuente_ant = f"""
        SELECT a.* REPLACE ({reemplazo})
        FROM ret_ant a
        LEFT JOIN atrib_mes m ON a.{ql} = m._llave AND a.Suministrador = m._sum
        """
    else:
        fuente_ant = "SELECT * FROM ret_ant"
    con.execute(f"""
    CREATE OR REPLACE TEMP VIEW ret_all AS
    SELECT * FROM read_parquet('{RET_PARQUET}')
    UNION ALL
    {fuente_ant}
    """)
    log(
        f"RET + prorrata mes anterior: {q_ant[3]:,} filas de {CSV_PRORRATA_MES_ANTERIOR} "
        f"(Cuarto de Hora {q_ant[0]} a {q_ant[1]}, Clave_Anio_Mes -> {AAMM})."
    )
else:
    con.execute(f"CREATE OR REPLACE TEMP VIEW ret_all AS SELECT * FROM read_parquet('{RET_PARQUET}')")
    if str(CSV_PRORRATA_MES_ANTERIOR).strip():
        log(f"Prorrata mes anterior: no existe {CSV_PRORRATA_MES_ANTERIOR}; se omite.")

# =============================================================================
# 3) VALIDACIÓN DE ESQUEMAS (RET y PAGOS)
# =============================================================================
log("Leyendo esquema de RET...")
ret_desc = con.execute("DESCRIBE SELECT * FROM ret_all").fetchdf()
ret_cols = set(ret_desc["column_name"].tolist())

log("Leyendo esquema de PAGOS...")
pagos_desc = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{PAGOS_PARQUET}')").fetchdf()
pagos_cols = set(pagos_desc["column_name"].tolist())

# Columnas mínimas para el flujo
require_cols(pagos_cols, ["Bloque_15min", "Sobrecosto"], "PAGOS")
require_cols(ret_cols, ["Cuarto de Hora", "Suministrador", "Medida_kWh"], "RET (para prorrata_sum)")

required_ret_for_group = [
    "Clave_Anio_Mes", "nombre_barra", "tension", "nombre_barra_cmg",
    "Suministrador", "Retiro", "Prorrata", "Cuarto de Hora"
]
require_cols(ret_cols, required_ret_for_group, "RET (para group_query)")

# Detectar llave (clave o medidor) en RET
if "clave" in ret_cols:
    key_expr = "r.clave"
elif "medidor" in ret_cols:
    key_expr = "r.medidor"
else:
    raise ValueError("No encontré 'clave' ni 'medidor' en RET_PARQUET.")

# Tipo desde RET si existe (para trazabilidad)
tipo_ret_expr = (
    'r."Tipo"' if "Tipo" in ret_cols else ('r."tipo"' if "tipo" in ret_cols else "NULL::VARCHAR")
)

log("Esquemas OK.")

# =============================================================================
# 4) PAGOS LIMPIO (TODAS LAS COLUMNAS, SIN AGRUPAR)
#    - filtro: Sobrecosto+CO válido (numérico), no NaN, y distinto de 0
# =============================================================================
log("Leyendo pagos.parquet completo + filtrando Sobrecosto+CO (no NULL/NaN/0)...")

# Diagnóstico rápido: cuánto se elimina y por qué
stats_pagos = con.execute(f"""
SELECT
  COUNT(*) AS total_rows,
  SUM(CASE WHEN TRY_CAST(Sobrecosto AS DOUBLE) IS NULL THEN 1 ELSE 0 END) AS sob_null_or_bad,
  SUM(CASE WHEN TRY_CAST(Sobrecosto AS DOUBLE) = 0 THEN 1 ELSE 0 END)     AS sob_zero,
  SUM(CASE
        WHEN TRY_CAST(Sobrecosto AS DOUBLE) IS NOT NULL
         AND isnan(TRY_CAST(Sobrecosto AS DOUBLE))
        THEN 1 ELSE 0 END) AS sob_nan
FROM read_parquet('{PAGOS_PARQUET}')
""").fetchdf().iloc[0].to_dict()

pagos_full_clean_query = f"""
SELECT
  p.*,
  TRY_CAST(p.Sobrecosto AS DOUBLE) AS Sobrecosto_num
FROM read_parquet('{PAGOS_PARQUET}') p
WHERE
  TRY_CAST(p.Sobrecosto AS DOUBLE) IS NOT NULL
  AND NOT isnan(TRY_CAST(p.Sobrecosto AS DOUBLE))
  AND TRY_CAST(p.Sobrecosto AS DOUBLE) <> 0
"""

n_clean = con.execute(f"SELECT COUNT(*) FROM ({pagos_full_clean_query})").fetchone()[0]

log(
    "PAGOS filtro Sobrecosto+CO: "
    f"total={int(stats_pagos['total_rows']):,} | "
    f"sob_null/bad={int(stats_pagos['sob_null_or_bad']):,} | sob_zero={int(stats_pagos['sob_zero']):,} | sob_nan={int(stats_pagos['sob_nan']):,} | "
    f"limpio={n_clean:,} | eliminadas={int(stats_pagos['total_rows'])-n_clean:,}"
)

# Traer a pandas
df_pagos_limpio = con.execute(pagos_full_clean_query).fetchdf()

# Reemplazar Sobrecosto por el numérico limpio y eliminar auxiliar
df_pagos_limpio["Sobrecosto"] = df_pagos_limpio["Sobrecosto_num"]
df_pagos_limpio.drop(columns=["Sobrecosto_num"], inplace=True)

log(f"✅ df_pagos_limpio | shape={df_pagos_limpio.shape} (todas las columnas de pagos.parquet)")

# La misma llave normalizada alimenta el merge pandas y la agregación DuckDB.
df_pagos_limpio = preparar_bloque_retiros(
    df_pagos_limpio, AAMM, DIA_CAMBIO_HORA_SEPTIEMBRE
)

# =============================================================================
# 5) PRORRATA POR (Cuarto de Hora, Suministrador) DESDE RET
# =============================================================================
log("Calculando df_prorrata_sum (Cuarto de Hora x Suministrador) en DuckDB...")

prorrata_sum_query = f"""
WITH ret_cto_hora AS (
  SELECT
    CAST("Cuarto de Hora" AS INTEGER) AS cuarto_hora,
    SUM(CAST(Medida_kWh AS DOUBLE))   AS tot_medida_kwh
  FROM ret_all
  GROUP BY 1
),
ret_sum_cto_hora AS (
  SELECT
    CAST("Cuarto de Hora" AS INTEGER) AS cuarto_hora,
    Suministrador,
    SUM(CAST(Medida_kWh AS DOUBLE))   AS medida_kwh
  FROM ret_all
  GROUP BY 1, 2
)
SELECT
  s.cuarto_hora AS "Cuarto de Hora",
  s.Suministrador,
  s.medida_kwh     AS "Medida_kWh",
  t.tot_medida_kwh AS "tot_Medida_kWh",
  CASE
    WHEN t.tot_medida_kwh = 0 THEN NULL
    ELSE s.medida_kwh / t.tot_medida_kwh
  END AS prorrata
FROM ret_sum_cto_hora s
JOIN ret_cto_hora t
  ON s.cuarto_hora = t.cuarto_hora
ORDER BY 1, 2
"""
df_prorrata_sum = con.execute(prorrata_sum_query).fetchdf()
log(f"✅ df_prorrata_sum | shape={df_prorrata_sum.shape}")

# =============================================================================
# 6) df_pagos_prorrata = merge(pagos_limpio, prorrata_sum) por Cuarto de Hora
#    - En pagos, usar Bloque_15min_retiros (mensual consecutivo).
# =============================================================================
log("Creando columna 'Cuarto de Hora' desde 'Bloque_15min_retiros'...")

df_pagos_limpio["Cuarto de Hora"] = df_pagos_limpio["Bloque_15min_retiros"].astype("Int32")
df_prorrata_sum["Cuarto de Hora"] = pd.to_numeric(df_prorrata_sum["Cuarto de Hora"], errors="coerce").astype("Int32")

# En septiembre, verificar el rango de retiros y la cobertura antes del INNER.
# Evita perder pagos, incluidos los cuatro intervalos finales del mes.
if AAMM[2:] == "09":
    max_bloque = calendar.monthrange(2000 + int(AAMM[:2]), 9)[1] * 96 - 4
    q_retiros = df_prorrata_sum["Cuarto de Hora"]
    # v11: los negativos son la prorrata del mes anterior (ventana 0).
    if (q_retiros.isna() | ~(q_retiros.between(1, max_bloque) | q_retiros.lt(0))).any():
        raise ValueError(
            f"RET debe usar Cuarto de Hora mensual consecutivo entre 1 y {max_bloque}. "
            "Se encontraron valores nulos o fuera de rango."
        )
    sin_retiro = ~df_pagos_limpio["Cuarto de Hora"].isin(q_retiros)
    if sin_retiro.any():
        ejemplos = df_pagos_limpio.loc[
            sin_retiro, ["FECHA_HORA", "Bloque_15min", "Bloque_15min_retiros"]
        ].drop_duplicates().head(20)
        raise ValueError(
            f"Hay {int(sin_retiro.sum())} pagos sin bloque equivalente en RET. "
            "Se detiene el proceso para evitar pérdidas en el cruce. Ejemplos:\n"
            + ejemplos.to_string(index=False)
        )
    log("Calendario septiembre: todos los pagos tienen bloque equivalente en retiros.")

# En los demás meses se conserva el tratamiento previo de bloques inválidos.
n_before = len(df_pagos_limpio)
df_pagos_limpio = df_pagos_limpio[df_pagos_limpio["Cuarto de Hora"].notna()].copy()
log(f"Filas eliminadas por Bloque_15min inválido: {n_before - len(df_pagos_limpio):,}")

# v11: los pagos de la ventana 0 del mes anterior (Bloque_15min < 0) tienen
# que cruzar todos con su prorrata; si no, se perderían en el INNER sin aviso.
# El 0 no existe (el mes va de 1 en adelante y el anterior de -1 para atrás):
# un 0 no se sabe de qué mes es.
ceros = df_pagos_limpio["Cuarto de Hora"].eq(0).fillna(False)
if ceros.any():
    ejemplos = df_pagos_limpio.loc[ceros, ["FECHA_HORA", "Bloque_15min", "CONFIGURACION", "Tipo"]].head(10)
    raise ValueError(
        f"Hay {int(ceros.sum())} pagos con Bloque_15min = 0: no se sabe si son del mes o del "
        "anterior (el mes anterior va de -1 para atrás). Revise el archivo de origen. Ejemplos:\n"
        + ejemplos.to_string(index=False)
    )
previos = df_pagos_limpio["Cuarto de Hora"].lt(0).fillna(False)
if previos.any():
    total_prev = float(df_pagos_limpio.loc[previos, "Sobrecosto"].sum())
    sin_prorrata = previos & ~df_pagos_limpio["Cuarto de Hora"].isin(df_prorrata_sum["Cuarto de Hora"])
    if sin_prorrata.any():
        ejemplos = df_pagos_limpio.loc[sin_prorrata, ["FECHA_HORA", "Bloque_15min", "CONFIGURACION"]].head(10)
        raise ValueError(
            f"Hay {int(sin_prorrata.sum())} pagos del mes anterior (Bloque_15min < 0) sin prorrata"
            + ("" if HAY_PRORRATA_ANTERIOR else f": falta {CSV_PRORRATA_MES_ANTERIOR or 'CSV_PRORRATA_MES_ANTERIOR'}")
            + ". Se detiene para no perderlos. Ejemplos:\n" + ejemplos.to_string(index=False)
        )
    log(f"Ventana 0 del mes anterior: {int(previos.sum()):,} pagos con Bloque_15min < 0 "
        f"(total {total_prev:,.6f}), todos con prorrata.")

log("Generando df_pagos_prorrata (INNER) por 'Cuarto de Hora'...")
df_pagos_prorrata = pd.merge(
    df_pagos_limpio,
    df_prorrata_sum,
    on="Cuarto de Hora",
    how="inner",
    validate="many_to_many"
)
log(f"✅ df_pagos_prorrata | shape={df_pagos_prorrata.shape}")

# =============================================================================
# 7) PIPELINE ORIGINAL: pago agregado por (qh, Tipo) y aplicado sobre RET.Prorrata
# =============================================================================
require_cols(pagos_cols, ["Tipo"], "PAGOS (para pago_agg)")

log("Creando vista pagos_limpio_min para agregación (DuckDB)...")
# Reutiliza los pagos ya homologados; no vuelve a leer la llave original del parquet.
con.register("pagos_limpio_normalizado_df", df_pagos_limpio)
con.execute(f"""
CREATE OR REPLACE TEMP VIEW pagos_limpio_min AS
SELECT
  TRY_CAST(Bloque_15min_retiros AS INTEGER) AS Bloque_15min_retiros,
  TRIM(CAST("Tipo" AS VARCHAR))     AS Tipo,
  TRY_CAST(Sobrecosto AS DOUBLE)    AS Sobrecosto
FROM pagos_limpio_normalizado_df
WHERE
  TRY_CAST(Sobrecosto AS DOUBLE) IS NOT NULL
  AND NOT isnan(TRY_CAST(Sobrecosto AS DOUBLE))
  AND TRY_CAST(Sobrecosto AS DOUBLE) <> 0
  AND TRY_CAST(Bloque_15min_retiros AS INTEGER) IS NOT NULL
  AND TRIM(CAST("Tipo" AS VARCHAR)) <> ''
""")

count_query = f"""
WITH pago_agg AS (
  SELECT
    Bloque_15min_retiros AS qh,
    Tipo         AS Tipo_pago,
    SUM(Sobrecosto) AS Sobrecosto_agg
  FROM pagos_limpio_min
  GROUP BY 1,2
)
SELECT COUNT(*) AS n_registros
FROM ret_all r
JOIN pago_agg n
  ON CAST(r."Cuarto de Hora" AS INTEGER) = n.qh
"""

def _group_query(clave_mes_expr="r.Clave_Anio_Mes"):
    return f"""
WITH pago_agg AS (
  SELECT
    Bloque_15min_retiros AS qh,
    Tipo         AS Tipo_pago,
    SUM(Sobrecosto) AS Sobrecosto_agg
  FROM pagos_limpio_min
  GROUP BY 1,2
)
SELECT
  {clave_mes_expr} AS Clave_Anio_Mes,
  r.nombre_barra,
  r.tension,
  r.nombre_barra_cmg,
  r.Suministrador,
  r.Retiro,
  {key_expr} AS clave,
  n.Tipo_pago,
  {tipo_ret_expr} AS Tipo_ret,
  SUM(CAST(r.Prorrata AS DOUBLE) * n.Sobrecosto_agg) AS pago
FROM ret_all r
JOIN pago_agg n
  ON CAST(r."Cuarto de Hora" AS INTEGER) = n.qh
GROUP BY
  {clave_mes_expr},
  r.nombre_barra,
  r.tension,
  r.nombre_barra_cmg,
  r.Suministrador,
  r.Retiro,
  {key_expr},
  n.Tipo_pago,
  {tipo_ret_expr}
"""

log("Contando registros del join grande (diagnóstico)...")
n_join = con.execute(count_query).fetchone()[0]
log(f"Registros resultantes (join): {n_join:,}")

log("Ejecutando group_query (df_agrupado)...")
df_agrupado = con.execute(_group_query()).fetchdf()
log(f"✅ df_agrupado | shape={df_agrupado.shape} | pago_total={pago_sum(df_agrupado):,.6f}")

# 9 REAL (la que va al zip, 2026-12-21): sin reparto; los cuartos del mes
# anterior (Cuarto de Hora < 0) quedan con el Clave_Anio_Mes del mes anterior.
if HAY_PRORRATA_ANTERIOR:
    tipo_cam = dict(zip(ret_desc["column_name"], ret_desc["column_type"]))["Clave_Anio_Mes"]
    clave_mes_real = (
        f'CASE WHEN CAST(r."Cuarto de Hora" AS INTEGER) < 0 '
        f"THEN CAST('{_aamm_anterior(AAMM)}' AS {tipo_cam}) ELSE r.Clave_Anio_Mes END"
    )
    log("Ejecutando group_query real (Clave_Anio_Mes del mes anterior en la ventana 0)...")
    df_agrupado_real = con.execute(_group_query(clave_mes_real)).fetchdf()
else:
    df_agrupado_real = df_agrupado.copy()
log(f"✅ df_agrupado_real | shape={df_agrupado_real.shape} | pago_total={pago_sum(df_agrupado_real):,.6f}")

# =============================================================================
# 7.1) v12: MEDIDORES DEL MES ANTERIOR QUE NO ESTÁN EN EL MES (solo la 9)
# =============================================================================
# Pedido del usuario (2026-12-15): la 9 (y la hoja PAGO_RETIRO, que sale de
# lo mismo) es el reporte para que cada suministrador sepa cuánto cobrarle a
# sus clientes, y Plabacom lo homologa contra los medidores del balance del
# mes. Lo que paga cada suministrador (11 / PAGO_EMPRESAS) no cambia.
#   - Medidor del mes anterior que está en el mes (misma clave y
#     Suministrador): conserva su plata del mes anterior (prorrata original).
#   - Medidor que no está en el mes (siempre según kWh del mes, Medida_kWh
#     del parquet del mes con el signo del total del mes, es decir, -kWh si
#     los retiros vienen negativos; solo medidores con kWh > 0):
#       a) su Suministrador sigue en el mes: entre los medidores del mes del
#          MISMO Suministrador (aunque la clave siga con otro Suministrador);
#       b) su Suministrador ya no está, pero la clave sigue en el mes con
#          otro(s) Suministrador(es): a esa clave, dividida entre sus
#          Suministradores actuales según sus kWh en esa clave (2026-12-21);
#       c) no están ni el Suministrador ni la clave: entre todos los
#          medidores del mes.
# Se conserva el total por Tipo_pago (y por Suministrador, salvo b y c). El detalle queda en 02 Salida/<9>_reparto_mes_anterior.csv.
MISMO_SUM = "mismo Suministrador"
MISMA_CLAVE = "misma clave, Suministrador(es) actual(es)"
TODOS_MES = "todos los medidores del mes"


def _repartir_medidores_mes_anterior(df):
    llave_mes = next((c for c in ("clave", "medidor") if c in ret_cols), None)
    pares_ant = con.execute(f"""
        SELECT DISTINCT CAST({q_llave_ant} AS VARCHAR) AS clave, CAST(Suministrador AS VARCHAR) AS Suministrador
        FROM ret_ant
    """).fetchdf()
    mes = con.execute(f"""
        SELECT CAST(r."{llave_mes}" AS VARCHAR) AS clave, CAST(r.Suministrador AS VARCHAR) AS Suministrador,
               SUM(CAST(r.Medida_kWh AS DOUBLE)) AS kwh_mes,
               ANY_VALUE(r.nombre_barra) AS nombre_barra, ANY_VALUE(r.tension) AS tension,
               ANY_VALUE(r.nombre_barra_cmg) AS nombre_barra_cmg, ANY_VALUE(r.Retiro) AS Retiro,
               ANY_VALUE({tipo_ret_expr}) AS Tipo_ret
        FROM read_parquet('{RET_PARQUET}') r
        GROUP BY 1, 2
    """).fetchdf()
    en_mes = set(zip(mes["clave"], mes["Suministrador"]))
    huerfanos = {(c, s) for c, s in zip(pares_ant["clave"], pares_ant["Suministrador"])
                 if (c, s) not in en_mes}
    log(f"Mes anterior en la 9: {len(pares_ant):,} medidor(es) de la ventana; "
        f"{len(pares_ant) - len(huerfanos):,} están en el mes y conservan su plata; "
        f"{len(huerfanos):,} no están y su plata se reparte.")

    par = list(zip(df["clave"].astype(str), df["Suministrador"].astype(str)))
    marca = pd.Series([p in huerfanos for p in par], index=df.index)
    quitar = df[marca]
    otros = sorted(set(quitar["Tipo_pago"].astype(str)) - {"BESS"})
    if otros:
        raise ValueError(
            f"Medidores del mes anterior que no están en el mes traen Tipo_pago {otros}: "
            "solo debería haber BESS (la ventana del mes anterior). Revisar."
        )
    # Los retiros vienen con Medida_kWh negativo (2026-12-21: en 2611 casi
    # todos, y la Prorrata es positiva). Se toma el kWh con el signo del total
    # del mes, igual que la Prorrata (kWh / kWh total del cuarto): si no, los
    # Suministradores con retiros negativos parecen "sin medidores en el mes".
    kwh = pd.to_numeric(mes["kwh_mes"], errors="coerce").fillna(0)
    if kwh.sum() < 0:
        mes["kwh_mes"] = -kwh
        log("Mes anterior en la 9: Medida_kWh del mes viene negativa (retiros); se reparte según -kWh.")
    con_kwh = mes[pd.to_numeric(mes["kwh_mes"], errors="coerce").fillna(0) > 0].copy()
    if len(quitar) and con_kwh.empty:
        raise ValueError("El parquet del mes no trae kWh > 0: no se puede repartir.")
    sum_con_kwh = set(con_kwh["Suministrador"])
    claves_con_kwh = set(con_kwh["clave"])

    def _regla(clave, sumi):
        if sumi in sum_con_kwh:
            return MISMO_SUM
        if clave in claves_con_kwh:
            return MISMA_CLAVE
        return TODOS_MES

    q = quitar.assign(clave=quitar["clave"].astype(str),
                      Suministrador=quitar["Suministrador"].astype(str),
                      Tipo_pago=quitar["Tipo_pago"].astype(str))
    q["regla"] = [_regla(c, s) for c, s in zip(q["clave"], q["Suministrador"])]
    # La bolsa es por Suministrador (a, c) o por clave (b).
    q["clave_bolsa"] = q["clave"].where(q["regla"].eq(MISMA_CLAVE), "")
    bolsas = q.groupby(["regla", "Suministrador", "clave_bolsa", "Tipo_pago"], as_index=False)["pago"].sum()
    sin_sum = set(q.loc[q["regla"].ne(MISMO_SUM), "Suministrador"])
    for sumi in sorted(sin_sum):
        bs = bolsas[bolsas["Suministrador"] == sumi]
        b_cl = bs[bs["regla"] == MISMA_CLAVE]
        b_to = bs[bs["regla"] == TODOS_MES]
        partes = []
        if len(b_cl):
            partes.append(f"{b_cl['clave_bolsa'].nunique():,} clave(s) siguen con otro Suministrador: "
                          f"{b_cl['pago'].sum():,.2f} va a esas claves")
        if len(b_to):
            partes.append(f"{b_to['pago'].sum():,.2f} se reparte entre todos los medidores del mes")
        log(f"   ⚠️ {sumi}: sin medidores en el mes. " + "; ".join(partes) + ".")

    agregados, reparto = [], []
    for b in bolsas.itertuples(index=False):
        if b.regla == MISMO_SUM:
            destino = con_kwh[con_kwh["Suministrador"] == b.Suministrador]
        elif b.regla == MISMA_CLAVE:
            destino = con_kwh[con_kwh["clave"] == b.clave_bolsa]
        else:
            destino = con_kwh
        alcance = b.regla
        peso = (destino["kwh_mes"] / destino["kwh_mes"].sum()).to_numpy()
        nuevo = destino.drop(columns=["kwh_mes"]).copy()
        nuevo["Tipo_pago"] = b.Tipo_pago
        nuevo["pago"] = b.pago * peso
        agregados.append(nuevo)
        reparto.append(pd.DataFrame({
            "Suministrador de origen": b.Suministrador, "clave de origen": b.clave_bolsa or "(varias)",
            "Tipo_pago": b.Tipo_pago,
            "Repartido entre": alcance, "clave que recibe": destino["clave"].to_numpy(),
            "Suministrador que recibe": destino["Suministrador"].to_numpy(),
            "kWh del mes": destino["kwh_mes"].to_numpy(), "Peso": peso, "Recibe": b.pago * peso,
        }))

    if agregados:
        nuevos = pd.concat(agregados, ignore_index=True)
        nuevos["Clave_Anio_Mes"] = int(AAMM) if pd.api.types.is_numeric_dtype(df["Clave_Anio_Mes"]) else AAMM
        nuevos = nuevos[[c for c in df.columns]]
        llaves_grupo = [c for c in df.columns if c != "pago"]
        base = df[~marca].copy()
        for c in ("Tipo_pago", "Tipo_ret", "clave", "Suministrador"):
            base[c] = base[c].astype("string")
            nuevos[c] = nuevos[c].astype("string")
        salida = (pd.concat([base, nuevos], ignore_index=True)
                  .groupby(llaves_grupo, dropna=False, as_index=False, sort=False)["pago"].sum())
    else:
        salida = df

    # Controles: total por Tipo_pago igual; por Suministrador igual salvo
    # cuando algún Suministrador ya no está en el mes (b y c).
    antes = df.groupby(df["Tipo_pago"].astype(str))["pago"].sum()
    despues = salida.groupby(salida["Tipo_pago"].astype(str))["pago"].sum()
    dif = (despues.reindex(antes.index).fillna(0) - antes).abs()
    if (dif > 1e-6 * antes.abs().clip(lower=1)).any():
        raise ValueError(f"El reparto del mes anterior no conserva el pago por Tipo_pago:\n{dif}")
    s_antes = df.groupby(df["Suministrador"].astype(str))["pago"].sum()
    s_despues = salida.groupby(salida["Suministrador"].astype(str))["pago"].sum()
    if not sin_sum:
        s_dif = (s_despues.reindex(s_antes.index).fillna(0) - s_antes).abs()
        if (s_dif > 1e-6 * s_antes.abs().clip(lower=1)).any():
            raise ValueError("El reparto del mes anterior cambió el pago de algún Suministrador.")

    quitar_out = quitar.copy()
    quitar_out["repartido_entre"] = q["regla"].to_numpy()
    if len(quitar_out):
        ruta_detalle = Path(OUT_PAGO_RETIROS_PLABACOM_CSV)
        ruta_detalle = ruta_detalle.with_name(ruta_detalle.stem + "_reparto_mes_anterior.csv")
        ruta_detalle.parent.mkdir(parents=True, exist_ok=True)
        quitar_out.to_csv(ruta_detalle, index=False, encoding="utf-8-sig")
        log(f"Mes anterior en la 9: {len(huerfanos):,} medidor(es) sin el mes, "
            f"{quitar['pago'].sum():,.6f} repartidos: "
            + "; ".join(f"{r} {q.loc[q['regla'].eq(r), 'pago'].sum():,.2f}"
                        for r in (MISMO_SUM, MISMA_CLAVE, TODOS_MES) if q["regla"].eq(r).any())
            + f". Detalle -> {ruta_detalle}")

    try:
        _excel_reparto_mes_anterior(df, salida, pares_ant, huerfanos, quitar_out, reparto,
                                    s_antes, s_despues, sin_sum)
    except Exception as error:  # el Excel es un informe: si falla, la 9 sigue
        log(f"   ⚠️ No se pudo escribir el Excel del reparto del mes anterior: {error}")
    return salida


def _excel_reparto_mes_anterior(df, salida, pares_ant, huerfanos, quitar_out, reparto,
                                s_antes, s_despues, sin_sum):
    """Informe en logs_pipeline: la plata del mes, la del mes anterior y su reparto en la 9."""

    # La plata de los pagos (SAE y demás), por Tipo_pago: del mes (bloque >= 1)
    # y del mes anterior (bloque < 0).
    plata = con.execute("""
        SELECT Tipo AS Tipo_pago,
               SUM(CASE WHEN Bloque_15min_retiros > 0 THEN Sobrecosto ELSE 0 END) AS mes,
               SUM(CASE WHEN Bloque_15min_retiros < 0 THEN Sobrecosto ELSE 0 END) AS mes_anterior
        FROM pagos_limpio_min GROUP BY 1 ORDER BY 1
    """).fetchdf()
    # Lo del mes anterior que la prorrata pone en cada medidor de la ventana.
    ventana = con.execute(f"""
        WITH n AS (SELECT Bloque_15min_retiros AS qh, Tipo AS Tipo_pago, SUM(Sobrecosto) AS s
                   FROM pagos_limpio_min WHERE Bloque_15min_retiros < 0 GROUP BY 1, 2)
        SELECT CAST(r.{q_llave_ant} AS VARCHAR) AS clave, CAST(r.Suministrador AS VARCHAR) AS Suministrador,
               n.Tipo_pago, SUM(CAST(r.Prorrata AS DOUBLE) * n.s) AS pago
        FROM ret_all r JOIN n ON CAST(r."Cuarto de Hora" AS INTEGER) = n.qh
        GROUP BY 1, 2, 3
    """).fetchdf()
    ventana["esta"] = [(c, s) not in huerfanos for c, s in zip(ventana["clave"], ventana["Suministrador"])]

    n_no = len(huerfanos)
    total_ant = float(plata["mes_anterior"].sum())
    conserva = float(ventana.loc[ventana["esta"], "pago"].sum())
    sin_mes = float(quitar_out["pago"].sum()) if len(quitar_out) else 0.0
    def _por_regla(regla):
        return float(quitar_out.loc[quitar_out["repartido_entre"].eq(regla), "pago"].sum()) if len(quitar_out) else 0.0
    resumen = [
        ("PLATA (pagos de entrada)", None),
        *[(f"  {t}: del mes (bloques 1 en adelante)", float(m)) for t, m in zip(plata["Tipo_pago"], plata["mes"])],
        *[(f"  {t}: del mes anterior (bloques -1 para atrás)", float(a))
          for t, a in zip(plata["Tipo_pago"], plata["mes_anterior"]) if a],
        ("  Total del mes", float(plata["mes"].sum())),
        ("  Total del mes anterior", total_ant),
        ("", None),
        ("MES ANTERIOR EN LA 9", None),
        ("  Medidores de la ventana (clave + Suministrador)", len(pares_ant)),
        ("  Están en el mes (conservan su plata)", len(pares_ant) - n_no),
        ("  No están en el mes", n_no),
        ("  Plata del mes anterior que conservan los medidores del mes", conserva),
        ("  Plata de los medidores que no están", sin_mes),
        ("    a) su Suministrador sigue: entre sus medidores del mes (según kWh)", _por_regla(MISMO_SUM)),
        ("    b) su Suministrador no está, la clave sigue: a esa clave, entre sus Suministradores actuales (según kWh)",
         _por_regla(MISMA_CLAVE)),
        ("    c) no están ni el Suministrador ni la clave: entre todos los medidores del mes (según kWh)",
         _por_regla(TODOS_MES)),
        ("  Suministradores sin medidores en el mes", ", ".join(sorted(sin_sum)) or "ninguno"),
        ("", None),
        ("CONTROL", None),
        ("  Total de la 9 antes del reparto", float(df["pago"].sum())),
        ("  Total de la 9 después del reparto", float(salida["pago"].sum())),
        ("  Diferencia", round(float(salida["pago"].sum() - df["pago"].sum()), 6)),
    ]

    por_sum = pd.DataFrame({"Suministrador": sorted(set(ventana["Suministrador"]) | set(s_antes.index))})
    v = ventana.groupby("Suministrador")
    por_sum["Mes anterior (prorrata original)"] = por_sum["Suministrador"].map(v["pago"].sum()).fillna(0.0)
    por_sum["Conservan medidores del mes"] = por_sum["Suministrador"].map(
        ventana[ventana["esta"]].groupby("Suministrador")["pago"].sum()).fillna(0.0)
    por_sum["De medidores que no están"] = por_sum["Suministrador"].map(
        ventana[~ventana["esta"]].groupby("Suministrador")["pago"].sum()).fillna(0.0)
    por_sum["Medidores que no están"] = por_sum["Suministrador"].map(
        pd.Series([s for _, s in huerfanos]).value_counts()).fillna(0).astype(int)
    reglas = (quitar_out.assign(Suministrador=quitar_out["Suministrador"].astype(str))
              .groupby("Suministrador")["repartido_entre"]
              .agg(lambda x: " + ".join(r for r in (MISMO_SUM, MISMA_CLAVE, TODOS_MES) if r in set(x)))
              if len(quitar_out) else pd.Series(dtype=str))
    por_sum["Se reparte en"] = por_sum["Suministrador"].map(reglas).fillna("")
    por_sum["9 antes del reparto"] = por_sum["Suministrador"].map(s_antes).fillna(0.0)
    por_sum["9 después del reparto"] = por_sum["Suministrador"].map(s_despues).fillna(0.0)
    por_sum["Diferencia"] = (por_sum["9 después del reparto"] - por_sum["9 antes del reparto"]).round(6)

    detalle = (pd.concat(reparto, ignore_index=True) if reparto else
               pd.DataFrame(columns=["Suministrador de origen", "clave de origen", "Tipo_pago", "Repartido entre",
                                     "clave que recibe", "Suministrador que recibe",
                                     "kWh del mes", "Peso", "Recibe"]))
    recibe = (detalle.groupby(["clave que recibe", "Suministrador que recibe", "Tipo_pago"], as_index=False)
              .agg(**{"kWh del mes": ("kWh del mes", "first"), "Recibe": ("Recibe", "sum")})
              .sort_values("Recibe", ascending=False))
    hojas = {
        "Resumen": pd.DataFrame(resumen, columns=["Concepto", "Valor"]),
        "Por Suministrador": por_sum,
        "Medidores que no están": quitar_out,
        "Lo que recibe cada medidor": recibe,
    }
    tope = 1_000_000  # Excel admite 1.048.576 filas por hoja
    if len(detalle) <= tope:
        hojas["Reparto por medidor"] = detalle
    else:
        log(f"   ⚠️ El reparto detallado tiene {len(detalle):,} filas (más de lo que cabe en Excel): "
            "el informe trae solo el total que recibe cada medidor.")
    carpeta = Path(__file__).resolve().parent / "logs_pipeline"
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"reparto_mes_anterior_{AAMM}_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
    with pd.ExcelWriter(str(ruta), engine="xlsxwriter") as xl:
        dinero = xl.book.add_format({"num_format": "#,##0.00"})
        for nombre, hoja in hojas.items():
            hoja.to_excel(xl, sheet_name=nombre, index=False)
            ws = xl.sheets[nombre]
            for k, col in enumerate(hoja.columns):
                ancho = min(60, max(12, len(str(col)) + 2,
                                    int(hoja[col].astype(str).str.len().max() or 0) + 2 if len(hoja) else 12))
                es_plata = nombre == "Resumen" and col == "Valor" or col in (
                    "pago", "Recibe", "Mes anterior (prorrata original)", "Conservan medidores del mes",
                    "De medidores que no están", "9 antes del reparto", "9 después del reparto", "Diferencia")
                ws.set_column(k, k, ancho, dinero if es_plata else None)
            ws.freeze_panes(1, 0)
    log(f"Mes anterior en la 9: informe -> {ruta}")


if HAY_PRORRATA_ANTERIOR:
    q_llave_ant = '"' + next(c for c in ("clave", "medidor") if c in ret_cols) + '"'
    df_agrupado = _repartir_medidores_mes_anterior(df_agrupado)
    log(f"✅ df_agrupado (con el reparto del mes anterior) | shape={df_agrupado.shape} "
        f"| pago_total={pago_sum(df_agrupado):,.6f}")

check_unique_triplet_if_clave_repeats(df_agrupado, "DF_AGRUPADO", "clave", "Suministrador", "Tipo_pago")

# En la real, un medidor que está en los dos meses sale en dos filas (mes
# anterior y mes): la llave única incluye Clave_Anio_Mes.
_llave_real = ["Clave_Anio_Mes", "clave", "Suministrador", "Tipo_pago"]
_dup_real = df_agrupado_real[df_agrupado_real.duplicated(subset=_llave_real, keep=False)]
if not _dup_real.empty:
    raise ValueError(
        "[CHECK DF_AGRUPADO_REAL] ❌ (Clave_Anio_Mes, clave, Suministrador, Tipo_pago) NO es único. Top:\n"
        + str(_dup_real.groupby(_llave_real).size().sort_values(ascending=False).head(20))
    )
log("[CHECK DF_AGRUPADO_REAL] ✅ (Clave_Anio_Mes, clave, Suministrador, Tipo_pago) es único.")
check_pago_preserved(df_agrupado, df_agrupado_real, name="9_REAL_VS_PLABACOM", col="pago")

for _df in (df_agrupado, df_agrupado_real):
    _df["Tipo_pago"] = _df["Tipo_pago"].astype("category")
    _df["Tipo_ret"]  = _df["Tipo_ret"].astype("category")

# =============================================================================
# 8) COORDINADOS (Excel): leer, limpiar, validar key única (Suministrador)
# =============================================================================
log(f"Leyendo Excel coordinados: {COORD_XLSX} (hoja '{COORD_SHEET}', cols {COORD_USECOLS})...")
df_coord = pd.read_excel(
    COORD_XLSX,
    sheet_name=COORD_SHEET,
    usecols=COORD_USECOLS,
    skiprows=0
)

# Normalizar nombres
df_coord.rename(
    columns={"Nombre Corto": "Suministrador", "Código Coordinado": "empresa"},
    inplace=True
)

log("Limpieza df_coord[Suministrador] (NaN / vacíos / 'nan')...")
n0 = len(df_coord)
df_coord["Suministrador"] = df_coord["Suministrador"].astype("string").str.strip()
df_coord = df_coord[df_coord["Suministrador"].notna()]
df_coord = df_coord[df_coord["Suministrador"] != ""]
df_coord = df_coord[df_coord["Suministrador"].str.lower() != "nan"]
log(f"Filas eliminadas por Suministrador vacío/NaN: {n0 - len(df_coord):,} (quedan {len(df_coord):,})")

df_coord["empresa"] = pd.to_numeric(df_coord["empresa"], errors="coerce").fillna(-1).astype(int)
log(f"✅ df_coord | shape={df_coord.shape} | suministradores_unicos={df_coord['Suministrador'].nunique():,}")

check_unique(df_coord, "Suministrador", name="DF_COORD")

# Normalizar Suministrador en df_agrupado antes del merge
df_agrupado["Suministrador"] = df_agrupado["Suministrador"].astype("string").str.strip()
df_agrupado_real["Suministrador"] = df_agrupado_real["Suministrador"].astype("string").str.strip()

# =============================================================================
# 9) MERGE FINAL + CHECK CONSERVACIÓN DE PAGO
# =============================================================================
log("Merge df_agrupado + df_coord (INNER) por Suministrador...")
df_pagos_medidor_plaba = pd.merge(
    df_agrupado,
    df_coord,
    on="Suministrador",
    how="inner",
    validate="many_to_one"
)

log(f"✅ df_pagos_medidor_plaba | shape={df_pagos_medidor_plaba.shape} | pago_total={pago_sum(df_pagos_medidor_plaba):,.6f}")
check_pago_preserved(df_agrupado, df_pagos_medidor_plaba, name="MERGE_COORD", col="pago")

df_pagos_medidor_real = pd.merge(
    df_agrupado_real,
    df_coord,
    on="Suministrador",
    how="inner",
    validate="many_to_one"
)
check_pago_preserved(df_agrupado_real, df_pagos_medidor_real, name="MERGE_COORD_REAL", col="pago")

# =============================================================================
# 10) EXPORT PRINCIPAL
# =============================================================================
# pago_retiro.parquet (hoja PAGO_RETIRO de la 4) sale de la 9 real (2026-12-21).
log(
    f"Exportando -> {OUT_FILE} (9 real) | filas={len(df_pagos_medidor_real):,} "
    f"| cols={df_pagos_medidor_real.shape[1]:,} | pago_total={pago_sum(df_pagos_medidor_real):,.6f}"
)
df_pagos_medidor_real.to_parquet(OUT_FILE, index=False, engine="pyarrow", compression="zstd")
log(f"✅ Export listo -> {OUT_FILE}")

# Salida solicitada: dos 9 (2026-12-21).
#   - PLABACOM: con el reparto del mes anterior, todo con Clave_Anio_Mes = AAMM.
#   - Real (va al zip): sin reparto, ventana 0 con el Clave_Anio_Mes del mes anterior.
for ruta_9, df_9 in ((OUT_PAGO_RETIROS_PLABACOM_CSV, df_pagos_medidor_plaba),
                     (OUT_PAGO_RETIROS_CSV, df_pagos_medidor_real)):
    out_csv_path = Path(ruta_9)
    out_csv_path.parent.mkdir(parents=True, exist_ok=True)
    df_9.to_csv(out_csv_path, index=False, encoding="utf-8-sig")
    meses = ", ".join(sorted(df_9["Clave_Anio_Mes"].astype(str).unique()))
    log(f"✅ Export listo -> {out_csv_path} | filas={len(df_9):,} | Clave_Anio_Mes={meses} "
        f"| pago_total={pago_sum(df_9):,.6f}")

# =============================================================================
# 11) PAGOS PRORRATEADOS POR FILA (df_pagos_prorrata)
# =============================================================================
# Importante: aquí estás usando la prorrata calculada por (qh, suministrador)
# y la aplicas a un Sobrecosto "por fila de pagos".
# OJO: este cálculo tiene sentido si Sobrecosto es atribuible al "Suministrador"
# y estás ok con que el merge duplicará filas por suministrador (many-to-many).
log("Calculando pago_prorrateado = prorrata * Sobrecosto/CO (por fila en df_pagos_prorrata)...")
df_pagos_prorrata["pago_prorrateado"] = (
    pd.to_numeric(df_pagos_prorrata["prorrata"], errors="coerce") *
    pd.to_numeric(df_pagos_prorrata["Sobrecosto"], errors="coerce")
)

OUT_PRORR = env("OUT_PRORR", "pagos_prorrateados.parquet")
df_pagos_prorrata.to_parquet(OUT_PRORR, index=False, engine="pyarrow", compression="zstd")
log(f"✅ Export listo -> {OUT_PRORR}")

cols = ["Bloque_15min", "CONFIGURACION", "Tipo"]  # <-- cambia por tus 3 columnas reales

# DataFrame con combinaciones únicas (solo esas 3 columnas)
df_comb = df_pagos_prorrata[cols].drop_duplicates().reset_index(drop=True)
'''

# -----------------------------------------------------------------------------
# SCRIPT 02: 02 genera pagos por empresa.py
# -----------------------------------------------------------------------------
SCRIPT_02 = r'''
# -*- coding: utf-8 -*-
"""
Created on Mon Feb  9 00:37:25 2026

@author: Freddy.Arriagada
"""

import time
from datetime import datetime

import duckdb
import pandas as pd

import os
import sys

# --- UTF-8 safe stdout/stderr (evita UnicodeEncodeError por emojis) ---
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def env(name: str, default, cast=str):
    """
    Lee variable de entorno.
    Si no existe / viene vacía, retorna default.
    """
    v = os.getenv(name)
    if v is None or str(v).strip() == "":
        return default
    try:
        return cast(v)
    except Exception:
        return default
# =========================
# CONFIG
# =========================
PARQUET_IN = env("PARQUET_IN", "pagos_prorrateados.parquet")
XLSX_CENTRALES = env("XLSX_CENTRALES", "Central Empresa.xlsx")

PARQUET_JOIN_OUT = env("PARQUET_JOIN_OUT", "pagos_prorrateados_completo.parquet")
PARQUET_EMP_OUT  = env("PARQUET_EMP_OUT", "pago_empresas.parquet")

THREADS = env("THREADS", 8, int)
COUNT_ROWS_EACH_STEP = bool(int(env("COUNT_ROWS_EACH_STEP", 1, int)))
SHOW_TOP = env("SHOW_TOP", 20, int)
# =========================


def log(msg: str):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)

class Timer:
    def __init__(self, label: str):
        self.label = label
        self.t0 = None
    def __enter__(self):
        self.t0 = time.perf_counter()
        log(f"▶ {self.label} ...")
        return self
    def __exit__(self, exc_type, exc, tb):
        dt = time.perf_counter() - self.t0
        if exc_type is None:
            log(f"✔ {self.label} ({dt:.2f}s)")
        else:
            log(f"✖ {self.label} falló ({dt:.2f}s): {exc}")
        return False

def sql_exec(con, label: str, sql: str, count_table: str | None = None):
    with Timer(label):
        con.execute(sql)
        if COUNT_ROWS_EACH_STEP and count_table:
            n = con.execute(f"SELECT COUNT(*) FROM {count_table};").fetchone()[0]
            log(f"   ↳ {count_table}: {n:,} filas")

def sql_df(con, label: str, sql: str) -> pd.DataFrame:
    with Timer(label):
        return con.execute(sql).fetchdf()


log("🚀 Inicio")

# 1) Conexión DuckDB
with Timer("Conectar DuckDB (in-memory)"):
    con = duckdb.connect(database=":memory:")
    con.execute(f"PRAGMA threads={THREADS};")
    con.execute("PRAGMA enable_progress_bar=false;")

# 2) Leer Excel (normalmente chico)
with Timer("Leer Excel de centrales"):
    centrales = pd.read_excel(XLSX_CENTRALES, engine="openpyxl")
    if "Central" in centrales.columns:
        centrales["Central"] = centrales["Central"].astype(str).str.strip()
    log(f"   ↳ centrales: {len(centrales):,} filas | {centrales.shape[1]} columnas")

with Timer("Registrar centrales en DuckDB"):
    con.register("centrales_df", centrales)

# 3) Crear VIEW pagos desde Parquet
sql_exec(
    con,
    "Crear VIEW pagos desde Parquet",
    f"""
    CREATE VIEW pagos AS
    SELECT *
    FROM read_parquet('{PARQUET_IN}');
    """
)

if COUNT_ROWS_EACH_STEP:
    n_pagos = con.execute("SELECT COUNT(*) FROM pagos;").fetchone()[0]
    log(f"   ↳ pagos: {n_pagos:,} filas")

# 4) JOIN (equivalente al merge inner)
sql_exec(
    con,
    "Crear tabla ppe (JOIN pagos ⨝ centrales)",
    """
    CREATE TABLE ppe AS
    SELECT
        p.*,
        c.*
    FROM pagos p
    JOIN centrales_df c
      ON trim(cast(p.CONFIGURACION as varchar)) = trim(cast(c.Central as varchar));
    """,
    count_table="ppe"
)

# 5) CONFIGURACION faltantes (no matchearon)
faltan = con.execute("""
WITH cfg AS (
  SELECT DISTINCT
    CONFIGURACION AS cfg_raw,
    trim(cast(CONFIGURACION as varchar)) AS cfg_key
  FROM pagos
  WHERE CONFIGURACION IS NOT NULL
),
cen AS (
  SELECT DISTINCT
    trim(cast(Central as varchar)) AS cfg_key
  FROM centrales_df
)
SELECT
  cfg_raw AS CONFIGURACION
FROM cfg
LEFT JOIN cen USING (cfg_key)
WHERE cen.cfg_key IS NULL
ORDER BY 1;
""").fetchdf()

log(f"   ↳ faltan: {len(faltan):,} configuraciones (distinct)")

# -----------------------------------------------------------------------------
# 5.1) Reporte visible de configuraciones faltantes
#      - La salida queda SOLO en CSV.
#      - Se muestra un bloque muy visible por pantalla para que el usuario no lo pase por alto.
# -----------------------------------------------------------------------------
BANNER = "=" * 100
if not faltan.empty:
    faltantes_csv = "configuraciones_faltantes.csv"
    faltan.to_csv(faltantes_csv, index=False, encoding="utf-8-sig")

    print("\n" + BANNER)
    print("⚠️  ATENCIÓN: CONFIGURACIONES FALTANTES EN 'Central Empresa.xlsx'")
    print(BANNER)
    print(f"Se encontraron {len(faltan):,} configuración(es) de pagos que NO tienen match en la columna 'Central'.")
    print(f"Archivo generado para revisión: {faltantes_csv}")
    print("-" * 100)
    print("Listado de configuraciones faltantes:")
    for i, cfg in enumerate(faltan["CONFIGURACION"].astype(str).tolist(), start=1):
        print(f"  {i:>3}. {cfg}")
    print(BANNER + "\n")

    log(f"   ↳ Exportado SOLO CSV: {faltantes_csv}")

    raise RuntimeError(
        f"Proceso interrumpido: se encontraron {len(faltan):,} configuración(es) faltante(s). "
        f"Revisa y corrige el archivo {faltantes_csv} antes de volver a ejecutar el pipeline."
    )
else:
    print("\n" + BANNER)
    print("✅ OK: NO HAY CONFIGURACIONES FALTANTES")
    print(BANNER + "\n")

# 6) Resumen por grupo
cols_grp = ["CONFIGURACION", "UNIDAD GENERADORA", "Suministrador", "Empresa", 'Tipo']
grp_select = ", ".join([f'"{c}"' for c in cols_grp])

sql_exec(
    con,
    "Crear tabla resumen (GROUP BY)",
    f"""
    CREATE TABLE resumen AS
    SELECT
      {grp_select},
      SUM(CAST(pago_prorrateado AS DOUBLE)) AS pago_prorrateado
    FROM ppe
    GROUP BY {grp_select};
    """,
    count_table="resumen"
)


# 7) Transacciones: RECIBE / PAGA (sin pivot)
sql_exec(
    con,
    "Crear tabla transacciones (RECIBE/PAGA)",
    """
    CREATE TABLE transacciones AS
    SELECT
      Empresa,Tipo,
      'RECIBE' AS transaccion,
      SUM(pago_prorrateado) AS pago_prorrateado
    FROM resumen
    GROUP BY Empresa, Tipo
    UNION ALL
    SELECT
      Suministrador AS Empresa,Tipo,
      'PAGA' AS transaccion,
      SUM(pago_prorrateado) AS pago_prorrateado
    FROM resumen
    GROUP BY Suministrador, Tipo;
    """,
    count_table="transacciones"
)


# 8) Exportar SOLO estos dos
sql_exec(
    con,
    f"Exportar ppe -> {PARQUET_JOIN_OUT}",
    f"COPY ppe TO '{PARQUET_JOIN_OUT}' (FORMAT PARQUET);"
)
sql_exec(
    con,
    f"Exportar transacciones -> {PARQUET_EMP_OUT}",
    f"COPY transacciones TO '{PARQUET_EMP_OUT}' (FORMAT PARQUET);"
)

RESUMEN_XLSX = "resumen_por_grupo.xlsx"
df_res_all = con.execute("SELECT * FROM resumen;").fetchdf()
df_res_all.to_excel(RESUMEN_XLSX, index=False)
log(f"✅ Exportado {RESUMEN_XLSX}")


log("✅ Exportado:")
log(f" - {PARQUET_JOIN_OUT}")
log(f" - {PARQUET_EMP_OUT}")



log("🏁 Fin")
'''

# -----------------------------------------------------------------------------
# SCRIPT 03: 03 genera planilla 4 y Sob.py
# -----------------------------------------------------------------------------
SCRIPT_03 = r'''
# -*- coding: utf-8 -*-
"""
Created on Wed Feb 11 17:23:04 2026

@author: Freddy.Arriagada
"""

import pandas as pd
from datetime import datetime
from pathlib import Path  # <-- NUEVO (para manejar rutas)

import os
import sys

# --- UTF-8 safe stdout/stderr (evita UnicodeEncodeError por emojis) ---
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def env(name: str, default, cast=str):
    """
    Lee variable de entorno.
    Si no existe / viene vacía, retorna default.
    """
    v = os.getenv(name)
    if v is None or str(v).strip() == "":
        return default
    try:
        return cast(v)
    except Exception:
        return default
# =============================================================================
# CONFIG
# =============================================================================
PAGO_EMPRESAS_PARQUET = env("PAGO_EMPRESAS_PARQUET", "pago_empresas.parquet")
PAGOS_PRORR_PARQUET   = env("PAGOS_PRORR_PARQUET", "pagos_prorrateados_completo.parquet")

PAGO_RETIRO_PARQUET   = env("PAGO_RETIRO_PARQUET", "pago_retiro.parquet")
CENTRALES_XLSX        = env("CENTRALES_XLSX", "Central Empresa.xlsx")
CENTRALES_SHEET_IN    = "Configuracion Empresa"  # hoja dentro del Excel de entrada (si no existe, lee la primera)

# xxxx: pre / def / rpre / rdef (ajústalo tú)
XXXX = env("XXXX", "pre")

# Reglas por Tipo -> nombre de archivo
TIPO_GRUPOS = [
    {
        "name": "CFrec",
        "tipos": ("C.Frec", 'CO', 'CO_ERNC', 'BESS', 'CPF(+)', 'CPF(-)', 'CSF(+)', 'CSF(-)', 'CTF(+)', 'CTF(-)', 'CRA', 'REA'),
        "filename_tpl": "4_REMUNERACIÓN_SC_CO_Y_Pagos_Retiros_{AAMM}_{XXXX}.xlsx",
    },
    {
        "name": "Sobrecostos",
        "tipos": ("SCMT", "OTRO"),
        "filename_tpl": "Pago_Sobrecostos_{AAMM}.xlsx",
    },
]

EXCEL_MAX_ROWS = env("EXCEL_MAX_ROWS", 1_048_576, int)

# =============================================================================
# Helpers
# =============================================================================
def log(msg: str):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}")

def require_cols(df: pd.DataFrame, required, df_name="df"):
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{df_name} no tiene columnas requeridas: {missing}. Columnas actuales: {list(df.columns)}")

def parsear_fechas_pagos(serie):
    """Acepta ISO y día-mes-año por fila, sin confundir día con mes."""
    texto = serie.astype("string").str.strip().str.replace("T", " ", regex=False)
    fechas = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    for base in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        for sufijo in (" %H:%M:%S.%f", " %H:%M:%S", " %H:%M", ""):
            pendientes = fechas.isna() & texto.notna()
            if not pendientes.any():
                break
            fechas.loc[pendientes] = pd.to_datetime(
                texto.loc[pendientes], format=base + sufijo, errors="coerce"
            )
    return fechas


def infer_aamm_from_fecha_hora(df: pd.DataFrame, col="FECHA_HORA") -> str:
    """
    Devuelve AAMM en formato YYMM (ej: 2026-01 -> 2601).
    Si hay más de un mes, elige el más frecuente y lo informa por log.
    """
    require_cols(df, [col], "df_pagos_prorrateados")
    # v11: los pagos de la ventana 0 del mes anterior (Bloque_15min < 0)
    # traen su fecha real (ej. 31-10 en noviembre): no cuentan para el mes
    # ni para el aviso de "múltiples meses".
    if "Bloque_15min" in df.columns:
        bloque = pd.to_numeric(df["Bloque_15min"], errors="coerce")
        df = df.loc[~bloque.lt(0).fillna(False)]
    dt = parsear_fechas_pagos(df[col])
    dt = dt.dropna()
    if dt.empty:
        raise ValueError(f"No se pudo inferir AAMM: '{col}' viene todo nulo o inválido.")

    ym = dt.dt.to_period("M")
    counts = ym.value_counts()
    top = counts.index[0]  # periodo más frecuente
    if len(counts) > 1:
        log(f"⚠️ Se detectaron múltiples meses en {col}: {list(counts.index.astype(str))}. "
            f"Se usará el más frecuente: {str(top)}")

    year = int(str(top)[:4])
    month = int(str(top)[5:7])
    aamm = f"{year % 100:02d}{month:02d}"
    return aamm

# -----------------------------------------------------------------------------
# PRESENTACIÓN EN EXCEL (CAMBIO MÍNIMO)
# -----------------------------------------------------------------------------
# Queremos que en el EXCEL se vea "SC_SSCC" en vez de "C.Frec",
# pero SIN tocar los filtros ni la lógica (se sigue filtrando por "C.Frec").
# Por eso, aplicamos este renombre SOLO al final, justo antes de escribir a Excel.
DISPLAY_RENAME = {"C.Frec": "SC_SSCC"}

# Tipos que deben alimentar exclusivamente la hoja PAGO_Configuracion
# del archivo 4_REMUNERACIÓN_...
# Nota: internamente SC_SSCC corresponde a C.Frec.
TIPOS_PAGO_CONFIGURACION_4_REM = ("C.Frec", "CO")

def apply_display_rename_df(df: pd.DataFrame) -> pd.DataFrame:
    """Reemplaza valores en celdas (solo presentación)."""
    out = df.copy()
    for col in out.columns:
        serie = out[col]
        if isinstance(serie.dtype, pd.CategoricalDtype):
            categorias = [DISPLAY_RENAME.get(c, c) for c in serie.cat.categories]
            if len(set(categorias)) == len(categorias):
                out[col] = serie.cat.rename_categories(categorias)
            else:
                # Si C.Frec y SC_SSCC ya coexistían, fusionar sus categorías.
                valores = serie.astype(object).map(lambda v: DISPLAY_RENAME.get(v, v))
                out[col] = pd.Categorical(
                    valores,
                    categories=list(dict.fromkeys(categorias)),
                    ordered=serie.cat.ordered,
                )
        else:
            out[col] = serie.replace(DISPLAY_RENAME)
    return out

def apply_display_rename_pivot(pt: pd.DataFrame) -> pd.DataFrame:
    """
    Reemplaza el nivel 0 del MultiIndex de columnas (Tipo) para que el encabezado
    muestre "SC_SSCC". No cambia la data base ni los filtros previos.
    """
    pt2 = pt.copy()
    if isinstance(pt2.columns, pd.MultiIndex):
        pt2 = pt2.rename(columns=DISPLAY_RENAME, level=0)
    else:
        pt2 = pt2.rename(columns=DISPLAY_RENAME)
    return pt2

# =============================================================================
# Pivots / filtros
# =============================================================================
def build_pivot_pago_config(df_pagos_prorrateados: pd.DataFrame) -> pd.DataFrame:
    require_cols(df_pagos_prorrateados, ["Bloque_15min", "Empresa", "CONFIGURACION", "pago_prorrateado"], "df_pagos_prorrateados_filtrado")
    df1 = df_pagos_prorrateados[["Bloque_15min", "Empresa", "CONFIGURACION", "pago_prorrateado"]].copy()
    df1["pago_prorrateado"] = pd.to_numeric(df1["pago_prorrateado"], errors="coerce").fillna(0)

    pt = pd.pivot_table(
        df1,
        index="Bloque_15min",
        columns=["Empresa", "CONFIGURACION"],
        values="pago_prorrateado",
        aggfunc="sum",
        fill_value=0,
    )
    return pt

def build_pivot_pago_empresas(df_pago_empresas: pd.DataFrame) -> pd.DataFrame:
    require_cols(df_pago_empresas, ["Empresa", "Tipo", "transaccion", "pago_prorrateado"], "df_pago_empresas_filtrado")

    df2 = df_pago_empresas[["Empresa", "transaccion", "pago_prorrateado",'Tipo']].copy()
    df2["pago_prorrateado"] = pd.to_numeric(df2["pago_prorrateado"], errors="coerce").fillna(0)

    pt = pd.pivot_table(
        df2,
        index="Empresa",
        columns=['Tipo',"transaccion"],
        values="pago_prorrateado",
        aggfunc="sum",
        fill_value=0,
    )
    return pt

def filter_pago_empresas(df_pago_empresas_full: pd.DataFrame,
                         df_pagos_filtrado: pd.DataFrame,
                         tipos: tuple) -> pd.DataFrame:
    if "Tipo" in df_pago_empresas_full.columns:
        return df_pago_empresas_full[df_pago_empresas_full["Tipo"].isin(tipos)].copy()

    if "transaccion" in df_pagos_filtrado.columns:
        base = df_pagos_filtrado[["Empresa", "transaccion", "pago_prorrateado"]].copy()
        base["pago_prorrateado"] = pd.to_numeric(base["pago_prorrateado"], errors="coerce").fillna(0)
        df_emp = (
            base.groupby(["Empresa", "transaccion"], as_index=False)["pago_prorrateado"]
            .sum()
        )
        return df_emp

    raise ValueError(
        "No puedo separar 'pago_empresas' por Tipo porque:\n"
        "- 'pago_empresas.parquet' no trae columna 'Tipo', y\n"
        "- 'df_pagos_prorrateados' filtrado no trae columna 'transaccion' para reconstruir.\n"
        "Solución: agrega 'Tipo' a pago_empresas.parquet o asegúrate de que pagos_prorrateados tenga 'transaccion'."
    )

def filter_pago_retiro(df_pago_retiro_full: pd.DataFrame, tipos: tuple) -> pd.DataFrame:
    """
    Filtros "respectivos" para PAGO_RETIRO:
    - El Tipo viene como Tipo_pago (no Tipo).
    - Si existe alguna columna típica de pago: convierte a numérico y elimina 0/NaN.
    """
    df = df_pago_retiro_full.copy()

    if "Tipo_pago" in df.columns:
        df = df[df["Tipo_pago"].isin(tipos)].copy()

    for col_pago in ["pago_retiro", "pago", "pago_prorrateado", "monto", "valor"]:
        if col_pago in df.columns:
            s = pd.to_numeric(df[col_pago], errors="coerce").fillna(0)
            df[col_pago] = s
            df = df[s != 0].copy()
            break

    return df

def read_centrales_excel(path: str, sheet_prefer: str) -> pd.DataFrame:
    try:
        return pd.read_excel(path, sheet_name=sheet_prefer)
    except Exception:
        log(f"⚠️ No pude leer sheet '{sheet_prefer}' en '{path}'. Leeré la primera hoja.")
        return pd.read_excel(path, sheet_name=0)

def write_df_to_sheet(writer, wb, df: pd.DataFrame, sheet_base: str, fmt_header):
    if isinstance(df.columns, pd.MultiIndex):
        df = df.copy()
        df.columns = ["|".join([str(x) for x in tup if x not in ("", None)]) for tup in df.columns.to_flat_index()]

    max_data_rows = EXCEL_MAX_ROWS - 1
    n = len(df)

    if n == 0:
        name = sheet_base[:31]
        df.head(0).to_excel(writer, sheet_name=name, index=False)
        ws = writer.sheets[name]
        for j, col in enumerate(df.columns):
            ws.write(0, j, str(col), fmt_header)
        return

    parts = (n + max_data_rows - 1) // max_data_rows
    if parts > 1:
        log(f"⚠️ '{sheet_base}' tiene {n:,} filas. Excel soporta {max_data_rows:,} por hoja. Se partirá en {parts} hojas.")

    for p in range(parts):
        start = p * max_data_rows
        end   = min((p + 1) * max_data_rows, n)
        chunk = df.iloc[start:end]

        name = sheet_base if p == 0 else f"{sheet_base}_{p+1}"
        name = name[:31]

        chunk.to_excel(writer, sheet_name=name, index=False)
        ws = writer.sheets[name]
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, max(0, len(chunk)), max(0, chunk.shape[1] - 1))

        for j, col in enumerate(chunk.columns):
            ws.write(0, j, str(col), fmt_header)
            
def ordenar_columnas_tipo(pt: pd.DataFrame) -> pd.DataFrame:
    """
    Ordena el nivel 'Tipo' del MultiIndex de columnas.
    Prioridad:
    - SCMT antes que OTRO
    - C.Frec (o SC_SSCC) primero
    - CO después
    """
    if not isinstance(pt.columns, pd.MultiIndex):
        return pt

    orden_tipo = {
        "SCMT": 0,
        "OTRO": 1,
        "C.Frec": 0,
        "SC_SSCC": 0,
        "CO": 1,
        "CO_ERNC": 2
    }

    cols = list(pt.columns)

    orden_transaccion = {
        "RECIBE": 0,
        "PAGA": 1,
        "Paga+Recibe": 2,
    }

    cols_sorted = sorted(
        cols,
        key=lambda x: (
            orden_tipo.get(str(x[0]), 99),  # orden por Tipo
            str(x[0]),
            orden_transaccion.get(str(x[1]), 99),  # RECIBE, PAGA, Paga+Recibe
            str(x[1])
        )
    )

    return pt[cols_sorted]

# =============================================================================
# Export
# =============================================================================
def sanitize_sheet_name(name: str) -> str:
    """Limpia nombres de hoja Excel y respeta el límite de 31 caracteres."""
    txt = str(name).strip()
    for ch in [":", "\\", "/", "?", "*", "[", "]"]:
        txt = txt.replace(ch, "_")
    txt = txt.replace(" ", "_")
    return txt[:31] if txt else "Hoja"


def write_pago_empresas_sheet(writer, wb, pt_tipo: pd.DataFrame, sheet_name: str, fmt_header, fmt_index, fmt_money, fmt_total):
    """Escribe una hoja PAGO_EMPRESAS para un único Tipo."""
    sheet = sanitize_sheet_name(sheet_name)
    ws = wb.add_worksheet(sheet)
    writer.sheets[sheet] = ws

    pt_emp = pt_tipo.copy()
    pt_emp = ordenar_columnas_tipo(pt_emp)

    # TOTAL por columna
    total_row = pt_emp.sum(axis=0)
    total_row.name = "TOTAL"
    pt_emp = pd.concat([pt_emp, total_row.to_frame().T])

    # Agrega columna TOTAL = Paga + Recibe
    if isinstance(pt_emp.columns, pd.MultiIndex):
        paga_cols = [c for c in pt_emp.columns if len(c) > 1 and str(c[1]).strip().lower() == "paga"]
        recibe_cols = [c for c in pt_emp.columns if len(c) > 1 and str(c[1]).strip().lower() == "recibe"]
        # PAGA se muestra positiva; el neto solicitado es Recibe - Paga.
        total_recibe = pt_emp[recibe_cols].sum(axis=1) if recibe_cols else 0
        total_paga = pt_emp[paga_cols].sum(axis=1) if paga_cols else 0
        total = total_recibe - total_paga
        tipo_total = str(pt_emp.columns[0][0]) if isinstance(pt_emp.columns, pd.MultiIndex) and len(pt_emp.columns) else "TOTAL"
        pt_emp[(tipo_total, "Paga+Recibe")] = total
        # Forzar orden visual en cada hoja PAGO_EMPRESAS_*: RECIBE, PAGA, Paga+Recibe.
        pt_emp = ordenar_columnas_tipo(pt_emp)
    else:
        pt_emp["Paga+Recibe"] = pt_emp.sum(axis=1)
        orden_cols = [c for c in ["RECIBE", "PAGA", "Paga+Recibe"] if c in pt_emp.columns]
        orden_cols += [c for c in pt_emp.columns if c not in orden_cols]
        pt_emp = pt_emp[orden_cols]

    idx_name = pt_emp.index.name or "Empresa"
    cols = pt_emp.columns

    start_row = 0
    start_col = 0

    ws.write(start_row, start_col, idx_name, fmt_header)
    ws.write(start_row + 1, start_col, "", fmt_header)

    if isinstance(cols, pd.MultiIndex):
        tipos = [c[0] for c in cols] if len(cols) else []
        trans = [c[1] for c in cols] if len(cols) else []

        for j, t in enumerate(trans, start=1):
            ws.write(start_row + 1, start_col + j, str(t), fmt_header)

        j = 0
        while j < len(tipos):
            tp = tipos[j]
            k = j
            while k < len(tipos) and tipos[k] == tp:
                k += 1
            c1 = start_col + 1 + j
            c2 = start_col + 1 + (k - 1)
            if c1 == c2:
                ws.write(start_row, c1, str(tp), fmt_header)
            else:
                ws.merge_range(start_row, c1, start_row, c2, str(tp), fmt_header)
            j = k
    else:
        for j, c in enumerate(cols, start=1):
            ws.write(start_row + 1, start_col + j, str(c), fmt_header)

    data_start_row = start_row + 2

    for i, idx_val in enumerate(pt_emp.index.tolist()):
        is_total = str(idx_val).strip().upper() == "TOTAL"
        fmt_row = fmt_total if is_total else fmt_index
        ws.write(data_start_row + i, start_col, idx_val, fmt_row)

    values_2d = pt_emp.to_numpy()
    for i in range(values_2d.shape[0]):
        idx_val = pt_emp.index.tolist()[i]
        is_total = str(idx_val).strip().upper() == "TOTAL"
        fmt_cell = fmt_total if is_total else fmt_money
        for j in range(values_2d.shape[1]):
            ws.write_number(data_start_row + i, start_col + 1 + j, float(values_2d[i, j]), fmt_cell)

    ws.freeze_panes(data_start_row, 1)
    last_row = data_start_row + len(pt_emp.index)
    last_col = 1 + len(pt_emp.columns)
    ws.autofilter(1, 0, max(1, last_row - 1), max(0, last_col - 1))

    ws.set_column(0, 0, 28)
    if last_col >= 2:
        ws.set_column(1, last_col - 1, 16)


def export_pivots_excel(out_xlsx: str,
                       pt_pago_config: pd.DataFrame,
                       pt_pago_empresas: pd.DataFrame,
                       df_pago_retiro: pd.DataFrame,
                       df_config_emp: pd.DataFrame):
    
    # ---------------------------------------------------------------------
    # Si el archivo existe, lo borramos antes (reescritura limpia).
    # Esto evita conflictos raros de overwrite. Si está abierto, dará PermissionError.
    # ---------------------------------------------------------------------
    out_path = Path(out_xlsx)
    if out_path.exists():
        out_path.unlink()

    with pd.ExcelWriter(str(out_path), engine="xlsxwriter") as writer:
        wb = writer.book

        fmt_header = wb.add_format({"bold": True, "bg_color": "#D9E1F2", "border": 1, "align": "center", "valign": "vcenter"})
        fmt_index  = wb.add_format({"border": 1})
        fmt_money  = wb.add_format({"num_format": '$ #,##0', "border": 1})
        fmt_total = wb.add_format({
        "bold": True,
        "bg_color": "#FFF2CC",  # amarillo suave (tipo Excel)
        "border": 1,
        "num_format": '$ #,##0'
    })

        # ---------------------------------------------------------------------
        # CAMBIO MÍNIMO (SOLO PRESENTACIÓN):
        # Aquí renombramos "C.Frec" -> "SC_SSCC" en:
        # - encabezados de la pivot (nivel Tipo),
        # - valores de df_pago_retiro / df_config_emp,
        # sin tocar filtros previos (se filtra con "C.Frec" como siempre).
        # ---------------------------------------------------------------------
        pt_pago_empresas = apply_display_rename_pivot(pt_pago_empresas)
        df_pago_retiro   = apply_display_rename_df(df_pago_retiro)
        df_config_emp    = apply_display_rename_df(df_config_emp)

        # ------------------------------------------------------------
        # Hoja 1: PAGO_Configuracion (tabla dinámica con encabezado 2 filas)
        # ------------------------------------------------------------
        sheet1 = "PAGO_Configuracion"
        ws1 = wb.add_worksheet(sheet1)
        writer.sheets[sheet1] = ws1

        idx_name = pt_pago_config.index.name or "Bloque_15min"
        cols = pt_pago_config.columns  # MultiIndex (Empresa, CONFIGURACION)

        start_row = 0
        start_col = 0

        ws1.write(start_row,     start_col, idx_name, fmt_header)
        ws1.write(start_row + 1, start_col, "", fmt_header)

        empresas = [c[0] for c in cols] if len(cols) else []
        configs  = [c[1] for c in cols] if len(cols) else []

        for j, conf in enumerate(configs, start=1):
            ws1.write(start_row + 1, start_col + j, str(conf), fmt_header)

        j = 0
        while j < len(empresas):
            e = empresas[j]
            k = j
            while k < len(empresas) and empresas[k] == e:
                k += 1
            c1 = start_col + 1 + j
            c2 = start_col + 1 + (k - 1)
            if c1 == c2:
                ws1.write(start_row, c1, str(e), fmt_header)
            else:
                ws1.merge_range(start_row, c1, start_row, c2, str(e), fmt_header)
            j = k

        data_start_row = start_row + 2

        for i, idx_val in enumerate(pt_pago_config.index.tolist()):
            ws1.write(data_start_row + i, start_col, idx_val, fmt_index)

        values_2d = pt_pago_config.to_numpy()
        for i in range(values_2d.shape[0]):
            for j in range(values_2d.shape[1]):
                ws1.write_number(data_start_row + i, start_col + 1 + j, float(values_2d[i, j]), fmt_money)

        ws1.freeze_panes(data_start_row, 1)
        last_row = data_start_row + len(pt_pago_config.index)
        last_col = 1 + len(cols)
        ws1.autofilter(1, 0, max(1, last_row - 1), max(0, last_col - 1))

        ws1.set_column(0, 0, 18)
        if last_col >= 2:
            ws1.set_column(1, last_col - 1, 16)

        # ------------------------------------------------------------
        # Hoja 2+: PAGO_EMPRESAS separado por Tipo
        # ------------------------------------------------------------
        pt_emp_all = pt_pago_empresas.copy()
        pt_emp_all = ordenar_columnas_tipo(pt_emp_all)

        if isinstance(pt_emp_all.columns, pd.MultiIndex):
            tipos_pago_empresas = []
            for tipo in pt_emp_all.columns.get_level_values(0).tolist():
                if tipo not in tipos_pago_empresas:
                    tipos_pago_empresas.append(tipo)

            for tipo in tipos_pago_empresas:
                pt_tipo = pt_emp_all.loc[:, pt_emp_all.columns.get_level_values(0) == tipo].copy()
                sheet_tipo = sanitize_sheet_name(f"PAGO_EMPRESAS_{tipo}")
                write_pago_empresas_sheet(
                    writer, wb, pt_tipo, sheet_tipo,
                    fmt_header, fmt_index, fmt_money, fmt_total
                )
        else:
            # Respaldo por si alguna vez la pivot viene sin MultiIndex.
            write_pago_empresas_sheet(
                writer, wb, pt_emp_all, "PAGO_EMPRESAS",
                fmt_header, fmt_index, fmt_money, fmt_total
            )

        # ------------------------------------------------------------
        # Hoja 3: PAGO_RETIRO (df directo)
        # ------------------------------------------------------------
        write_df_to_sheet(writer, wb, df_pago_retiro, "PAGO_RETIRO", fmt_header)

        # ------------------------------------------------------------
        # Hoja 4: Configuracion Empresa (df directo)
        # ------------------------------------------------------------
        write_df_to_sheet(writer, wb, df_config_emp, "Configuracion Empresa", fmt_header)

def export_for_tipos(df_pagos_full: pd.DataFrame,
                     df_pago_empresas_full: pd.DataFrame,
                     df_pago_retiro_full: pd.DataFrame,
                     df_config_emp_full: pd.DataFrame,
                     tipos: tuple,
                     out_xlsx: str):
    df_pagos_f = df_pagos_full[df_pagos_full["Tipo"].isin(tipos)].copy()

    log(f"▶ Export '{out_xlsx}' | Tipos={tipos} | Registros pagos={len(df_pagos_f):,}")
    if df_pagos_f.empty:
        log("⚠️ No hay registros para estos Tipos. Se omite este archivo.")
        return

    df_emp_f = filter_pago_empresas(df_pago_empresas_full, df_pagos_f, tipos)

    df_retiro_f = filter_pago_retiro(df_pago_retiro_full, tipos)
    log(f"   ↳ PAGO_RETIRO filtrado: {len(df_retiro_f):,} filas")

    # Para el archivo 4_REMUNERACIÓN_..., la hoja PAGO_Configuracion
    # debe incluir solamente SC_SSCC y CO.
    # Internamente SC_SSCC se maneja como C.Frec y solo se renombra para presentación.
    if "4_REMUNERACIÓN" in Path(out_xlsx).name:
        df_pagos_config = df_pagos_f[df_pagos_f["Tipo"].isin(TIPOS_PAGO_CONFIGURACION_4_REM)].copy()
        log(
            "   ↳ PAGO_Configuracion filtrado solo a "
            f"{TIPOS_PAGO_CONFIGURACION_4_REM}: {len(df_pagos_config):,} filas"
        )
    else:
        df_pagos_config = df_pagos_f

    pt1 = build_pivot_pago_config(df_pagos_config)
    pt2 = build_pivot_pago_empresas(df_emp_f)

    export_pivots_excel(out_xlsx, pt1, pt2, df_retiro_f, df_config_emp_full)
    log(f"✔ Listo: {out_xlsx}")

# =============================================================================
# MAIN
# =============================================================================
log("🚀 Inicio")

# ---------------------------------------------------------------------
# SALIDA (CAMBIO MÍNIMO):
# Crear/verificar carpeta "02 Salida" en la MISMA ruta del .py
# ---------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
_out_dir = env("OUT_DIR", "02 Salida")
OUT_DIR = BASE_DIR / _out_dir
OUT_DIR.mkdir(parents=True, exist_ok=True)
log(f"📁 Carpeta de salida: {OUT_DIR}")

df_pago_empresas      = pd.read_parquet(PAGO_EMPRESAS_PARQUET)
df_pagos_prorrateados = pd.read_parquet(PAGOS_PRORR_PARQUET)

df_pago_retiro        = pd.read_parquet(PAGO_RETIRO_PARQUET)
df_config_emp         = read_centrales_excel(CENTRALES_XLSX, CENTRALES_SHEET_IN)

require_cols(df_pagos_prorrateados, ["Tipo", "FECHA_HORA"], "df_pagos_prorrateados")
aamm = infer_aamm_from_fecha_hora(df_pagos_prorrateados, col="FECHA_HORA")
log(f"📌 AAMM inferido desde FECHA_HORA: {aamm}")

for grp in TIPO_GRUPOS:
    # -----------------------------------------------------------------
    # Armamos el nombre del archivo y lo forzamos a quedar dentro de 02 Salida
    # -----------------------------------------------------------------
    filename = grp["filename_tpl"].format(AAMM=aamm, XXXX=XXXX)
    out_xlsx = str(OUT_DIR / filename)

    export_for_tipos(
        df_pagos_full=df_pagos_prorrateados,
        df_pago_empresas_full=df_pago_empresas,
        df_pago_retiro_full=df_pago_retiro,
        df_config_emp_full=df_config_emp,
        tipos=grp["tipos"],
        out_xlsx=out_xlsx,
    )

log("✅ Fin")
'''


# =============================================================================
# 4) MAIN
# =============================================================================
def build_steps():
    env_00 = {
        "CSV_PAGOS_CFREC": CSV_PAGOS_CFREC,
        "CSV_PAGOS_SOBRE": CSV_PAGOS_SOBRE,
        "CSV_CO": CSV_CO,
        "CSV_NUEVO_CALCULO_PRORRATA": CSV_NUEVO_CALCULO_PRORRATA,
        "CSV_SAE_PRORRATA": CSV_SAE_PRORRATA,
        "CSV_PAGOS_VARIOS_PRORRATA": CSV_PAGOS_VARIOS_PRORRATA,
        "OUT_PARQUET": PAGOS_PARQUET,
        "TOL_REL": "1e-9",
    }

    env_01 = {
        "AAMM": AAMM,
        "DIA_CAMBIO_HORA_SEPTIEMBRE": (
            "" if DIA_CAMBIO_HORA_SEPTIEMBRE is None else str(DIA_CAMBIO_HORA_SEPTIEMBRE)
        ),
        "RET_PARQUET": RET_PARQUET,
        "PAGOS_PARQUET": PAGOS_PARQUET,
        "COORD_XLSX": COORD_XLSX,
        "COORD_SHEET": COORD_SHEET,
        "COORD_USECOLS": COORD_USECOLS,
        "OUT_FILE": OUT_PAGO_RETIRO,
        "OUT_PAGO_RETIROS_CSV": OUT_PAGO_RETIROS_CSV,
        "OUT_PAGO_RETIROS_PLABACOM_CSV": OUT_PAGO_RETIROS_PLABACOM_CSV,
        "OUT_PRORR": OUT_PRORRATA,
        "CSV_PRORRATA_MES_ANTERIOR": CSV_PRORRATA_MES_ANTERIOR,
    }

    env_02 = {
        "PARQUET_IN": OUT_PRORRATA,
        "XLSX_CENTRALES": CENTRALES_XLSX,
        "PARQUET_JOIN_OUT": OUT_PRORRATA_JOIN,
        "PARQUET_EMP_OUT": OUT_PAGO_EMP,
        "THREADS": str(DUCKDB_THREADS),
        "COUNT_ROWS_EACH_STEP": "1" if COUNT_ROWS_EACH_STEP else "0",
        "SHOW_TOP": str(SHOW_TOP),
    }

    env_03 = {
        "PAGO_EMPRESAS_PARQUET": OUT_PAGO_EMP,
        "PAGOS_PRORR_PARQUET": OUT_PRORRATA_JOIN,
        "PAGO_RETIRO_PARQUET": OUT_PAGO_RETIRO,
        "CENTRALES_XLSX": CENTRALES_XLSX,
        "CENTRALES_SHEET_IN": CENTRALES_SHEET_IN,
        "XXXX": XXXX,
        "OUT_DIR": OUT_DIR_EXCEL,
    }

    return [
        Step("00", "00 formatea pagos.py", "Formatea y consolida CSVs → pagos.parquet", SCRIPT_00, env_00, post_00),
        Step("01", "01 genera pagos por clave duckDB.py", "Cálculo pagos por retiro/medidor + prorrata", SCRIPT_01, env_01, post_01),
        Step("02", "02 genera pagos por empresa.py", "Join con centrales + pagos por empresa", SCRIPT_02, env_02, post_02),
        Step("03", "03 genera planilla 4 y Sob.py", "Genera Excels finales por Tipo", SCRIPT_03, env_03, post_03),
    ]


def main():
    steps = build_steps()

    with open(LOG_FILE, "w", encoding="utf-8", errors="replace") as fp:
        tee_out = Tee(sys.__stdout__, fp)
        tee_err = Tee(sys.__stderr__, fp)

        with redirect_stdout(tee_out), redirect_stderr(tee_err):
            log(hr("=", 90), fp=fp)
            log("🚀 INICIO PIPELINE ÚNICO", fp=fp)
            log(f"AAMM={AAMM} | XXXX={XXXX}", fp=fp)
            log(f"WorkDir: {WORK_DIR}", fp=fp)
            log(f"Log file: {LOG_FILE}", fp=fp)
            log(hr("=", 90), fp=fp)

            t0 = time.perf_counter()

            try:
                n = len(steps)
                for i, step in enumerate(steps, start=1):
                    run_embedded_step(step, i, n, fp_log=fp)

                dt = time.perf_counter() - t0
                log(hr("=", 90), fp=fp)
                log(f"🏁 FIN PIPELINE OK | {dt:.2f}s", fp=fp)
                log(hr("=", 90), fp=fp)

            except Exception as e:
                dt = time.perf_counter() - t0
                log(hr("!", 90), fp=fp)
                log(f"💥 PIPELINE TERMINÓ CON ERROR | {dt:.2f}s", fp=fp)
                log(f"ERROR: {repr(e)}", fp=fp)
                log(hr("!", 90), fp=fp)
                raise

    log(f"✅ Log consolidado: {LOG_FILE}")


if __name__ == "__main__":
    main()
