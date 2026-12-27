# -*- coding: utf-8 -*-
"""
Buscar puntos de medida PRMTE por nombre aproximado.

Funciona guardado en cualquier carpeta: no usa nada del resto del
programa. Solo necesita Python con 'requests'.

  1. Baja de la API de medidas del Coordinador la lista de puntos de
     medida y la guarda (en __config__ si la encuentra hacia arriba de
     esta carpeta; si no, al lado de este archivo). Despues busca sin
     conectarse, hasta que se aprieta 'Actualizar lista'. Si la API
     informa mas puntos de los que llegaron, lo avisa.
  3. 'Comprobar en la API': un id exacto que no esta en la lista se
     pregunta a la API de medidas (la misma de la descarga, mes
     anterior). Si tiene medidas, existe: se agrega a la lista y queda
     guardado aparte ("encontrados_por_medidas"), asi no se pierde al
     volver a actualizar.
  2. Se escribe el nombre aproximado ('arena 220', 'tocopila') y la
     lista se filtra mientras se escribe. Doble clic copia el id exacto.

  4. 'Datos del mes' (aparte, opcional): con un punto elegido y una
     clave AAMM, pregunta a la API de medidas (canal 1 y 3) y muestra
     si tiene datos, cuantos cuartos, la energia de cada canal, el
     flujo (que canal predomina y el neto), por dia, y deja guardar los
     cuartos en un CSV.

El token se toma de __config__/tks.json ("coordinador" -> "prmte") si
esta; si no, se pega en la ventana.

La lista sale de GET /medidas-v2/measurement-point/all (portal de la
API, 2026-11-09), que entrega los puntos por paginas:
{"page", "pageSize", "totalElements", "totalPages",
 "content": [{"measurePointId", "subStation", "region", "tension",
              "coordinatorId"}]}.
"""

import difflib
import json
import re
import threading
import unicodedata
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# La lista de puntos de medida, por paginas (portal de la API).
URL_PUNTOS = "https://medidas.api.coordinador.cl/medidas-v2/measurement-point/all"
TAMANO_PAGINA = 1000
# Tope de seguridad. La API real entrega de a 10 por pagina aunque se
# le pidan 1000 (2026-11-16: 6.886 puntos = 689 paginas): el tope se
# agranda solo segun 'totalElements' y lo que trae cada pagina.
MAXIMO_PAGINAS = 500
TOPE_ABSOLUTO_PAGINAS = 5000
# Los datos de cada punto que se muestran, en este orden.
CAMPOS = (("subStation", "Subestación"), ("tension", "Tensión"),
          ("region", "Región"), ("coordinatorId", "Coordinado"))
TIMEOUT = 120
MAXIMO_RESULTADOS = 60


# ------------------------------------------------------------
# Donde guardar / leer (sirve desde cualquier carpeta)
# ------------------------------------------------------------

def carpeta_config():
    """El __config__ mas cercano hacia arriba (el del balance o, si
    todavia no esta, el de Revisor_Relq/); si no hay, esta misma carpeta."""

    for carpeta in [AQUI, *AQUI.parents]:
        for candidata in (carpeta / "Revisor_Relq" / "__config__",
                          carpeta / "__config__"):
            if candidata.is_dir():
                return candidata
    return AQUI


def token_guardado():
    try:
        datos = json.loads((carpeta_config() / "tks.json").read_text(encoding="utf-8"))
        token = datos.get("coordinador", {}).get("prmte", "")
        return "" if token in ("", "PEGAR_AQUI_LA_CLAVE") else token.strip()
    except (OSError, ValueError, AttributeError):
        return ""


def ruta_lista():
    return carpeta_config() / "puntos_prmte.json"


# ------------------------------------------------------------
# La lista de puntos
# ------------------------------------------------------------

def _registros(datos):
    """La lista de dicts de una respuesta, venga como venga envuelta."""

    if isinstance(datos, list):
        return [d for d in datos if isinstance(d, dict)]
    if isinstance(datos, dict):
        for valor in datos.values():
            if isinstance(valor, list) and valor and isinstance(valor[0], dict):
                return valor
    return []


def _ids(registros):
    """(id, registro) de cada registro que trae un id de punto reconocible."""

    for punto in a_puntos(registros):
        yield punto["id"], punto


def a_puntos(registros):
    """[{'id':..., 'detalle':...}] sin repetidos, de cualquier forma de respuesta."""

    puntos = {}
    for r in registros:
        clave_id = next(
            (k for k in r if re.sub(r"[^a-z]", "", k.lower()) in
             ("idpuntomedida", "measurepointid", "idpunto", "puntomedida", "id")),
            None,
        )
        if clave_id is None or not str(r[clave_id]).strip():
            continue
        ident = str(r[clave_id]).strip()
        detalle = " · ".join(
            str(v).strip() for k, v in r.items()
            if k != clave_id and isinstance(v, (str, int)) and str(v).strip()
            and not isinstance(v, bool) and len(str(v)) < 80
        )
        campos = {c: str(r.get(c) or "").strip() for c, _ in CAMPOS}
        puntos.setdefault(ident, {"detalle": detalle, **campos})
    return [{"id": i, **datos} for i, datos in sorted(puntos.items())]


def bajar_puntos(token, avisar=print):
    """
    Todos los puntos de /measurement-point/all, pagina por pagina
    (page empieza en 0). Devuelve (puntos, url).

    No se confia en 'totalPages' ni en 'totalElements' para parar: se
    sigue pidiendo la pagina siguiente hasta que la API conteste vacio,
    repita la pagina anterior o de error. Un error en la PRIMERA pagina
    es un error de verdad (token, red); despues, es el fin de la lista y
    se queda con lo bajado. Al final se compara con 'totalElements'.
    """

    import requests

    registros, pagina, total, anterior = [], 0, None, None
    total_elementos = None
    vistos = set()
    fin = "tope de paginas"
    tope = MAXIMO_PAGINAS
    while pagina < tope:
        avisar(f"Bajando la pagina {pagina + 1}"
               + (f" de ~{tope - 5}" if total_elementos else "")
               + f" ({len(registros):,} puntos)...")
        problema = None
        try:
            r = requests.get(
                URL_PUNTOS, timeout=TIMEOUT,
                # 'size' es el nombre que usan las API Spring; si esta
                # no lo conoce, lo ignora.
                params={"page": pagina, "pageSize": TAMANO_PAGINA,
                        "size": TAMANO_PAGINA, "user_key": token},
                headers={"accept": "application/json"},
            )
            if r.status_code != 200:
                problema = f"HTTP {r.status_code} {r.text[:300]}"
            else:
                try:
                    datos = r.json()
                except ValueError:
                    problema = "la respuesta no es JSON"
        except requests.RequestException as error:
            problema = str(error)

        if problema is not None:
            if pagina == 0:
                raise RuntimeError(f"{URL_PUNTOS} (pagina 0): {problema}")
            fin = f"la pagina {pagina + 1} dio error ({problema[:80]})"
            break

        contenido = _registros(datos)
        if not contenido:
            fin = f"la pagina {pagina + 1} vino vacia"
            break
        if contenido == anterior:
            fin = f"la pagina {pagina + 1} repitio la anterior"
            break
        nuevos = {str(i) for i, _ in _ids(contenido)} - vistos
        if not nuevos:
            # La API ignora 'page' pasado el final y devuelve algo ya
            # bajado (otra pagina, no la anterior): no hay mas.
            fin = f"la pagina {pagina + 1} solo traia puntos ya bajados"
            break
        vistos |= nuevos
        registros += contenido
        anterior = contenido
        if isinstance(datos, dict):
            if datos.get("totalPages") is not None:
                total = int(datos["totalPages"])
            if datos.get("totalElements") is not None:
                total_elementos = int(datos["totalElements"])
        # Las paginas que de verdad hacen falta, con lo que trae cada una.
        if total_elementos:
            necesarias = -(-total_elementos // len(contenido)) + 5
            tope = min(max(tope, necesarias), TOPE_ABSOLUTO_PAGINAS)
        pagina += 1

    puntos = a_puntos(registros)
    if not puntos:
        raise RuntimeError(f"{URL_PUNTOS} respondio sin puntos de medida.")
    resumen = (f"{len(puntos):,} puntos en {pagina} pagina(s); se paro "
               f"porque {fin}")
    if total_elementos is not None and len(registros) < total_elementos:
        avisar(f"OJO: la API informa {total_elementos:,} puntos y llegaron "
               f"{len(registros):,} ({resumen}): la lista quedo incompleta. "
               f"Usa 'Comprobar en la API' para un punto que no aparezca.")
    else:
        avisar(resumen + (f"; la API informa {total_elementos:,}."
                          if total_elementos is not None else "."))
    return puntos, URL_PUNTOS


# ------------------------------------------------------------
# Un punto que no esta en la lista: se pregunta por sus medidas
# ------------------------------------------------------------

# El mismo endpoint y la misma forma de pedir que la descarga de
# Medidas_SAE (Script/Medidas/Descarga_PRMTE.py): si el punto tiene
# medidas, existe aunque /measurement-point/all no lo traiga.
URL_MEDIDAS = "https://medidas.api.coordinador.cl/medidas-v2/measurement"
CANALES = (1, 3)


def mes_anterior(hoy=None):
    hoy = hoy or date.today()
    anio, mes = (hoy.year, hoy.month - 1) if hoy.month > 1 else (hoy.year - 1, 12)
    return f"{anio:04d}{mes:02d}"


def comprobar_punto(token, ident, periodo=None):
    """
    Pregunta a la API de medidas por 'ident' (id exacto), canal 1 y 3,
    en el mes 'periodo' (AAAAMM; por defecto el mes anterior). Devuelve
    (punto, mensaje): punto es el dict de la lista (con 'origen' =
    "medidas") si respondio con medidas, o None.
    """

    import requests

    ident = str(ident or "").strip()
    if not ident:
        return None, "Escribe el id exacto del punto."
    periodo = periodo or mes_anterior()

    ultimo = ""
    for canal in CANALES:
        try:
            r = requests.get(
                URL_MEDIDAS, timeout=TIMEOUT,
                params={"channelId": canal, "measurePointId": ident,
                        "period": f"{periodo}010000", "user_key": token},
                headers={"accept": "application/json"},
            )
        except requests.RequestException as error:
            ultimo = str(error)
            continue
        if r.status_code != 200:
            ultimo = f"HTTP {r.status_code} {r.text[:200]}"
            continue
        try:
            datos = r.json()
        except ValueError:
            ultimo = "la respuesta no es JSON"
            continue
        registro = datos[0] if isinstance(datos, list) and datos else None
        if not isinstance(registro, dict) or not registro.get("measurement"):
            ultimo = f"canal {canal} sin medidas en {periodo}"
            continue

        campos = {c: str(registro.get(c) or "").strip() for c, _ in CAMPOS}
        if not campos["subStation"]:
            campos["subStation"] = "(encontrado por medidas)"
        punto = {"id": ident, "detalle": "encontrado por medidas", **campos,
                 "origen": "medidas"}
        return punto, (
            f"'{ident}' existe: tiene medidas en {periodo} (canal {canal}), "
            f"pero /measurement-point/all no lo trae. Quedo agregado a la lista."
        )

    return None, f"'{ident}' no respondio con medidas en {periodo} ({ultimo})."


def unir_encontrados(puntos, encontrados):
    """La lista bajada mas los puntos hallados por medidas que no trae."""

    ids = {p["id"] for p in puntos}
    return puntos + [p for p in encontrados if p["id"] not in ids]


# ------------------------------------------------------------
# Los datos de un punto en un mes (opcion aparte)
# ------------------------------------------------------------

def periodo_desde_aamm(aamm):
    """'2611' -> '202611'. Error si no es una clave AAMM valida."""

    aamm = str(aamm or "").strip()
    if not re.fullmatch(r"\d{4}", aamm) or not 1 <= int(aamm[2:]) <= 12:
        raise ValueError(f"'{aamm}' no es una clave AAMM (ej. 2611 = noviembre 2026).")
    return f"20{aamm}"


def cuartos_del_mes(periodo):
    import calendar

    return calendar.monthrange(int(periodo[:4]), int(periodo[4:]))[1] * 96


def _numero(valor):
    """Los canales vienen como texto: a numero (vacio = None)."""

    texto = str(valor if valor is not None else "").strip().replace(",", ".")
    if texto.lower() in ("", "none", "null", "nan"):
        return None
    try:
        return float(texto)
    except ValueError:
        return None


def _es_principal(valor):
    return valor is True or str(valor).strip().lower() in ("true", "1", "si", "sí")


def consultar_datos(token, ident, aamm, get=None):
    """
    Lo que la API de medidas tiene del punto 'ident' en el mes 'aamm',
    canal 1 y 3 (los de la descarga). Una llamada por canal y de cada
    una se toma solo ese canal, igual que la descarga. La energia se
    suma solo de las filas principales, igual que el balance.

    Devuelve un dict con la cabecera de la API (coordinado, subestacion,
    medidores, ultima lectura, canales), y por canal: filas, cuartos con
    valor, vacios, energia, maximo, minimo, primer y ultimo intervalo;
    por dia (segun la fecha de 'dateRange') la energia de cada canal; y
    las filas para el CSV.
    """

    if get is None:
        import requests

        def get(*a, **k):
            return requests.get(*a, **k)

    ident = str(ident or "").strip()
    if not ident:
        raise ValueError("Elige un punto en la lista o escribe su id exacto.")
    periodo = periodo_desde_aamm(aamm)
    salida = {
        "punto": ident, "aamm": str(aamm).strip(), "periodo": periodo,
        "esperados": cuartos_del_mes(periodo), "cabecera": {}, "canales": {},
        "por_dia": {}, "filas": {}, "errores": [],
    }
    for canal in CANALES:
        try:
            r = get(URL_MEDIDAS, timeout=TIMEOUT,
                    params={"channelId": canal, "measurePointId": ident,
                            "period": f"{periodo}010000", "user_key": token},
                    headers={"accept": "application/json"})
        except Exception as error:  # noqa: BLE001 - se informa
            salida["errores"].append(f"canal {canal}: {error}")
            continue
        if r.status_code != 200:
            salida["errores"].append(f"canal {canal}: HTTP {r.status_code} {r.text[:200]}")
            continue
        try:
            datos = r.json()
        except ValueError:
            salida["errores"].append(f"canal {canal}: la respuesta no es JSON")
            continue
        registro = datos[0] if isinstance(datos, list) and datos else None
        if not isinstance(registro, dict):
            salida["errores"].append(f"canal {canal}: respuesta vacia")
            continue

        if not salida["cabecera"]:
            salida["cabecera"] = {
                "Coordinado": registro.get("coordinatorId", ""),
                "Subestación": registro.get("subStation", ""),
                "Periodo (API)": registro.get("period", ""),
                "Última lectura": registro.get("lastReadingDate", ""),
                "Medidor(es)": ", ".join(
                    str(m.get("name", "")) + (" (principal)" if _es_principal(m.get("principal")) else "")
                    for m in (registro.get("measurer") or []) if isinstance(m, dict)
                ),
            }
        del_canal = next((c for c in (registro.get("channel") or [])
                          if isinstance(c, dict) and str(c.get("channelId")) == str(canal)), {})
        filas = [m for m in (registro.get("measurement") or []) if isinstance(m, dict)]
        valores, principales = [], 0
        for m in filas:
            principal = _es_principal(m.get("principal"))
            principales += principal
            valor = _numero(m.get(f"channel{canal}"))
            fecha = str(m.get("dateRange") or "")
            clave = (fecha, principal)
            salida["filas"].setdefault(clave, {"utc": m.get("utcRange", "")})[canal] = valor
            if principal and valor is not None:
                valores.append((fecha, valor))
                dia = fecha[:10]
                por_dia = salida["por_dia"].setdefault(dia, {})
                por_dia[canal] = por_dia.get(canal, 0.0) + valor
        fechas = sorted(str(m.get("dateRange") or "") for m in filas if m.get("dateRange"))
        salida["canales"][canal] = {
            "slug": del_canal.get("slug", ""),
            "descripcion": del_canal.get("description", ""),
            "filas": len(filas),
            "principales": principales,
            "con_valor": len(valores),
            "energia": sum(v for _, v in valores),
            "maximo": max((v for _, v in valores), default=None),
            "minimo": min((v for _, v in valores), default=None),
            "desde": fechas[0] if fechas else "",
            "hasta": fechas[-1] if fechas else "",
        }
    return salida


def _nombre_canal(datos, canal):
    c = datos["canales"].get(canal, {})
    return f"canal {canal}" + (f" ({c['slug']})" if c.get("slug") else "")


def _f(valor, decimales=3):
    if valor is None:
        return "-"
    return f"{valor:,.{decimales}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def resumen_datos(datos):
    """El texto que se muestra (y se copia) de consultar_datos()."""

    lineas = [f"Punto {datos['punto']} — {datos['aamm']} (periodo {datos['periodo']})"]
    con_datos = {c: d for c, d in datos["canales"].items() if d["con_valor"]}
    if not con_datos:
        lineas.append("SIN DATOS: la API no trae medidas de este punto en ese mes.")
    for k, v in datos["cabecera"].items():
        if str(v).strip():
            lineas.append(f"  {k}: {v}")
    lineas.append(f"  Cuartos del mes: {datos['esperados']:,}".replace(",", "."))
    for canal, d in sorted(datos["canales"].items()):
        lineas.append("")
        lineas.append(f"{_nombre_canal(datos, canal).capitalize()}"
                      + (f" — {d['descripcion']}" if d["descripcion"] else ""))
        if not d["filas"]:
            lineas.append("  sin filas")
            continue
        faltan = datos["esperados"] - d["con_valor"]
        lineas += [
            f"  Filas: {d['filas']:,} ({d['principales']:,} principales)".replace(",", "."),
            f"  Cuartos con valor (principales): {d['con_valor']:,}".replace(",", ".")
            + (f" — faltan {faltan:,} para el mes completo".replace(",", ".") if faltan > 0
               else f" — {-faltan:,} más que los cuartos del mes".replace(",", ".") if faltan < 0
               else " — mes completo"),
            f"  Desde {d['desde']} hasta {d['hasta']}",
            f"  Energía: {_f(d['energia'])}  (máx. por cuarto {_f(d['maximo'])}, mín. {_f(d['minimo'])})",
        ]
    if len(con_datos) == 2:
        (c1, d1), (c3, d3) = sorted(con_datos.items())
        total = d1["energia"] + d3["energia"]
        lineas.append("")
        lineas.append("Flujo")
        if total:
            mayor = c1 if d1["energia"] >= d3["energia"] else c3
            lineas.append(f"  Predomina {_nombre_canal(datos, mayor)}: "
                          f"{_f(100 * con_datos[mayor]['energia'] / total, 1)} % de la energía de los dos canales")
        lineas.append(f"  Neto {_nombre_canal(datos, c1)} − {_nombre_canal(datos, c3)}: "
                      f"{_f(d1['energia'] - d3['energia'])}")
        lineas.append("  (desde el punto de vista del medidor; el signo en el balance lo da el Flujo de la homologación)")
    elif len(con_datos) == 1:
        canal = next(iter(con_datos))
        lineas.append("")
        lineas.append(f"Flujo: solo {_nombre_canal(datos, canal)} trae valores.")
    if datos["errores"]:
        lineas.append("")
        lineas.append("Lo que respondió la API:")
        lineas += [f"  {e}" for e in datos["errores"]]
    return "\n".join(lineas)


def guardar_csv_datos(datos, ruta):
    """Los cuartos de consultar_datos() en un CSV (; y coma decimal, para Excel)."""

    import csv

    canales = sorted(datos["canales"])
    with open(ruta, "w", encoding="utf-8-sig", newline="") as archivo:
        w = csv.writer(archivo, delimiter=";")
        w.writerow(["Punto", "dateRange", "utcRange", "principal"]
                   + [_nombre_canal(datos, c) for c in canales])
        for (fecha, principal), fila in sorted(datos["filas"].items()):
            w.writerow([datos["punto"], fecha, fila.get("utc", ""),
                        "si" if principal else "no"]
                       + ["" if fila.get(c) is None else str(fila[c]).replace(".", ",")
                          for c in canales])


# ------------------------------------------------------------
# La busqueda
# ------------------------------------------------------------

def limpiar(texto):
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^0-9A-Za-z]+", " ", texto.upper()).split())


def buscar(puntos, texto, limite=MAXIMO_RESULTADOS):
    """[(punto, parecido 0..100)]: todas las palabras (en cualquier orden)
    arriba; despues lo que se parece aunque este mal escrito."""

    palabras = limpiar(texto).split()
    if not palabras:
        return []
    salida = []
    for p in puntos:
        suyas = limpiar(p["id"] + " " + p["detalle"]).split()
        notas = []
        for palabra in palabras:
            if palabra in suyas or (palabra.isdigit() and any(
                    s.isdigit() and int(s) == int(palabra) for s in suyas)):
                notas.append(1.0)
            elif any(palabra in s for s in suyas):
                notas.append(0.9)
            else:
                notas.append(max((difflib.SequenceMatcher(None, palabra, s).ratio()
                                  for s in suyas), default=0.0))
        nota = sum(notas) / len(notas)
        if nota >= 0.6:
            salida.append((p, round(100 * nota)))
    salida.sort(key=lambda x: (-x[1], x[0]["id"]))
    return salida[:limite]


# ------------------------------------------------------------
# Cuadro de error con boton "Copiar" (copia de Script/dialogos.py: esta
# herramienta no importa nada del programa).
# ------------------------------------------------------------

def mostrar_error(titulo, mensaje, parent=None, **_opciones):
    """Como messagebox.showerror(titulo, mensaje), con boton Copiar."""

    import tkinter as tk

    raiz = parent or tk._default_root
    ventana = tk.Toplevel(raiz)
    ventana.title(titulo)
    ventana.resizable(True, True)
    if raiz is not None:
        ventana.transient(raiz)

    texto_completo = f"{titulo}\n\n{mensaje}"
    lineas = max(4, min(20, str(mensaje).count("\n") + 2 + len(str(mensaje)) // 80))

    cuerpo = tk.Frame(ventana, padx=14, pady=12)
    cuerpo.pack(fill="both", expand=True)
    tk.Label(
        cuerpo, text="✖", fg="#c0392b", font=("Segoe UI", 20, "bold"),
    ).pack(side="left", anchor="n", padx=(0, 12))
    caja = tk.Text(
        cuerpo, wrap="word", width=78, height=lineas, font=("Segoe UI", 9),
        relief="flat", background=ventana.cget("background"),
    )
    caja.insert("1.0", str(mensaje))
    caja.config(state="disabled")  # se puede seleccionar, no editar
    caja.pack(side="left", fill="both", expand=True)

    botones = tk.Frame(ventana, padx=14, pady=10)
    botones.pack(fill="x")
    aviso = tk.Label(botones, text="", fg="#2d7a2d", font=("Segoe UI", 8))

    def copiar():
        ventana.clipboard_clear()
        ventana.clipboard_append(texto_completo)
        aviso.config(text="Copiado: pégalo donde quieras.")

    tk.Button(botones, text="Aceptar", width=12, command=ventana.destroy).pack(
        side="right"
    )
    tk.Button(
        botones, text="Copiar", width=12, bg="#1f5fa8", fg="white",
        font=("Segoe UI", 9, "bold"), command=copiar,
    ).pack(side="right", padx=8)
    aviso.pack(side="left")

    ventana.bind("<Escape>", lambda e: ventana.destroy())
    ventana.bind("<Return>", lambda e: ventana.destroy())
    ventana.grab_set()
    ventana.focus_set()
    ventana.wait_window()
    return "ok"


# ------------------------------------------------------------
# La ventana
# ------------------------------------------------------------

def main():
    import tkinter as tk
    from tkinter import messagebox, ttk

    root = tk.Tk()
    root.title("Buscar puntos de medida PRMTE")
    root.geometry("1000x640")

    estado = {"puntos": [], "encontrados": [], "fecha": "", "origen": ""}
    var_token = tk.StringVar(value=token_guardado())
    var_texto = tk.StringVar()
    var_info = tk.StringVar()

    arriba = tk.LabelFrame(root, text="Lista de puntos (API de medidas)", padx=10, pady=6)
    arriba.pack(fill="x", padx=14, pady=(10, 4))
    tk.Label(arriba, text="Token PRMTE:").pack(side="left")
    tk.Entry(arriba, textvariable=var_token, show="•", width=34).pack(side="left", padx=6)
    boton_bajar = tk.Button(arriba, text="Actualizar lista")
    boton_bajar.pack(side="left", padx=6)
    boton_comprobar = tk.Button(arriba, text="Comprobar en la API")
    boton_comprobar.pack(side="left", padx=6)
    tk.Label(arriba, text="(id exacto escrito abajo)",
             fg="#444444", font=("Segoe UI", 8)).pack(side="left", padx=4)

    medio = tk.LabelFrame(root, text="Nombre aproximado del punto", padx=10, pady=6)
    medio.pack(fill="x", padx=14, pady=4)
    entrada = tk.Entry(medio, textvariable=var_texto, font=("Consolas", 11, "bold"))
    entrada.pack(side="left", fill="x", expand=True)
    tk.Label(medio, text="ej. arena 220, tocopilla", fg="#444444",
             font=("Segoe UI", 8)).pack(side="left", padx=8)

    # Opcion aparte: los datos del punto elegido en un mes.
    var_aamm = tk.StringVar(value=mes_anterior()[2:])
    datos_mes = tk.LabelFrame(root, text="Datos del punto elegido en un mes (opcional)",
                              padx=10, pady=6)
    datos_mes.pack(side="bottom", fill="x", padx=14, pady=(0, 10))
    tk.Label(datos_mes, text="Clave AAMM:").pack(side="left")
    tk.Entry(datos_mes, textvariable=var_aamm, width=6,
             font=("Consolas", 11, "bold")).pack(side="left", padx=6)
    boton_datos = tk.Button(datos_mes, text="Consultar datos", bg="#2d7a2d", fg="white",
                            font=("Segoe UI", 9, "bold"))
    boton_datos.pack(side="left", padx=6)
    tk.Label(datos_mes, text="(el punto seleccionado en la lista, o el id exacto escrito arriba)",
             fg="#444444", font=("Segoe UI", 8)).pack(side="left", padx=4)

    marco = tk.Frame(root)
    marco.pack(fill="both", expand=True, padx=14, pady=4)
    columnas = (("id", "Punto de medida (id exacto)", 250),
                ("parecido", "Parecido", 70)) + tuple(
        (c, titulo, 130) for c, titulo in CAMPOS)
    tabla = ttk.Treeview(marco, columns=[c for c, _, _ in columnas],
                         show="headings", selectmode="browse")
    for col, titulo, ancho in columnas:
        tabla.heading(col, text=titulo)
        tabla.column(col, width=ancho, anchor="center" if col == "parecido" else "w")
    sb = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    tabla.pack(side="left", fill="both", expand=True)

    abajo = tk.Frame(root)
    abajo.pack(fill="x", padx=14, pady=(4, 10))
    boton_copiar = tk.Button(abajo, text="Copiar id", bg="#1f5fa8", fg="white",
                             font=("Segoe UI", 9, "bold"))
    boton_copiar.pack(side="left")
    tk.Label(abajo, textvariable=var_info, anchor="w", fg="#444444",
             wraplength=700, justify="left").pack(side="left", padx=12)

    def mostrar(*_):
        tabla.delete(*tabla.get_children())
        puntos = estado["puntos"]
        if not puntos:
            return
        if not limpiar(var_texto.get()):
            var_info.set(f"{len(puntos):,} puntos en la lista. Escribe un nombre.")
            return
        resultados = buscar(puntos, var_texto.get())
        for p, nota in resultados:
            tabla.insert("", "end", values=(
                p["id"], f"{nota} %", *[p.get(c, "") for c, _ in CAMPOS]))
        if resultados:
            tabla.selection_set(tabla.get_children()[0])
        var_info.set(f"{len(resultados)} parecido(s) de {len(puntos):,}. "
                     f"Doble clic o 'Copiar id'." if resultados
                     else "Ningun punto se parece. Prueba con menos palabras.")

    def copiar(*_):
        sel = tabla.selection()
        if sel:
            ident = tabla.item(sel[0], "values")[0]
            root.clipboard_clear()
            root.clipboard_append(ident)
            var_info.set(f"Copiado: {ident}")

    def guardar():
        ruta_lista().write_text(json.dumps(
            {"origen": estado["origen"], "fecha": estado["fecha"],
             "puntos": [p for p in estado["puntos"] if p.get("origen") != "medidas"],
             "encontrados_por_medidas": estado["encontrados"]},
            ensure_ascii=False, indent=1), encoding="utf-8")

    def actualizar():
        token = var_token.get().strip()
        if not token:
            messagebox.showwarning("Falta el token", "Pega el token PRMTE.")
            return
        boton_bajar.config(state="disabled")

        def trabajo():
            try:
                puntos, url = bajar_puntos(
                    token, avisar=lambda m: root.after(0, var_info.set, m))
                root.after(0, listo, puntos, url, None)
            except Exception as error:  # noqa: BLE001 - se muestra
                root.after(0, listo, None, None, error)

        threading.Thread(target=trabajo, daemon=True).start()

    def listo(puntos, url, error):
        boton_bajar.config(state="normal")
        if error is not None:
            var_info.set("No se pudo bajar la lista.")
            mostrar_error("API de medidas", str(error))
            return
        estado.update(origen=url, fecha=date.today().isoformat())
        estado["puntos"] = unir_encontrados(puntos, estado["encontrados"])
        guardar()
        resumen = var_info.get()
        mostrar()
        var_info.set(f"Lista bajada de {url}. {resumen}")
        entrada.focus_set()

    def comprobar():
        token = var_token.get().strip()
        ident = var_texto.get().strip()
        if not token:
            messagebox.showwarning("Falta el token", "Pega el token PRMTE.")
            return
        if not ident:
            messagebox.showwarning("Falta el id", "Escribe abajo el id exacto del punto.")
            return
        boton_comprobar.config(state="disabled")
        var_info.set(f"Consultando las medidas de '{ident}'...")

        def trabajo():
            try:
                punto, mensaje = comprobar_punto(token, ident)
            except Exception as error:  # noqa: BLE001 - se muestra
                punto, mensaje = None, str(error)
            root.after(0, comprobado, punto, mensaje)

        threading.Thread(target=trabajo, daemon=True).start()

    def comprobado(punto, mensaje):
        boton_comprobar.config(state="normal")
        if punto is not None:
            ya = {p["id"] for p in estado["puntos"]}
            if punto["id"] in ya:
                mensaje = f"'{punto['id']}' tiene medidas y ya estaba en la lista."
            else:
                estado["encontrados"].append(punto)
                estado["puntos"].append(punto)
                try:
                    guardar()
                except OSError as error:
                    mensaje += f" (no se pudo guardar: {error})"
            mostrar()
        var_info.set(mensaje)

    def punto_elegido():
        sel = tabla.selection()
        if sel:
            return tabla.item(sel[0], "values")[0]
        return var_texto.get().strip()

    def consultar():
        token = var_token.get().strip()
        ident = punto_elegido()
        aamm = var_aamm.get().strip()
        if not token:
            messagebox.showwarning("Falta el token", "Pega el token PRMTE.")
            return
        if not ident:
            messagebox.showwarning("Falta el punto", "Busca el punto y selecciónalo en la lista.")
            return
        try:
            periodo_desde_aamm(aamm)
        except ValueError as error:
            messagebox.showwarning("Clave AAMM", str(error))
            return
        boton_datos.config(state="disabled")
        var_info.set(f"Consultando los datos de '{ident}' en {aamm}...")

        def trabajo():
            try:
                datos, error = consultar_datos(token, ident, aamm), None
            except Exception as e:  # noqa: BLE001 - se muestra
                datos, error = None, e
            root.after(0, consultado, datos, error)

        threading.Thread(target=trabajo, daemon=True).start()

    def consultado(datos, error):
        boton_datos.config(state="normal")
        if error is not None:
            var_info.set("No se pudieron consultar los datos.")
            mostrar_error("Datos del punto", str(error))
            return
        var_info.set(f"Datos de '{datos['punto']}' en {datos['aamm']}: ver la ventana.")
        ventana_datos(datos)

    def ventana_datos(datos):
        from tkinter import filedialog

        v = tk.Toplevel(root)
        v.title(f"{datos['punto']} — {datos['aamm']}")
        v.geometry("820x620")
        texto = resumen_datos(datos)
        caja = tk.Text(v, wrap="word", height=18, font=("Consolas", 9))
        caja.insert("1.0", texto)
        caja.config(state="disabled")
        caja.pack(fill="x", padx=10, pady=(10, 4))

        canales = sorted(datos["canales"])
        cols = ["dia"] + [f"c{c}" for c in canales] + (["neto"] if len(canales) == 2 else [])
        tk.Label(v, text="Energía por día (filas principales, según la fecha de dateRange)",
                 anchor="w").pack(fill="x", padx=10)
        marco_dias = tk.Frame(v)
        marco_dias.pack(fill="both", expand=True, padx=10, pady=4)
        dias = ttk.Treeview(marco_dias, columns=cols, show="headings")
        dias.heading("dia", text="Día")
        dias.column("dia", width=110, anchor="w")
        for c in canales:
            dias.heading(f"c{c}", text=_nombre_canal(datos, c))
            dias.column(f"c{c}", width=180, anchor="e")
        if "neto" in cols:
            dias.heading("neto", text=f"Neto c{canales[0]} − c{canales[1]}")
            dias.column("neto", width=180, anchor="e")
        for dia, por in sorted(datos["por_dia"].items()):
            fila = [dia] + [_f(por.get(c)) for c in canales]
            if "neto" in cols:
                fila.append(_f(por.get(canales[0], 0.0) - por.get(canales[1], 0.0)))
            dias.insert("", "end", values=fila)
        sb2 = ttk.Scrollbar(marco_dias, orient="vertical", command=dias.yview)
        dias.configure(yscrollcommand=sb2.set)
        sb2.pack(side="right", fill="y")
        dias.pack(side="left", fill="both", expand=True)

        botones = tk.Frame(v)
        botones.pack(fill="x", padx=10, pady=(4, 10))
        aviso = tk.Label(botones, text="", fg="#2d7a2d")

        def copiar_resumen():
            v.clipboard_clear()
            v.clipboard_append(texto)
            aviso.config(text="Resumen copiado.")

        def guardar():
            ruta = filedialog.asksaveasfilename(
                parent=v, defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                initialfile=f"medidas_{datos['punto']}_{datos['aamm']}.csv")
            if not ruta:
                return
            try:
                guardar_csv_datos(datos, ruta)
                aviso.config(text=f"Guardado: {ruta}")
            except OSError as error:
                mostrar_error("Guardar CSV", str(error), parent=v)

        tk.Button(botones, text="Cerrar", width=12, command=v.destroy).pack(side="right")
        tk.Button(botones, text="Guardar cuartos (CSV)", command=guardar,
                  state="normal" if datos["filas"] else "disabled").pack(side="right", padx=6)
        tk.Button(botones, text="Copiar resumen", command=copiar_resumen).pack(side="right")
        aviso.pack(side="left")

    # La lista guardada de la vez anterior: se busca sin conectarse.
    try:
        guardada = json.loads(ruta_lista().read_text(encoding="utf-8"))
        estado["encontrados"] = guardada.get("encontrados_por_medidas", [])
        estado["puntos"] = unir_encontrados(guardada["puntos"], estado["encontrados"])
        estado.update(origen=guardada.get("origen", ""), fecha=guardada.get("fecha", ""))
        var_info.set(f"{len(estado['puntos']):,} puntos (lista del "
                     f"{guardada.get('fecha', '?')}). Escribe un nombre.")
    except (OSError, ValueError, KeyError):
        var_info.set("Pega el token y aprieta 'Actualizar lista' (solo la primera vez).")

    boton_bajar.config(command=actualizar)
    boton_comprobar.config(command=comprobar)
    boton_copiar.config(command=copiar)
    boton_datos.config(command=consultar)
    tabla.bind("<Double-1>", copiar)
    entrada.bind("<Return>", copiar)
    var_texto.trace_add("write", mostrar)
    root.mainloop()


if __name__ == "__main__":
    main()
