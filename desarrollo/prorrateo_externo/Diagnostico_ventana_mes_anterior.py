# -*- coding: utf-8 -*-
"""
Diagnóstico de la ventana del mes anterior en el prorrateo (v11), SIN correr
el prorrateo. Solo lee archivos; escribe un único Excel de diagnóstico.

Se deja en la misma carpeta que Prorratea_Sobrecostos_CO_modificado_v11.py
(usa los mismos nombres de archivo) y se ejecuta:

    python Diagnostico_ventana_mes_anterior.py

Qué revisa:

1. CLAVES DUPLICADAS EN LA 9 (el error del check del triplete).
   La 9 agrupa por clave, Suministrador, Tipo_pago y además por nombre_barra,
   tension, nombre_barra_cmg, Retiro y Tipo. Este script toma cada medidor
   (clave + Suministrador) de SAE_AAMM_prorrata_mes_anterior.csv que también
   está en el parquet del mes y compara esos datos:
     a) como los leía el v11 ANTERIOR (columnas con mayúscula exacta, textos
        recortados) -> los que difieren son los que se duplicaban;
     b) como los lee el v11 CORREGIDO -> deben quedar 0.
   Si la lista (a) contiene las claves del mensaje de error, la causa queda
   confirmada. También revisa que en el propio parquet del mes cada medidor
   tenga una sola combinación de esos datos (si no, el problema sería otro).

2. LA PLATA DE LA VENTANA DEL MES ANTERIOR.
   - Todos los Bloque_15min < 0 del SAE con pago tienen prorrata en el CSV
     (si falta un cuarto, ese pago no se reparte).
   - La Prorrata de cada cuarto del CSV suma 1 (si suma distinto, el pago
     repartido no es igual al pago del SAE). Lo mismo para el parquet del mes,
     como referencia.
   - El pago del SAE de esos bloques y lo que se repartiría
     (suma de Prorrata x pago por cuarto).
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd

# =============================================================================
# PARÁMETROS (los mismos del v11)
# =============================================================================
AAMM = "2611"
CSV_SAE = f"SAE_{AAMM}.csv"
CSV_PRORRATA_MES_ANTERIOR = f"SAE_{AAMM}_prorrata_mes_anterior.csv"
RET_PARQUET = "retiros_y_prorrata_por_medidor.parquet"
SALIDA = f"Diagnostico_ventana_mes_anterior_{AAMM}.xlsx"

ATRIBUTOS = ("nombre_barra", "tension", "nombre_barra_cmg", "Retiro", "Tipo", "tipo")
TOL_PRORRATA = 1e-6


def q(nombre):
    return '"' + str(nombre).replace('"', '""') + '"'


def lit(ruta):
    return "'" + str(ruta).replace("'", "''") + "'"


def main():
    carpeta = Path(__file__).resolve().parent
    csv_ant = carpeta / CSV_PRORRATA_MES_ANTERIOR
    parquet = carpeta / RET_PARQUET
    sae = carpeta / CSV_SAE
    for ruta in (csv_ant, parquet, sae):
        if not ruta.exists():
            sys.exit(f"No está {ruta}")

    con = duckdb.connect()
    con.execute(f"CREATE TEMP VIEW csv AS SELECT * FROM read_csv_auto({lit(csv_ant)}, header=true, all_varchar=true)")
    con.execute(f"CREATE TEMP VIEW mes AS SELECT * FROM read_parquet({lit(parquet)})")
    cols_csv = list(con.execute("DESCRIBE SELECT * FROM csv").fetchdf()["column_name"])
    esquema = con.execute("DESCRIBE SELECT * FROM mes").fetchdf()
    tipos = dict(zip(esquema["column_name"], esquema["column_type"]))

    resumen = [("Archivos", ""), ("CSV mes anterior", str(csv_ant)), ("Parquet del mes", str(parquet)),
               ("SAE", str(sae)), ("", ""),
               ("Columnas del CSV", ", ".join(cols_csv)),
               ("Columnas del parquet", ", ".join(f"{c} ({t})" for c, t in tipos.items()))]

    llave = next((c for c in ("clave", "medidor") if c in tipos), None)
    if llave is None or "Suministrador" not in tipos:
        sys.exit("El parquet no trae clave/medidor o Suministrador.")
    llave_csv = next((c for c in cols_csv if c.lower() in ("clave", "medidor")), None)
    atributos = [c for c in ATRIBUTOS if c in tipos]
    resumen.append(("Llave en el parquet / en el CSV", f"{llave} / {llave_csv}"))
    resumen.append(("Datos del retiro que agrupa la 9", ", ".join(atributos)))

    # --- Cómo leía cada versión una columna del CSV --------------------------
    por_nombre = {c.lower(): c for c in cols_csv}

    def expr(col, version):
        tipo = tipos[col]
        if version == "anterior":
            origen = col if col in cols_csv else None
            if origen is None:
                return f"CAST(NULL AS {tipo})"
            return f"TRY_CAST(NULLIF(trim({q(origen)}), '') AS {tipo})"
        otras = {"clave": ("medidor",), "medidor": ("clave",)}.get(col.lower(), ())
        origen = next((por_nombre[c.lower()] for c in (col, *otras) if c.lower() in por_nombre), None)
        if origen is None:
            return f"CAST(NULL AS {tipo})"
        if str(tipo).upper().startswith("VARCHAR"):
            return f"CAST(NULLIF({q(origen)}, '') AS {tipo})"
        return f"TRY_CAST(NULLIF(trim({q(origen)}), '') AS {tipo})"

    # Medidores del CSV, con su llave como la leía cada versión.
    hojas = {}
    for version in ("anterior", "corregido"):
        sel = ", ".join(f"{expr(c, version)} AS {q(c)}" for c in (llave, "Suministrador", *atributos))
        con.execute(f"CREATE OR REPLACE TEMP TABLE ant_{version} AS SELECT DISTINCT {sel} FROM csv")

    # Datos del mes para esos medidores (todas las combinaciones que haya).
    con.execute(f"""
    CREATE OR REPLACE TEMP TABLE mes_med AS
    SELECT DISTINCT m.{q(llave)}, m.Suministrador, {", ".join(f"m.{q(c)}" for c in atributos)}
    FROM mes m
    SEMI JOIN (SELECT DISTINCT {q(llave)}, Suministrador FROM ant_corregido) k
      ON m.{q(llave)} = k.{q(llave)} AND m.Suministrador = k.Suministrador
    """)
    varias = con.execute(f"""
    SELECT {q(llave)} AS clave, Suministrador, COUNT(*) AS combinaciones
    FROM mes_med GROUP BY 1, 2 HAVING COUNT(*) > 1 ORDER BY 1, 2
    """).fetchdf()

    n_med = con.execute("SELECT COUNT(*) FROM (SELECT DISTINCT * FROM ant_corregido)").fetchone()[0]
    n_en_mes = con.execute(f"""
    SELECT COUNT(*) FROM (SELECT DISTINCT {q(llave)}, Suministrador FROM ant_corregido) a
    SEMI JOIN mes_med m ON a.{q(llave)} = m.{q(llave)} AND a.Suministrador = m.Suministrador
    """).fetchone()[0]
    resumen += [("", ""), ("1) CLAVES DUPLICADAS EN LA 9", ""),
                ("Medidores (clave + Suministrador) en el CSV", n_med),
                ("De ellos, también en el parquet del mes", n_en_mes),
                ("Medidores con más de una combinación de datos en el propio parquet del mes",
                 len(varias))]

    for version in ("anterior", "corregido"):
        if version == "corregido":
            # El corregido usa los datos del mes para los medidores que están en los dos.
            difs = pd.DataFrame()
        else:
            dif_cols = " OR ".join(f"a.{q(c)} IS DISTINCT FROM m.{q(c)}" for c in atributos)
            difs = con.execute(f"""
            SELECT a.{q(llave)} AS clave, a.Suministrador,
                   {", ".join(f"a.{q(c)} AS {q(c + ' (CSV, como lo leía)')}, m.{q(c)} AS {q(c + ' (parquet del mes)')}" for c in atributos)}
            FROM ant_{version} a JOIN mes_med m
              ON a.{q(llave)} = m.{q(llave)} AND a.Suministrador = m.Suministrador
            WHERE {dif_cols}
            ORDER BY 1, 2
            """).fetchdf()
            # Qué columna difiere, por medidor.
            def columnas(fila):
                return ", ".join(
                    c for c in atributos
                    if not (pd.isna(fila[c + " (CSV, como lo leía)"]) and pd.isna(fila[c + " (parquet del mes)"]))
                    and fila[c + " (CSV, como lo leía)"] != fila[c + " (parquet del mes)"]
                )
            if len(difs):
                difs.insert(2, "Columna(s) distinta(s)", difs.apply(columnas, axis=1))
            hojas["Duplicaba v11 anterior"] = difs
            sin_llave = con.execute(
                f"SELECT COUNT(*) FROM ant_anterior WHERE {q(llave)} IS NULL").fetchone()[0]
            if sin_llave:
                resumen.append(("v11 ANTERIOR: medidores con la llave vacía (la columna se llama "
                                "distinto en el CSV y en el parquet; da otro error, no este)", sin_llave))
            conteo = difs["Columna(s) distinta(s)"].value_counts() if len(difs) else pd.Series(dtype=int)
            resumen.append(("v11 ANTERIOR: medidores que salían en dos filas de la 9", len(difs)))
            for cols, n in conteo.items():
                resumen.append((f"    por diferencia en: {cols}", int(n)))
            if len(difs):
                ejemplos = ", ".join(f"{r.clave} / {r.Suministrador}" for r in difs.head(10).itertuples())
                resumen.append(("    primeros (compárelos con el mensaje de error)", ejemplos))

    # El corregido: el CSV toma los datos del mes cuando el medidor está en los dos,
    # así que la única fuente de duplicados que queda es el propio parquet del mes.
    resumen.append(("v11 CORREGIDO: medidores que saldrían en dos filas de la 9", len(varias)))
    if len(varias):
        hojas["Mes con datos distintos"] = varias

    # --- 2) La plata -------------------------------------------------------------
    df_sae = pd.read_csv(sae, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    df_sae.columns = [str(c).strip() for c in df_sae.columns]
    cols_sae = {c.lower(): c for c in df_sae.columns}
    c_bloque, c_pago = cols_sae.get("bloque_15min"), cols_sae.get("pago")
    resumen += [("", ""), ("2) LA PLATA DE LA VENTANA DEL MES ANTERIOR", "")]
    if not c_bloque or not c_pago:
        resumen.append(("SAE sin columnas Bloque_15min / Pago", ", ".join(cols_sae.values())))
    else:
        bloque = pd.to_numeric(df_sae[c_bloque], errors="coerce")
        pago = pd.to_numeric(df_sae[c_pago].str.strip().replace("", None), errors="coerce").fillna(0.0)
        bloques = (pd.DataFrame({"cuarto": bloque, "pago_sae": pago})[bloque.lt(0)]
                   .groupby("cuarto", as_index=False)["pago_sae"].sum())
        bloques["cuarto"] = bloques["cuarto"].astype(int)
        c_cuarto = por_nombre.get("cuarto de hora")
        c_prorrata = por_nombre.get("prorrata")
        prorrata = con.execute(f"""
        SELECT TRY_CAST({q(c_cuarto)} AS INTEGER) AS cuarto,
               SUM(TRY_CAST({q(c_prorrata)} AS DOUBLE)) AS suma_prorrata, COUNT(*) AS filas
        FROM csv GROUP BY 1
        """).fetchdf()
        cruce = bloques.merge(prorrata, on="cuarto", how="outer").sort_values("cuarto")
        cruce["pago_repartido"] = cruce["pago_sae"].fillna(0) * cruce["suma_prorrata"].fillna(0)
        cruce["diferencia"] = cruce["pago_repartido"] - cruce["pago_sae"].fillna(0)
        sin_prorrata = cruce[cruce["pago_sae"].fillna(0).ne(0) & cruce["suma_prorrata"].isna()]
        fuera = cruce[cruce["suma_prorrata"].notna() & (cruce["suma_prorrata"] - 1).abs().gt(TOL_PRORRATA)]
        hojas["Plata por cuarto"] = cruce
        mes_q = con.execute("""
        SELECT MIN(s), MAX(s), COUNT(*) FROM (
          SELECT SUM(CAST(Prorrata AS DOUBLE)) AS s FROM mes GROUP BY "Cuarto de Hora")
        """).fetchone()
        resumen += [
            ("Bloques < 0 en el SAE", len(bloques)),
            ("Cuartos en el CSV de prorrata del mes anterior", len(prorrata)),
            ("Bloques < 0 con pago y SIN prorrata (ese pago no se reparte)", len(sin_prorrata)),
            ("Cuartos del CSV cuya Prorrata no suma 1", len(fuera)),
            ("Suma de Prorrata por cuarto en el CSV (mín / máx)",
             f"{prorrata['suma_prorrata'].min():.12f} / {prorrata['suma_prorrata'].max():.12f}"),
            ("Suma de Prorrata por cuarto en el parquet del mes (mín / máx, referencia)",
             f"{mes_q[0]:.12f} / {mes_q[1]:.12f} ({mes_q[2]:,} cuartos)"),
            ("Pago del SAE en bloques < 0", round(float(cruce["pago_sae"].sum()), 2)),
            ("Pago que se repartiría (Prorrata x pago)", round(float(cruce["pago_repartido"].sum()), 2)),
            ("Diferencia", round(float(cruce["diferencia"].sum()), 2)),
        ]

    salida = carpeta / SALIDA
    with pd.ExcelWriter(salida) as xl:
        pd.DataFrame(resumen, columns=["Revisión", "Resultado"]).to_excel(xl, sheet_name="Resumen", index=False)
        for nombre, df in hojas.items():
            df.to_excel(xl, sheet_name=nombre[:31], index=False)
    for fila in resumen:
        print(f"{fila[0]}: {fila[1]}" if fila[1] != "" else fila[0])
    print(f"\nDetalle en {salida}")


if __name__ == "__main__":
    main()
