# -*- coding: utf-8 -*-
"""
Separa de la 9 (02 Salida/9_Pagos_Retiros_AAMM.csv) los medidores que NO
están en el balance de energía del mes, SIN volver a correr el prorrateo.

Por qué: con la ventana del mes anterior, la 9 trae medidores que solo
existían en el mes anterior (ej. retiros del 31-10 de un medidor que en
noviembre ya no está). Plabacom no los encuentra en el balance del mes y la
homologación falla.

Se deja en la carpeta del v11 o v12 y se ejecuta:

    python Separar_medidores_mes_anterior.py

Lee (no modifica nada):
  - 02 Salida/9_Pagos_Retiros_AAMM.csv
  - retiros_y_prorrata_por_medidor.parquet  (solo la columna de la clave)

Escribe en 02 Salida (la 9 original queda intacta):
  - 9_Pagos_Retiros_AAMM_solo_mes.csv: las filas cuyo medidor está en el
    balance del mes. Mismas columnas y formato que la 9.
  - 9_Pagos_Retiros_AAMM_medidores_mes_anterior.csv: las filas cuyo
    medidor no está en el balance del mes. Esta plata NO se pierde: queda
    aquí para decidir dónde se publica.

Comprueba que las dos partes suman exactamente la 9 original (por Tipo_pago)
y que los medidores separados solo traen pagos BESS (lo único que viene de
la ventana del mes anterior). Si algo no cuadra, se detiene sin escribir.
"""

import sys
from pathlib import Path

import pandas as pd

AAMM = "2611"
CSV_9 = f"02 Salida/9_Pagos_Retiros_{AAMM}.csv"
RET_PARQUET = "retiros_y_prorrata_por_medidor.parquet"
TIPO_VENTANA = "BESS"


def main():
    carpeta = Path(__file__).resolve().parent
    ruta_9 = carpeta / CSV_9
    ruta_ret = carpeta / RET_PARQUET
    for ruta in (ruta_9, ruta_ret):
        if not ruta.exists():
            sys.exit(f"No está {ruta}")

    import pyarrow.parquet as pq

    nombres = pq.ParquetFile(ruta_ret).schema_arrow.names
    llave = "clave" if "clave" in nombres else "medidor" if "medidor" in nombres else None
    if llave is None:
        sys.exit(f"{ruta_ret.name} no trae 'clave' ni 'medidor'.")
    claves_mes = set(pq.read_table(ruta_ret, columns=[llave]).column(0).to_pandas()
                     .dropna().astype(str))
    print(f"Medidores en el balance del mes ({ruta_ret.name}): {len(claves_mes):,}")

    # La 9 tal como la escribió el prorrateo: se lee como texto para
    # reescribirla sin cambiar nada; 'pago' aparte para los controles.
    df = pd.read_csv(ruta_9, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    col_clave = "clave" if "clave" in df.columns else "medidor"
    for c in (col_clave, "Tipo_pago", "pago", "Suministrador"):
        if c not in df.columns:
            sys.exit(f"{ruta_9.name} no trae la columna '{c}'. Columnas: {list(df.columns)}")
    pago = pd.to_numeric(df["pago"], errors="coerce")
    if pago.isna().any():
        sys.exit(f"{ruta_9.name}: {int(pago.isna().sum())} fila(s) con 'pago' no numérico.")

    fuera = ~df[col_clave].astype(str).isin(claves_mes)
    solo_mes, anterior = df[~fuera], df[fuera]

    # Controles: nada se pierde y lo separado es solo de la ventana (BESS).
    total = pago.groupby(df["Tipo_pago"]).sum()
    partes = (pago[~fuera].groupby(df.loc[~fuera, "Tipo_pago"]).sum()
              .add(pago[fuera].groupby(df.loc[fuera, "Tipo_pago"]).sum(), fill_value=0))
    if not partes.reindex(total.index).sub(total).abs().le(1e-6).all():
        sys.exit("Las dos partes no suman la 9 original: no se escribió nada.")
    otros = sorted(set(anterior["Tipo_pago"]) - {TIPO_VENTANA})
    if otros:
        sys.exit(f"Hay medidores fuera del balance del mes con Tipo_pago {otros}: no vienen solo "
                 f"de la ventana del mes anterior. Revisar antes de separar; no se escribió nada.")

    salida_mes = ruta_9.with_name(f"9_Pagos_Retiros_{AAMM}_solo_mes.csv")
    salida_ant = ruta_9.with_name(f"9_Pagos_Retiros_{AAMM}_medidores_mes_anterior.csv")
    solo_mes.to_csv(salida_mes, index=False, encoding="utf-8-sig")
    anterior.to_csv(salida_ant, index=False, encoding="utf-8-sig")

    print(f"\n9 original: {len(df):,} filas, total {pago.sum():,.2f}")
    print(f"  {salida_mes.name}: {len(solo_mes):,} filas, total {pago[~fuera].sum():,.2f}")
    print(f"  {salida_ant.name}: {len(anterior):,} filas "
          f"({anterior[col_clave].nunique():,} medidores), total {pago[fuera].sum():,.2f}")
    print("\nPor Tipo_pago (original = solo mes + mes anterior):")
    for tipo in total.index:
        a = pago[~fuera & df["Tipo_pago"].eq(tipo)].sum()
        b = pago[fuera & df["Tipo_pago"].eq(tipo)].sum()
        print(f"  {tipo}: {total[tipo]:,.2f} = {a:,.2f} + {b:,.2f}")
    if len(anterior):
        print("\nMedidores fuera del balance del mes, por Suministrador:")
        por_sum = pago[fuera].groupby(df.loc[fuera, "Suministrador"]).agg(["count", "sum"])
        for sumi, fila in por_sum.sort_values("sum", ascending=False).iterrows():
            print(f"  {sumi}: {int(fila['count'])} fila(s), {fila['sum']:,.2f}")


if __name__ == "__main__":
    main()
