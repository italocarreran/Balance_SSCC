# BITACORA_BESS.md — registro de sesiones del BESS (`Balance_BESS.py`)

Solo se agrega. Nunca se edita ni borra una entrada vieja. La única
excepción es la sección "Pendientes abiertos", que sí se edita porque es un
estado, no un historial.

Desde 2026-10-06 la bitácora está separada en dos: esta, del BESS (`Balance_BESS.py`), y
`BITACORA_CRA.md` del CRA. Lo que toca a los dos (reglas, estructura común,
`Script/nucleo` cuando lo usan ambos) se anota en las dos.

---

## Pendientes abiertos

- **Última ventana en meses anteriores a octubre 2026 (2026-12-26):** correr
  la reliquidación de junio (2606) en Windows, regenerando Ofertas SSCC, y
  ver que la ventana 30 se pague parcial.

- **Planilla autocontenida (2026-12-22):** correr 2611 real en Windows y
  confirmar que la hoja 'Mes anterior' se crea y que los montos no cambian.

- **Reemplazos de SSCC (2026-11-19 (1) y (2)):** en Windows, dejar el
  `7_Reasignaciones_SSCC_2610*.xlsm` en `Subastas/`, regenerar la hoja
  Subastas y recalcular E Costos y RE545. El MW horario sin ponderar queda
  así "por ahora" (el usuario lo va a confirmar). Confirmado (2026-11-19):
  una hora reemplazada no se paga (`QUITAR_REEMPLAZADAS = True`).

- **Ventanas completas (2026-11-18 (4), hecho 2026-12-09 (2)):** desde
  noviembre 2026 la ventana 0 sale completa con el 11_ Definitivo del mes
  anterior en `BESS/Mes anterior/`. Falta: correr noviembre real en
  Windows (boton Traer -> 11_ de octubre; regenerar Ofertas SSCC, E Costos,
  RE545 y PRORRATA_RETIROS) y ver la fila nueva y su boton en la ventana.
- **SAE de la ventana del mes anterior (2026-12-10 (2) a (5)):** hecho en
  Balance_BESS y en la v11 del programa de prorrateo
  (`desarrollo/prorrateo_externo/`). Falta: correr noviembre real (Traer el
  11_ y el parquet de octubre en `Mes anterior/`, generar el SAE) y entregar
  la v11 a quien corre el prorrateo. Reliquidaciones: por ahora siempre el
  Definitivo del mes anterior ("después lo vemos para reliquidación").
- **Obs. O2026-0052689, AES (2026-11-18 (8)):** pendiente, probablemente
  no se acoge. `C2_SOLO_INYECCION` queda en False (cálculo de siempre); en
  octubre la regla daba +$77 MM en RE545. Notas en `docs/Obs_O2026-0052689_*`.

- **FD "No participó" devuelto (2026-11-18):** recalcular 2610 (E Costos
  y RE545) y confirmar en el `SSCC_Desempeño_2610` las horas de EMOAC (31-32
  y 345) y de Enel (Manzano, Don Humberto, La Cabaña); preguntar al DCO qué
  significa "No participó" con FD = 1.

- **Carpeta del mes con `BESS/` (2026-11-16 (8)):** abrir en Windows un
  caso de antes (debe seguir igual, sin crear `BESS/`) y crear un mes nuevo
  (debe quedar `BESS/...` + `Cmg/` + `FD y FMA/` + `Prorrata retiros/`).
  Probar `Herramientas/Reorganizar_Carpetas.py` con un mes real de antes y
  confirmar que la ventana no marca hojas desactualizadas después (los
  sellos se conservan).

- **Buscar_Puntos_PRMTE (2026-11-16 (6)):** confirmar en Windows que ahora
  llegan los 6.886 puntos y si con `size` la API entrega más de 10 por
  página (si sigue de a 10, la descarga hace ~690 pedidos).

- **Verificadores de signo (2026-11-16 (1) y (2)):** en la corrida real
  de 2610 salieron SOC-019 ARICA2, ALFALFAL-VR2 y ELENA (97 % al revés):
  el usuario corrige el Flujo en `homol`. Falta: volver a correr y mirar la
  columna "SoC vs medida" de Control_corrida.xlsx para ARENA, ESTEPA,
  GABRIELA, DEL-DESIERTO y LILE (misma convención kWhD −1 / kWhR +1 que las
  tres alertadas); borrar las 4 filas repetidas de LILE en `homol`
  (HOM-001: su energía sale al doble); y confirmar los umbrales de SOC-021
  con un PFV real.

- **SoC desde PI (2026-11-11 (49)):** probar el botón **Traer** de la fila
  del SoC en el PC con AF (Windows, `pip install pythonnet`): que las rutas
  AF1 pasadas a AF2 existan tal cual, qué ruta encuentra la búsqueda para
  MANZANO, ARICA2, ANDES2B, ELENA, ALFALFAL-VR2 y LILE (pegarlas en
  `SoC_PI`, con `Herramientas/Buscar_Rutas_PI.py`), y comparar un mes contra
  el SOC de DataLink (2610). Probar también esa herramienta contra el AF
  real (2026-11-12 (1)).

- **Ventana más rápida (2026-11-11 (48)):** fases 1 a 5 del
  `desarrollo/PLAN_OPTIMIZACION_VENTANAS_BESS.md` hechas, con los valores
  por defecto de las decisiones D1–D5 (§6). Falta, del usuario:
  - probar en **Windows** lo que acá no se puede ver: arranque en frío (que
    "Cargando…" aparezca enseguida y después el árbol), que "Actualizar" ya
    no haga parpadear el árbol, la rueda con touchpad (si no se nota
    diferencia, se revierte la 4.2), que los diálogos aparezcan armados y
    centrados, y una corrida completa de "Ejecutar todo" (registro y
    `Registro_ultima_corrida.txt` completos);
  - correr `python -X importtime Balance_BESS.py 2> importtime.txt` y mirar
    si existe `Script/nucleo/__pycache__/` (si la carpeta del programa es de
    solo lectura o está en red, Python recompila ~80 módulos en cada
    arranque: `python -m compileall Script` o instalar en disco local);
  - contestar D1/D2: si la carpeta del caso está en red u OneDrive y la
    ventana se sigue congelando, hacer la Fase 6 (revisar en segundo plano).
  - Fase 7 (opcionales: hojas sin abrir el libro, acciones repetidas) sin
    hacer.

- **Reliquidación enero 2601 — observaciones (2026-10-21, revisión con el
  usuario, sin cambios de código todavía):**
  - **Regla de los 10 kWh** (hoy en `ecostos_valorizacion.py`; antes `calcular_au_av`): viene de la macro VBA
    (`sumaIP > 10`), sin respaldo en el Estudio de Costos.

- **Tiempos (2026-10-16 (2)):** el cuello de botella es la escritura de
  las hojas de cálculo (3 min 14 s de los 4 min 34 s de "cálculo"). Ver
  la entrada del día.

- **Hojas de cálculo sin auxiliares (pedido 2026-10-15 (11), "para
  después"):** en `Calculo E Costos` y `Calculo RE545` (y las demás de
  cálculo) dejar solo lo relevante para ver, revisar y entender el paso a
  paso; las auxiliares se quitan de la hoja (como se hizo con FD y
  Subastas: se reponen al leer si algo las necesita). Hay que revisar
  columna por columna con el usuario qué es auxiliar.

- **Cambio de hora en la ventana (2026-10-15 (3)):** abrir `Balance_BESS.py`
  en Windows y revisar la línea nueva bajo el AAMM con 2609, 2604 y 2607 (no
  se pudo probar: sin tkinter en la máquina de desarrollo). Los demás
  cálculos que dependan del cambio de hora (el FMA CPF de abajo, Hora_mes de
  subastas, etc.) pueden usar `nucleo.cambio_hora`; el usuario los está
  revisando.

- **FMA CSF de abril (2026-10-15 (9)):** el usuario no tiene el
  `csf_` del sábado de cambio de abril. Septiembre ya calza (no trae la
  hora 0). Cuando haya uno de abril, ver si trae dos veces la hora 23 y,
  si es así, mandar la segunda a la 25 como en CPF y CTF.

- **Escritura rápida (2026-10-13 (3)):** abrir en **Excel** (Windows) un
  `Balance_BESS.xlsx` después de actualizar una hoja suelta y confirmar
  que abre sin el aviso "encontramos un problema con el contenido". Se
  validó con pandas, openpyxl y LibreOffice, no con Excel. Si Excel
  reclamara, el cambio se revierte en `escritura.py` (volver a
  `_abrir_existente` + escribir directo en `ruta_salida`).

- **Hoja `Centrales` (2026-10-13):** en el primer libro real, apretar
  "Actualizar" en la fila `hoja 'Centrales'` (hasta entonces cada paso lee
  `Centrales.xlsx` y avisa) y volver a importar `FD` y `Ofertas SSCC` para
  que traigan la columna `Central`. Confirmar que E Costos y RE545 dan lo
  mismo que antes y revisar el aviso de unidades de FD sin central.
- ~~Decidir si la hoja `Subastas` debe dejar de abrir el
  `SSCC_Desempeño_*`~~ — resuelto (2026-10-13 (2)): `Subastas` ya no
  lleva FD ni FMA; se aplican en RE545 desde las hojas `FD` y `FMA`.
- **FD/FMA en RE545 (2026-10-13 (2)):** en el libro real, actualizar las
  hojas `FMA` y `Subastas` y recalcular RE545; `AI:AT` y `AU` tienen que
  dar lo mismo que antes. Si alguna vez una BESS tuviera FD **CTF**, la
  hoja `FD` no trae `CTF Horario` y ese FD quedaría sin dato (hoy ya
  quedaba así: el usuario confirmó que las BESS no tienen FD CTF).
- **¿`Energía SSCC` ya viene ponderada?** Se toma `CANTIDAD PONDERADA MW`
  del Access. Si esa "ponderación" ya incluyera FD o FMA, RE545 los
  estaría aplicando dos veces. Confirmar con el usuario qué pondera esa
  columna (la otra candidata es `CANTIDAD MW`, `COLUMNA_ENERGIA_SSCC_ACCDB`).

- Crear casos de prueba con datos reales y comparar la salida Python
  contra `11_PAGOS_BESS_2607_Definitivo.xlsm` (Medidores, Ofertas SSCC,
  CMg, FD, Subastas, Calculo E Costos) (plan §13 punto 10, §20.3). Todo se
  validó hasta ahora solo con casos sintéticos.
- Confirmar si la columna `V` (clave de homologación día+central, interna
  a `calcular_r`) necesita persistirse en una hoja propia para poder
  auditarla fila a fila contra la planilla 11, o si alcanza con auditar
  "Ofertas SSCC por Dia" + `Diccionario!E:F:G` a mano.
- ~~Bloqueante: confirmar la estructura real de columnas de `Subastas`~~
  — **resuelto**: el usuario entregó un `Libro1.xlsx` con la macro real y
  encabezados+fórmulas de la hoja `subastas` real. Confirmó que faltaba la
  columna `Concepto` (B) — ver entrada de esta sesión ("Corrección grande:
  `NOMBRES_SUBASTAS` estaba mal desde el principio"). `NOMBRES_SUBASTAS`
  ya está corregido y validado con los valores exactos de ese archivo.
- ~~Confirmar con el usuario qué son [Configuración, Ciclo, Clave, SUBIDA,
  BAJADA]~~ — resuelto en la misma entrega: viven en `Subastas!S:W` (antes
  se documentaba como `R:V`, un error menor de una letra). Coincide
  exactamente con lo que `construir_dic_umbrales_subastas()` ya calculaba
  en Python — sigue sirviendo como dato de validación cruzada si el
  usuario comparte valores reales de esa tabla para comparar.
- ~~Revisar con el usuario los valores reales de `Subastas!Sub_Baj`~~ —
  resuelto: `Sub_Baj` SÍ tiene `BAJADA`/`SUBIDA` reales, el dato nunca
  estuvo mal. Lo que estaba mal era `NOMBRES_SUBASTAS`: el nombre
  `"Sub_Baj"` estaba pegado a la posición equivocada (una posición antes
  de donde realmente vive), así que el código, sin saberlo, terminaba
  filtrando sobre los valores de `Control` (`CSF`/`CTF`/`CPF`, sin
  dirección) en vez de sobre `BAJADA`/`SUBIDA` reales. Eso explica
  exactamente el crash de la sesión anterior (0 filas tras el filtro
  `.isin(["BAJADA","SUBIDA"])` — nunca iba a haber match comparando contra
  texto que dice "CSF"). Falta re-confirmar con un caso real que ahora sí
  aparezcan filas `BAJADA`/`SUBIDA` con la corrección aplicada.
- ~~Validar contra un caso real que `Subastas!Control` tenga exactamente
  los valores `CPF`/`CSF`~~ — aclarado: `Control` (real) tiene el tipo SIN
  dirección (`CSF`/`CTF`/`CPF`, confirmado con el archivo real), y
  `construir_dic_prorrata()` ya buscaba por substring "cpf"/"csf" — sigue
  funcionando igual, sin cambios de código. Lo que SÍ cambió es que
  `construir_dic_reservas_subastas()` (reservas por subasta de `Calculo
  RE545`) usaba por error `Control` cuando necesitaba `Concepto` (las
  etiquetas completas `CPF(-)`/`CSF(+)`/etc que usa la fórmula real de
  `Subastas!$B:$B`) — corregido en esta sesión.
- Confirmar con más de un archivo de SoC real que el patrón "fila de
  nombre limpio + fila de ruta SCADA apiladas" (resuelto esta sesión,
  `detectar_fila_nombres()`) es estable. Con el único archivo real visto
  hasta ahora, los nombres de la fila 2 ya vienen idénticos a
  `Medidas_SAE.xlsx` — sospechar que el `Diccionario` quizás ni haga falta
  para el SoC, pero falta confirmarlo con otro período/archivo.
- Correr una vez el botón "Actualizar" de `Medidas_SAE.xlsx` contra la API
  real: confirmar la forma de la respuesta y que el `intervalo` de las dos
  APIs sea el inicio del cuarto de hora en las dos (de eso depende el cruce
  contra el calendario compartido).
- ~~Confirmar si la columna `Canal` de la hoja `Gen real` tiene que
  significar algo~~ — **resuelto**: sí. La API de operación real no expone
  canales, pero sí devuelve **MWh**, y todo el balance trabaja en **kWh**.
  Esa columna es ahora la **unidad** de la medida (`MWh`/`kWh`, vacía =
  MWh) y es lo que decide el factor de conversión.
- Confirmar si la columna `Flujo` de la hoja `Gen real` hace falta o si todas
  las centrales van con 1 (el script original no aplicaba signo).
- Abrir la ventana en Windows con la unidad `F:` conectada y confirmar que
  el botón "Traer FD" encuentra el FD en
  `…\Indicadores Publicar\<Vn>\03 Desempeño para publicar` y que los links
  de "Origen: ..." abren el explorador en esa carpeta (lo unico de esta
  sesion que no se puede probar sin la unidad).
- Abrir la ventana en Windows y confirmar los anchos de columna del
  diagrama (`ANCHO_ESTRUCTURA` 420 px, `ANCHO_ESTADO` 86 px,
  `ANCHO_ACCION` 104 px) con las fuentes reales de Windows (Consolas /
  Segoe UI): en Linux, medido con `xvfb`, las columnas quedan rectas y los
  botones todos de 96x22, pero las fuentes no son exactamente las mismas.
- Correr un caso REAL con la planilla combinada (`Balance_BESS.xlsx`) y
  confirmar que actualizar una hoja sola no toca ninguna de las otras
  nueve. Está cubierto por pruebas con casos sintéticos, no con un libro
  real de ~27.000 filas.
- Correr `traer_csv_cmg()`/`generar_cmg()` una vez contra el CSV real de
  `T:\CMgReales 15MIN`
  para confirmar que las barras de `Resumen BESS!Barra inyección` están
  escritas exactamente igual que la columna `BARRA` del CSV (con el relleno
  de guiones bajos, ej. `TOCOPILLA_____110`) y que el CSV real trae las 7
  columnas que dejan `BARRA` en D y `Cuarto de Hora` en H (ver
  `_validar_layout_cmg`).
- Validar la Prorrata SSCC normalizada (corregida esta sesión) contra más
  filas de la planilla 11 real — solo se confirmaron 2 casos puntuales
  (los que el usuario reportó), aunque el mecanismo (normalizar por fila)
  quedó confirmado con certeza matemática, no es una inferencia.
- ~~Investigar el reporte del usuario "En el R545 tengo diferencias igual
  parten en AK:AN"~~ — resuelto esta sesión: no era un problema de
  columnas AK:AN en sí (esas coinciden perfectamente comparando por
  posición/orden, no por letra de Excel — la salida nunca reprodujo la
  letra real, ver más abajo), sino que `AR:AT` (`CPF(+)`/`CSF(+)`/`CTF(+)`
  del bloque "FMA", el tercero de los tres bloques de reservas) se
  calculaban con el mismo `SUMIFS` que el resto, cuando en el archivo real
  son la **constante 1** en las 26.784 filas, no una fórmula. Ver entrada
  de esta sesión.
- Revisar si `construir_dic_mapeo_diccionario()` (columnas A:B, usada por
  el FD homologado de `Calculo E Costos!AM:AR`) y `_mapas_homologacion_
  fge()` (columnas E:F:G, usada por `Medidores!V`) también deberían usar
  `_bloques_columnas_diccionario()` en vez de índices de columna fijos
  (`0,1` y `4,5,6`) — hoy coinciden con los bloques reales por casualidad
  en el único `Diccionario` visto, pero si el orden de los bloques
  cambiara en otro archivo (o se agregara un bloque nuevo a la izquierda)
  esas posiciones fijas se romperían. No se tocó porque HOY funcionan
  bien y cambiarlas sin otro caso real de por medio sería un cambio
  especulativo.
- Correr un caso real completo (`Consolidado_entradas.xlsx` +
  `Pagos_BESS.xlsx`) con la corrección de `Subastas` aplicada, para
  confirmar que ahora sí aparecen filas `L=1` (participa en subasta) y
  que las Prorratas/reservas de RE545 no quedan todas en 0. Es el
  siguiente paso natural después de esta sesión.
- `Calculo E Costos`, `Calculo RE545`, `PRORRATA_RETIROS` y `Resumen` están
  implementadas. Queda pendiente el CSV (`Verificacion_CSV`) y validar las
  dos hojas nuevas contra el libro real completo de un período.
- Confirmar contra un caso real cuál de las columnas de `Subastas` suma
  cada bloque de reservas de `Calculo RE545` (`AC:AH`, `AI:AN`, `AO:AT`).
  Se siguió la fórmula (posición `O`/`P`/`Q`), pero los nombres reales de
  esas columnas (`FD`, `FMA`, sin nombre) están corridos una columna
  respecto de los títulos de grupo de RE545 (Subastas/FD/FMA). Ver plan
  §26.3.
- Decidir si la columna `Energía SSCC` de la hoja `Subastas` de
  `Consolidado_entradas.xlsx` tiene que quedar escrita ahí. El cálculo ya
  no es un pendiente (`calcular_subastas_energia_sscc()`), pero se hace
  del lado de `Pagos_BESS.xlsx`, que se genera después y en otro archivo;
  escribirla en la hoja `Subastas` implicaría que el botón "Generar
  Pagos_BESS" modifique el archivo de la otra ventana. Es una decisión de
  presentación, no de cálculo.
- Revisar `Subastas!M` ("Ciclo"). Aplicando el mismo corrimiento de una
  columna que el usuario confirmó (y que se usó para `L`, `AW` y
  `Subastas!N`), la fórmula original `=K&H&I` sería
  `Configuración & Dia & Hora_dia`, no `Propietario & Hora_dia &
  Hora_mes` como está hoy. Hoy no afecta ningún cálculo (ninguna otra
  columna consume `Ciclo`), por eso no se tocó sin preguntar.
- ~~Confirmar si la carpeta `Subastas/` (creada en su momento, no existe
  en la planilla original) es el nombre/ubicación que se quiere
  mantener~~ — resuelto: se queda, y además ahora tiene adentro la
  subcarpeta `DB subastas/` (nombre elegido por el usuario) con los
  Access, que son el origen real.
- **Confirmar de dónde sale `Energía SSCC`** (`Subastas!O`, antes
  `DB!P`): hoy se toma `CANTIDAD PONDERADA MW` del Access
  (`COLUMNA_ENERGIA_SSCC_ACCDB`), que es la `Quantity2`. La otra
  candidata es `CANTIDAD MW` (`Quantity`). Con los datos reales vistos
  no se pueden distinguir (las dos coinciden en casi todas las filas,
  porque `entradas_sscc.py` completa la ponderada vacía con la cruda).
  Es un cambio de una línea si el usuario confirma la otra.
- ~~`FMA` de `Subastas` (`Q`) pendiente~~ — **resuelto** esta sesión:
  sale de las tres salidas de FMA (`fma_cpf_*`, `fma_csf_*`,
  `fma_cft_*`) que ahora se guardan en `FD y FMA/`, siguiendo el
  documento de trazabilidad del usuario. Falta validarlo contra un
  `DB!V` real.
- ~~`FD` de `Subastas` (`P`) pendiente~~ — **resuelto**: sale del
  `SSCC_Desempeño_*`, hoja por familia, cruzando Control + Unidad +
  Hora_mes (`calcular_fd_subastas()`). Falta validarlo contra un `DB!Y`
  real.
- ~~Vector de Participación CSF~~ — **resuelto**: es el "Indicador de
  participación" que se deriva de la columna `Respuesta CSF` de la hoja
  `CSF Horario` del mismo archivo. Ya multiplica al FMA de las filas
  CSF. Falta validarlo contra un `DB!AC` real.
- **Agregar/confirmar el bloque `FD` de la hoja `Diccionario`**:
  `Configuración` → unidad como la nombra el `SSCC_Desempeño_*`. Ese
  bloque ya existía (es el que usa `Calculo E Costos!AM:AR`) y ahora lo
  usa también `Subastas!FD`; hay que revisar que cubra todas las
  centrales que aparecen en subastas, porque las que falten se buscan
  con el nombre tal cual y quedan avisadas en el log.
- **Agregar el bloque `FMA CPF` a la hoja `Diccionario` de
  `Centrales.xlsx`**: dos columnas, `Configuración` → central como la
  nombra `fma_cpf` (ej. `SAE-DEL-DESIERTO` → `BESS DEL DESIERTO`). Es
  la equivalencia que en la planilla 3 vivía en `FMA_CPF!AD:AE` y que
  el documento de trazabilidad recomienda mudar acá. Mientras no esté,
  el FMA de CPF se busca con el nombre tal cual y se avisa en el log.
- **Confirmar el comportamiento de `CTF(+)`**: la fórmula real de
  `DB!V` tiene dos bloques consecutivos para `CTF(+)` y, por cómo están
  anidados los `SI`, el segundo nunca se evalúa — así que `CTF(+)`
  busca solo en la primera tabla mientras que `CTF(-)` busca en las
  dos. Se replicó ese comportamiento tal cual (el documento lo pide
  expresamente) y quedó en una constante,
  `CTF_MAS_BUSCA_EN_LAS_DOS_TABLAS = False`, para poder comparar
  después contra la versión corregida. Con centrales BESS es casi
  seguro que no cambia nada (no hacen CTF).
- **Definir el ajuste de `Hora_mes` por cambio de hora.** La fórmula
  real de la planilla 3 es `=($F9-1)*24+$G9+IF(F9>$F$2,1,0)`, donde
  `SUBASTAS!F2` es el día del mes en que cambia la hora. Hoy
  `calcular_hora_mes_subastas()` tiene ese ajuste como parámetro
  (`dia_cambio_hora`) y lo deja **apagado**, que es lo correcto en los
  10 meses del año sin cambio de hora, pero falta definir de dónde sale
  ese día en los otros dos (el `archivo_de_configuracion.yaml` del
  script viejo tiene un `cambio_de_hora: -1` en las variables
  mensuales, pero no está claro si es un día o un signo). Mientras
  tanto, el log avisa si algún día del mes no trae 24 horas.
- ~~Confirmar dos rarezas de la propuesta nueva del `Diccionario`~~ —
  resueltas por el usuario: el `FMA_CPF` cruzado entre Andes 3 y Andes 4
  era un error suyo y ya lo corrigió en su archivo; que Nuevo Quillagua 2
  y Víctor Jara no tengan `FMA_CPF` **está bien**, y pidió que se tolere
  pero se advierta igual (hecho: el aviso ahora dice cuántas centrales
  son, cuáles, y que su FMA CPF queda en 0).
- **Confirmar la homologación FD de `SAE-CRCA-PFV-NUEVO-QUILLAGUA-2`**: el
  `Diccionario` la mapea a sí misma y la hoja `FD` no tiene ninguna unidad
  con ese nombre. Pero sí trae una unidad que **ninguna** central reclama:
  `BESS PFV MARIA ELENA`. Muy probablemente sean la misma central (la
  barra de Nuevo Quillagua 2 es `PEQ___________220`). Si lo es, hay que
  escribirlo en la columna `FD` del `Diccionario` y desaparecen 1.488 de
  las 2.232 alertas.
- **Confirmar que `SAE-CRCA-PFV-ANDES4` no presta CSF**: su unidad
  (`BESS PFV ANDES SOLAR IV`) está en el bloque CPF de la hoja `FD` pero
  no en el CSF, así que su FD CSF queda en 0 (las 744 alertas restantes).
  Si es correcto, no hay nada que arreglar.
- Medir contra un caso real cuánto baja la generación del FMA CPF con el
  índice de carpeta nuevo (antes: >6 minutos, el usuario la tuvo que
  cortar). En sintético se comprobó que el árbol se recorre 1 vez en vez
  de 31 por versión, pero falta el número real sobre la unidad de red.
- **FMA CSF en cero para algunas centrales** (reporte del usuario: "el FMA
  de CSF es horario y sistémico, es raro que algunas centrales queden en
  cero"). NO es la homologación: se midió contra el
  `Consolidado_entradas.xlsx` real que mandó el usuario y las 9
  `Configuración` de `Subastas` ya cruzaban 9/9 contra el bloque `FD` del
  `Diccionario` viejo. El sospechoso que queda es el **Vector de
  Participación CSF** (`_participacion_csf()` en
  `Script/Fd/Desempeno_Horario.py`), que multiplica al FMA base y vale
  **0** cuando el `SSCC_Desempeño_*` dice "No Participó" para esa unidad en
  esa hora (y su alternativa TG/TV tampoco). Si eso es correcto, el cero
  es el resultado esperado y no hay nada que arreglar. Falta que el
  usuario tome una central+hora con FMA CSF en cero y la mire en la hoja
  `CSF Horario` del `SSCC_Desempeño_*` para confirmarlo.

- Confirmar el nombre definitivo de `Pagos_BESS.xlsx` (provisorio, elegido
  por el usuario como "pagos_bess o algo así por ahora").
- Probar la ventana nueva (diagrama + botones "Generar") con una carpeta
  base real: solo se probó por ahora con `python -m py_compile` (no hay
  entorno grafico en esta sesión para abrir la ventana) y con pruebas
  sintéticas de la lógica de árbol (`_prefijos_arbol`) y de generación
  parcial (`generar_consolidado`, `generar_pagos_bess`) por separado.
- Evaluar si `guardar_config()` necesita escritura atómica (ver
  `METODOLOGIA.md` §7).
- **Septiembre 2026 con datos reales (cambio de hora):** la API tiene
  septiembre solo hasta el 13-09 (confirmado por el usuario). Con el
  cambio de 2026-10-07, "Medidas_SAE.xlsx" se genera igual y
  `Puntos_fallidos.xlsx` detalla lo que falta: confirmar con la corrida
  real que el log diga "hora local 06-09 00:00…" y "cuartos de hora del
  mes: 2,876", que el ⚠ aparezca y que "Ver detalle" abra el Excel en
  Windows. Volver a generar cuando el Coordinador publique el mes
  completo (el ⚠ tiene que desaparecer). Regenerar también
  `fma_ctf_2609.xlsx`.
- **API de medidas v2 — confirmar con la primera corrida real (o con el
  responsable de la API):** (a) qué significa `period=AAAAMMDDhhmm`: hoy
  se pide `AAAAMM010000`; si la v2 devuelve solo ese día o da error, el
  log/el error muestran la respuesta de la API y se cambia
  `FORMATO_PERIODO_V2`; (b) si `dateRange` es la hora LOCAL (como el
  `intervalo` de la v1) aunque traiga "Z": si fuera UTC real, todo el
  calendario quedaría corrido 3-4 h; (c) si pide `user_key` (hoy se
  manda la misma clave `prmte`); (d) si los canales vienen con punto o
  coma decimal (se aceptan los dos). Si la v2 no anda, `USAR_API_V2 =
  False` en `Script/Medidas/Descarga_PRMTE.py` vuelve a la v1.
- **¿`Medidas_SAE.xlsx` de agosto mal numerado?** Si la API de medidas
  entrega `intervalo`/`intervaloUtc` en ISO (`2026-08-05...`), el
  `dayfirst=True` que había en `parse_fecha_mixta()` leía los días 1-12
  con día y mes cruzados y desordenaba el `Cuarto de Hora` sin dar error.
  Revisar el formato real de la API y, si es ISO, regenerar agosto.

---

---

## 2026-09-10 — Organización inicial del repositorio

Se recibieron los archivos de la etapa Medidores (`Balance_BESS.py`,
`nucleo.py`), el plan de traspaso a Python y una plantilla de metodología.
El repositorio estaba prácticamente vacío (solo un `README.md` de una
línea). Se ordenó siguiendo la plantilla de metodología recibida:

- `Balance_BESS.py` y `nucleo.py` agregados en la raíz del repositorio, sin
  cambios respecto de lo recibido.
- Plan de traspaso agregado como documento de dominio en
  `docs/Plan_Traspaso_Python_Balance_BESS.md`.
- `METODOLOGIA.md` adaptado con la información real del proyecto
  (secciones 1, 2, 4, 5, 7 y 8 completadas; ya no es la plantilla genérica).
- Creados `MAPA.md` (un bloque por script), `BITACORA.md` (este archivo),
  `REGLAS.md` (checklist de inicio/cierre de sesión), `requirements.txt`
  (`pandas`, `openpyxl`) y `.gitignore` (`config.json`, `__pycache__/`,
  salidas `.xlsx` de casos concretos).
- `README.md` actualizado con instalación, uso y tabla de navegación hacia
  el resto de los documentos.

Estado dejado: solo está implementada la etapa Medidores, y dentro de ella
solo las columnas A:J, L, N y O. Las columnas K, M, P, Q, R, S, T quedan
como `pd.NA` (pendientes, ver arriba). No hay implementación de etapas
posteriores del balance ni de `OfertasSSCC`. No se corrió el proceso contra
un caso real en esta sesión (no había datos de un caso disponibles); queda
pendiente crear casos de prueba para validar contra la planilla 11.

---

## 2026-09-10 (2) — Plan actualizado: AAMM manual y especificación cerrada de columnas

Se recibió una versión actualizada del plan de traspaso
(`docs/Plan_Traspaso_Python_Balance_BESS.md`, secciones 16–18 nuevas) más un
pedido explícito: el archivo de SoC no se llama literalmente
`SOC_AAMM.xlsx`; el período AAMM debe ingresarlo el usuario en un recuadro
de la ventana, no inferirse del nombre de un archivo.

Cambios en `nucleo.py`:

- `buscar_soc(medidas_dir, aamm)` ahora recibe el AAMM como parámetro
  (validado por la nueva `validar_aamm()`) y busca cualquier `.xlsx` dentro
  de `Medidas/` cuyo nombre contenga "SOC" y ese AAMM, en vez de exigir el
  patrón literal `SOC_AAMM.xlsx`. Se probó con un nombre deliberadamente no
  literal (`"resumen soc julio 2607 v2.xlsx"`) y detecta correctamente.
- `revisar_estructura(carpeta_base, aamm)` y `ejecutar(carpeta_base, aamm, ...)`
  ahora reciben el AAMM en vez de extraerlo del archivo de SoC. El checklist
  agrega una fila "Periodo (AAMM)" que bloquea Ejecutar si no son 4 dígitos.
- Se agregó `CARPETA_OFERTAS = "Ofertas"` y `ofertas_dir` en
  `resolver_rutas()`, con una fila no bloqueante en el checklist (ubicación
  ya definida por el plan §16.2; falta patrón de archivo y lectura).
- `LETRA_A_CAMPO` se extendió de A a AE siguiendo la tabla cerrada del plan
  (§16.3). Se corrigió el orden final de columnas para que use
  `list(LETRA_A_CAMPO.values())` en vez de `sorted(LETRA_A_CAMPO)`: con
  claves de dos letras ("AA", "AB"...) el orden alfabético de texto ya no
  coincide con el orden real de columnas de Excel.
- Se implementó `K` = copia de `L` fila a fila (`Copia_Ventana`).
- Se separaron `COLUMNAS_VACIAS` (M, P, Q, U, Z, AA — diseño confirmado,
  no pendiente) de `COLUMNAS_PENDIENTES_OFERTAS` (R, S, T, V, W, X, Y, AB,
  AC, AD, AE — dependen de las macros de Ofertas SSCC).

Cambios en `Balance_BESS.py`:

- Nuevo campo "Periodo del caso (AAMM)" en la ventana (`Entry` limitado a
  4 dígitos), con su propio `StringVar` persistido en `config.json`.
  Cambiar el AAMM (Enter o al perder foco) vuelve a correr la validación
  de estructura.
- `revisar()` y la llamada a `nucleo.ejecutar()` pasan el AAMM ingresado.

**No se implementaron** `R, S, T, V, W, X, Y, AB, AC, AD, AE`: el plan
actualizado (§17, §18) exige que las macros de Ofertas SSCC se repliquen
fielmente, pero esta sesión solo tiene el nombre de esas macros y qué
columna produce cada una — no su código VBA. Implementarlas sin eso sería
adivinar la lógica, lo que el propio plan prohíbe (§18: "no reemplazar
lógica conocida por placeholders" — y en este caso la lógica todavía no es
conocida por el asistente). Quedan documentadas en
`docs/Plan_Traspaso_Python_Balance_BESS.md` §19.2 y en "Pendientes
abiertos" arriba.

Verificación: se armó un caso sintético en el scratchpad (carpeta con
`Medidas_SAE.xlsx`, un archivo de SoC con nombre no literal, y
`Centrales.xlsx`) y se corrió `nucleo.ejecutar()` de punta a punta: genera
31 columnas en el orden correcto, `K` coincide con `L`, y las columnas
vacías/pendientes quedan como `NaN`. No se probó contra un caso real ni
contra la planilla 11 (sigue sin datos reales disponibles en el entorno).

---

## 2026-09-10 (3) — Ofertas SSCC implementado a partir del código VBA fuente

Se recibió `Trazabilidad_11_PAGOS_BESS_2607_Definitivo.md` con el código VBA completo de
`Generar_Resumen_Ofertas_SSCC` y `Resumir_Medidores_Central_Ventana_Oferta_Completa`, y las
fórmulas de Excel de `Medidores!K,L,N,O,R,S,T,V`. Esto resuelve el pendiente principal de la
sesión anterior.

**Hallazgo importante antes de programar:** las fórmulas muestran que `V` (y por macro, `W, X,
Y, AB, AC, AD, AE`) NO son columnas por fila de `Medidores` — son tablas auxiliares de otro
largo (central × día, central × ventana) que solo viven en esas letras de columna porque ahí
había espacio libre en la planilla. Mantenerlas como columnas `pd.NA` del mismo largo que A:U
(como se hizo la sesión anterior, cuando eran genuinamente "pendientes") dejó de tener sentido
una vez que se pueden calcular: ahora se escriben como hojas propias de `Hoja_Medidas.xlsx`
("Resumen Ofertas SSCC", "Ofertas SSCC por Dia", "Resumen Ventana Oferta"). Esto está
documentado con más detalle en `docs/Plan_Traspaso_Python_Balance_BESS.md` §20.

Cambios en `nucleo.py`:

- `LETRA_A_CAMPO` ahora va de A a U (se sacaron V, W, X, Y, AB, AC, AD, AE). `COLUMNAS_VACIAS`
  quedó en M, P, Q, U. Se eliminó `COLUMNAS_PENDIENTES_OFERTAS` (ya no queda nada pendiente).
- Nuevas funciones que replican la macro `Generar_Resumen_Ofertas_SSCC`:
  `construir_resumen_ofertas_sscc()` y sus auxiliares privados (`_contiene_bess_o_sae`,
  `_servicio_termina_en_rs`, `_es_respuesta_si`, `_normalizar_periodo`, etc., prefijo `_` como
  las de detección de SoC).
- `cargar_resumen_en_medidores()` replica `OSSCC_CargarResumenEnMedidores` (equivalente a
  `Medidores!W:Y`), incluyendo la homologación vía `Diccionario!E:F:G` y el aviso de nombres de
  `Medidores!clave` no encontrados en el diccionario.
- `calcular_r()` replica la fórmula de `R` (`VLOOKUP` contra la tabla `V:Y`), usando
  `_mapas_homologacion_fge()`/`_homologar_fge()` para la homologación específica vía
  `Diccionario!F/G→E` que usa la fórmula de `V` — un mapeo DISTINTO del que usa
  `construir_homologacion()` para el SoC (una es posicional por columna, la otra trata toda la
  fila como equivalencias simétricas). Si no hay match, `R` queda `NaN` y se registra un aviso
  en vez de fallar (no debería pasar si `Diccionario` está completo, pero no se asume).
- `calcular_s()` replica la fórmula de `S`, vectorizada por "corridas" de `Ventana` constante
  (no se reinicia por central, igual que la fórmula original).
- `construir_resumen_ventana_oferta()` replica `Resumir_Medidores_Central_Ventana_Oferta_
  Completa` (equivalente a `Medidores!AB:AE`).
- `calcular_t()` replica la fórmula de `T` (`1 - Completa`), vía merge contra el resumen
  anterior.
- `buscar_archivo_ofertas()` busca el archivo `*OfertasSSCC*` más reciente en `Ofertas/` — a
  diferencia del SoC, si hay más de uno SÍ se elige automáticamente por fecha de modificación
  (así lo hace la macro `OSSCC_BuscarArchivoOfertas` original).
- `revisar_estructura()`: la fila de Ofertas SSCC pasó de `pendiente` (no bloqueaba) a `falta`
  (bloquea Ejecutar) si no hay carpeta `Ofertas/` o no hay archivo `*OfertasSSCC*` — ahora es
  obligatoria (plan §17-18).
- `construir_medidores()` y `ejecutar()` quedaron con nuevos parámetros (`ruta_ofertas`,
  `diccionario`) y devuelven además las tres tablas auxiliares. `escribir_salida()` las escribe
  como hojas nuevas.

**Trampa encontrada y corregida en la misma sesión:** el primer intento de
`buscar_archivo_ofertas()` comparaba contra el literal `"ofertasscc"` (dos "s" seguidas), pero
`"OfertasSSCC".lower()` da tres "s" seguidas ("Ofertas" + "SSCC"). El patrón ahora se deriva en
tiempo de ejecución con `"OfertasSSCC".lower()` (constante `PATRON_NOMBRE_OFERTAS`) en vez de
transcribirlo a mano, para no repetir el error. Ver `METODOLOGIA.md` §7 si se agrega ahí.

**Verificación:** caso sintético con 1 central, 2 días, `Hora` en convención 1-24 (como usa la
planilla real, confirmado porque `(INICIO_VENTANA-1)*4=36` y `(25-INICIO_VENTANA)*4=60` dieron
exactamente los conteos de filas de las ventanas de inicio y de cierre del caso de prueba) y un
archivo de Ofertas SSCC con oferta completa las 24 horas ambos días: las 3 ventanas (inicio,
normal, última) quedaron `Completa=1` con 36/96/60 filas respectivamente, y R=1/T=0 en las 192
filas de `Medidores`. Un segundo caso con una hora "No" en vez de "Sí" marcó correctamente
`Oferta completa=0`. No se probó contra un caso real ni contra la hoja `Medidores` de la
planilla 11 (sigue pendiente, ver arriba).

---

## 2026-09-10 (4) — El archivo de SoC puede ser .csv, no solo .xlsx

El usuario aclaró que `SOC_AAMM` (el archivo de SoC) puede llegar como `.csv`, manteniendo la
misma estructura de bloques horizontales por central (`Status | Questionable | Time Stamp |
Value`) que ya soportaba `extraer_soc()`. Antes de tocar código se preguntó explícitamente por
la estructura del CSV (¿tabla larga o mantiene los bloques?) para no adivinar mal un formato
que ya funcionaba: el usuario confirmó que mantiene los bloques, solo cambia el contenedor.

Cambios en `nucleo.py`:

- `EXTENSIONES_SOC = {".xlsx", ".csv"}` (antes `buscar_soc()` exigía `.xlsx` a secas).
- Nueva función `leer_soc_crudo(ruta_soc)`: elige `pd.read_csv(ruta_soc, header=None)` o
  `pd.read_excel(ruta_soc, sheet_name=0, header=None)` según la extensión.
  `extraer_soc()` la usa en vez de llamar a `pd.read_excel` directo.
  `detectar_fila_nombres()`/`detectar_bloques()` no cambiaron: ya trabajan sobre el DataFrame
  resultante sin que les importe de dónde vino.

Probado con un CSV sintético (mismo layout de bloque que ya se probaba en Excel, separador
coma, UTF-8): `extraer_soc()` lo lee igual que un `.xlsx` equivalente, sin incidencias.

No se tocó el formato del archivo de OfertasSSCC (sigue siendo Excel, como confirma el propio
VBA que filtra por extensiones `.xlsx/.xlsm/.xlsb/.xls`) ni el de `Medidas_SAE.xlsx`.

---

## 2026-09-10 (5) — Corrección: el archivo de SoC no era .csv, era otro archivo

El usuario subió un `SOC_2607.csv` real para probar el soporte agregado en la entrada anterior,
y falló: `extraer_soc()` no encontró los encabezados `Time Stamp`/`Value`. Al inspeccionar el
archivo, resultó ser una tabla larga con columnas `Fecha_Hora, CONFIGURACION, Central, Pago,
Tipo_pago, Bloque_15min` — un archivo de pagos/liquidación, sin ninguna columna de SoC, que
solo coincidía por casualidad con el patrón de nombre "SOC"+AAMM.

Se preguntó al usuario antes de tocar más código (no se adaptó el parser a esta estructura
nueva a ciegas). Confirmó: era el archivo equivocado, "dejalo como antes es un xlsx" — el
archivo de SoC real siempre es `.xlsx`, con la estructura de bloques horizontales que
`extraer_soc()` ya soportaba desde el principio.

Se revirtió el soporte de `.csv` para el SoC agregado en la entrada anterior:

- `nucleo.buscar_soc()` vuelve a exigir `.xlsx` exclusivamente.
- Se eliminó `nucleo.leer_soc_crudo()`; `extraer_soc()` vuelve a llamar `pd.read_excel`
  directamente, como antes de esa sesión.
- Se revirtieron las menciones a "SoC puede ser .csv" en `README.md`, `MAPA.md` y
  `METODOLOGIA.md` §5 (documentos de estado actual, no de historial).
- Se agregó una trampa en `METODOLOGIA.md` §7: un archivo que matchea el patrón de nombre
  "SOC"+AAMM pero no tiene la estructura de bloques esperada no es el archivo de SoC, aunque
  comparta el nombre — no adaptar el parser a ciegas, preguntar primero.
- `docs/Plan_Traspaso_Python_Balance_BESS.md` sección 21 se corrigió en el mismo lugar (no se
  duplicó una sección nueva) para reflejar que el archivo sigue siendo siempre `.xlsx`.

Esta entrada de bitácora no borra ni edita la entrada anterior (2026-09-10 (4)) según la regla
de solo-agregar; queda como registro de que esa sesión partió de una premisa equivocada y esta
la corrigió.

---

## 2026-09-10 (6) — Hojas auxiliares de Ofertas SSCC: se unen y se recorta una

Pedido del usuario: las tablas "Ofertas SSCC por Dia" y "Resumen Ventana Oferta" deben quedar
en la misma hoja, y "Resumen Ofertas SSCC" es auxiliar — mejor no crearla como hoja.

Cambios en `nucleo.py`:

- `construir_resumen_ofertas_sscc()` sigue calculándose igual dentro de `construir_medidores()`
  (sin cambios en su lógica), pero deja de devolverse/persistirse: es un paso intermedio que
  solo hace falta en memoria para construir la tabla equivalente a `Medidores!W:Y`.
  `construir_medidores()` ahora devuelve `(df_medidores, avisos, df_wxy, df_resumen_ventana)`
  (antes devolvía también `df_resumen_ofertas`).
- Nueva función `_escribir_tabla_con_titulo(writer, hoja, df, titulo, fila_inicio)`: escribe un
  título en negrita y la tabla debajo, dentro de una hoja dada, y devuelve la fila donde debería
  empezar el siguiente bloque (para poder apilar varias tablas en la misma hoja).
- `escribir_salida()` ya no recibe `df_resumen_ofertas`; ahora escribe `df_wxy` y
  `df_resumen_ventana` una debajo de la otra en una sola hoja nueva, `HOJA_OFERTAS_SSCC =
  "Ofertas SSCC"`, cada una con su título.
- `Hoja_Medidas.xlsx` queda con tres hojas: `Medidores`, `Ofertas SSCC`, `Log` (antes tenía
  cinco).

Probado con el mismo caso sintético de sesiones anteriores: la hoja combinada queda con el
título+tabla de "Ofertas SSCC por dia" (31 filas) seguido de una fila en blanco y el
título+tabla de "Resumen ventana oferta" (3 filas), en el orden y con los valores esperados.

---

## 2026-09-10 (7) — Hojas CMg, FD, Subastas + renombre del archivo de salida

Pedido del usuario: agregar las hojas CMg, FD y Subastas, replicando las macros
`Cargar_CMg_Desde_Archivo`, `Cargar_SSCC_Desempeno_En_FD` y `Cargar_Remuneracion_Subastas_Rapido`
del documento de trazabilidad VBA, y renombrar el archivo de salida de `Hoja_Medidas.xlsx` a
`Consolidado_entradas.xlsx`.

Se leyó el código VBA completo de las tres macros y de sus funciones auxiliares
(`UltimaFilaEntreColumnasCMg`, `FiltrarFilasBESSoSAE`/`EsBESSoSAE`, `AjustarBloqueFormulas`,
`BuscarArchivoSSCCMasReciente`, `AbrirConexionExcelSubastas`/`AjustarFormulasMNSubastasRapido`/
`BuscarArchivoSubastasMasRecienteRapido`), más la sección de fórmulas del libro (`5.2 FD`,
`5.3 Subastas`) del documento de trazabilidad, ya usado en sesiones anteriores para Ofertas SSCC.

**Hallazgo estructural (igual patrón que V:Y/AB:AE de Medidores, pero por columnas):** en `FD`,
el bloque CSF (A:M, viene de `CSF Horario`) y el bloque CPF (Q:AE, viene de `CPF Horario`) son
dos tablas independientes de distinto largo que comparten la hoja en rangos de columnas
distintos, no de filas. Se escriben lado a lado (`escribir_salida()` usa `startcol` en
`df.to_excel()`), cada una con su propio número de filas.

Cambios en `nucleo.py`:

- Nuevas carpetas/archivos: `CARPETA_CMG="Cmg"` (+ `ARCHIVO_CMG="cmg.xlsx"`, nombre literal fijo,
  a diferencia de todos los demás archivos externos del proyecto), `CARPETA_SSCC_DESEMPENO=
  "SSCC_Desempeño"`, `CARPETA_SUBASTAS="Subastas"`.
- `_buscar_archivo_excel_mas_reciente()`: generaliza `buscar_archivo_ofertas()` (antes solo
  servía para Ofertas) para reusarse también en `buscar_archivo_sscc_desempeno()` y
  `buscar_archivo_subastas()`, con un flag `desde_inicio` porque Ofertas busca el patrón en
  cualquier posición del nombre, mientras que SSCC_Desempeño y Subastas exigen que el nombre
  *empiece* con el patrón (así lo hacen sus macros originales, con `Dir("patron*.*")`).
  `EXTENSIONES_OFERTAS` se renombra a `EXTENSIONES_EXCEL` (ya no es solo de Ofertas).
- `leer_cmg()`: replica `Cargar_CMg_Desde_Archivo` — hoja `CMg` o la primera si no existe,
  columnas A:I con su encabezado real (no se inventan nombres), ordenadas por columna D
  ascendente y luego H ascendente.
- `construir_fd()` + `_construir_bloque_fd_csf()`/`_construir_bloque_fd_cpf()`: replican
  `Cargar_SSCC_Desempeno_En_FD` y las fórmulas de FD (`A=str(B)&F`, `B=(DAY(D)-1)*24+E+1+
  IF(DAY(D)>100,1,0)`, `C=DAY(D)`, `K=J`, `L=K`, `M=B` para el bloque CSF; análogo con
  Q,R,S,T,U,V,AA,AC,AD,AE para el bloque CPF). El término `IF(DAY(fecha)>100,...)` se conserva
  tal cual aunque nunca sea cierto para un día real (fiel a la fórmula original, no se "limpia").
  Filtro BESS/SAE **sin** BAT (`_contiene_bess_o_sae_sin_bat()`, distinta de la de Ofertas SSCC
  que sí incluye BAT — son dos filtros reales distintos, no se fusionaron).
- `construir_subastas()`: replica `Cargar_Remuneracion_Subastas_Rapido` (que en VBA usa ADO/SQL
  contra la hoja `DB`; en Python se lee directo con pandas aplicando el mismo filtro/selección,
  sin necesitar ADO). Arma B:L (copia), M (fórmula `=K&H&I`), O/P/Q (copias de P/Y/V). `N` queda
  `pd.NA` documentada como pendiente: su fórmula real depende de `'Calculo E Costos'`, una hoja
  de una etapa posterior sin implementar — no se adivina.
- `revisar_estructura()`, `ejecutar()`, `escribir_salida()`: extendidos para validar, leer y
  escribir las tres hojas nuevas. Las tres entradas son obligatorias (bloquean Ejecutar si
  faltan), igual criterio que Ofertas SSCC.
- `ARCHIVO_SALIDA` cambia de `"Hoja_Medidas.xlsx"` a `"Consolidado_entradas.xlsx"`.

**Decisión de arquitectura (a confirmar con el usuario, ver "Pendientes abiertos"):** la macro
original de Subastas buscaba su archivo directamente en la carpeta del `.xlsm`, sin subcarpeta.
Se le creó una carpeta propia `Subastas/` para ser consistente con el resto de las entradas
externas de este proyecto (cada una con su carpeta bajo la carpeta base del caso), no porque la
planilla original lo hiciera así.

**Verificación:** caso sintético con datos para las 6 entradas (Medidas_SAE, SoC, Centrales,
OfertasSSCC, cmg.xlsx, SSCC_Desempeño_\*, 3_REMUNERACIÓN_SUBASTAS_E_ID_\*). Se verificaron a
mano los valores esperados de las fórmulas de FD (A, B, C, K, L, M del bloque CSF; Q, R, S, AC,
AD, AE del bloque CPF) y de Subastas (M, O, P, Q) contra los datos de entrada armados a
propósito, y coincidieron exactamente. `Consolidado_entradas.xlsx` quedó con las 6 hojas
esperadas: `Medidores`, `Ofertas SSCC`, `CMg`, `FD`, `Subastas`, `Log`. No se probó contra un
caso real ni contra la planilla 11.

---

## 2026-09-10 (8) — Encabezados reales de FD/Subastas + Ofertas SSCC lado a lado

El usuario entregó un Excel (`Libro1.xlsx`) con los encabezados reales de `FD` y `Subastas`, y
pidió que las dos tablas de la hoja "Ofertas SSCC" (sesión anterior, apiladas verticalmente)
queden una al lado de la otra en vez de una debajo de la otra.

**Encabezados FD/Subastas (plan §24):** confirman exactamente las fórmulas ya implementadas la
sesión anterior — nada cambió en los VALORES calculados, solo se reemplazaron los nombres de
columna por letra (`"A"`, `"B"`, ...) por los nombres reales (`NOMBRES_FD_CSF`, `NOMBRES_FD_CPF`,
`NOMBRES_SUBASTAS` en `nucleo.py`). Detalle interesante: los encabezados reales confirman que
`FD!M` y `FD!AE` repiten literalmente el nombre "Hora Mes" de `FD!B`/`FD!R` — coincide con que
también repiten su valor (`M=B`, `AE=R`), así que no hay contradicción. Como Python no permite
indexar sin ambigüedad un DataFrame con nombres de columna duplicados, el renombre se aplica con
`set_axis()` al final de cada función (`_construir_bloque_fd_csf`/`_construir_bloque_fd_cpf`),
después de terminar todos los cálculos con nombres de letra únicos — nunca antes.

También se detectó que `Subastas!K` (la columna que se filtra por BESS/SAE) se llama
"Propietario" en la vida real, y `Subastas!M` ("Ciclo") es literalmente
`Propietario & Hora_dia & Hora_mes` — nombres mucho más claros que "K", "H", "I". `Subastas!Q`
no tiene encabezado en el archivo real: se dejó sin nombre (columna `""`), no se le inventó uno.

**Ofertas SSCC lado a lado:** `_escribir_tabla_con_titulo()` ahora acepta `columna_inicio`
además de `fila_inicio`, y devuelve `(fila_siguiente, columna_siguiente)` en vez de solo la
fila — cada llamada usa el que corresponda según cómo se estén acomodando los bloques
(`escribir_salida()` ahora encadena por columna para esta hoja en particular).

Probado con el mismo caso sintético de sesiones anteriores: los encabezados de `FD` y
`Subastas` en el archivo generado coinciden letra por letra con los del `Libro1.xlsx` entregado,
y la hoja "Ofertas SSCC" quedó con "Ofertas SSCC por dia" en A1:C... y "Resumen ventana oferta"
arrancando 2 columnas después (F1:I...), ambas en la fila 1.

---

## 2026-09-11 — `Calculo E Costos`: etapa base (H + CMg + traspaso de Medidores)

El usuario pidió crear la hoja `Calculo E Costos` ("Ecostos"), cuya lógica sale de la macro
`Actualizar_Calculos_Columnas` (columna H de barras por fórmula, CMg asignado por
`Asignar_CMg_a_Calculos_Turbo`), en un archivo **separado** de `Consolidado_entradas.xlsx`
("pagos_bess o algo así por ahora"). El archivo de encabezados reales que el usuario intentó
enviar para esta hoja llegó dos veces sin la hoja `Ecostos` (solo traía `FD`/`Subastas`, ya
confirmadas la sesión anterior) — queda pendiente, ver "Pendientes abiertos".

`Actualizar_Calculos_Columnas` resultó ser una macro de ~1500 líneas con dependencias profundas
(Subastas, Resumen, Diccionario, FD, y una "Prorrata SSCC" que en el documento de trazabilidad
figuraba como fuente externa pendiente). Antes de traducir todo de una vez, se preguntó al
usuario: (a) si la Prorrata SSCC era un archivo externo disponible, y (b) cómo priorizar el
trabajo dado el tamaño de la macro. Respuestas: la Prorrata SSCC **no es un archivo externo**,
es una tabla dinámica derivable de `Subastas` (`Filas: Configuración, Hora_mes` / `Columnas:
Control` / `Valores: Cuenta de Sub_Baj`) — no es un bloqueador real. Y la prioridad elegida fue
explícitamente **"por etapas: primero H + CMg + traspaso de Medidores"**.

Esta sesión implementa exactamente esa primera etapa (plan §25):

- `_normaliza_cuarto()`: replica `NormalizaCuarto` (numérico → texto del entero redondeado,
  otro → texto recortado, vacío/error → `""`).
- `construir_dic_cmg(df_cmg)`: replica el armado del diccionario de
  `Asignar_CMg_a_Calculos_Turbo` a partir de `df_cmg` (columnas por posición, ya sin renombrar
  desde `leer_cmg()`: D=Barra, F=valor a asignar en Q, H=Cuarto de Hora). Clave
  `UCase(Barra)+"|"+NormalizaCuarto(CuartoHora)`; ante clave repetida gana la primera fila.
- `construir_mapa_barra(resumen_bess)`: resuelve `H` (antes fórmula
  `=VLOOKUP(G,Resumen!B:G,6,FALSE)`) homologando **por nombre de columna**
  (`Nombre activo`/`Barra inyección` de `Resumen BESS`) en vez de por posición, porque
  `Centrales.xlsx` no reproduce el layout `Resumen!B:G` del libro original. `leer_centrales()`
  ya devolvía `resumen` pero `ejecutar()` lo descartaba (`_, diccionario = ...`); ahora se
  captura y se usa.
- `construir_calculo_e_costos(df_medidores, mapa_barra, dic_cmg, registrar=print)`: arma A:G
  (con D↔E invertidas, igual que `Traspasar_Medidores_A_Calculos_Rapido`), `Barra` (H),
  `Energia_Positiva`/`Energia_Negativa` (I/J, energía de `Medidores!Gen_Unidad` separada por
  signo, solo si `Ventana_No_Completa=1`), `SoC` (K, copia de `Medidores!SoC`),
  `Copia_Ventana` (P, copia de `Medidores!Copia_Ventana`) y `CMg` (Q, homologado por Barra +
  Cuarto de Hora). Nombres de columna: placeholders, ver "Pendientes abiertos".
- `escribir_pagos_bess(ruta_salida, df_ecostos, registrar=print)`: escribe `Pagos_BESS.xlsx`
  (nueva constante `ARCHIVO_SALIDA_PAGOS`) con la única hoja `Calculo E Costos`
  (`HOJA_CALCULO_ECOSTOS`).
- `ejecutar()`: encadena las funciones anteriores después de escribir
  `Consolidado_entradas.xlsx`, y ahora también escribe `Pagos_BESS.xlsx`.

Explícitamente fuera de esta etapa (decisión del usuario): el resto de columnas de
`Actualizar_Calculos_Columnas` (L, M, N, O, R, S, T, U, W, X, Y, AB:AF, AG:AX, AZ) y toda la
hoja `Calculo RE545`.

**Verificación:** dos scripts de prueba sintéticos (sin persistir en el repo, borrados al
cerrar la sesión, según la convención). El primero prueba cada función nueva contra
`DataFrame`s armados a mano (incluye el caso "clave CMg repetida gana la primera fila" y el
caso "Ventana_No_Completa≠1 → energía en 0 en esta hoja"). El segundo repite las pruebas clave
pasando por un `.xlsx` real (vía `leer_centrales()`/`leer_cmg()`) para confirmar que los tipos
que devuelve `pandas`/`openpyxl` al leer un archivo real (no un `DataFrame` construido a mano)
no rompen `_normaliza_cuarto()` ni la homologación por nombre. Todos los casos coincidieron con
lo esperado a mano. No se probó contra un caso real ni contra la planilla 11.

---

## 2026-09-11 (2) — Fix: `Resumen BESS` con título arriba de los encabezados

Al correr contra un `Centrales.xlsx` real (primera vez que el usuario probó la etapa `Calculo
E Costos` fuera de un caso sintético) salió:

```
La hoja 'Resumen BESS' de Centrales.xlsx debe tener una columna de nombre de central
('Nombre activo') y una de barra de inyeccion ('Barra inyección'). Columnas encontradas:
['Cuadro N° 1: Resumen BESS', 'Unnamed: 1', ..., 'Unnamed: 8']
```

Causa: `leer_centrales()` leía `Resumen BESS` con `pd.read_excel(header=0)`, asumiendo que la
fila 1 ya traía los encabezados. El archivo real trae un título fusionado
("`Cuadro N° 1: Resumen BESS`") en esa fila, y los encabezados reales van una fila más abajo —
mismo problema que ya se había resuelto para el SoC (`detectar_fila_nombres()`), pero acá
todavía no se había aplicado el mismo criterio.

**Fix:** nueva función `_leer_resumen_bess(ruta, nombre_hoja)` que lee la hoja cruda
(`header=None`) y busca, en las primeras 15 filas, la que contiene textos que matchean
`'nombre'+'activ'` y `'barra'` (normalizados) — nunca una posición fija. `leer_centrales()` la
usa para `Resumen BESS`; `Diccionario` no se toca porque ya se leía con `header=None` sin
asumir fila fija. `construir_mapa_barra()` no necesitó cambios: ya buscaba por nombre de
columna, no por posición.

**Verificación:** test sintético con una hoja de 4 filas (título fusionado, encabezados,
2 centrales) reproduciendo exactamente la estructura del error real; `leer_centrales()` +
`construir_mapa_barra()` devolvieron el mapa esperado. Sin persistir en el repo (convención de
pruebas).

---

## 2026-09-11 (3) — Ventana nueva: diagrama de carpetas + "Generar" por salida

El usuario adjuntó `Revisor_Reliquidacion.py` (otro proyecto suyo) como referencia de cómo
quiere que se vea la ventana: un diagrama de texto de la estructura de carpetas/archivos
(prefijos `├──`/`└──`/`│`, monoespaciada) con un botón por fila cuando corresponde, en vez del
checklist plano que había hasta ahora. Pedido concreto: al lado de `Consolidado_entradas.xlsx`
un botón "Generar" que abra una ventana con una casilla por entrada (Medidas, CMg, Ofertas,
etc.) para elegir qué recalcular, y lo mismo para `Pagos_BESS.xlsx` ("ajustamos detalles
después").

Antes de tocar código se preguntó al usuario (`AskUserQuestion`) el punto más consecuente: qué
pasa con una entrada destildada al apretar Actualizar. Eligió explícitamente **"se preserva lo
que ya había"** (frente a "se regenera todo igual" o "queda vacío"), y confirmó el layout
general (carpeta+AAMM igual que hoy, árbol debajo — reemplazando al checklist plano, ya que el
árbol muestra el mismo estado OK/FALTA/PENDIENTE).

**`nucleo.py` — regeneración parcial (cambio de arquitectura, no solo de UI):**

- `_copiar_hoja_existente(wb_origen, nombre_hoja, wb_destino)`: copia una hoja completa (solo
  valores, sin fórmulas ni formato) de un workbook `openpyxl` a otro. Es el mecanismo real de
  "preservar": nunca se intenta reconstruir `Ofertas SSCC` o `FD` (bloques de distinto largo,
  con títulos y `startcol`) a partir de un DataFrame leído de vuelta — se copia la hoja física
  tal cual, evitando reinventar su estructura.
- `escribir_salida()` gana `ruta_existente` y `hojas_regenerar` (`None` = comportamiento
  clásico, regenera las 5 hojas). Cuando `hojas_regenerar` es un set, las hojas fuera de ese set
  se preservan vía `_copiar_hoja_existente()`; si no existían antes, quedan vacías y se registra
  un aviso (log de la corrida + fila del `Log`) en vez de fallar en silencio.
- `SECCIONES_CONSOLIDADO`: agrupa las 4 casillas de la ventana con las hojas que produce cada
  una. Decisión de diseño: **no hay una casilla por archivo de entrada**, sino una casilla
  `"medidores"` que junta Medidas_SAE + SoC + Centrales(Diccionario) + OfertasSSCC, porque
  `construir_medidores()` los necesita siempre los 4 juntos — tildar solo "Ofertas" y dejar
  "Medidas" destildada no permitiría recalcular nada coherente. `"cmg"`, `"fd"`, `"subastas"`
  quedan independientes porque cada uno sale de una sola función/archivo.
- `generar_consolidado(carpeta_base, aamm, secciones_activas, registrar, progreso)`: reemplaza
  a la vieja `ejecutar()`. Valida (y exige) los archivos de entrada **solo para las secciones
  tildadas** — si `"medidores"` no está tildada, no hace falta tener Medidas_SAE/SoC/Centrales/
  Ofertas presentes ni siquiera un AAMM válido.
- `generar_pagos_bess(carpeta_base, registrar, progreso)`: separado de `generar_consolidado()`
  (ya no hace todo un `ejecutar()` monolítico). Lee `Medidores` de `Consolidado_entradas.xlsx`
  ya generado (`pd.read_excel`, no se recalcula) en vez de recibir `df_medidores` en memoria
  como antes — refleja que ahora son dos flujos independientes disparados por botones distintos.
  Perdió el parámetro `aamm` (no lo usaba: todo sale de `Medidores`, que ya trae Mes/Dia/Hora).
- La vieja `ejecutar(carpeta_base, aamm, ...)` se **eliminó** (no solo se dejó como wrapper):
  nada la llama ya que la ventana dispara `generar_consolidado`/`generar_pagos_bess` por
  separado, y mantenerla como código muerto no aportaba nada.

**`Balance_BESS.py` — reescritura de la ventana:**

- `_profundidad_fila()`, `_es_ultimo_en_su_nivel()`, `_prefijos_arbol()`: arman los prefijos
  tipo árbol a partir de la lista plana `(etiqueta, estado, detalle)` que ya devolvía
  `revisar_estructura()`, sin pedirle a `nucleo.py` que sepa de árboles/interfaz. La profundidad
  se deduce del TEXTO de la etiqueta (`"algo/"` = carpeta de primer nivel, `"  hoja ..."` =
  nieto, el resto = archivo hijo de la carpeta anterior) en vez de que `nucleo.py` devuelva un
  campo de profundidad — mantiene a `nucleo.py` sin conceptos de UI.
- El panel "Entradas detectadas" (`pintar_checklist`, filas planas) se reemplaza por "Estructura
  del caso" (`pintar_arbol`, con los prefijos de arriba). Al final del árbol se agregan a mano
  las dos filas de salida (`Consolidado_entradas.xlsx`, `Pagos_BESS.xlsx`), cada una con su
  botón "Generar...".
- Se eliminó el botón único "Ejecutar": cada salida se dispara desde su propia ventana
  (`abrir_ventana_generar_consolidado`, `abrir_ventana_generar_pagos`), con casillas (la primera)
  o solo una explicación (la segunda, sin casillas todavía). `lanzar_generacion()` es el helper
  compartido: corre la función de `nucleo` en un hilo, y hace que `registrar`/`progreso` escriban
  en el log/barra de la ventana PRINCIPAL (no hay log propio por ventana secundaria), para no
  duplicar esos widgets.
- Al terminar una generación se vuelve a llamar `revisar()` para refrescar el árbol (por si el
  archivo de salida cambió de OK/FALTA), y se cierra la ventana "Generar" correspondiente.

**Verificación:** sin entorno gráfico disponible en esta sesión (no hay `tkinter` instalado acá,
solo se pudo correr `python -m py_compile` sobre `Balance_BESS.py`/`nucleo.py`). Se probó por
separado, con scripts sintéticos borrados al cerrar la sesión:
- La lógica de árbol (`_profundidad_fila`/`_prefijos_arbol`, copiadas fuera de `Balance_BESS.py`
  para poder importarlas sin `tkinter`) contra la lista real que devuelve
  `revisar_estructura()` en una carpeta de prueba: el árbol impreso en consola tiene la forma
  esperada.
- `escribir_salida()` con `hojas_regenerar`: preserva hojas no tildadas desde `ruta_existente`,
  regenera las tildadas, y avisa (sin fallar) cuando una hoja a preservar no existía todavía.
- `generar_consolidado()`: no exige Medidas/Ofertas/Centrales si `"medidores"` no está tildada;
  corre de punta a punta con solo `"cmg"` tildada; rechaza secciones desconocidas y el caso de no
  tildar nada.
- `generar_pagos_bess()`: exige `Consolidado_entradas.xlsx` con `Medidores` antes de correr, y
  de punta a punta con datos reales (vía `Centrales.xlsx`/`cmg.xlsx` reales) da los mismos
  resultados que la implementación anterior.

**No probado:** la ventana real (no hay `tkinter` en este entorno) — falta que el usuario la
abra y confirme que el diagrama se ve como esperaba y que los botones "Generar" funcionan en la
práctica.

---

## 2026-09-11 (4) — `Calculo E Costos`, etapa 2: L, N, O, R, S, T, U, W, X, Y, AB, AC, AD

El usuario pidió terminar el cálculo de Ecostos ("necesito que termines con el calculo de
Ecostos"). Antes de implementar se leyó completa la macro `Actualizar_Calculos_Columnas`
(módulo `J_Calculo_Ecostos`, ~1500 líneas) y sus funciones auxiliares (`CrearDiccionarioSubastas`,
`CrearDiccionarioProrrata`, las funciones de ordenamiento por bloques, `CalcularAsignacionEnergia`,
etc.), y se encontró un problema real: buena parte de las columnas restantes (`M`, `AE`, `AF` y
todo `AG:AZ`) depende de una hoja `Resumen` del libro original — **distinta** de
`Centrales.xlsx!Resumen BESS` — con una tabla central→factor y un umbral único (`H8`), y de un
umbral de subida/bajada por central+ventana. Ninguna de las dos cosas está mapeada en la
migración. Se le preguntó al usuario 3 veces con distinto nivel de detalle técnico (la primera
con letras de columna VBA, que no se entendió — "no t entendí" / "no entiendo dime el valoer");
la pregunta se simplificó a lenguaje llano y tampoco se resolvió del todo, pero el usuario dio
una pista concreta que sí resolvió una pieza clave (ver abajo). **Las otras dos (hoja `Resumen`
y umbral de subida/bajada) siguen abiertas** — ver "Pendientes abiertos".

**El problema de `L` y cómo se resolvió:** la fórmula real de `L` compara
central+mes+día+hora de `Calculo E Costos` contra `Subastas`, filtrando por un "tipo"
BAJADA/SUBIDA. El código VBA documentaba esa clave por posición (`Subastas!D` = tipo,
`G,H,I,K` = el resto de la clave), pero esas letras no coinciden con los encabezados reales de
`Subastas` ya confirmados (`D` es `Fecha`, no un texto BAJADA/SUBIDA) — se le pidió al usuario
que revisara la macro `Traspasar_Medidores_A_Calculos_Rapido` por si la respuesta estaba ahí (no
estaba: se confirmó con `grep` que esa macro no menciona nada de Subastas/BAJADA/SUBIDA/Resumen).
El usuario confirmó directamente: **"Es la columna C de la hoja subastas que ya generamos"** —
`Subastas!Sub_Baj`, tal como sugería el propio nombre de la columna. Con eso se reconstruyó la
clave equivalente por NOMBRE de columna real (no por posición): tipo=`Sub_Baj`,
central=`Configuración` (esta última **inferida**, no confirmada letra por letra: es el mismo
campo que usa la tabla dinámica Prorrata SSCC como identificador de central, y da una
alineación semántica limpia con Mes/Dia/Hora_dia; se descartó `Propietario` porque es el campo
que se usa para filtrar por BESS/SAE, no para identificar una central puntual). Queda como
pendiente validar esto contra un caso real (ver "Pendientes abiertos").

**Implementado en `nucleo.py`** (todo lo que NO depende de la hoja `Resumen`):

- `_normaliza_valor_vba(valor)`: replica `NormalizarValor` (mayúsculas+recorte; números sin
  decimales de más, igual que `CStr` en VBA) para armar claves compuestas comparables entre
  `Calculo E Costos` y `Subastas`.
- `calcular_l(df_ecostos, df_subastas)`: ver arriba.
- `calcular_n_o(df_ecostos)`: por grupo (central+ventana), suma acumulada de energía positiva/
  negativa (solo filas `L=1`) ordenando por `Cuarto de Hora` descendente, repartida a todas las
  filas que comparten ese `Cuarto de Hora`.
- `calcular_r_ecostos(df_ecostos)`: ranking por grupo, `CMg` descendente + `Cuarto de Hora`
  descendente, con empates compartiendo el ranking de inicio del bloque ("competition
  ranking"). **Nombre con sufijo `_ecostos` a propósito** — ver el error de abajo.
- `calcular_s_t_u`, `calcular_w_x`, `calcular_y_ab_ac_ad`: ver plan §25.7 para el detalle de
  cada una (`W` tiene una excepción fiel al original: la primera fila de todo el archivo no
  reinicia a 1, toma el valor de `Hora`).
- `completar_calculo_e_costos_grupos(df_ecostos, df_subastas, registrar=print)`: combina todas
  las anteriores. `generar_pagos_bess()` ahora también lee la hoja `Subastas` de
  `Consolidado_entradas.xlsx` (además de `Medidores`) y la llama después de
  `construir_calculo_e_costos()`.

**Error encontrado y corregido durante esta sesión (antes de comitear):** la primera versión de
`calcular_r_ecostos` se llamaba simplemente `calcular_r()`, pisando en silencio a la función que
YA existía con ese nombre para Medidores (`Oferta_Completa_Dia`, lógica no relacionada). Python
no avisa de la redefinición; recién se manifestó como un `TypeError` de argumentos al correr el
test de punta a punta (`construir_medidores()` llama a `calcular_r()` en tiempo de ejecución, y
para ese momento el nombre ya apuntaba a la versión nueva de 1 argumento). Se corrigió
renombrando a `calcular_r_ecostos` y se agregó una trampa en `METODOLOGIA.md` §7: antes de
agregar una función nueva, `grep` para confirmar que el nombre no existe ya.

También se corrigió, en el mismo pase de pruebas, un bug real en `calcular_w_x`: la primera
versión calculaba `W` como "posición dentro del bloque" en vez de "contador que suma 1 desde el
valor de la fila anterior", así que la excepción de la primera fila (`W` = `Hora` en vez de 1)
no se arrastraba al resto de su bloque. Se corrigió sumando el offset (`Hora - 1`) a todas las
filas del primer bloque.

**Verificación:** un test sintético con 2 grupos (central+ventana) y valores elegidos a mano
para poder calcular cada columna manualmente de antemano (incluye empates en `CMg`+`Cuarto de
Hora` para `R`, una fila con `Energia_Positiva=0` para probar el "no calificaI" de `Y`/`AB`, y
un cambio de `Copia_Ventana` a mitad de archivo para probar que `W` es realmente global y no por
grupo) — todas las columnas coincidieron con el cálculo a mano. Un segundo test corrió
`generar_pagos_bess()` de punta a punta con `Centrales.xlsx`/`cmg.xlsx`/`Consolidado_entradas.xlsx`
(con hojas `Medidores` y `Subastas`) reales, confirmando que las 13 columnas nuevas aparecen en
`Pagos_BESS.xlsx` con los tipos y valores esperados. Sin persistir en el repo (convención de
pruebas). No se probó contra un caso real ni contra la planilla 11 — sigue pendiente, y ahora es
más urgente por la inferencia de `L` sin confirmar.

---

## 2026-09-11 (5) — `Calculo E Costos`: M, AE, AF + nombres reales de toda la hoja

El usuario adjuntó `Centrales.xlsx` (real) y un `Libro1.xlsx` con 4 hojas: `FD`, `subastas`,
`E COSTOS` y `Resumen` — respondiendo al bloqueo de la sesión anterior ("Que necesitas de la
hoja original de resumen porque eso es todo lo que hay... puede que los indices esten
diferente").

**Hallazgo clave**: la hoja `Resumen` del libro original y `Centrales.xlsx!Resumen BESS` son
**la misma tabla** — mismos 9 encabezados en el mismo orden (`Nombre activo`, `Pmax (MW)`,
`Horas para descarga forzada`, `Capacidad (MWh)`, `Energía mínima`, `Barra inyección`, `%
Energía sobre mínima (indicador nuevo ciclo)`, `Ciclos max diarios`, `Eficiencia`). No hacía
falta una hoja nueva: el "factor" de `AE`/`AF` es la columna `Pmax (MW)`, y el "umbral" de `M`
es el valor de `% Energía sobre mínima...` en la primera fila de datos (que en el archivo real
cae justo en `H8`, de ahí la referencia fija del VBA original).

**Implementado en `nucleo.py`:**

- `construir_dic_resumen_factor(resumen_bess)`: arma central→`Pmax (MW)` y el umbral de SoC
  mínimo, a partir de la MISMA hoja que ya usa `construir_mapa_barra()` (misma búsqueda por
  nombre de columna normalizado, no por posición).
- `calcular_m(df_ecostos, umbral_soc_minimo)`: `1` si `SoC > umbral`, si no `0`.
- `_calcular_asignacion_energia(bloque, energia_maxima, factor)` + `calcular_ae_af(df_ecostos, dic_factor)`:
  replica `CalcularAsignacionEnergia` — reparte el máximo de `N`/`O` del grupo en bloques de 15
  minutos según el orden `W` y el factor de la central; sin factor o factor=0, queda en blanco
  (`pd.NA`) en vez de fabricar un error de Excel. `Int()` de VBA se replica con `math.floor`
  (redondea hacia abajo incluso en negativos, distinto de truncar hacia cero).
- `completar_calculo_e_costos_grupos()` ahora también agrega `M`, `AE`, `AF`, y al final
  renombra TODAS las columnas con `NOMBRES_CALCULO_E_COSTOS` (nombres reales, de la hoja
  `E COSTOS` de `Libro1.xlsx` — fila 3 tiene el encabezado real de cada columna). Mismo patrón
  que `NOMBRES_FD_CSF`/`NOMBRES_SUBASTAS`: todo el cálculo interno sigue usando los nombres/
  letras de siempre, el rename es el último paso antes de escribir.
- `generar_pagos_bess()` ahora también arma `dic_factor`/`umbral_soc_minimo` (de la misma
  lectura de `Centrales.xlsx` que ya hacía para `mapa_barra`) y se los pasa a
  `completar_calculo_e_costos_grupos()`.

**Confirmación indirecta de la columna `L`**: el archivo de encabezados reales muestra que
`Calculo E Costos!G` se llama literalmente `Configuracion` — el mismo nombre de campo que
`Subastas!Configuración`, que es lo que se venía usando (inferido) para homologar centrales en
`calcular_l()`. Sube la confianza en esa elección, aunque sigue sin confirmarse fila por fila.

**Lo que sigue pendiente (`AG:AZ`)**, según la misma hoja `E COSTOS`:
- `AG:AL` ("Prorratas") necesitan la tabla dinámica Prorrata SSCC, todavía no construida.
- `AM:AR` ("FD") necesitan una categoría `CTF` que no existe en nuestra hoja `FD` (solo tiene
  CSF/CPF) — origen sin identificar.
- `AW` (Descuento FD) necesita el umbral de subida/bajada de Subastas: el archivo de
  encabezados reales muestra `Subastas!R:V` (`Configuración`, `Ciclo`, `Clave`, `SUBIDA`,
  `BAJADA`) como una tabla de resumen aparte, pero sin filas de datos de ejemplo, y no coincide
  con `Subastas!U:W` que usaba el código VBA — la posición real sigue sin confirmarse.

**Verificación:** tests sintéticos (sin persistir en el repo) para `construir_dic_resumen_factor`
(incluye el caso "primera fila con nombre válido" cuando hay filas sin central), `calcular_m`,
`_calcular_asignacion_energia` (bloque completo y bloque parcial con fracción), `calcular_ae_af`
(incluye el caso "central sin factor -> NA"), y que `completar_calculo_e_costos_grupos()`
devuelve exactamente las columnas de `NOMBRES_CALCULO_E_COSTOS` en ese orden. Se repitió también
el test de regresión completo de la etapa 2 (2 grupos, empates en ranking, etc. de la sesión
anterior) contra los nombres reales, sin cambios en los valores esperados. Un test de punta a
punta corrió `generar_pagos_bess()` completo con archivos reales de `Centrales.xlsx`/`cmg.xlsx`/
`Consolidado_entradas.xlsx`, confirmando que las 28 columnas de `Pagos_BESS.xlsx` salen con los
nombres reales y los tipos esperados. No se probó contra un caso real ni contra la planilla 11.

---

## 2026-09-11 (6) — `Calculo E Costos`, etapa 3: `AG:AV` (Prorratas, FD homologado, costo ponderado)

El usuario aportó dos confirmaciones cortas que destrabaron esta etapa: **"creo que no tiene
ctf no está en los FD y en la hoja de los ecostos sale con 0"** y **"Las subastas que te mande
vs las del original están corridas una columna, la primera en el original está vacía"**.

La segunda explica retroactivamente la discrepancia de letras encontrada la sesión anterior
para la columna `L`: aplicando ese corrimiento de una columna a lo que documentaba el VBA
(`Subastas!D`=tipo, `G,H,I,K`=clave), se obtiene exactamente `Sub_Baj` + `Configuración+Mes+
Dia+Hora_dia` — lo mismo que ya se había implementado por inferencia, ahora con una explicación
clara. La primera confirma que `CTF` (columnas `AI`, `AL`, `AO`, `AR`) no necesita ningún
origen: en el VBA original están hardcodeadas en 0 (`salidaAGAX(i,3)=0`, etc.), nunca dependen
de un diccionario — coincide exactamente con lo que el usuario reportó ver en el archivo real.

**Implementado en `nucleo.py`** (todo lo que no depende del umbral de subida/bajada, que sigue
sin resolverse — ver "Pendientes abiertos"):

- `construir_prorrata_sscc(df_subastas)`: arma la tabla dinámica Prorrata SSCC con
  `pandas.pivot_table` directamente desde `Subastas` (`index=[Configuración, Hora_mes],
  columns=Control, values=Sub_Baj, aggfunc=count`) — confirmado hace varias sesiones que NO es
  un archivo externo, pero recién ahora se construye en Python.
- `construir_dic_prorrata()`: busca entre las columnas que deja el pivot la que contenga "cpf"
  y la que contenga "csf" en el nombre (inferido, no confirmado que `Control` tenga esos dos
  valores exactos — avisa si no las encuentra, no falla).
- `calcular_prorratas()`: homologa por central+`Hora Mes` → `(AG, AH)`. `AJ=AG`, `AK=AH`
  (duplicados a propósito, así lo hace el VBA original: `salidaAGAX(i,4)=valorAG`). `AI=AL=0`.
- `construir_dic_mapeo_diccionario()`: TERCERA lectura de la hoja `Diccionario` (columna A→B,
  primera coincidencia gana) — distinta de `construir_homologacion()` y de
  `_mapas_homologacion_fge()`, documentado como trampa nueva en `METODOLOGIA.md` §7.
- `_calcular_bloque()` + `construir_dic_fd_bloque()` + `calcular_fd_prorrateado()`: homologan la
  central contra `Diccionario`, arman una clave "bloque de 4 + central homologada" (uno para
  descarga usando `Y`, otro para carga usando `AC`) y buscan esa clave en `FD!CSF(±)`/`CPF(±)`
  → `(AM, AN, AP, AQ)`. Central no encontrada en `Diccionario` → blanco (`pd.NA`); central
  encontrada pero sin match en `FD` → 0 (fiel al original, que solo registra un aviso). `AO=AR=0`.
- `_calcular_costo_ponderado()` + `calcular_as_at()`: replica `CalcularCostoPonderado` → `(AS,
  AT)`, combinando las Prorratas, el FD homologado y `AE`/`AF`.
- `calcular_au_av()`: promedio de `AB`/`AD` por grupo (central+ventana), activado solo si la
  suma GLOBAL de energía por ventana (TODAS las centrales que comparten esa `Copia_Ventana`, sin
  agrupar por central — una agrupación distinta de la de `N/O/R/Y/AB/AC/AD`) supera ±10 → `(AU,
  AV)`.
- `completar_calculo_e_costos_grupos()` ahora recibe también `diccionario`, `df_fd_csf` y
  `df_fd_cpf`, y agrega las 16 columnas nuevas antes del rename final.
- `generar_pagos_bess()` ahora también busca y lee el archivo `SSCC_Desempeño_*` (con
  `buscar_archivo_sscc_desempeno()` + `construir_fd()`, igual que ya hacía `generar_consolidado()`
  para la sección `"fd"`) y mantiene `diccionario` de `leer_centrales()` en vez de descartarlo.

**`NOMBRES_CALCULO_E_COSTOS` gana valores DUPLICADOS a propósito**: `AG:AL` ("Prorratas") y
`AM:AR` ("FD") comparten los mismos 6 nombres cortos (`CPF(-)`, `CSF(-)`, `CTF(-)`, `CPF(+)`,
`CSF(+)`, `CTF(+)`) porque así están en el archivo real (se distinguen por un encabezado de
grupo en las filas 1-2 que no se replica en nuestro esquema de una sola fila de encabezado) —
mismo criterio que el `"Hora Mes"` duplicado de `FD`. Documentado como trampa en
`METODOLOGIA.md` §7 (indexar por ese nombre después del rename da una `Series` ambigua).

**Verificación:** tests sintéticos (sin persistir en el repo) para cada función nueva por
separado con valores calculados a mano (incluye el caso "central sin match en Diccionario ->
blanco", "central con match pero sin FD -> 0", `CalcularCostoPonderado` con energía/precio en
blanco, y `AU`/`AV` con una tercera central en el mismo `Copia_Ventana` para probar que la suma
global cruza centrales). Un test llamó a `completar_calculo_e_costos_grupos()` completo y
confirmó que el orden final de columnas coincide exactamente con `NOMBRES_CALCULO_E_COSTOS`. Un
test de punta a punta corrió `generar_pagos_bess()` con un archivo `SSCC_Desempeño_*` sintético
pero con la estructura real que espera `construir_fd()` (datos desde la fila 12, filtro BESS/SAE
en columna D) — corrió sin errores; la única discrepancia fue que `pd.read_excel` renombra
columnas duplicadas al releer (`"CPF(-)"` → `"CPF(-).1"`), un comportamiento conocido de pandas
al leer, no un problema de lo que se escribió (confirmado escribiendo y releyendo un `DataFrame`
con columnas duplicadas de prueba). No se probó contra un caso real ni contra la planilla 11.

---

## 2026-09-11 (7) — `Calculo E Costos`, etapa 4: `AW`, `AX`, `AZ` (+ `Subastas!N`) — hoja completa

El usuario pidió terminar lo que quedaba de Ecostos ("Termina lo pendiente de E Costos porfa. Lo
que sigue pendiente (AW, AX, AZ)"). Al empezar la sesión el repositorio **no tenía** el documento
de trazabilidad del `.xlsm`: las sesiones anteriores lo habían leído como adjunto, pero lo único
que quedó escrito fue *qué* faltaba, no el código VBA ni las fórmulas de las tres columnas. Sin
eso había que adivinar la lógica, que es justo lo que prohíben `REGLAS.md` y el plan §18, así que
se pidió el documento antes de tocar código. El usuario lo entregó y pidió dejarlo en el repo:
ahora vive en **`docs/Trazabilidad_11_PAGOS_BESS_2607_Definitivo.md`** (331 KB, incluye el VBA
completo y todas las fórmulas del libro), y `README.md` lo agrega a la tabla de navegación. Es la
causa raíz de este bloqueo: no vuelve a pasar.

**El "bloqueante" resultó no existir.** Lo que estaba anotado como una dependencia circular
(`AW` → umbral → `COUNTIFS` sobre `Subastas!N` → `Calculo E Costos`) se deshizo al leer la
fórmula real de `Subastas!N` (sección 5.3 del documento):

```
=IFERROR(XLOOKUP(1,('Calculo E Costos'!$D$2:$D$50000=J3)*('Calculo E Costos'!$G$2:$G$50000=K3),
        'Calculo E Costos'!$P$2:$P$50000,""),"")
```

`Calculo E Costos!P` es `Ciclo de Carga del mes` (= `Copia_Ventana`), que viene de `Medidores` y
está disponible desde la etapa base: **no depende de ninguna columna calculada**. Y de paso: la
columna `Energía SSCC` no es una energía, es un número de ciclo. El nombre engañaba.

**Implementado en `nucleo.py`** (sección nueva "etapa 4", después de `calcular_au_av`):

- `calcular_subastas_energia_sscc(df_subastas, df_ecostos)`: replica el XLOOKUP de arriba
  homologando por NOMBRE de columna (`Hora_mes` + `Configuración` de nuestra hoja `Subastas`
  contra `Hora Mes` + `clave` de Ecostos), con el mismo corrimiento de una columna ya confirmado
  para `L`. Primera coincidencia gana (XLOOKUP sin modo de búsqueda); sin coincidencia, `""`.
- `construir_dic_umbrales_subastas(df_subastas, energia_sscc)`: replica la tabla `Subastas!U:W`
  del libro original (`U = S&"&"&T`, `V`/`W` = `COUNTIFS` por SUBIDA/BAJADA). **No era un archivo
  externo ni una hoja aparte**: se deriva de `Subastas` + `Subastas!N` contando filas por
  central+ciclo+tipo, exactamente como la Prorrata SSCC. Diferencia deliberada con el original:
  las combinaciones salen de los datos en vez de una lista fija escrita a mano — es equivalente,
  porque una combinación sin datos daría umbral 0 y con umbral 0 ninguna fila pasa el filtro
  `W <= umbral*4` (`W` arranca en 1), o sea `AW = 0` de las dos formas.
- `_clave_central_ciclo()`: la clave `central&ciclo`, que en el original se arma distinto de cada
  lado (concatenación de Excel en `Subastas!U`, `TextoSeguro(G)&"&"&TextoSeguro(P)` en el VBA) y
  tiene que dar lo mismo. Usa `_valor_clave()` para que un `3` y un `3.0` den los dos `"3"`.
- `calcular_aw_ax(df_ecostos, dic_umbrales)`: replica `AW` y `AX` del bloque "AU, AV, AW, AX Y AZ".
  **Ojo con un detalle que parece un error de tipeo y no lo es:** los promedios van cruzados —
  `AB` se promedia con el umbral de **BAJADA** y `AD` con el de **SUBIDA**. Así está en el VBA
  original, se replicó tal cual.
- `calcular_az(df_ecostos)`: `MAX(0, (SUMA(AX) - SUMA(U)) / cantidad de filas)` por grupo
  central+ventana, mismo valor en todas las filas del grupo.
- `NOMBRES_CALCULO_E_COSTOS` suma `AW` → `Descuento FD`, `AX` → `Total`, `AZ` → `Monto a
  compensar`. **`Total` queda duplicado a propósito** (es también el nombre real de `U`), igual
  que los `CPF(-)`/`CSF(-)`/... repetidos entre `AG:AL` y `AM:AR`: en el archivo real se
  distinguen por el encabezado de grupo de las filas 1-2, que este esquema de una sola fila de
  encabezado no replica. Para llegar sin ambigüedad a una de esas columnas hay que ir por
  posición, no por nombre (los tests de esta sesión lo hacen así).

`AY` **no** se calcula: la macro salta de `AX` a `AZ` y el documento no muestra ninguna región de
fórmulas para `AY4:AY26787` (sección 5.4). Se documentó explícitamente para que no parezca un
olvido.

**Verificación** (tests sintéticos, sin persistir en el repo, según la convención):

- `Subastas!N`: cruce por Hora_mes+central, incluido el caso "no hay fila que cruce → `''`" y el
  caso "gana la primera coincidencia".
- Umbrales: los conteos SUBIDA/BAJADA salieron exactamente los esperados a mano, incluido un tipo
  distinto de SUBIDA/BAJADA (no cuenta), una fila sin ciclo (no entra en ninguna clave) y la
  normalización `5.0` → `"5"` en la clave.
- `AW`: un grupo armado a propósito con `W = [1, 4, 5, 9]` y umbrales (subida 2, bajada 1), donde
  los filtros `W<=4` y `W<=8` dejan subconjuntos distintos — promedios 15 y 4 calculados a mano,
  y las 4 filas coincidieron. Casos borde: grupo sin umbrales → 0; umbral 0/0 → 0; `AE` en blanco
  → 0 **solo en esa fila**; `cantidadADW = 0` → 0 en **todo** el grupo.
- `AX = AU + AV - AW` fila a fila, y `AZ` constante por grupo, nunca negativo (probado con una
  suma de `U` enorme) y dividido por la cantidad de filas del grupo.
- Corrida completa de `completar_calculo_e_costos_grupos()` con datos sintéticos: devuelve las 48
  columnas de `NOMBRES_CALCULO_E_COSTOS` en orden, las tres nuevas numéricas en todas las filas.

No se probó contra un caso real ni contra la planilla 11 — sigue siendo el pendiente principal.

---

## 2026-09-11 (8) — `Calculo RE545`, etapa base (`A:V`)

El usuario pidió seguir con `Calculo RE545` y entregó `Calculo_RE545_reducido_para_IA.xlsx`
(hoja real recortada: fila 3 = nombres de columna, filas 1-2 = títulos de grupo, hoja
`Mapa_Formulas` con todas las familias de fórmulas, columna `CF` con la fila original). Se copió
al repo como `docs/Calculo_RE545_reducido_para_IA.xlsx` — mismo criterio que el documento de
trazabilidad: si es la fuente de una decisión, vive en el repo, no en un adjunto de sesión.

Avisó además que quedaba poco contexto y que se iba a dormir, así que esta entrada se escribe
con el detalle suficiente para que la próxima sesión continúe sin preguntarle nada.

**Hallazgo estructural:** `Calculo RE545` es casi toda **fórmulas en la hoja**, no valores
escritos por macro (al revés que `Calculo E Costos`, donde la macro J escribe casi todo). Las
únicas columnas que escribe el VBA son las del traspaso y `Q`/`R`.

**Cómo se reparten las dos hojas** (`Traspasar_Medidores_A_Calculos_Rapido` recorre `Medidores`
una sola vez y escribe en las dos): `A:G`, `K` y `P` van **iguales a las dos**; lo que se reparte
es la energía, según `Medidores!T` (`Ventana_No_Completa`): `= 1` → E Costos; cualquier otro
número, vacío, no numérico o error → RE545. Solo RE545 recibe además `T` (= `Medidores!L`,
"Ventana de valorizacion") y `R` (`CMg!I`, "CMg Promedio", porque `CompletarDestinoTurbo` se
llama con `escribirR:=True` para esta hoja y `False` para la otra).

**Cambios en `nucleo.py`:**

- `construir_dic_cmg()` ahora guarda **el par** `(CMg!F, CMg!I)` en vez de solo `CMg!F` — son los
  dos elementos del `Array()` del diccionario VBA. Se agregó `_buscar_cmg(dic_cmg, barra,
  cuarto_hora)` como helper compartido (replica `CompletarDestinoTurbo`), y
  `construir_calculo_e_costos()` ahora toma `[0]` de ese par. **Si algo se rompe en CMg, mirar
  acá primero**: es un cambio en una estructura que ya usaban las dos hojas.
- `construir_calculo_re545()`: etapa base (traspaso + Barra + Q/R + T).
- `construir_dic_resumen_eficiencia()`: central → `Eficiencia` de `Resumen BESS` (la 9na columna
  de las 9 de esa tabla = el `VLOOKUP(...,9,0)` de `V`). Es una **tercera** lectura de esa hoja,
  distinta de `construir_mapa_barra()` y `construir_dic_resumen_factor()` — no fusionar.
- `calcular_s_re545()`: el "ranking cmg" de esta hoja. **No es el mismo** que el de E Costos:
  agrupa por central + `T` (ventana de valorización) y ordena por `CMg Promedio` + `Hora`, no por
  `CMg` + ciclo.
- `calcular_u_v_re545()`: `U` (`EiniT`) = `SoC % × Pmax (MW) × 1000`; `V` (`EalmT`) = la carga
  total del grupo central+ventana cambiada de signo, por la `Eficiencia`. Central que no está en
  `Resumen BESS` → las dos en blanco (equivale al `#N/A` del VLOOKUP).
- `completar_calculo_re545()`: agrega `L`, `M`, `N`, `O`, `S`, `U`, `V` y renombra a
  `NOMBRES_CALCULO_RE545`. `L`, `M`, `N` y `O` son **literalmente las mismas fórmulas** que en E
  Costos, así que se reusan `calcular_l()`, `calcular_m()` y `calcular_n_o()` (verificado contra
  la fórmula real de RE545, que es la versión explícita de lo que esa función ya hacía).
- `escribir_pagos_bess()` acepta un `df_re545` opcional y escribe la hoja `Calculo RE545`
  (`HOJA_CALCULO_RE545`) en `Pagos_BESS.xlsx`; `generar_pagos_bess()` la arma y la pasa.

**Trampa nueva, importante:** `R`, `S`, `T`, `U` y `V` existen en las dos hojas y **significan
cosas distintas** en cada una (`U` es "Total" en E Costos y "EiniT" en RE545). Nunca reusar una
función de una hoja en la otra sin leer antes la fórmula real de la columna.

**Verificación** (tests sintéticos, sin persistir en el repo): el reparto de energía entre las dos
hojas (incluido el caso `Ventana_No_Completa` vacío → RE545) y que la hoja hermana sigue dando lo
complementario; `T` = `Medidores!L`; `Q`/`R` del par de CMg; `S` con un grupo armado a propósito
con empates de `CMg Promedio` resueltos por `Hora` (valores calculados a mano: 1.5, 1.25, 1.0,
1.75, 1.0); `U`/`V` con una central sin ficha en `Resumen BESS` → blanco; y la corrida completa
de `completar_calculo_re545()` devolviendo las 22 columnas con los nombres reales. Se corrieron
también los tests de la etapa 4 de E Costos como regresión (el cambio de `construir_dic_cmg`
podía romperlos): pasan.

**Lo que sigue** (detalle por bloque en el plan §26.3): `AC:AU`, `AW:BG` y `BI:CE`.

---

## 2026-09-11 (9) — `Calculo RE545`, etapa 2: `AC:AU` (reservas por subasta)

Segunda etapa de RE545, en la misma sesión (el usuario pidió avanzar sin consultarlo).

`AC:AU` son tres bloques de 6 columnas con los **mismos 6 encabezados** (`CPF(-)`, `CSF(-)`,
`CTF(-)`, `CPF(+)`, `CSF(+)`, `CTF(+)`), que se distinguen por el título de grupo de la fila 2:
"Subastas" (`AC:AH`), "FD" (`AI:AN`) y "FMA" (`AO:AT`). Los tres son el mismo `SUMIFS` contra
`Subastas` cambiando solo la columna sumada, y `AU` = `SUMPRODUCT` de los tres bloques `/4*1000`.

- `construir_dic_reservas_subastas(df_subastas)`: arma los tres diccionarios
  `(central, hora del mes, tipo) -> suma`. Criterios por NOMBRE (`Configuración`, `Hora_mes`,
  `Control`), columnas sumadas por POSICIÓN (`O`, `P`, `Q`).
- `calcular_reservas_re545(df_re545, dics)`: devuelve las 18 columnas + `AU`.
- `NOMBRES_CALCULO_RE545` suma los 18 nombres repetidos + `SUMA Reservas*FMA*FD`.

**Decisión documentada (pendiente de validar, no bloquea):** los nombres reales de `Subastas`
llaman `FD` a `O` y `FMA` a `P` — corridos una columna respecto de los títulos de grupo de RE545,
que dicen Subastas/FD/FMA para `O`/`P`/`Q`. Es el mismo corrimiento de una columna que el usuario
ya había descrito para el archivo de Subastas. Se siguió **la fórmula** (posición), no el nombre,
porque la fórmula es la fuente primaria. Si al validar con datos reales los tres bloques salen
corridos entre sí, esto es lo primero que hay que revisar (plan §26.3).

**Verificación:** tests sintéticos con dos filas de `Subastas` que comparten central+hora+tipo
(para probar que el `SUMIFS` suma y no pisa), un tipo que no existe en los datos (→ 0, no blanco),
una fila de RE545 cuya hora del mes no cruza con nada (→ los 18 en 0 y `AU` en 0) y `AU`
calculado a mano (`(8x4x1 + 7x4x0.25)/4*1000 = 9.750`). Regresión completa de E Costos (etapas
2-4) y de la etapa base de RE545: pasan.

---

## 2026-09-11 (10) — `Calculo RE545`, etapa 3: `AW:BG` (resumen por central + ventana)

Tercera etapa de RE545 en la misma sesión.

**Hallazgo estructural:** `AW:BG` **no son más columnas del bloque principal**: son una tabla
aparte de 288 filas (9 centrales × 32 ventanas) contra las 26.787 del bloque principal,
compartiendo la hoja. Tercer caso del mismo patrón en este proyecto (ya había pasado con los
bloques CSF/CPF de `FD` y con las dos tablas de `Ofertas SSCC`). Se escribe al lado del bloque
principal con una columna en blanco de separación (`escribir_pagos_bess()` ahora acepta
`df_resumen_re545` y usa `startcol`).

**De dónde sale `AY` ("Oferta Completa"), que no es fórmula ni la escribe ninguna macro:** es la
columna `Completa` de `construir_resumen_ventana_oferta()` — la misma tabla central+ventana que ya
alimenta `Medidores!T` (`T = 1 - Completa`). Coinciden el nombre, la clave, el dominio (0/1) y el
sentido, y el archivo real lo confirma: la central cuya última ventana queda incompleta tiene
`AY = 0` justo ahí. No hubo que inventar nada ni pedir un archivo nuevo: `generar_pagos_bess()`
reconstruye ese resumen desde la hoja `Medidores` ya generada.

**Otro dato que se resolvió de paso:** `Medidores!$S$1` (que usa `BV`) es la **hora de inicio de
ventana**, el mismo dato que la constante `INICIO_VENTANA` — se deduce de la fórmula de
`Medidores!L`, que incrementa la ventana justo cuando la hora es igual a `S1`.

**Cambios en `nucleo.py`:** `NOMBRES_RESUMEN_RE545`, `calcular_bv_re545()`,
`construir_resumen_ventanas_re545()`. Además `completar_calculo_re545()` ya **no** renombra (el
renombre pasó a `renombrar_calculo_re545()`, que se llama al final): la tabla resumen necesita el
DataFrame con los nombres internos.

**Verificación:** tests sintéticos con grupos armados a propósito — `AZ`/`BA` tomando la PRIMERA
fila del grupo y no la última (el `AGGREGATE(15,6,...,1)` del original), `BB` como suma de `AU`,
`BF` sumando solo las filas de la hora anterior al inicio de ventana, `BC` calculado a mano
(`MIN(MAX(MIN(120,50),20),40) = 40`), el caso "oferta incompleta → `BC = 0`" y el caso "ventana 31
→ `BC = 0`". Más un test de escritura real del `.xlsx` confirmando que las dos tablas quedan lado
a lado con una columna en blanco entre medio. Regresión de E Costos y de las etapas 1-2 de RE545:
pasan.

**Pendiente:** `BI:CE` (Componentes 1 y 2) y, con eso, `BD`/`BE` del resumen.

---

## 2026-09-11 (11) — `Calculo RE545`, etapa 4: `BI:CE` — hoja completa

Última etapa de RE545 en la misma sesión. Con esto quedan **completas las dos hojas de cálculo**
del libro (`Calculo E Costos` y `Calculo RE545`).

**Corrección de un error propio de las etapas anteriores de esta misma sesión** (queda anotado
porque cambia valores ya commiteados): `VLOOKUP(G, Resumen!$B$8:$J$26, 4, 0)` **no es `Pmax
(MW)`**, es **`Capacidad (MWh)`**. El orden real de las 9 columnas de `Resumen BESS` es `Nombre
activo`, `Pmax (MW)`, `Horas para descarga forzada`, `Capacidad (MWh)`, `Energía mínima`, `Barra
inyección`, `% Energía sobre mínima`, `Ciclos max diarios`, `Eficiencia` — y es consistente con
que `H` use el índice 6 para `Barra inyección`. Afectaba a `U` (`EiniT`) y a `BC` (`Edisp_T`), que
se habían implementado con `Pmax`. Se agregó `construir_dic_resumen_capacidad()` y se corrigieron
las dos. Tabla de referencia de qué índice usa cada columna, en el plan §26.7. **`AE`/`AF` de
E Costos siguen bien con `Pmax`** (ahí el VBA usa `Resumen!B:C`, o sea el índice 2), igual que `BN`
de RE545.

**Implementado (`calcular_componentes_re545()` + `completar_checks_resumen_re545()`):** `BI`
(`Orden`, con el salto de 4 filas del original), `BJ` (`Periodo`), `BK`/`BL` (sumas por
central+orden+ventana+periodo), `BM` (`LARGE(IF(...))` matricial: el k-ésimo `CMg` más grande
entre todas las filas con el mismo `BK`, con `k = Periodo/15 + 1`), `BN` (`Edisp_Asig`), `BO`,
`BQ`, `BR`, `BS` (`INDEX/MATCH` matricial), `BT`, `BU`, `BV`, `BW`, `BX`, `BY`, `BZ`, `CA`, `CC` y
`CE` (`Monto a compensar`). Y con eso, `BD`/`BE` del resumen `AW:BG`.

**Las dos recursiones, que es lo único que no se puede vectorizar:** `BN` necesita los `BN`
anteriores de su grupo (se recorre de arriba hacia abajo) y `BU` necesita los `BU` **posteriores**
(se recorre de abajo hacia arriba, porque `BT` mira las filas siguientes). `BY` necesita los `BZ`
anteriores, pero `BZ` no depende de `BY`, así que ahí alcanza con calcular `BZ` primero.

**Verificación:** un caso sintético de 8 filas (2 horas × 4 bloques) con todos los valores
elegidos para poder calcular a mano: `BI` = 1,1,1,1,2,2,2,2; `BM` = 80,70,60,50 repetido; `BN`
cortándose al llegar al `Edisp_T` del grupo (150, 150, 100, 0, ...); `BT`/`BU` con la recursión
hacia arriba (400,400,400,400,300,200,100,0 y 0,0,0,0,100,100,100,100); `BY` como acumulado de
`BZ`; y `CE` en sus dos ramas — la de `MAX(...,0)` (da 0) y una positiva calculada a mano
(`(28.500 - 26.000)/8 = 312,5` por fila). Más el caso de inyección negativa (`BZ = 0`, `BY = BX`,
`BU = 0` por `BS = 0`) y los dos checks del resumen. Regresión de E Costos (etapas 2-4) y de las
etapas 1-3 de RE545: pasan.

**Lo que sigue** (nuevo frente, ninguna analizada todavía): las hojas de salida que consumen estas
dos — `PRORRATA_RETIROS`, `Compensacion total`, `Resumen` y el CSV.

---

## 2026-09-11 (12) — Casillas por hoja en la ventana "Generar" de `Pagos_BESS.xlsx`

El usuario pidió cerrar el pendiente que había quedado anotado ("ajustamos detalles después"):
la ventana "Generar" de `Pagos_BESS.xlsx` era todo o nada (una sola hoja, sin casillas), a
diferencia de la de `Consolidado_entradas.xlsx` (`SECCIONES_CONSOLIDADO`). Ahora que la hoja
tiene dos salidas (`Calculo E Costos` y `Calculo RE545`, completas desde la sesión anterior),
pedido explícito: **dos casillas, una por hoja**.

**Cambios en `nucleo.py`** (mismo patrón que `SECCIONES_CONSOLIDADO`/`generar_consolidado`):

- `SECCIONES_PAGOS`: tupla con `("ecostos", "Calculo E Costos", descripción, ("Calculo E
  Costos",))` y `("re545", "Calculo RE545", descripción, ("Calculo RE545",))`.
- `escribir_pagos_bess()` gana `ruta_existente` y `hojas_regenerar` (antes solo tenía
  `df_ecostos`/`df_re545`/`df_resumen_re545`/`registrar`). Con `hojas_regenerar=None` se
  comporta exactamente igual que antes (retrocompatible: los tests de sesiones anteriores que
  la llaman posicionalmente sin estos parámetros nuevos siguen funcionando tal cual). Con un
  `set`, la hoja que NO está en el set se copia tal cual desde `ruta_existente` en vez de
  escribirse desde el DataFrame — reusa `_copiar_hoja_existente()`, la misma función que ya
  usaba `escribir_salida()` para `Consolidado_entradas.xlsx`. Si no hay versión anterior para
  preservar, la hoja queda vacía y se registra un aviso (mismo criterio, sin duplicar código).
- `generar_pagos_bess()` gana el parámetro obligatorio `secciones_activas` (antes no lo tenía;
  es un cambio incompatible a propósito, como ya había pasado con `generar_consolidado()`).
  Valida secciones desconocidas y "ninguna tildada" antes de tocar ningún archivo. Las lecturas
  compartidas (`Medidores`, `Subastas`, `Centrales.xlsx`, `cmg.xlsx`) se hacen siempre que haga
  falta alguna sección; lo que se condiciona es el CÁLCULO de cada hoja:
  - `dic_eficiencia`/`dic_capacidad` (que solo usa RE545: `V`, `U`/`BC`/`BN`) solo se arman si
    `"re545"` está tildada.
  - El archivo `SSCC_Desempeño_*` (que solo usa `Calculo E Costos`, para `AM:AR`) solo se exige
    y se lee si `"ecostos"` está tildada. **Confirmado con un caso real armado a propósito**:
    tildar solo `"re545"` corre sin pedir ese archivo aunque no exista en la carpeta del caso;
    tildar solo `"ecostos"` sí lo exige y falla con un mensaje claro si falta.
  - `df_ecostos`/`df_re545`/`df_resumen_re545` quedan en `None` si su sección no está tildada, y
    así se le pasan a `escribir_pagos_bess()` junto con el `hojas_regenerar` correspondiente.

**Cambios en `Balance_BESS.py`:** `abrir_ventana_generar_pagos()` reescrita para recorrer
`nucleo.SECCIONES_PAGOS` igual que `abrir_ventana_generar_consolidado()` recorre
`SECCIONES_CONSOLIDADO` — un `LabelFrame` con casilla + descripción por sección, valida que haya
al menos una tildada, y pasa `secciones_activas` a `generar_pagos_bess()`.

**Verificación:** tests sintéticos de `escribir_pagos_bess()` (primera corrida escribe las dos
hojas; segunda corrida con solo `"ecostos"` recalcula esa hoja y preserva RE545 tal cual estaba,
sin vaciarlo; tercera corrida con solo `"re545"` al revés; caso sin versión anterior para
preservar → hoja vacía + aviso) y de `generar_pagos_bess()` (secciones vacías/desconocidas →
`ErrorEntrada`). Además un caso **con archivos reales** armado a propósito (`Centrales.xlsx`,
`cmg.xlsx`, `Consolidado_entradas.xlsx` con `Medidores`/`Subastas`) para confirmar en la práctica
que "solo RE545" no pide `SSCC_Desempeño_*` y que "solo E Costos" sí, y que una corrida que falla
a mitad de camino (por archivo faltante) no toca el `Pagos_BESS.xlsx` ya existente. Regresión
completa de las sesiones anteriores (Calculo E Costos etapas 2-4, Calculo RE545 etapas 1-4):
pasa. No se probó la ventana tkinter en sí (sin entorno gráfico en esta sesión, como siempre).

---

## 2026-09-11 (13) — Confirmado: `Configuración` (no `Propietario`) para homologar centrales

El usuario confirmó explícitamente: **"si se usa configuración"**. Cierra la última inferencia
sin confirmar de las que quedaban documentadas — la homologación de central en `calcular_l()`
(y, por extensión, en todo lo que reusa el mismo criterio: `AG:AL`/`AM:AR` de Prorratas/FD
homologado, `AW` con la tabla de umbrales, `calcular_reservas_re545()` de `Calculo RE545`, y
`calcular_subastas_energia_sscc()`) usa `Subastas!Configuración`, **no** `Subastas!Propietario`.
No se tocó código: la implementación ya usaba `Configuración` desde que se resolvió por
inferencia razonada (mismo nombre de campo que `Calculo E Costos!G`, alineación semántica con
Mes/Dia/Hora_dia); esta sesión solo pasa esa elección de "inferida, pendiente de confirmar" a
"confirmada por el usuario" en toda la documentación (`docs/Plan_Traspaso_Python_Balance_BESS.md`
§25.6, `METODOLOGIA.md` §7, `BITACORA.md`).

**Sigue pendiente** (no es lo mismo que la homologación en sí): validar fila por fila contra un
caso real que la cantidad de filas con `L=1` sea razonable — eso confirma que el CRUCE funciona
bien con datos reales, más allá de que ya esté confirmado qué columna usar.

---

## 2026-09-11 (14) — Fix: crash con datos reales cuando `Subastas` no tiene filas BAJADA/SUBIDA

**Primera corrida contra datos reales** (el usuario corrió `generar_pagos_bess()` desde la
ventana, con `SSCC_Desempeño_Julio_2026_V2.xlsx` real: 6.696 filas CSF/CPF leídas bien). Se
cayó en `completar_calculo_e_costos_grupos()` → `calcular_l()` → `_construir_set_subastas_tipo()`
con:

```
ufunc 'add' did not contain a loop with signature matching types
(dtype('int64'), dtype('<U1')) -> None
```

**Causa raíz:** el filtro por `Subastas!Sub_Baj` en `{BAJADA, SUBIDA}` no encontró **ninguna
fila** en el archivo real del usuario — la tabla filtrada (`sub`) quedó con 0 filas. Con 0 filas,
`pandas.Series.map()` es un no-op que no llega a ejecutar la función: devuelve una Series vacía
con el **mismo dtype que tenía antes** de mapear, en vez del dtype que devolvería la función.
Como `Subastas!Mes` se lee de Excel como `int64` (es una columna numérica), el resultado de
`sub["Mes"].map(_normaliza_valor_vba)` quedó en `int64` en vez de texto, y al concatenarlo con
`"¦"` (separador de clave) para armar la clave compuesta, `numpy` no encuentra una operación
`int64 + texto` y lanza el error. **No se reprodujo con los tests sintéticos de sesiones
anteriores** porque ninguno armó a propósito el caso "cero filas después de filtrar" — siempre
había al menos una fila BAJADA o SUBIDA en los datos de prueba.

**Fix en `nucleo.py`:** nueva función `_columna_clave_vba(serie)` = `serie.map(_normaliza_valor_
vba).astype(str)` — el `.astype(str)` fuerza el dtype a texto **siempre**, esté vacía la Series o
no, corrigiendo el caso que `.map()` no cubre. Reemplaza el patrón `columna.map(_normaliza_valor_
vba)` en los 4 lugares donde participa de una concatenación con "+": `_construir_set_subastas_
tipo()` (el que crasheaba), `calcular_l()`, `calcular_prorratas()` y `calcular_subastas_energia_
sscc()`. Los otros dos usos de `.map(_normaliza_valor_vba)` en el archivo (`calcular_reservas_
re545()`) no se tocaron: ahí el resultado se usa como clave de tupla en un diccionario, no se
concatena con "+", así que no está expuesto a este bug.

**Verificación:** se reprodujo el error exacto con un `DataFrame` armado a propósito (columnas
`object`/`int64` "clásicas", no el dtype `str` nuevo de pandas 3.x que usa este sandbox por
defecto — hubo que forzar los dtypes explícitamente para reproducirlo, porque con el dtype nuevo
la concatenación no fallaba) y una fila cuyo `Sub_Baj` no es ni `BAJADA` ni `SUBIDA` (0 filas tras
filtrar). Confirmado que antes del fix reproduce el `ufunc 'add'` exacto y que después corre sin
error, devolviendo `L=0` en todas las filas (comportamiento correcto: si de verdad no hay ninguna
subasta que cruce, nadie participa). Regresión completa de las 14 sesiones anteriores: pasa.

**Hallazgo de fondo, no un bug de código, queda como pendiente:** que el filtro haya dado 0 filas
significa que en el caso real usado, **ninguna fila de `Subastas!Sub_Baj` normaliza exactamente a
`BAJADA` o `SUBIDA`**. Puede ser el período correcto (sin subastas ese mes) o puede ser que el
texto real use otra palabra/formato — hay que confirmarlo con el usuario (ver "Pendientes
abiertos"). Mientras tanto, con ese caso, `L`, `M`, `N`, `O` y las reservas por subasta de
`Calculo RE545` dan 0/vacío en todas las filas — no es un error, es el resultado correcto de la
fórmula real con ese filtro.

---

## 2026-09-11 (15) — Fix: SoC con nombres de central como ruta SCADA + hallazgo en `Subastas`

Segunda corrida contra datos reales del usuario, dos problemas nuevos.

### Fix: SoC — nombres de bloque como ruta SCADA completa

El log mostró: `Centrales en Medidas_SAE.xlsx sin bloque de SoC: [9 centrales limpias]` y
`Centrales en el SOC que no estan en Medidas_SAE.xlsx: [rutas tipo
'\\SRV-SCADA-AF1\SEN\Generación\SEN\03 Región II\SAE-Del Desierto|Nombre PCP/PID']` — cero
cruces. Causa: en el archivo real de SoC (exportación tipo PI), el nombre de cada bloque de
central **no es el nombre limpio**: es la ruta SCADA completa del punto, con un sufijo `|Nombre
PCP/PID` (o `|Nombre` en al menos un caso) pegado al final. `detectar_bloques()` toma ese texto
tal cual (`nombre_bess_origen = str(valor).strip()`, es lo correcto — no reinterpreta nada), pero
`extraer_soc()` buscaba ese texto LITERAL en el `Diccionario`, y ningún humano escribe esa ruta
completa a mano en una hoja de equivalencias — por eso el cruce daba siempre 0.

**Fix:** `_extraer_nombre_desde_ruta_scada(texto)` — si el texto tiene `\`, devuelve solo el
último tramo (después de la última `\`) sin el sufijo después de `|` (ej. de la ruta de arriba
saca `"SAE-Del Desierto"`). No es una reinterpretación de datos: es separar una estructura ya
presente en el archivo (ruta + sufijo), no adivinar a qué central corresponde. `extraer_soc()`
ahora prueba primero el texto literal (compatibilidad con cualquier SoC "limpio" sin ruta) y, si
no hay match, prueba de nuevo con el nombre extraído — el `Diccionario` puede tener cualquiera de
las dos formas. Si ninguna tiene match, usa el nombre **limpio** (no la ruta completa) como
`central`, solo para que avisos/incidencias sean legibles — sigue sin cruzar contra `Medidores`,
mismo comportamiento que antes.

**Importante, se lo dejo dicho al usuario en el chat:** este fix por sí solo **no alcanza** para
la mayoría de las 9 centrales. Comparando el nombre que queda tras extraerlo de la ruta contra el
nombre limpio real de `Medidas_SAE.xlsx`:

| Extraído de la ruta SoC | Real en Medidas_SAE.xlsx | ¿Cruza solo con el fix? |
|---|---|---|
| `SAE-Tocopilla` | `SAE-TOCOPILLA` | Sí (`normalizar()` ya ignora mayúsculas) — pero el merge final es por texto LITERAL, así que de todas formas necesita un `Diccionario` que devuelva el texto exacto `SAE-TOCOPILLA` |
| `SAE-Del Desierto` | `SAE-DEL-DESIERTO` | No (espacio vs guion) |
| `SAE-PE La Cabaña` | `SAE-CRCA-PE-LA-CABANA` | No (falta prefijo `CRCA-`) |
| `SAE-PFV Victor Jara` | `SAE-CRCA-PFV-VICTOR-JARA` | No (falta prefijo) |
| `SAE-PFV Andes Solar 4` | `SAE-CRCA-PFV-ANDES4` | No |
| `SAE-PFV Andes Solar III` | `SAE-CRCA-PFV-ANDES3` | No (`III` vs `3`) |
| `SAE-PFV Nuevo Quillagua II` | `SAE-CRCA-PFV-NUEVO-QUILLAGUA-2` | No (`II` vs `2`) |
| `SAE-PFV Don Humberto` | `SAE-CRCA-PFV-DON-HUMBERTO` | No (falta prefijo) |

Las 9 (todas, en la práctica) necesitan una fila en `Centrales.xlsx!Diccionario` con el nombre
limpio de `Medidas_SAE` y el nombre extraído de la ruta (o la ruta completa, cualquiera de las
dos funciona ahora) — eso es contenido del archivo del usuario, no algo que el código deba
adivinar (`Diccionario` es mantenimiento manual, ver `METODOLOGIA.md`).

**Caso sin resolver, no es una ruta SCADA:** `'07 Region RM'` apareció como un bloque completo
aparte, sin `\` ni `|`. No encaja con el patrón de los otros 8 — no se adivinó qué es (podría ser
un bloque real mal cortado, o una columna/central que no corresponde). Se le preguntó al usuario.

### Hallazgo (sin tocar código): posible columna faltante en `Subastas`

El usuario compartió una foto de la hoja `Subastas` real de la planilla 11. Una fila de datos
muestra, en celdas consecutivas: `CSF(-)` (que es exactamente el resultado de la fórmula real de
`Control`, sección 5.3 del documento de trazabilidad: `=IF(AND(C1="CSF",D1="SUBIDA"),"CSF(+)",
IF(AND(C1="CSF",D1="BAJADA"),"CSF(-)",...))`) seguido de `CSF` y de `BAJADA`. Esa fórmula necesita
DOS insumos (`C`=servicio SIN dirección, `D`=dirección) para armar el label de `Control` — pero
`NOMBRES_SUBASTAS` hoy solo tiene UNA columna entre `Control` y `Fecha` (`Sub_Baj`, que se asumía
que guardaba `SUBIDA`/`BAJADA` directamente, confirmado hace sesiones por el usuario: "Es la
columna C de la hoja subastas que ya generamos"). Si la foto es correcta, falta una columna
"Servicio" que nunca se mapeó, y **todo lo que sigue después de `Control` queda corrido una
posición**. Esto también explicaría el otro hallazgo de la sesión anterior (`Sub_Baj` dando 0
filas BAJADA/SUBIDA con datos reales — si el filtro estaba comparando contra la columna
equivocada, por supuesto no cruza nada).

**No se tocó código todavía.** Este archivo ya tuvo varias rondas de "corrimiento de columna" mal
resueltas por inferencia (ver sesiones anteriores); antes de tocar `NOMBRES_SUBASTAS` de nuevo
hace falta confirmación letra por letra del usuario, no otra inferencia visual sobre una captura
de pantalla. Se le pidió que confirme el contenido exacto de las primeras columnas de `Subastas`
en la planilla 11 real.

**Verificación:** tests sintéticos de `_extraer_nombre_desde_ruta_scada()` (ruta con los dos
sufijos vistos, texto sin ruta queda intacto) y de `extraer_soc()` de punta a punta (con y sin
`Diccionario`, y confirmando que `nombre_scada_original` sigue guardando la ruta completa sin
tocar, solo `central` cambia). Regresión completa: pasa.

---

## 2026-09-11 (16) — Corrección grande: `NOMBRES_SUBASTAS` estaba mal desde el principio

El usuario adjuntó `Libro1.xlsx` con la hoja `subastas` real (encabezados **y fórmulas**, no solo
nombres) y pidió: "revisa la macro `Cargar_Remuneracion_Subastas_Rapido` y arma según el adjunto
en el mismo formato de salida que tengo en la planilla 11". Se copió el archivo al repo como
`docs/Libro1_Subastas_real.xlsx` (mismo criterio que los otros adjuntos que son fuente de una
decisión). Cruzando ese archivo contra el código VBA de la macro (ya en el documento de
trazabilidad) se encontró la causa raíz de la confusión que venía arrastrándose desde hace varias
sesiones (el "corrimiento de columna" que nunca terminaba de cuadrar del todo).

**La prueba definitiva** es la fórmula real de `Subastas!B1`:

```
=IF(AND(C1="CSF",D1="SUBIDA"),"CSF(+)",IF(AND(C1="CSF",D1="BAJADA"),"CSF(-)",
  IF(AND(C1="CTF",D1="SUBIDA"),"CTF(+)",IF(AND(C1="CTF",D1="BAJADA"),"CTF(-)","REVISAR"))))
```

Esta fórmula arma la columna `B` a partir de DOS insumos: `C` (el tipo de servicio SIN dirección:
`CSF`/`CTF`/`CPF`) y `D` (la dirección: `SUBIDA`/`BAJADA`). `NOMBRES_SUBASTAS` **solo tenía una
columna ahí** (`B`="Control", asumiendo que guardaba el label completo como `"CSF(-)"`, y
`C`="Sub_Baj" asumiendo que ahí vivía directamente `SUBIDA`/`BAJADA`) — le faltaba contar una
columna entera: la real `B` = `Concepto` (el label completo, lo que veníamos llamando "Control"),
`C` = `Control` (el tipo SIN dirección, una columna que nunca se había mapeado) y recién `D` =
`Sub_Baj`. Confirmado letra por letra contra los datos reales del archivo (fila 3: `B3='CSF(-)'`,
`C3='CSF'`, `D3='BAJADA'`, `K3='SAE-CRCA-PFV-DON-HUMBERTO'`, `L3='EGP_CHILE'`).

**`NOMBRES_SUBASTAS` corregido, de punta a punta** (16 posiciones `B:Q`, todas confirmadas contra
el archivo real):

| Letra | Antes (mal) | Ahora (confirmado) |
|---|---|---|
| B | `Control` | **`Concepto`** |
| C | `Sub_Baj` | **`Control`** |
| D | `Fecha` | **`Sub_Baj`** |
| E | `Año` | **`Fecha`** |
| F | `Mes` | **`Año`** |
| G | `Dia` | **`Mes`** |
| H | `Hora_dia` | **`Dia`** |
| I | `Hora_mes` | **`Hora_dia`** |
| J | `Configuración` | **`Hora_mes`** |
| K | `Propietario` | **`Configuración`** |
| L | `Clave horaria` | **`Propietario`** |
| M | `Ciclo` | **`Clave horaria`** |
| N | `Energía SSCC` | **`Ciclo`** |
| O | `FD` | **`Energía SSCC`** |
| P | `FMA` | **`FD`** |
| Q | *(sin nombre)* | **`FMA`** |

Cada nombre "de antes" cayó exactamente una posición más adelante de donde debía — **no** era un
corrimiento uniforme de todo el archivo (la explicación que se venía dando, "la primera columna
del original está vacía"), era que faltaba UNA columna real (`Concepto`) al principio del bloque
de 11 que copia la macro (`DB!B:L → Subastas!B:L`, confirmado con el `MsgBox` de la macro:
`"DB B:L → Subastas B:L"`, `"DB P → Subastas O"`, `"DB Y → Subastas P"`, `"DB V → Subastas Q"`).
`A` (antes de `B`=Concepto) sigue genuinamente sin usar — eso sí estaba bien.

**Consecuencia feliz: casi nada de la lógica ya escrita estaba mal, solo los nombres.**
`construir_subastas()` arma los valores por **posición** (columna 0 del bloque B:L, columna 1,
etc.), y esas posiciones eran correctas — el bug estaba únicamente en qué nombre se le pegaba a
cada posición al final (`NOMBRES_SUBASTAS`). Por ejemplo, la fórmula de "Clave horaria"
(`=Configuración&Dia&Hora_dia`, confirmada con la fórmula real `M3=K3&H3&I3`) ya se calculaba
así en el código (usando las letras internas `K`,`H`,`I` como *posiciones*, que por construcción
coinciden con las letras reales de Excel en el bloque B:L) — solo estaba mal etiquetada como
`"Ciclo"`. Verificado con los valores exactos de dos filas del archivo real (test sintético, ver
abajo): el resultado coincide.

**Cambios de código:**

- `NOMBRES_SUBASTAS`: corregido (tabla de arriba).
- `calcular_subastas_energia_sscc()` → renombrada **`calcular_subastas_ciclo()`**: la columna
  `N` que esta función resuelve **no es "Energía SSCC", es "Ciclo"** — el nombre real de la
  columna que trae el XLOOKUP (`Calculo E Costos!P` = "Ciclo de Carga del mes") coincide
  exactamente con que sea un número de ciclo, no una energía. La lógica/fórmula que ya estaba
  implementada es la correcta — solo el nombre estaba equivocado. `construir_dic_umbrales_
  subastas()` renombra su parámetro `energia_sscc` → `ciclo_subastas` (mismo motivo).
- `construir_dic_reservas_subastas()` (reservas por subasta de `Calculo RE545`, `AC:AU`): usaba
  `df_subastas["Control"]` como criterio de tipo (`CPF(-)`/`CSF(+)`/etc) — **esto sí era un bug
  real, no solo un nombre**: la fórmula real usa `Subastas!$B:$B` como rango de coincidencia
  contra el encabezado de columna (`AC$3="CPF(-)"`), y `Subastas!B` es `Concepto` (el label
  completo), no `Control` (que ahora sabemos que es solo el tipo sin dirección — nunca iba a
  poder distinguir `(-)` de `(+)`). Corregido a `df_subastas["Concepto"]`.
- `construir_prorrata_sscc()`/`construir_dic_prorrata()` (Prorrata SSCC, `AG:AL`): **sin
  cambios** — el pivot ya usaba `columns="Control"`, y ahora que se sabe que `Control` real es
  el tipo sin dirección (`CSF`/`CTF`/`CPF`), sigue siendo exactamente lo que el pivot necesita
  (agrupa por tipo, no por tipo+dirección — coincide con que el VBA original duplique
  literalmente `AJ=AG`/`AK=AH`, sin distinguir dirección en absoluto). Era una decisión correcta
  desde el principio, ahora con más fundamento.

**Pieza extra que este archivo confirmó, sin que hiciera falta pedirla:** la tabla de umbrales
SUBIDA/BAJADA (`AW`, bloqueada durante varias sesiones hasta la "etapa 4") vive en
`Subastas!S:W` (`S`=Configuración, `T`=Ciclo, `U`=Clave, `V`=SUBIDA, `W`=BAJADA) — coincide
exactamente con lo que `construir_dic_umbrales_subastas()` ya calculaba en Python de forma
independiente (no la lee del archivo, la deriva). Buena señal cruzada de que esa parte del
cálculo está bien encaminada.

**Verificación:** nuevo test (`test_subastas_real.py`, no persistido) que arma dos filas de
`DB` con los valores EXACTOS de las filas 3 y 7 del `Libro1.xlsx` real (mismo texto, mismos
números) y confirma que `construir_subastas()` separa correctamente `Concepto`/`Control`/
`Sub_Baj`, ubica `Configuración`/`Propietario` en su lugar, calcula `Clave horaria` igual que la
fórmula real, deja `Ciclo` vacío (se calcula después, en `Pagos_BESS.xlsx`) y copia `Energía
SSCC`/`FD`/`FMA` en las posiciones correctas (`40.6`/`0.8533`/`0` y `74.5`/`1`/`0`, tal cual el
archivo). Se corrigieron los tests de sesiones anteriores que usaban los nombres viejos
(`test_etapa4.py`, `test_re545.py`) para que seteen `Concepto` además de `Control` donde
corresponde. Regresión completa (E Costos etapas 2-4, RE545 etapas 1-4, secciones de
`Pagos_BESS.xlsx`, SoC): pasa.

**No se tocó** (fuera de alcance de esta corrección, quedan igual): `FD`/`E COSTOS`/`Resumen` del
mismo `Libro1.xlsx` — se revisaron de pasada y coinciden con lo ya implementado (`NOMBRES_FD_CSF`,
`NOMBRES_FD_CPF`, `NOMBRES_CALCULO_E_COSTOS`), sin cambios.

**Todavía pendiente** (ver "Pendientes abiertos"): correr un caso real completo con esta
corrección aplicada, para confirmar que ahora sí aparecen filas `L=1` y que Prorratas/reservas de
RE545 no quedan en 0 (la falta de la columna `Concepto` explicaría, retroactivamente, por qué el
caso real de la sesión anterior daba 0 filas `BAJADA`/`SUBIDA`).

---

## 2026-09-11 (17) — Fix: fila de nombres del SoC (fila 2, no la 3) + selector Medidores/Ofertas separado

Dos pedidos cortos del usuario, con un archivo real (`SOC_2607.xlsx`) que resolvió el primero de
punta a punta.

### Fix: `detectar_fila_nombres()` se quedaba con la fila equivocada

El usuario avisó: "el soc sigue sin nada en la fila 2 está el nombre de la central porsi no la
3". Con el archivo real se confirmó la estructura exacta: fila 2 = nombre limpio de la central
(`"SAE-CRCA-PFV-DON-HUMBERTO"`, idéntico al de `Medidas_SAE.xlsx`), fila 3 = la ruta SCADA
completa (`"\\SRV-SCADA-AF2\SEN\Generación\...\SAE-PFV Don Humberto|Nombre"`, la misma pieza que
ya se había resuelto la sesión anterior con `_extraer_nombre_desde_ruta_scada`), fila 4 en blanco,
fila 5 los encabezados `Status/Questionable/Time Stamp/Value`. Dos filas útiles APILADAS (sin
blanco entre medio) antes del hueco en blanco que precede a los encabezados — `detectar_fila_
nombres()` subía desde los encabezados y se quedaba con la PRIMERA fila útil que encontraba
(fila 3, la ruta), sin darse cuenta de que había otra más arriba (fila 2, el nombre limpio).

**Fix:** en vez de devolver la primera fila útil encontrada subiendo, ahora se sigue subiendo
mientras las filas sigan siendo útiles (sin blanco de por medio) y se devuelve la MÁS ARRIBA de
ese bloque contiguo. Con una sola fila útil (el caso más común hasta ahora) el comportamiento es
idéntico a antes — retrocompatible.

**Verificación, con el archivo real completo:** `extraer_soc()` sobre `SOC_2607.xlsx` (sin ningún
`Diccionario`/homologación, `mapa_homologacion={}`) detecta las **9 centrales exactas** de
`Medidas_SAE.xlsx` (`SAE-CRCA-PE-LA-CABANA`, `SAE-CRCA-PFV-ANDES3`, ..., `SAE-TOCOPILLA`),
**26.793 filas**, **cero incidencias**. La misteriosa central suelta `'07 Region RM'` de la sesión
anterior queda explicada: es lo que la fila 3 (ruta SCADA) tiene para el bloque de `SAE-CRCA-
PFV-MANZANO` en particular — un dato incompleto que ya no se usa, porque ahora se lee la fila 2.
Con esto, y salvo que otro archivo real muestre lo contrario, probablemente **ya no hace falta
ningún `Diccionario` para homologar el SoC** — los nombres de fila 2 ya vienen idénticos a
`Medidas_SAE.xlsx`. Se agregó `test_soc_fila_nombres.py` (no persistido) con el caso real (2 filas
apiladas), el caso simple (1 fila, retrocompatibilidad) y un caso con 3 filas apiladas.

### Selector separado: `Medidores` y `Ofertas SSCC` como casillas independientes

Pedido: "separa medidas de ofertas el selector". Hasta ahora `SECCIONES_CONSOLIDADO` tenía una
sola sección `"medidores"` que escribía las dos hojas juntas (`("Medidores", "Ofertas SSCC")`),
porque `construir_medidores()` las arma en una sola pasada (`Medidores!R:S:T` depende de Ofertas
SSCC). Ahora son dos ids separados (`"medidores"` → hoja `Medidores`; `"ofertas_sscc"` → hoja
`Ofertas SSCC`), cada uno decidiendo solo si se REESCRIBE su propia hoja — pero **la lectura
combinada sigue siendo una sola**: alcanza con que cualquiera de las dos esté tildada para que se
lean los 4 archivos de entrada (`Medidas_SAE.xlsx`, SoC, `Centrales.xlsx`, OfertasSSCC) y se corra
`construir_medidores()`; lo que cambia es solo qué hoja(s) se escriben al final (`hojas_
regenerar`, mismo mecanismo de preservación que ya usaban `CMg`/`FD`/`Subastas`). No hacía falta
tocar `Balance_BESS.py`: la ventana ya recorre `SECCIONES_CONSOLIDADO` genéricamente, así que
ahora dibuja 5 casillas en vez de 4 sin ningún cambio de código — solo se agrandó la ventana
(`620x420` → `620x560`) para que entren.

**Verificación:** `test_selector_medidas_ofertas.py` (no persistido), con las funciones de
lectura/cálculo monkeypatcheadas para no depender de archivos Excel completos: confirma que
tildar solo `"ofertas_sscc"` dispara igual la lectura combinada (se llama a `construir_
medidores()`) pero `Medidores` queda preservado tal cual estaba, y viceversa con solo
`"medidores"` tildada. Regresión completa de las 16 sesiones anteriores: pasa. No se probó la
ventana tkinter en sí (sin entorno gráfico en esta sesión, como siempre).

---

## 2026-09-11 (18) — Diagnóstico mejorado: "sin bloque de SoC" ahora dice si es un problema de Diccionario

El usuario corrió de nuevo con el fix de la sesión anterior. Mejoró mucho (de 9 centrales sin
cruzar a 1): `Centrales en Medidas_SAE.xlsx sin bloque de SoC: ['SAE-CRCA-PFV-NUEVO-QUILLAGUA-2']`
— pero avisó que esa central sí está en su archivo de SoC.

**Diagnóstico:** con el `SOC_2607.xlsx` real que había compartido, `extraer_soc()` (aislado, sin
`Diccionario`) SÍ detecta esa central perfectamente — fila 2 trae literalmente
`'SAE-CRCA-PFV-NUEVO-QUILLAGUA-2'`, idéntico a `Medidas_SAE.xlsx`, sin ningún carácter raro (se
revisó con `repr()`, sin espacios/unicode ocultos). Sin `Diccionario`, esta central cruza sola.

**Hipótesis más probable, confirmada como técnicamente posible con una prueba:** el
`Centrales.xlsx!Diccionario` del usuario probablemente tiene una fila para esta central con el
nombre "feo" (estilo ruta SCADA, ej. `"SAE-PFV Nuevo Quillagua II"`) escrito ANTES que el nombre
limpio en esa misma fila. `construir_homologacion()` toma el PRIMER valor de cada fila como
"canónico" — si ese orden quedó así (probablemente porque el `Diccionario` se armó en una época
en que solo se conocía el nombre feo, antes de esta sesión), la homologación **rompe** un cruce
que la fila 2 del SoC ya resolvía sola: convierte el nombre limpio en el feo, y el feo no cruza
contra nada en `Medidas_SAE.xlsx`. Se armó una prueba sintética que reproduce exactamente este
mecanismo (`construir_homologacion()` con una fila `["SAE-PFV Nuevo Quillagua II",
"SAE-CRCA-PFV-NUEVO-QUILLAGUA-2"]` → el nombre limpio homologa hacia el feo).

**No se tocó la lógica de homologación** (cambiar cuál valor de la fila gana como "canónico"
afectaría potencialmente otras centrales que sí dependen del orden actual — cambio de más riesgo
del que amerita una hipótesis todavía sin confirmar con el archivo real del usuario). En cambio,
se mejoró el **diagnóstico**: el aviso "Centrales en Medidas_SAE.xlsx sin bloque de SoC" ahora
busca, para cada central faltante, si existe algún `nombre_scada_original` (el nombre crudo antes
de homologar) que normalice igual a esa central — si lo encuentra, lo dice explícitamente en el
aviso ("el SoC SÍ trae un bloque con nombre crudo [...] — revisar si Diccionario lo está
homologando a otro nombre"). Si el usuario corre de nuevo, el mensaje mismo va a confirmar o
descartar la hipótesis sin necesitar que comparta su `Diccionario`.

**Verificación:** test sintético (`test_soc_diagnostico.py`, no persistido) con la lógica exacta
del bloque nuevo: caso "hay candidato crudo" (muestra la pista) y caso "de verdad no hay bloque"
(mensaje simple, sin inventar pistas falsas). Regresión completa: pasa.

**Pendiente:** confirmar con el próximo aviso (o con el contenido real de `Diccionario`) si la
hipótesis es correcta. Si lo es, la corrección más simple sería reordenar esa fila del
`Diccionario` (poner el nombre limpio primero) — eso ya lo puede hacer el usuario directamente en
su archivo, sin esperar un cambio de código.

---

## 2026-09-11 (19) — Dos bugs reales confirmados y arreglados con la primera comparación fila a fila contra la planilla 11

El usuario compartió, por primera vez, una comparación directa: `Pagos_BESS.xlsx` generado por
Python con una hoja extra pegada a mano (`Ecostos planilla 11`) con los valores reales del
`.xlsm` original para las mismas filas, más su `Centrales.xlsx` real (dos veces) y confirmó que
el aviso mejorado de la sesión anterior efectivamente detectó la pista ("el SoC SÍ trae un
bloque..."). Con estos tres archivos se resolvieron dos bugs reales de una — la primera vez que
el proyecto se valida contra datos reales, no solo sintéticos, y encontró exactamente el tipo de
error que esa validación existe para atrapar.

### Fix 1: `construir_homologacion()` mezclaba tablas de equivalencia distintas

Se leyó el `Diccionario` real completo. Confirmó algo que el plan ya sabía en teoría (sección
4.2/B: "la hoja presenta bloques asociados a FD/Subastas/ofertas") pero que `construir_
homologacion()` nunca implementó correctamente: son **tablas independientes por columnas**
(`A:B`=FD, columnas `C:D` vacías, `E:F:G`=Subastas/ofertas), no una fila = todos los sinónimos de
una central. Para 6 de las 9 centrales las dos tablas coinciden fila a fila por casualidad del
orden en que se cargaron — pero para las últimas 3 (`VICTOR-JARA`, `ANDES4`, `NUEVO-QUILLAGUA-2`)
el orden de la tabla de la derecha está corrido una fila respecto de la izquierda. La función
vieja trataba la fila entera como un solo grupo de sinónimos, así que en esas 3 filas mezclaba
central de una tabla con la central de la fila vecina de la otra tabla — literalmente homologaba
`NUEVO-QUILLAGUA-2` hacia `ANDES4` (la central de la fila anterior en el bloque de la derecha).
Esto explica el aviso persistente que el usuario venía reportando (y que el diagnóstico de la
sesión anterior confirmó correctamente: "el SoC SÍ trae el bloque").

**Pista clave para encontrarlo:** las otras dos funciones que leen esta misma hoja
(`construir_dic_mapeo_diccionario()`, columnas `A:B`; `_mapas_homologacion_fge()`, columnas
`E:F:G`) **ya** usaban posiciones de columna fijas — nunca tuvieron este bug, porque ya estaban
diseñadas sabiendo que son tablas separadas. Solo `construir_homologacion()` (la más vieja de
las tres, escrita antes de que se entendiera bien la estructura de bloques) se había quedado con
el enfoque ingenuo de "toda la fila es un grupo".

**Fix:** `_bloques_columnas_diccionario()` — detecta los bloques de columnas automáticamente
(separador = una columna vacía en TODAS las filas del archivo, no alcanza con mirar una sola
fila porque la fila de encabezados de grupo típicamente solo tiene texto en la primera columna
de cada bloque). `construir_homologacion()` ahora arma el mapa bloque por bloque, sin mezclar
equivalencias entre bloques distintos.

**Verificación:** con el `Diccionario` real completo, las 9 centrales homologan correctamente
hacia sí mismas (antes, `NUEVO-QUILLAGUA-2` homologaba mal). Corrida de punta a punta con el
`SOC_2607.xlsx` real + el `Diccionario` real: 9 centrales, 26.793 filas, **cero** incidencias.
Test sintético (`test_diccionario_bloques.py`, no persistido) que reproduce exactamente la
estructura real (incluida la fila corrida) y confirma retrocompatibilidad con un `Diccionario`
de una sola tabla (sin bloques separados por columnas vacías).

### Fix 2: la Prorrata SSCC (`AG:AL`) devolvía la cuenta cruda, no la proporción

El usuario reportó: "hay algunos pocos casos en los que los controles de frecuencia salen con 2
y otras diferencias donde en la planilla 11 es 0.5 y en la que genera el python es 1 [...] el
problema está en la prorrata de CF". Con la hoja de comparación se encontró la causa exacta:
para un grupo con 1 fila `CPF` + 1 fila `CSF`, la planilla real trae `AG=0.5, AH=0.5` — pero
nuestro código, que hacía `pivot_table(..., aggfunc="count")` y devolvía la cuenta tal cual, daba
`AG=1, AH=1` (la cuenta cruda de cada tipo). Para un grupo con 2 `CPF` + 1 `CSF`, la planilla
real trae `AG=0.6666..., AH=0.3333...` — exactamente `2/3` y `1/3`. El nombre "Prorrata" lo decía
literalmente: es una **proporción** (reparte el 100% del grupo entre los tipos que aparecen), no
una cuenta. El "sale con 2" que reportó el usuario es el mismo bug: cuando había 2 filas del
mismo tipo sin ningún otro tipo compitiendo, la cuenta cruda daba 2 en vez de la proporción
correcta (1.0, ya que 2/2=1).

**Fix:** `construir_prorrata_sscc()` ahora divide cada fila del pivot por la suma de esa misma
fila (entre todos los valores de `Control` presentes), antes de devolverlo — convirtiendo la
cuenta cruda en una proporción que suma exactamente 1 por fila.

**Verificación:** los DOS casos exactos que trajo la comparación real (`1+1 → 0.5/0.5` y
`2+1 → 0.6666../0.3333..`) coinciden ahora al dígito. Test sintético (`test_prorrata_
normalizada.py`, no persistido) con esos dos casos más un caso de una sola fila (retrocompatible,
sigue dando 1.0) y una prueba general de que cada fila del pivot siempre suma 1. Regresión
completa de las 18 sesiones anteriores: pasa (ningún test viejo dependía de un grupo con más de
una fila del mismo tipo, así que ninguno se rompió con la normalización).

**Downstream, sin cambios de código:** `AS`/`AT` (`_calcular_costo_ponderado`, "Energía descarga/
carga con FD") y todo lo que depende de `AG:AL` ya eran fieles a la fórmula real
(`factor = precio1*cantidad1 + precio2*cantidad2`, una suma ponderada, no un promedio) — el bug
estaba enteramente aguas arriba, en qué valores de `cantidad1`/`cantidad2` recibían. Con `AG:AL`
corregidos, `AS`/`AT` deberían salir bien ahora sin tocar esa función.

**Archivos de referencia guardados** (mismo criterio que sesiones anteriores — si es la fuente de
una decisión, vive en el repo): `docs/Centrales_real.xlsx`, `docs/SOC_real_2607.xlsx`,
`docs/Pagos_BESS_comparacion_real.xlsx` (esta última es la primera comparación real vs Python
lado a lado que existe en el proyecto — vale la pena mirarla de nuevo si aparece otra
discrepancia).

**Pendiente:** el usuario todavía no confirmó si con estos dos fixes el resto de la hoja coincide
completamente contra la planilla 11 — falta una corrida nueva de punta a punta.

## 2026-09-11 (20) — Fix: `Calculo RE545!AR:AT` no eran `SUMIFS`, eran la constante 1

El usuario reportó, con una nueva comparación real (`Pagos_BESS.xlsx` con una hoja pegada
`RE545 P11`, análoga a la de la sesión anterior pero para `Calculo RE545`): "En el R545 tengo
diferencias igual parten en AK:AN".

**Primer paso, para no perseguir un fantasma:** como ya se documentó (plan §26.2, BITACORA de
sesiones anteriores), la salida de `Calculo RE545` **no reproduce la letra de Excel real** — las
columnas vacías del original (`W:AB`) no se escriben, así que todo lo que sigue queda corrido de
letra. Comparando por **orden/contenido** (no por letra) los tres bloques de 6 columnas
(`Subastas`, `FD`, `FMA`) contra la hoja `RE545 P11` pegada por el usuario, fila a fila por las
26.784 filas, usando como clave `Mes+Dia+Hora+Minuto+Configuracion`:

- Bloque `Subastas`: 0 diferencias.
- Bloque `FD` (donde el usuario ubicó "AK:AN" en SU comparación, que sí tiene las columnas reales
  sin correr): 0 diferencias.
- Bloque `FMA`: **80.352 diferencias** (positions `CPF(+)`, `CSF(+)`, `CTF(+)` de ese bloque, en
  TODAS las filas).

O sea: la molestia real no estaba en `AK:AN` de nuestra salida (que es el bloque `FD`, sin
diferencias), sino en el bloque `FMA` (que en nuestra salida compacta cae en columnas distintas,
pero el usuario lo estaba mirando alineado con la posición real del `.xlsm`, donde si cae en
`AK:AN`... da igual: la comparación por contenido mostró exactamente dónde estaba el problema real,
sin necesidad de discutir letras).

**Causa exacta**, confirmada contra las fórmulas guardadas del archivo real
(`docs/Calculo_RE545_reducido_para_IA.xlsx`, hoja `Mapa_Formulas`, que lista la fórmula de cada
rango de columnas del `.xlsm` real): `AO:AQ` (`CPF(-)`/`CSF(-)`/`CTF(-)` del bloque `FMA`) SÍ son
`SUMIFS(Subastas!$Q:$Q, ...)`, igual que los otros 15 valores de los tres bloques — pero `AR:AT`
(`CPF(+)`/`CSF(+)`/`CTF(+)`, el mismo bloque) **no aparecen como fórmula en el mapa**: son el
valor literal `1`, constante, en las 26.784 filas del archivo real (confirmado también
directamente en la hoja `RE545 P11` pegada por el usuario: `CPF(+)=CSF(+)=CTF(+)=1` sin ninguna
excepción). El plan (§26.3) asumía "los tres [bloques] son el mismo SUMIFS" — cierto para 15 de
las 18 columnas, falso para estas 3. Nuestro código, al no distinguir el caso, les aplicaba el
mismo `SUMIFS`, que casi siempre da 0 (rara vez hay match exacto central+hora+tipo en `Subastas`
para esas combinaciones) — de ahí el "sale con 2 [en realidad 0] donde debería ser otra cosa" que
reportaba el usuario, y el arrastre a `AU` (`SUMA Reservas*FMA*FD = SUMPRODUCT(...)/4*1000`, que
multiplica por estas columnas).

**Fix:** `calcular_reservas_re545()` — al armar el tercer bloque (`FMA`), las posiciones 3, 4 y 5
(`CPF(+)`, `CSF(+)`, `CTF(+)`) ya no consultan el diccionario de `SUMIFS`: se fijan directamente
en `1.0`, para todas las filas, sin excepción — es dato constante, no una fórmula que dependa de
`Subastas`.

**Verificación:**
- La función nueva es, por construcción, independiente de los diccionarios de `SUMIFS` para esas
  3 columnas (siempre devuelve 1.0 sin mirar `Subastas`) — coincide automáticamente con las
  26.784 filas reales, que también son constantes.
- Recalculando `AU` fila a fila con los valores reales de los otros 15 componentes (que ya
  coincidían) más `AR=AS=AT=1` en vez del `SUMIFS` viejo: **0 diferencias** contra el `AU` real en
  las 26.784 filas (antes del fix: 4.628 filas con diferencia, hasta 36.609 de magnitud).
- Test sintético actualizado/agregado (`test_re545.py`, `test_re545_fma_constante.py`, no
  persistidos) que confirman que `AR`/`AS`/`AT` dan 1.0 sin importar el contenido de `Subastas`
  (incluso con diccionarios vacíos), y que las otras 15 columnas del bloque de reservas siguen
  siendo el `SUMIFS` de siempre, sin tocarse.
- Regresión completa de las 19 sesiones anteriores: pasa (se actualizó a mano el valor esperado
  de un test viejo, `test_re545.py`, que tenía hardcodeado el resultado incorrecto de `AU` para
  un caso con `CSF(+)`; el valor nuevo es el correcto según la fórmula real).

**Archivo de referencia:** `015231ed-Pagos_BESS.xlsx` (hoja `RE545 P11`, pegada por el usuario) —
no se copió a `docs/` porque no aporta nada que `docs/Pagos_BESS_comparacion_real.xlsx` (sesión
anterior) o `docs/Calculo_RE545_reducido_para_IA.xlsx` (ya en el repo, fuente directa de la
fórmula real que confirmó el fix) no tuvieran ya.

## 2026-09-11 (21) — Fix grande: `BK/BL/BS` de `Calculo RE545!BI:CE` cruzaban mal S contra BI

El usuario, todavía mirando la misma comparación real (`RE545 P11`), reportó más diferencias
usando los nombres de columna de **nuestra** salida (no las letras reales): "AR:AT, BI, AZ" y
después, más específico: "Curva Cmg Decendente promedio horario, (blanco), Curva Cmg Decendente".

**Primer chequeo (para no repetir la confusión de letras de la entrada anterior):** comparando por
contenido, `AR:AT` (el fix de la sesión 20) y `BI`/`AZ` con letra REAL (`Orden`, `EiniT` del
resumen) daban 0 diferencias — esos ya estaban bien. El problema real estaba en dos columnas
específicas que el usuario nombró explícitamente: `Curva Cmg Decendente promedio horario` (`BK`
real) y `Curva Cmg Decendente` (`BM` real).

**Causa exacta**, encontrada comparando fila a fila y confirmada contra las fórmulas guardadas del
archivo real (`docs/Calculo_RE545_reducido_para_IA.xlsx`, hoja `Mapa_Formulas`):

```
BK4 = SUMIFS(R:R, G:G,G4, S:S,BI4, T:T,T4, E:E,BJ4)
BL4 = SUMIFS(Q:Q, S:S,BI4, E:E,BJ4, G:G,G4, T:T,T4)
BS4 = IFERROR(INDEX(I, MATCH(1, (BR=BR4)*(S=BI4)*(G=G4)*(E=BJ4), 0)), "")
```

El criterio `S:S,BI4` compara la columna `S` (`ranking cmg`) de las OTRAS filas contra el `BI`
(`Orden`) de LA FILA ACTUAL — no `BI` contra `BI`. `calcular_bk_bl_bm_bs_re545()` armaba una sola
clave usando `BI` de los dos lados (la de acumulación Y la de búsqueda), lo que da el resultado
correcto únicamente cuando `S` y `BI` coinciden fila a fila por casualidad — que es exactamente lo
que pasaba en el único caso sintético que existía hasta ahora (por eso nunca se detectó). Con
datos reales, donde `S` y `BI` difieren, el agrupamiento salía mal.

Esto no se quedaba en `BK`/`BM`: al ser el insumo de `BN` (`Edisp_Asig`), `BO` (`Total C1_545`),
`CC` (`Total C2_545`) y, al final, `CE` (`Monto a compensar` — la ÚLTIMA columna de toda la hoja),
el error se propagaba a lo largo de toda la sección `BI:CE`.

**Fix:** `calcular_bk_bl_bm_bs_re545()` ahora arma DOS listas de claves — `claves_acumulacion`
(con `S` de cada fila, para poblar los diccionarios de suma/primer-valor) y `claves_busqueda` (con
`BI` de cada fila, para leer el resultado) — en vez de una sola clave usada de los dos lados.
También se corrigió el valor por defecto de `BS` sin match: antes daba `KeyError` (nunca pasaba
porque la clave vieja siempre existía en el propio diccionario); ahora, correctamente, da `NA`
(blanco), igual que el `IFERROR` real — a diferencia de `BK`/`BL`, que sin match dan `0` (`SUMIFS`
real).

**Verificación exhaustiva** (con `Pagos_BESS.xlsx` real, hoja `RE545 P11`, 26.784 filas):
- Reconstruyendo `BK`/`BM` a partir de los datos crudos de la propia salida (`Configuracion`,
  `Ventana de valorizacion`, `ranking cmg`, `CMg Promedio`, `CMg`, `Orden`, `Periodo`) y pasándolos
  por la función corregida: **0** diferencias contra los valores reales, en las 26.784 filas.
- Corriendo la etapa completa `BI:CE` (`calcular_componentes_re545()`) con `AU` y el resumen
  `AW:BG` reconstruidos con sus valores REALES (para no arrastrar la contaminación del bug de `AU`
  de la sesión anterior, que también ensuciaba el resumen `AW:BG` generado con el código viejo):
  `Edisp_Asig`, `Total C1_545`, `Total C2_545` y **`Monto a compensar`** (la columna final de toda
  la hoja) dan **0** diferencias en las 26.784 filas.
- Test sintético nuevo (`test_re545_bk_bl_bs_cruzado.py`, no persistido) que reproduce un caso con
  `S != BI` fila a fila y confirma que el resultado cambia respecto del comportamiento viejo (el
  test viejo, `test_re545d.py`, nunca hubiese detectado esto porque su `S` sintético coincidía con
  `BI` por construcción — se le agregó una columna `S` explícita, documentando por qué, para que
  siga siendo válido sin ocultar el hueco de cobertura).
- Regresión completa de las 20 sesiones anteriores: pasa.

**Confirmado también:** la contaminación de `Edisp_Asig`/`Total C1_545`/`Total C2_545` que
aparecía al principio de esta validación (antes de sustituir el resumen `AW:BG` por valores
reales) no era un bug nuevo — era el mismo bug de `AU` de la sesión 20 propagándose a través de
`BV` → `Margen ultima hora`/`Total Reservas* FD *FMA`/`Edisp_T` del resumen. Con los dos fixes (20
y 21) aplicados juntos en el pipeline real (donde el resumen se reconstruye siempre a partir del
`AU` ya corregido), no hace falta ningún fix adicional para esa cadena.

---

## 2026-09-11 (22) — `cmg.xlsx` ahora lo genera el programa (botón "Generar" en su fila del árbol)

**Pedido del usuario:** `cmg.xlsx` (entrada de `Cmg/`) se armaba a mano corriendo un script suelto
(`Extrae_CMG_barras.py`) al lado del CSV. Quería (1) un botón "Generar" al lado del nombre en la
ventana de Balance_BESS, (2) que el CSV de origen se busque en la ruta de red
`T:\CMgReales 15MIN\AAAA\AAMM\Mensual\CMg\Cmg para balance` en vez de al lado del `.py`, y (3) que
las barras a filtrar salgan de `Centrales.xlsx` (hoja `Resumen BESS`) en vez de estar escritas en
el código.

**Lo que se hizo:**

- `nucleo.py`: sección nueva "GENERACION DE cmg.xlsx DESDE EL CSV 15-MINUTAL" con
  `ruta_csv_cmg_15min()`, `barras_desde_resumen_bess()`, `construir_cmg_desde_csv()`,
  `_validar_layout_cmg()` y `generar_cmg(carpeta_base, aamm, ruta_csv=None, ...)` — misma firma
  `registrar`/`progreso` que `generar_consolidado`/`generar_pagos_bess`, así entra sin cambios en
  el `lanzar_generacion()` que ya existe en la ventana.
- Constantes nuevas: `RAIZ_CMG_REALES` (`T:\CMgReales 15MIN`), `SUBCARPETAS_CMG_REALES`,
  `PLANTILLA_CSV_CMG_15MIN`, `SEPARADOR_CSV_CMG`, `CODIFICACION_CSV_CMG`,
  `COLUMNA_CSV_CMG_VALOR`. La letra de unidad queda en UN solo lugar por si cambia.
- Las barras salen de `construir_mapa_barra()` (la misma función que ya alimenta
  `Calculo E Costos!Barra`), no de una lectura nueva: así el filtro del CSV y la homologación
  posterior **no se pueden desincronizar**. Se comparan en mayúsculas (mismo criterio que
  `_buscar_cmg`) pero se conserva el texto tal cual viene del CSV.
- `Balance_BESS.py`: la fila `cmg.xlsx` del árbol lleva su propio botón "Generar". No abre ventana
  con casillas como las dos salidas — no hay nada que elegir. Pide confirmación si el archivo ya
  existe. `pintar_arbol()` guarda ahora las referencias de los botones dibujados dentro del árbol
  (`botones_arbol`), y `terminar()` tolera que ese widget ya no exista (el árbol se repinta entero
  en cada `revisar()`).
- La fila `cmg.xlsx` del diagrama dice además si el CSV de origen del período está disponible o
  no, que es lo que decide si el botón va a poder hacer algo.

**Detalle que importa y es fácil de romper:** `leer_cmg()` lee `cmg.xlsx` **por posición**
(D = Barra, F = valor de Q, H = Cuarto de Hora, I = CMg promedio). El layout que sale de
`construir_cmg_desde_csv()` (columnas del CSV + `Cuarto de Hora` + promedio horario) es justo ese,
pero depende de que el CSV siga trayendo 7 columnas. Por eso `_validar_layout_cmg()` avisa en el
log si `BARRA` deja de caer en D o `Cuarto de Hora` en H, y corta con `ErrorEntrada` si quedan
menos de 9 columnas.

**Lo que NO cambió respecto del script original:** la numeración del `Cuarto de Hora` global sigue
saliendo de los bloques que el CSV realmente trae (no se asumen 96 por día), así que los días de
cambio de hora con 92/100 cuartos siguen funcionando; ahora además se listan en el log los días
que no tienen 24 h.

**Verificación:** caso sintético end-to-end (CSV de 2 días —uno con 23 h—, 3 barras en el CSV y 3
en `Centrales.xlsx`, una de ellas sin datos): genera `cmg.xlsx`, avisa de la barra sin datos,
detecta el día de 23 h, y el archivo resultante se vuelve a leer con `leer_cmg()` +
`construir_dic_cmg()` dando las claves `BARRA|cuarto` esperadas. `python -m py_compile
Balance_BESS.py nucleo.py` pasa. La ventana en sí no se pudo abrir (no hay `tkinter` en el
contenedor de la sesión): el cableado del botón se revisó a mano.

**Pendiente:** correrlo una vez contra el CSV real de la unidad `T:` para confirmar que las barras
de `Centrales.xlsx` están escritas exactamente igual que en el CSV (con el relleno de guiones
bajos, ej. `TOCOPILLA_____110`). Si alguna no coincide, el log lo dice barra por barra.

---

## 2026-09-11 (23) — Reorganización: paquete `Script/`, un botón por fila, salidas desglosadas por hoja

**Pedido del usuario**, seis puntos:

1. los botones a la izquierda del detalle;
2. el cálculo adentro de una carpeta `Script/`, con `nucleo.py` ahí y una subcarpeta `Cmg/`
   con `Extrae_CMG_barras.py` (la idea declarada es ir modularizando `nucleo.py` por etapas);
3. sacar la fila "Periodo (AAMM)" de entre las carpetas del diagrama — el SoC va dentro de
   `Medidas/`;
4. desglosar `Consolidado_entradas.xlsx` como carpeta, una fila por hoja, cada una con botón
   "Actualizar", y eliminar la ventana intermedia de "Generar". Si el archivo no existe, que
   se genere;
5. lo mismo para `Pagos_BESS.xlsx`;
6. el `cmg<AAMM>_def_15minutal.csv` pasa a vivir en la carpeta `Cmg/` del caso, al lado de
   `cmg.xlsx`, con un botón "Traer cmg_15min" que lo baja de la ruta de red.

**Estructura nueva del repo:**

```
Balance_BESS.py
Script/
    __init__.py
    nucleo.py
    Cmg/
        __init__.py
        Extrae_CMG_barras.py
```

`Balance_BESS.py` hace `from Script import nucleo`; `nucleo.py` hace `from .Cmg import
Extrae_CMG_barras` (con fallback a `from Cmg import ...` por si se importa suelto con
`Script/` en el `sys.path`). **Regla nueva, importante para la modularización que viene:**
un módulo de etapa NO importa `nucleo` — recibe rutas y datos, y levanta su propia excepción
(`ErrorCmg`), que `nucleo` traduce a `ErrorEntrada`. Así no hay ciclos de import cuando se
saquen más etapas. El nombre del archivo usa guiones bajos y no espacios para que sea
importable (el usuario lo escribió como "Extrae CMG barras.py").

**Contrato nuevo de `revisar_estructura()`:** antes devolvía tuplas
`(etiqueta, estado, detalle)` y la ventana deducía la profundidad de cada fila mirando el
TEXTO de la etiqueta (`_profundidad_fila()`: ¿termina en "/"?, ¿empieza con dos espacios?).
Eso ya venía frágil y con el desglose por hojas no daba más. Ahora devuelve dicts
`{id, etiqueta, nivel, estado, detalle}`:

- el **nivel** lo pone `nucleo` porque es estructura, no dibujo (que un archivo esté adentro
  de una carpeta, o una hoja adentro de un archivo, no es una decisión de interfaz);
- el **id** es estable y es lo único que la ventana necesita para saber qué botón colgarle a
  cada fila (`_boton_de_fila()`), así `nucleo` sigue sin saber nada de botones.

**Ventana:**

- columnas `Estructura | Estado | Acción | Detalle`. La celda de acción tiene ancho FIJO en
  píxeles (`ANCHO_ACCION`), si no cada fila correría el detalle según el largo de su botón.
- desaparecieron las dos ventanas "Generar" con casillas. Botones: `Traer cmg_15min` y
  `Generar` en `Cmg/`, `Actualizar` en cada fila-hoja de las dos salidas, `Actualizar todo`
  en la fila del archivo.
- mientras corre algo, TODOS los botones del árbol quedan deshabilitados (`corriendo` +
  `habilitar_botones`), y al terminar el árbol se repinta entero (que es lo que los
  rehabilita).
- el campo del período (AAMM) sigue arriba; lo que se sacó es la FILA del diagrama. El SoC
  quedó donde corresponde, colgando de `Medidas/`.

**CMg en dos pasos:** `nucleo.traer_csv_cmg()` copia el CSV de la unidad de red a
`<CARPETA_BASE>/Cmg/` y `nucleo.generar_cmg()` arma `cmg.xlsx` con el CSV que quedó ahí. Se
copia en vez de leer directo de la red a propósito: el caso queda autocontenido (se puede
regenerar `cmg.xlsx` sin la unidad conectada) y queda registrado con qué archivo se trabajó.

**Dos bugs encontrados de paso, los dos arreglados:**

1. **El `Log` de `Consolidado_entradas.xlsx` perdía todos los avisos de preservación.**
   `escribir_salida()` armaba el `df_log` ANTES del bloque `with pd.ExcelWriter(...)`, pero
   los avisos de "no se regeneró la hoja X y no había versión anterior" los agrega
   `_preservar_o_avisar()` DENTRO de ese bloque. Resultado: el `Log` decía "Sin
   observaciones" mientras cuatro hojas quedaban vacías. Nunca se había notado porque hasta
   ahora lo normal era generar todo junto; con un botón por hoja, generar una sola es el caso
   normal y esos avisos son justamente los que hay que ver. El log ahora se arma al final
   (`_armar_log()`).
2. **El estado de una hoja no se podía deducir de que la hoja existiera.** Al generar una sola
   sección, el archivo se crea con TODAS las hojas (las no pedidas, vacías), así que el
   diagrama las mostraba todas como "generada". Se agregó `hojas_con_datos()` (openpyxl en
   `read_only`, `max_row > 1`): una hoja vacía se ve PENDIENTE. El estado de la fila del
   archivo es ahora el rollup de sus hojas ("le faltan hojas por generar").

**Verificación:** caso sintético con `Consolidado_entradas.xlsx` a medias — el árbol
renderizado (niveles, prefijos, estados, botones) sale correcto y el SoC cuelga de `Medidas/`;
`traer_csv_15min` + `generar_cmg` contra una "unidad de red" falsa, con el `cmg.xlsx`
resultante releído por `leer_cmg()`/`construir_dic_cmg()`; `generar_consolidado()` de una sola
sección sobre una carpeta sin el archivo (lo crea, deja el resto de las hojas vacías y ahora
sí las lista en el `Log`); y el error esperado cuando se pide "Generar" sin haber traído el
CSV. `py_compile` de los tres módulos pasa. La ventana en sí no se pudo abrir (no hay
`tkinter` en el contenedor de la sesión): el cableado se revisó a mano y los helpers del árbol
(`_prefijos_arbol`) se probaron aparte, sin tkinter.

**Pendiente que deja esta sesión:** abrir la ventana una vez en Windows para confirmar el
ancho de la columna "Acción" (`ANCHO_ACCION = 150 px`) contra los botones más largos
("Traer cmg_15min", "Actualizar todo") y el alto de fila (`ALTO_ACCION = 26 px`).

---

## 2026-09-11 (24) — Encabezados de grupo (celdas combinadas) en Pagos_BESS.xlsx

> **Nota de integración:** esta entrada se escribió en paralelo a las (22) y (23) (rama
> `claude/brave-wozniak-24n138`, PR #11), en las dos se numeró como "(22)". Al fusionar se
> renumeró a (24), que es el orden real en que entró a `main`. El trabajo de esta sesión es
> independiente del de las otras dos y no se pisan: acá se tocó `escribir_pagos_bess()`; allá,
> la estructura del repo y la ventana. Dos cosas que esta entrada menciona cambiaron de lugar
> con la (23): `nucleo.py` ahora es `Script/nucleo.py`, y el `py_compile` de verificación es
> `python -m py_compile Balance_BESS.py Script/nucleo.py Script/Cmg/Extrae_CMG_barras.py`.


El usuario pidió agregar "los encabezados de celdas combinadas que van arriba de algunas hojas",
como en el libro real. Pregunté alcance (Calculo RE545 / Calculo E Costos / hojas de
`Consolidado_entradas.xlsx`) — contestó "todas las anteriores", respetando la lógica que ya
funciona y siguiendo la estructura del `Libro1` que había entregado antes.

**Investigación primero, antes de tocar código** (todos los archivos reales ya en `docs/`):
- `docs/Calculo_RE545_reducido_para_IA.xlsx` (hoja "Calculo RE545 reducido"): confirma, en la
  fila 3 del archivo real, los títulos de grupo `Dia`/`Nombre`/`BESS` (sobre `Mes:Hora`,
  `Configuracion:Barra`, `Descarga:SoC%`) y `Subastas`/`FD`/`FMA` (sobre los tres bloques de
  reservas) y `Componente 1`/`Componente 2` (sobre partes de `BI:CE`) — el merge en sí se perdió
  en la reducción, pero el texto queda solo en la celda más a la izquierda de cada grupo, igual
  que en un merge real.
- `docs/Libro1_Subastas_real.xlsx` (hoja "E COSTOS", agregada en una sesión anterior para el fix
  de `NOMBRES_SUBASTAS` pero nunca revisada a fondo hasta ahora): es la ÚNICA referencia real que
  tenemos con los merges de Excel intactos (`ws.merged_cells.ranges`) — confirma exactamente los
  mismos 8 grupos que después aparecen (sin merge, solo texto) en Calculo RE545: `Dia`(A2:C2),
  `Nombre`(G2:H2), `BESS`(I2:K2), `Componente 2`(S2:U2), `Prorratas (-)`(AG2:AI2),
  `Prorratas (+)`(AJ2:AL2), `FD`(AM2:AR2), `Componente 1`(AU2:AX2).
- Las otras dos hojas del mismo archivo ("FD", "subastas") NO tienen merges ni título de grupo —
  confirmado, no se les agregó nada. No hay archivo real de referencia para "Medidores"/"CMg"/
  "Ofertas SSCC" con títulos de grupo, así que tampoco se tocaron esas hojas de
  `Consolidado_entradas.xlsx` — agregar algo ahí sería inventar sin dato real, contra la
  metodología del proyecto.

**Trampa importante:** las letras reales de estos merges (ej. `S2:U2`, `AG2:AI2`) NO son las
letras de nuestra salida — la hoja de salida nunca reprodujo la letra de Excel real, solo el
orden y el contenido (documentado desde antes, ver plan §26.2). Cada grupo se definió entonces
como `(etiqueta, [claves internas del diccionario NOMBRES_CALCULO_XXX])`, y la posición real en
la hoja se calcula recién al escribir, buscando esas claves en `list(NOMBRES_CALCULO_XXX)` — así
el grupo cae en la columna que le toca en NUESTRO orden, sea cual sea. Se verificó que las claves
de cada grupo real (ej. `S`,`T`,`U` para "Componente 2") caen CONTIGUAS en nuestro orden interno
también (aunque a veces con nombres repetidos entre grupos, como `CPF(-)`/`CSF(-)`/`CTF(-)`, que
aparecen tanto en "Prorratas (-)" como en el bloque "FD" — por eso los grupos se identifican
siempre por clave interna, nunca por nombre de columna, que no es único).

**Implementación:**
- `GRUPOS_CALCULO_E_COSTOS` y `GRUPOS_CALCULO_RE545` (nuevas constantes, mismo estilo que
  `NOMBRES_CALCULO_XXX`): 8 grupos cada una.
- `_escribir_encabezados_grupo(ws, columnas_internas, grupos, fila=1, columna_inicio=1)` (nueva
  función): calcula la columna real de cada grupo buscando sus claves en `columnas_internas` y
  hace el merge con openpyxl (`ws.merge_cells(...)`) si el grupo tiene más de 1 columna.
- `escribir_pagos_bess()`: ahora escribe ambas hojas con `startrow=1` (deja la fila 1 libre) y
  llama a `_escribir_encabezados_grupo()` después de cada `to_excel()`. **Cambio de estructura**:
  antes la fila 1 tenía los nombres de columna y los datos arrancaban en la fila 2; ahora la fila
  1 tiene los títulos de grupo (celdas combinadas, con huecos donde no hay grupo), la fila 2 tiene
  los nombres de columna, y los datos arrancan en la fila 3. La tabla resumen de RE545 (`AW:BG`,
  que se escribe al lado del bloque principal) también se corrió a `startrow=1` para que sus
  nombres de columna queden alineados con los del bloque principal — no tiene título de grupo
  propio, no hay evidencia real de uno.
- De paso, se corrigió `completar_calculo_e_costos_grupos()`: devolvía `df.rename(columns=
  NOMBRES_CALCULO_E_COSTOS)` sin seleccionar antes por `list(NOMBRES_CALCULO_E_COSTOS)` (a
  diferencia de `renombrar_calculo_re545()`, que sí lo hacía) — no causaba ningún bug visible
  porque `df` nunca traía columnas de más, pero dejaba el orden de salida atado al orden de
  asignación interno en vez del orden documentado, y sin esa garantía los encabezados de grupo
  (que dependen de la posición) se podían desalinear. Ahora usa el mismo patrón `df[list(...)]
  .rename(...)` que RE545.

**Verificación:**
- Test nuevo (`test_encabezados_grupo.py`, no persistido): escribe una hoja completa de cada una,
  confirma que los 8 merges de cada hoja existen, no se pisan entre sí, caen exactamente en la
  columna esperada (recalculada independientemente a partir de `GRUPOS_CALCULO_XXX`), que las
  columnas sin grupo (`AZ`/Monto a compensar en E Costos; `AU`/`BI`/`BJ`/`BQ`/`BR`/`CE` en RE545)
  quedan sueltas sin merge, y que los nombres de columna/datos quedaron en las filas 2/3.
- `test_secciones_pagos.py` (existente) actualizado: los `assert ws.cell(row=2, ...)` que
  apuntaban a datos pasaron a `row=3` (fila 2 ahora son nombres de columna); se agregaron
  aserciones nuevas para los encabezados de grupo. De paso se corrigió un problema en el fixture
  del propio test: `pd.DataFrame({c: [v] for c in NOMBRES_XXX.values()})` colapsa los nombres
  reales duplicados (dict comprehension sobre `.values()`), armando una hoja sintética más
  angosta que la real — no afectaba nada antes de esta sesión porque no se validaba la posición
  de nada, pero desalineaba los encabezados de grupo. Reemplazado por un helper que selecciona
  primero por clave interna (`list(NOMBRES_XXX)`) y recién ahí renombra, igual que la producción.
- Regresión completa de las 21 sesiones anteriores: pasa.

**Pendiente:** no se agregó nada a `Consolidado_entradas.xlsx` (Medidores, Ofertas SSCC, CMg, FD,
Subastas) por falta de un archivo real de referencia con títulos de grupo para esas hojas — si el
usuario comparte uno, se puede repetir el mismo mecanismo (`_escribir_encabezados_grupo()`, ya
genérico) para esas hojas también.

## 2026-09-11 (25) — Nuevo documento: `docs/Estructura_Archivos_Reales.md`

El usuario pidió que los archivos Excel reales que manda (de entrada del proceso, o de
comparación/validación) queden bien descritos en algún `.md`, específicamente dudando si
`Centrales.xlsx` estaba bien documentado. Motivo explícito: va a abrir otra sesión de chat y no
quiere tener que re-adjuntar archivos ni re-explicar cosas ya dichas — la sesión nueva tiene que
entender la estructura real "a la primera".

**Diagnóstico:** la información SÍ existía, pero repartida y parcialmente desactualizada —
`docs/Plan_Traspaso_Python_Balance_BESS.md` secciones 3.4/3.5/3.6 (las que describen
`Medidas_SAE.xlsx`/`SOC_AAMM.xlsx`/`Centrales.xlsx`/Ofertas SSCC) son de las primeras del
documento, escritas ANTES de que se validara nada contra datos reales, y solo algunas tienen una
nota de "corrección" pegada al final (la de `Diccionario` sí, gracias a una sesión anterior; la de
`SOC` no tanto). Para reconstruir el resto de una sesión nueva había que rastrear `BITACORA.md`
sesión por sesión — exactamente lo que el usuario no quiere tener que hacer, y exactamente lo que
esta sesión no quiere que la SIGUIENTE tenga que hacer.

**Qué se hizo:** documento nuevo, `docs/Estructura_Archivos_Reales.md`, escrito de cero (no
parcheado sobre el plan viejo) como referencia única y actual de CADA archivo Excel real del
proyecto, con dos secciones:

- **A. Archivos de entrada del proceso** (los 7 que arma el usuario en la carpeta del caso:
  `Medidas_SAE.xlsx`, `SOC_AAMM.xlsx`, `Centrales.xlsx` [`Resumen BESS` + `Diccionario`],
  `*OfertasSSCC*`, `cmg.xlsx`, `SSCC_Desempeño_*.xlsx`, `3_REMUNERACIÓN_SUBASTAS_E_ID_*.xlsx`).
  Para cada uno: ubicación/patrón de nombre, hoja(s), fila exacta donde arrancan encabezados y
  datos, columnas reales en orden (tabla), trampas ya confirmadas, función de `nucleo.py` que lo
  lee, y el archivo real guardado en `docs/` que lo respalda (si hay). Reconstruido leyendo
  directo con `openpyxl` los 5 archivos reales que ya teníamos guardados
  (`docs/Centrales_real.xlsx`, `docs/SOC_real_2607.xlsx`, `docs/Libro1_Subastas_real.xlsx` [hojas
  `FD`/`subastas`/`E COSTOS`]) más el código ya funcionando de `nucleo.py` para los dos archivos
  sin copia real guardada (`Medidas_SAE.xlsx`, `*OfertasSSCC*`, `cmg.xlsx` — marcados con ⚠️ donde
  la estructura sale del código y no de un archivo real visto).
- **B. Archivos de referencia real para validar la salida** (las hojas de comparación tipo
  "planilla 11" que el usuario pega/adjunta cuando reporta una diferencia): qué trae cada uno de
  los 5 archivos ya guardados en `docs/` y el método de comparación (por clave/nombre de columna,
  nunca por letra de Excel — la salida propia nunca reprodujo la letra real).
- **C.** una guía corta de qué hacer si mandan un Excel nuevo no descrito acá.

**Corrección real encontrada al escribir la sección de `Centrales.xlsx!Diccionario`:** el ejemplo
que se iba a poner tenía un typo de transcripción (`"BESS PE LA CAÑADA"` en vez del valor real
`"BESS PE LA CABAÑA"`) — se relee el archivo real (`docs/Centrales_real.xlsx`) letra por letra
antes de cerrar el documento, en vez de confiar en la memoria de la sesión, y se corrige.

**Enganchado a `README.md`** (fila nueva al principio de la tabla de documentación, con el caso de
uso explícito) **y a `METODOLOGIA.md`** (fila nueva en "el set de documentos" + una regla nueva:
"si el usuario menciona o adjunta un archivo Excel real, leer `docs/Estructura_Archivos_Reales.md`
primero" — para que una sesión nueva lo encuentre solo con la regla de expansión de contexto
normal, sin que el usuario tenga que señalarlo).

**Pendiente:** no hay archivo real guardado todavía para `Medidas_SAE.xlsx`, `*OfertasSSCC*` ni
`cmg.xlsx` — si el usuario comparte alguno, guardarlo en `docs/` y sacar el ⚠️ de esa sección
(pasa a ✅).

---

## 2026-09-11 (26) — Fusión de la rama de encabezados de grupo con la reorganización en `Script/`

El PR #11 (`claude/brave-wozniak-24n138`, encabezados de grupo en `Pagos_BESS.xlsx` +
`docs/Estructura_Archivos_Reales.md`) salió de `main` ANTES de las sesiones (22) y (23) y quedó en
conflicto. Se fusionó `main` dentro de esa rama.

**Conflictos reales: uno solo, `BITACORA.md`.** Las dos ramas agregaron su entrada al final y las
dos la numeraron "(22)" (y la segunda de esa rama, "(23)"). Se conservaron las cuatro entradas y
las de la rama se renumeraron a (24) y (25) — el orden real en que entran a `main` — con una nota
de integración explicando el renumerado. Ninguna entrada vieja se tocó.

`Script/nucleo.py` lo fusionó git solo (detectó el rename `nucleo.py` → `Script/nucleo.py` y los
dos lados tocaban partes distintas de `escribir_pagos_bess()`: allá los encabezados de grupo, acá
el mensaje de preservación). El resto de los archivos, automático.

**Lo que SÍ hubo que arreglar a mano es una interacción que ninguna de las dos ramas podía ver
sola:** `_copiar_hoja_existente()` copia valores y anchos de columna, pero **no** las celdas
combinadas. Con los encabezados de grupo de la rama (24) y el botón "Actualizar" por hoja de la
(23), cada vez que se actualiza UNA de las dos hojas de `Pagos_BESS.xlsx` la otra se preserva…
perdiendo la combinación de sus encabezados (el texto quedaba, la combinación no). Antes esto no
se notaba porque preservar era la excepción; ahora es el caso normal. Se agregó el copiado de
`merged_cells.ranges`.

**Verificación:** test dedicado a esa interacción — se generan las dos hojas (8 rangos combinados
cada una), se actualiza solo `Calculo RE545` y se comprueba que `Calculo E Costos` conserva sus 8
rangos y el texto de los grupos. Se confirmó además, monkeypatcheando la versión vieja de
`_copiar_hoja_existente()`, que sin el fix quedaban en **0** (no es una suposición: es el
comportamiento medido). Más la regresión de las sesiones (22) y (23) (árbol del diagrama,
`Traer cmg_15min` + `Generar`, `generar_consolidado()` de una sola sección) y `py_compile` de los
tres módulos.

También se actualizó `docs/Estructura_Archivos_Reales.md` (que nació en la rama (25) y cuyo
propósito es ser la referencia AL DÍA): su §5 ahora documenta los dos archivos de `Cmg/` —el CSV
15-minutal y el `cmg.xlsx` derivado—, cómo se generan, y la trampa de que `leer_cmg()` los lee por
posición; y las rutas `nucleo.py` pasaron a `Script/nucleo.py`.

## 2026-09-11 (27) — `Medidas_SAE.xlsx` ahora lo genera el programa (paquete `Script/Medidas/`)

> **Nota de integración:** las entradas (27) y (28) se escribieron en paralelo a las (24)-(26)
> (rama `claude/dazzling-gauss-jjxo0q`) y las dos ramas las habían numerado (24) y (25). Al
> fusionar se renumeraron al orden real en que entran a `main`. Los trabajos son independientes
> y no se pisan: allá, los encabezados de grupo de `Pagos_BESS.xlsx`; acá, `Medidas_SAE.xlsx`.


Misma idea que con `cmg.xlsx` (sesión 22), aplicada a la primera entrada del caso. El usuario
entregó los cuatro scripts sueltos que se corrían a mano uno detrás de otro (autor original:
Freddy.Arriagada) y pidió seis cosas:

1. el Excel de homologación pasa a `Auxiliares/`, al lado de `Centrales.xlsx`;
2. `Medidas_SAE.xlsx` tiene un botón "Actualizar" que corre todo de un viaje;
3. la lista `FILTROS_TOPOLOGY` del script 3 sale del código y pasa a `Centrales.xlsx`; **deja de
   ser un reemplazo**: esas centrales se sacan del archivo de homologación, así que el paso 3 las
   **agrega**, con la clave que indique la lista;
4. la hoja nueva de `Centrales.xlsx` la diseño yo y él la crea;
5. los códigos van en `Script/Medidas/`, hermana de `Script/Cmg/`;
6. las salidas intermedias no se ven en la ventana.

**El hallazgo que ordenó todo:** el paso 2 terminaba escribiendo exactamente las 9 columnas de
`nucleo.COLUMNAS_AI`, en el mismo orden (`Mes, Dia, Hora, Minutos, Hora Mes, Cuarto de Hora,
clave, intervalo, Gen_Unidad`). O sea que esta cadena ya era, sin saberlo, el generador de la
entrada que hasta ahora había que dejar a mano en `Medidas/`.

**Estructura:** `Script/Medidas/` con `comun.py` (`ErrorMedidas` + helpers de texto),
`Homologacion.py`, `Descarga_PRMTE.py`, `Claves_Balance.py` y `Generacion_Real.py` — uno por
script original. Se mantiene la regla de `Cmg/`: un módulo de etapa **no importa `nucleo`**;
recibe rutas y datos y levanta su propia excepción, que `nucleo` traduce a `ErrorEntrada`.
`nucleo.generar_medidas_sae()` orquesta los cuatro pasos.

**La hoja `Medidas API` de `Centrales.xlsx`** (diseñada acá, la crea el usuario): `topologyName`
(el nombre exacto de la API), `clave` (con qué nombre aparece en `Medidas_SAE.xlsx`) y `Factor`
(opcional, 1 por defecto; es el equivalente del `Flujo` del archivo de homologación, `-1` para los
retiros). Dos filas pueden apuntar a la misma clave: se suman. La hoja entera es opcional — sin
ella no se agrega ninguna central por ese camino y el resto corre igual.

**Decisión de diseño que importa:** el `Cuarto de Hora` es un índice global del mes que después
cruza contra `CMg`, así que las dos fuentes **comparten un solo calendario** (el que arma
`Claves_Balance`, numerado por `intervaloUtc` porque la hora local se repite en el cambio de hora).
Si cada fuente numerara por su cuenta, un día de cambio de hora las desalinearía en silencio. La
API de operación real no entrega UTC, así que sus filas se pegan por hora local: en un día de
cambio de hora hacia atrás hay ambigüedad real, se toma la primera ocurrencia y se avisa en el
log. Si el cruce da 0 coincidencias, se corta con un error explícito en vez de escribir un
`Medidas_SAE.xlsx` al que le faltan esas centrales.

**Credencial:** los scripts traían el `user_key` escrito adentro (vacío en el 1, `"-"` en el 3).
Primero lo saqué a un campo de la ventana guardado en `config.json`, señalando que al ser una
credencial no debería quedar versionada; **el usuario decidió dejarlo en el código** y se hizo así.
Queda en una sola constante, `USER_KEY` en `Script/Medidas/comun.py`, para las dos APIs — el
problema real que tenía era estar repetido en dos archivos y con valores distintos. Consecuencia
asumida, anotada en `METODOLOGIA.md` §5: queda versionada, así que el repositorio no puede volverse
público sin rotarla antes.

**Dos bugs de los scripts originales, arreglados** (no estaban en el pedido):

1. **Los lotes descargados no llevaban el período en el nombre.** El paso 2 hacía
   `glob("medidas_batch_*.parquet")` y el paso 1 anotaba los puntos ya procesados en un archivo
   único, así que correr dos meses en la misma carpeta mezclaba los lotes de los dos y daba por
   procesados puntos de otro mes. Ahora los dos llevan el período en el nombre. (De paso se fue el
   `punt∟os_procesados.txt`, con un carácter raro en medio del nombre.)
2. **El umbral de "punto de medida completo" era la constante `2976`** (= 31 × 96). Está mal para
   cualquier mes de 30 días o menos —descartaría todos los puntos— y para los meses con cambio de
   hora. Ahora es la cantidad de cuartos de hora que el mes descargado realmente trae
   (`intervaloUtc` distintos), que es lo mismo que `2976` pretendía ser.

**Lo que se sacó a propósito:** el `log_inconsistencias_medidas.xlsx` del script 3, que comparaba
el criterio de desempate viejo contra el de mayor `idMeasure`. Era una investigación ya cerrada (el
propio script titula esa sección "CRITERIO DEFINITIVO"). Lo que sí queda en el log es cuántos
grupos venían duplicados. Los diagnósticos del paso 2 (`reporte_medidas_consolidadas.xlsx`) también
se mudaron al log, por el punto 6 del pedido. Los lotes y la marca de reanudación viven en
`<CARPETA_BASE>/Medidas/_trabajo/`, que la ventana no muestra.

**Refactor menor:** `_leer_resumen_bess()` se generalizó en `_leer_hoja_con_encabezado(ruta, hoja,
columnas_buscadas)` para poder leer la hoja nueva con el mismo criterio (buscar la fila de
encabezados en vez de asumir la primera, porque las hojas reales traen un título arriba).
`_leer_resumen_bess()` quedó como un caso particular.

**Verificación:** test sintético de punta a punta con DataFrames con la forma de las dos respuestas
de API (monkeypatch de `Descarga_PRMTE.descargar` y `Generacion_Real.descargar_mes`; el resto del
proceso es puro pandas). Dos días, tres puntos de medida —uno incompleto a propósito—, tres
centrales en la hoja `Medidas API` —dos apuntando a la misma clave con factores opuestos— y un
grupo duplicado para probar el desempate. Resultados verificados a mano: el punto incompleto se
descarta (187 vs 192 cuartos), `SAE-UNO` da −1 por cuarto (canal 1 con `Flujo` +1 menos canal 3 con
`Flujo` −1), `SAE-ANDES-III` da 0 (inyección + retiro), `PFV-ANDES-IV` da 192 + 4 del desempate, la
central que no está en la lista no aparece, las tres claves comparten los cuartos 1..192, y el
archivo resultante lo relee `leer_medidas_sae()` con las columnas exactamente iguales a
`COLUMNAS_AI`. Más el caso sin la hoja `Medidas API` (devuelve lista vacía y el proceso sigue), la
regresión de las sesiones 22 y 23, y `py_compile` de todos los módulos.

**Lo que NO se pudo probar:** las dos funciones que hablan con la API (no hay red ni credencial en
el contenedor) y la ventana (no hay `tkinter`). Ver pendientes.

**Pendientes que deja esta sesión:**

- Correr el botón una vez contra la API real: confirmar la forma de la respuesta (que
  `mediciones` traiga `intervalo`/`intervaloUtc`/`canalVal1`/`canalVal3`/`principal`, y que el
  filtro de puntos incompletos siga descartando lo mismo que antes), y que el `intervalo` de las
  dos APIs sea el INICIO del cuarto de hora en las dos — de eso depende el cruce contra el
  calendario, y si no coincidiera el log lo va a decir fuerte ("ninguna fila cruza").
- Confirmar con el usuario si `Factor` hace falta o si todas las centrales de la hoja van con 1.
  El script original no aplicaba ningún signo; lo agregué porque, sin él, un retiro no tiene cómo
  expresarse — pero con el archivo real puede resultar que la API ya entregue el signo.

---

## 2026-09-11 (28) — La homologación de Gen real se muda al archivo de homologación

> **Nota de integración:** las entradas (27) y (28) se escribieron en paralelo a las (24)-(26)
> (rama `claude/dazzling-gauss-jjxo0q`) y las dos ramas las habían numerado (24) y (25). Al
> fusionar se renumeraron al orden real en que entran a `main`. Los trabajos son independientes
> y no se pisan: allá, los encabezados de grupo de `Pagos_BESS.xlsx`; acá, `Medidas_SAE.xlsx`.


El usuario entregó el `Homologacion ClavesTF y PRMTE.xlsx` real y cambió de opinión sobre dónde va
la lista de centrales de operación real: **no** en `Centrales.xlsx` (como se había hecho en la
sesión 24) sino en el **mismo archivo de homologación**, en una hoja `Gen real`, "con la misma info
que ahí: clave, Punto de Medida, Canal, Flujo". Tiene sentido: es homologación igual que `homol`, y
así se mantiene con el mismo archivo en vez de repartida en dos.

**El archivo real** (útil para futuras sesiones): una sola hoja `homol`, 74 filas, columnas
`clave | Punto de Medida | Canal | Flujo`. `Punto de Medida` es el `idPuntoMedida`
(`DNHUMBER_033_FB1_EGP`), `Canal` es el `slugCanal` (`kWhD` / `kWhR`) y `Flujo` es ±1. 7 claves,
37 puntos de medida. Los lectores se probaron contra él antes de tocar nada.

**Lo que se movió:** `nucleo.leer_medidas_api()` y la constante `HOJA_MEDIDAS_API` desaparecen;
ahora es `Homologacion.leer_gen_real()` + `HOJA_GEN_REAL`. `generar_medidas_sae()` ya **no necesita
`Centrales.xlsx` para nada** (era su única dependencia con ese archivo). En el diagrama, el archivo
de homologación se desglosa por hojas igual que `Centrales.xlsx`: `homol` (obligatoria) y
`Gen real` (opcional, se ve PENDIENTE si no está).

**La decisión que tuve que tomar solo, porque el usuario está fuera:** de las cuatro columnas, tres
se leen solas (`clave` es la clave del balance; `Flujo` es el ±1 que en la sesión 24 se llamaba
`Factor`; `Punto de Medida` tiene que ser el `topologyName` de la API de operación real, que es lo
único que identifica a una central en esa API). La que no tiene lectura obvia es **`Canal`**: la
API de operación real no expone canales. Se acepta la columna (para que la hoja tenga la misma
forma que `homol`, que es lo que se pidió) pero **no se usa** para nada. Queda anotado como
pendiente por si tenía que significar algo.

**Verificación:** el test sintético de punta a punta de la sesión 24, con el `Gen real` ahora en el
archivo de homologación y con las columnas en el orden real (`clave` primero): mismos resultados
exactos que antes (`SAE-UNO` −192, `SAE-ANDES-III` 0 por inyección+retiro, `PFV-ANDES-IV` 196 con
el desempate), o sea que mover la hoja no cambió ningún comportamiento. Más: `leer_homologacion()`
y `leer_gen_real()` contra el archivo real subido (74 filas / hoja ausente → lista vacía), el árbol
renderizado con ese archivo en `Auxiliares/`, y la regresión de CMg. `py_compile` de todo.

**Pendiente nuevo:** confirmar si la columna `Canal` de la hoja `Gen real` tiene que significar
algo. Hoy se ignora.

---

## 2026-09-11 (29) — Fusión a `main` de la rama de Medidas

Se fusionó `claude/dazzling-gauss-jjxo0q` (entradas 27 y 28) a `main`, que mientras tanto había
recibido el PR #11 (entradas 24-26).

**Conflicto real: otra vez solo `BITACORA.md`**, y por la misma razón de siempre — las dos ramas
agregan su entrada al final y las dos numeran desde donde estaba `main` cuando salieron. Las de
esta rama se renumeraron a (27) y (28) con su nota de integración. Ninguna entrada vieja se tocó.
Todo el código (`Script/nucleo.py` incluido, donde una rama tocó `escribir_pagos_bess` y la otra
agregó `generar_medidas_sae`) lo fusionó git solo.

**Verificado que sobrevivieron las dos mitades:** los encabezados de grupo de `Pagos_BESS.xlsx`
(rama 24), el paquete `Script/Medidas/` (ramas 27-28), y el copiado de celdas combinadas al
preservar una hoja (entrada 26). Los cuatro tests sintéticos pasan, incluido el de la interacción
entre ramas (actualizar una hoja de `Pagos_BESS.xlsx` conserva los 8 rangos combinados de la otra).

**`docs/Estructura_Archivos_Reales.md` actualizado** — es el documento que existe para estar al día,
así que se le agregó lo que cambió con las entradas 27-28: `Medidas_SAE.xlsx` ahora dice cómo se
genera, y se agregó la sección 3.b del archivo de homologación, con las dos hojas (`homol`
confirmada contra el archivo real: 74 filas, 7 claves, 37 puntos de medida, canales `kWhD`/`kWhR`;
`Gen real` todavía sin archivo real, estructura definida en la conversación) y la advertencia de
que una central no puede estar en las dos hojas: el paso de operación real **agrega**, no
reemplaza, así que se contaría dos veces.

---

## 2026-09-12 — Las subastas salen de su origen real (los Access), y "Calcular" en Pagos_BESS

Cinco pedidos del usuario en una: renombrar los botones de `Pagos_BESS.xlsx`, y sobre todo dejar
de sacar las subastas de la planilla 3 para sacarlas de donde realmente vienen. Entregó como
referencia el script `entradas_sscc.py` (el suelto que corre a mano, autor original
Gerardo.Vieyra), su `archivo_de_configuracion.yaml`, un documento de trazabilidad
(`subastas_AAMM.xlsx` → `DB!B:K`) y la salida real de ese script para marzo 2026.

**1) Botones de `Pagos_BESS.xlsx`: "Calcular" en vez de "Actualizar"** (`Balance_BESS.py`). La
fila del archivo dice ahora **"Calcular todo"** y la de cada hoja **"Calcular"**. No cambió
ninguna función: solo el texto del botón y el diagrama del docstring. Los de
`Consolidado_entradas.xlsx` siguen diciendo "Actualizar" (son entradas que se refrescan, no
cálculos).

**2) `Script/Subastas/Ofertas_Adjudicadas.py` (paquete nuevo).** Mismo patrón que `Script/Cmg/`:
sabe todo lo de los Access y no importa `nucleo`. Replica la rutina `calc_subastas` del script
viejo, incluida la parte delicada: por cada día se parte del Access del PO (hora 0, sin sufijo) y
cada PID de la hora `HH` **reemplaza las horas >= HH**, dejando las anteriores como estaban; de
qué archivo salió cada fila queda en `Hora_PID`. Después, los mismos filtros: fuera las filas con
`CANTIDAD MW = 0`, precio 0 fuera de la banda 1, `CANTIDAD PONDERADA MW` vacía completada con
`CANTIDAD MW`, y duplicados fuera.

Cambios respecto del script viejo, todos pedidos: los `.accdb` no se leen de la red sino que se
copian primero a la carpeta del caso; el período es el AAMM de la ventana y no un `.yaml`; y no
escribe ningún Excel. `pyodbc` se importa **dentro** de las funciones que leen, no arriba: es la
única dependencia del proyecto que solo existe en Windows (necesita el *Microsoft Access Database
Engine*) y no tiene por qué romper el import de todo el programa donde no esté.

**3) `Subastas/DB subastas/` + botón "Traer subastas".** La carpeta la crea el programa si no
existe (pedido explícito), en `revisar_estructura()`. El botón (`nucleo.traer_subastas`) copia de
`\\nas-cen1\Estadisticas\progdiar_adjudicaSEN\` todos los `OfertasSSCCAdj*` del período —hasta
744 por mes— salteando los que ya están copiados y no cambiaron (mismo tamaño y misma fecha). La
ruta de red es la segunda y última del programa que apunta fuera de la carpeta base del caso, y
está en una sola constante (`RAIZ_SUBASTAS_ORIGEN`), igual que la del CSV de CMg.

**4) `construir_subastas_desde_accdb()` arma la hoja `Subastas` del consolidado** con las mismas
columnas `B:Q` de siempre —el formato no cambió, solo de dónde sale—. Siguiendo el documento de
trazabilidad: `Concepto` = `SERVICIO` tal cual; `Control` = `SERVICIO[:3]`; `Sub_Baj` mirando el
penúltimo carácter (no "si contiene un +": se replicó al pie de la letra
`=IF(LEFT(RIGHT(C,2),1)="+",...)`); `Fecha` = `DATE(Año,Mes,Dia)`; `Hora_dia` = `HORA` **sin
sumar ni restar 1**; `Hora_mes` = `(Dia-1)*24 + Hora_dia`; `Configuración` directa. `Ciclo` sigue
vacía acá (se calcula en `Calculo E Costos`, como antes).

La planilla 3 **no se borró**: quedó como respaldo y se usa solo si `DB subastas/` no tiene ningún
Access del período, avisándolo en el log. Así los casos viejos siguen andando. Su fila del
diagrama dejó de ser un "FALTA" que bloquea.

**5) `Propietario` desde `Centrales.xlsx`** (punto 7 del usuario: lo dejó en la columna B de
`Resumen BESS` y corrió todo lo demás una columna a la derecha). `construir_mapa_propietario()`
lo busca **por nombre de columna**, como ya hacían todos los lectores de esa hoja
(`_leer_resumen_bess` detecta la fila de encabezados), así que el corrimiento no rompió nada — se
verificó explícitamente armando un `Centrales.xlsx` con la columna insertada y volviendo a correr
`construir_mapa_barra`, `construir_dic_resumen_factor`, `..._capacidad` y `..._eficiencia`: los
cuatro dan lo mismo que antes. Un `Centrales.xlsx` viejo sin esa columna no revienta: la columna
`Propietario` queda vacía y se avisa en el log.

**Lo que NO se resolvió, y está anotado en "Pendientes abiertos":** `FD` y `FMA` (`Subastas!P:Q`)
quedan vacías por pedido del usuario —venían pegadas en `DB!Y`/`DB!V` y no existen en el Access—;
`Energía SSCC` se tomó de `CANTIDAD PONDERADA MW` y falta que el usuario confirme que no es
`CANTIDAD MW`; y el ajuste de `Hora_mes` por cambio de hora quedó como parámetro apagado, con un
aviso en el log si algún día del mes no trae 24 horas.

**Verificación.** No hay Access ni driver de Access en el entorno de esta sesión, así que se probó
en dos mitades: (a) la transformación, contra la **salida real** de `entradas_sscc.py` para marzo
2026 que entregó el usuario (`docs/subastas_2603_salida_entradas_sscc.xlsx`, 39.181 filas), que
tiene exactamente las columnas que devuelve la consulta a los Access — de ahí salen 2.904 filas
BESS/SAE y los pares `Concepto`/`Control`/`Sub_Baj` quedan consistentes en las cuatro
combinaciones presentes (`CSF(+)`, `CSF(-)`, `CPF(+)`, `CPF(-)`); y (b) la lectura de los Access,
con un caso sintético que reemplaza `leer_accdb` y verifica el solapamiento PO/PID hora por hora
y los cuatro filtros. Además, un caso end-to-end que crea la carpeta, copia desde una "red"
simulada (dos veces, para ver que la segunda no vuelve a copiar), corre `generar_consolidado` con
solo la sección `subastas` y revisa la hoja escrita. **Falta correrlo una vez contra Access
reales en Windows**: es el próximo paso natural.

---

## 2026-09-12 (2) — FMA desde sus tres salidas, carpeta "FD y FMA" y Subastas ordenada

Continuación de la entrada anterior, con un documento de trazabilidad nuevo del usuario
(`docs/Trazabilidad_FMA_a_DB_V_planilla3.md`) y tres pedidos.

**1) La hoja `Subastas` sale ordenada por `Hora_mes`** (`_ordenar_subastas_por_hora_mes()`), con
desempate por `Configuración` y `Concepto` para que dos corridas sobre los mismos datos den
exactamente el mismo archivo. Se aplica a los dos caminos (Access y respaldo planilla 3). El orden
es puramente de presentación: todo lo que consume `Subastas` lo hace por clave (`calcular_l`,
`construir_prorrata_sscc`, `construir_dic_umbrales_subastas`), nunca por posición de fila. Detalle:
se ordena por el valor **numérico** de `Hora_mes`, porque por el camino de la planilla 3 puede
llegar como texto y ahí "10" iría antes que "9".

**2) La carpeta `SSCC_Desempeño/` pasa a llamarse `FD y FMA/`** (`CARPETA_FD_FMA`), porque ahora
guarda las dos cosas: el `SSCC_Desempeño_*` del que sale la hoja `FD` y las tres salidas de FMA.
Un caso viejo que todavía tenga la carpeta con el nombre anterior sigue funcionando: si la nueva
no existe y la vieja sí, se usa la vieja (`resolver_rutas`), y el diagrama muestra el nombre de la
que realmente se está usando, no la constante.

**3) `Subastas!FMA` (la columna `Q`, antes `DB!V`) ya se calcula.** Módulo nuevo
`Script/Subastas/Fma.py` (lee y normaliza los tres archivos) + `calcular_fma_subastas()` en
`nucleo` (el cruce fila por fila, replicando la fórmula de `DB!V`):

| Concepto | De dónde sale | Clave |
|---|---|---|
| `CPF(+)` / `CPF(-)` | `fma_cpf_*` | central (traducida) + Año + Mes + Día + Hora |
| `CSF(+)` / `CSF(-)` | `fma_csf_*` | Año + Mes + Día + Hora |
| `CTF(+)` / `CTF(-)` | `fma_cft_*` | Configuración + Año + Mes + Día + Hora |
| otro | — | 0 |

Lo que no se encuentra queda en **0**, igual que el `IFERROR` exterior de la fórmula original.

**Tres trampas del documento que se respetaron al pie de la letra**, porque ninguna es deducible
mirando los archivos:

- **CPF**: se suman las 7 columnas de horas y, si la suma **llega a 0,98, pasa a ser 1** (no se
  redondea: se reemplaza). Los `Tiempo f<49.975 [%]` / `f>50.025 [%]` **ya vienen como fracción**
  (0,33 = 33 %), así que **no** se vuelven a dividir por 100.
- **CSF**: la hora del archivo va de **0 a 23** y la de las subastas de **1 a 24** → se le suma 1.
  Y se usan las columnas **`-m`/`+m`** (`FMA CSF-m [%]`, `FMA CSF+m [%]`), **no** las que se llaman
  igual sin la "m", que también existen en el archivo y darían otro número.
- **CTF**: varias activaciones en la misma hora **se suman**; y `CTF(-)` busca por `unidad` y, si no
  encuentra, por `Configuracion`, mientras que `CTF(+)` busca **solo en la primera** — eso es un bug
  de la fórmula original (el segundo bloque `CTF(+)` es inalcanzable por cómo están anidados los
  `SI`) que el documento pide **conservar** en la primera réplica. Quedó en la constante
  `CTF_MAS_BUSCA_EN_LAS_DOS_TABLAS = False` para poder comparar después.

**Dependencia auxiliar nueva:** la equivalencia `Configuración → central como la nombra fma_cpf`
(en la planilla vivía en `FMA_CPF!AD:AE`) se busca en un bloque titulado **`FMA CPF`** de la hoja
`Diccionario` de `Centrales.xlsx`, con el mismo mecanismo de bloques lado a lado que ya tenía esa
hoja (`construir_dic_bloque_diccionario()`, genérica). Si el bloque no está, se prueba con el
nombre tal cual y se avisa — hay que agregarlo (ver "Pendientes abiertos").

**Lo que quedó fuera:** el **Vector de Participación CSF**, que multiplica al FMA de las filas CSF.
Vive en `CSF_FD` de la planilla 3, o sea depende de la trazabilidad de FD, que todavía no existe.
Se usa 1 y queda anotado como el único supuesto que hoy puede dar un número distinto del de la
planilla. `Subastas!FD` (la columna `P`) sigue vacía por la misma razón.

**Verificación.** Archivos sintéticos armados con los esquemas exactos del documento: se comprobó
a mano el CPF con la suma por debajo del umbral (0,97 → se usa 0,97) y por arriba (0,99 → se usa
1), que el CSF corre la hora en uno y toma las columnas "m", y que el CTF suma las tres
activaciones de una misma hora repartiéndolas por signo. Después, un cruce de 10 filas de Subastas
que cubre las seis combinaciones de concepto más la traducción de nomenclatura CPF, la hora sin
dato (→ 0), el respaldo por `Configuracion` del `CTF(-)`, el `CTF(+)` que **no** cae a la segunda
tabla y un concepto raro (→ 0): las 10 dieron el valor esperado. Y un caso end-to-end que escribe
`Consolidado_entradas.xlsx` con la carpeta nueva, verifica el orden por `Hora_mes` y que el
programa siga aceptando la carpeta con el nombre viejo. **Falta compararlo contra un `DB!V` real**
(el documento propone justamente esa validación, §24).

---

## 2026-09-12 (3) — Boton "Traer FD"

El usuario pidio un boton que baje el FD, apuntando a que en `entradas_sscc.py` y su
`archivo_de_configuracion.yaml` esta como se llega a el.

**Precision importante:** el script **no copia** el FD de ningun lado. Lo que hay ahi son dos
piezas sueltas: el nombre del archivo
(`SSCC_Disponibilidad_CSF_<Mes>_20<AA>_<version_fd>.zip`, con `version_fd` = V1 para el Preliminar
y V2 para el Definitivo) y la raiz `ruta_fma_dco`. La ruta completa aparece en el comentario de la
rutina de FMA CPF:

    ...\02 Cálculo indicadores\2021\12. Diciembre\Indicadores Publicar\V1\01 Respuesta\...

de donde sale que la carpeta del periodo es
`<RAIZ>\<AAAA>\<MM>. <Mes>\Indicadores Publicar\<version>`. Eso es lo que se armo.

**`Script/Fd/Indicadores_DCO.py`** (paquete nuevo, mismo patron que los otros: no importa
`nucleo`, solo biblioteca estandar). `nucleo.traer_fd()` lo llama desde el boton **"Traer FD"**,
que cuelga de la fila de la carpeta `FD y FMA/`. Copia lo que encuentra a esa carpeta y, si lo
publicado es el `.zip`, lo descomprime ahi mismo: lo que la etapa FD lee despues es el Excel
`SSCC_Desempeño_*` que viene adentro, y asi queda justo donde `buscar_archivo_sscc_desempeno()` lo
busca.

**Cuatro decisiones que hubo que tomar** (ninguna venia dada, todas estan en el codigo comentadas
y son de una linea si se quiere cambiarlas):

- **Que version bajar.** La ventana no tiene selector Pre/Def, asi que se toma la **mas alta
  publicada** (V2 le gana a V1) y se dice en el log cual uso. La funcion acepta `version` por si
  despues se quiere elegir a mano.
- **Las carpetas de año y mes se buscan comparando por nombre normalizado**, no con una ruta
  literal: las escribe una persona todos los meses, y `"03. Marzo"` y `"3. Marzo"` tienen que ser
  la misma (se probo que lo son).
- **La busqueda del archivo es recursiva** dentro de la carpeta de version, porque el DCO cambia
  de subcarpeta de un mes a otro. Se filtra por prefijo **y** por el año en el nombre, para no
  llevarse un archivo de otro periodo que haya quedado suelto ahi (se probo con uno de febrero de
  2025 puesto a proposito en la misma carpeta: no se copia).
- **Al descomprimir se sacan solo los Excel**, sueltos en la carpeta (sin recrear el arbol del
  zip), y se ignoran las entradas con ruta absoluta o con `..`: un zip no tiene por que poder
  escribir fuera de la carpeta a la que se lo descomprime.

**Verificacion:** un arbol del DCO simulado con las dos versiones publicadas, un zip con un Excel
y un `.txt` adentro, y ruido de otro periodo en la misma carpeta. Se comprobo la resolucion de la
ruta, que elija V2, que se pueda forzar V1, que copie y descomprima, que el `.txt` NO salga, que
el archivo de otro mes NO se copie, que lo que queda lo encuentre despues
`buscar_archivo_sscc_desempeno()`, y los mensajes de error de los dos casos que de verdad van a
pasar (mes todavia sin publicar y servidor sin conectar). **Falta correrlo una vez contra el DCO
real**, que es donde se va a ver si el FD esta en esa carpeta de version o mas adentro con otro
nombre.

---

## 2026-09-12 (4) — Boton "Traer FMA"

Mismo pedido que el del FD, ahora para el FMA. Y **la misma precision, mas fuerte todavia**: en
`entradas_sscc.py` el FMA no se copia de ningun lado, se **construye**, y cada una de las tres sale
de un origen distinto:

| | De donde | Que se le hace |
|---|---|---|
| CPF | reportes diarios del DCO, en el MISMO arbol del que sale el FD (`<version>/01 Respuesta/01 Indices CPF/20AA.MM_Respuesta_CPF/Reporte diario <D>-<M>-<AAAA>/tabla_resumen_<D>_<M>_<AAAA>.xlsx`) | se lee cada hoja menos "Resumen" (una por central), se le pegan Año/Mes/Dia/Hora/Central y se agrupan las columnas de horas |
| CSF | los `csf_20AAMMDD.xlsx` diarios (los del `agc_face`) | concatenacion, sin transformacion |
| CTF | el `CTF_20AAMM.csv` | se le saca la zona horaria a `t0`/`tfin` |

**`Script/Fd/Indices_FMA.py`** (modulo nuevo, al lado de `Indicadores_DCO.py` porque comparten la
raiz de red y el destino). `nucleo.traer_fma()` lo llama desde el boton **"Traer FMA"**. Escribe
las tres con los nombres exactos de `entradas_sscc.py` (`fma_cpf_AAMM.xlsx`, `fma_csf_AAMM.xlsx`,
`fma_cft_AAMM.xlsx` -- "cft" incluido) en `FD y FMA/`, que son justo los que busca
`Script/Subastas/Fma.py` para armar `Subastas!FMA`. **Las dos mitades quedaron probadas juntas**:
lo que escribe este modulo lo lee el otro sin tocar nada, y el FMA CPF de una fila dio el 0,3201
esperado a mano.

**Los botones en la ventana.** Como cada fila del arbol lleva un solo boton, quedaron asi: "Traer
FD" en la fila del `SSCC_Desempeño_*` (que es lo que trae) y "Traer FMA" en la fila de
`fma_cpf_<AAMM>.xlsx`, con las otras dos filas de FMA diciendo en su detalle que las arma ese
mismo boton. Un boton por cosa que produce, sin repetir el mismo tres veces.

**Un error que aparecio en la prueba y vale la pena dejar escrito:** al sacarle la zona horaria al
CTF, la primera version uso `pd.to_datetime(..., utc=True).dt.tz_localize(None)`, que **convierte**
a UTC: `04:00-03:00` terminaba en las 07:00 y eso corria TODAS las horas del CTF (se vio como
horas 8 y 10 donde tenian que ser 5 y 7). Lo correcto es lo que hace el script original -dejar la
hora tal como esta escrita y solo sacar el ofset-, que es lo que ahora hace
`_sacar_zona_horaria()`, contemplando ademas el caso de ofsets mezclados en la misma columna (el
dia del cambio de hora, donde pandas ya no devuelve una columna tz-aware).

De paso, `buscar_archivos_fma()` ahora prefiere el `.xlsx` sobre el `.csv` cuando estan los dos
(el CTF se escribe en los dos formatos): antes ganaba el mas reciente, que es no determinista.

**Otras decisiones:** un dia sin reporte se saltea con aviso en vez de cortar todo (el original
revienta con la excepcion de pandas); si falta el origen de una de las tres, las otras dos se
arman igual y se avisa cual falto; y no se uso `chardet` para la codificacion del CSV de CTF -se
prueban en orden las que de verdad aparecen-, para no sumar una dependencia por eso.

**Verificacion:** un arbol del DCO simulado con reportes diarios de dos dias, cada uno con la hoja
"Resumen" (que se saltea) y dos centrales, con el encabezado en la fila 5 y las 29 columnas
reales; mas los insumos de CSF y CTF en la carpeta del caso. Se comprobo que salen las tres, que
"Resumen" no queda como central, que las horas van de 1 a 24, que los `"-"` quedan en 0, que el
CTF conserva la hora local, y que `cargar_tablas_fma()` lee las tres salidas y da el numero
esperado. **Falta correrlo contra el DCO real**, que es donde se va a ver si los reportes estan
donde dice el script y si el reporte sigue teniendo 29 columnas.

---

## 2026-09-12 (5) — Las rutas reales de los FMA y un boton "Generar" por cada uno

El usuario paso las tres rutas de entrada que faltaban y pidio que **cada FMA tenga su propio
boton "Generar"** en vez del unico "Traer FMA" de la entrada anterior.

**Las tres rutas** (confirmadas por el usuario, ya no inferidas):

| | Origen |
|---|---|
| CPF | `...\Indicadores Publicar\<V1/V2>\01 Respuesta\01 Indices CPF\20AA.MM_Respuesta_CPF\Reporte diario D-M-20AA\tabla_resumen_D_M_20AA.xlsx` (confirma lo que ya estaba) |
| CSF | `\\nas-cen1\D. Transferencias\SCADA\reporte_agc_face_NM10` |
| CTF | `...\Indicadores Publicar\<V1/V2>\01 Respuesta\06 Indices CTF\CTF_<AAAA><MM>.csv` |

La del CPF confirma la que ya se habia deducido del comentario del script. Las otras dos son
nuevas: el **CTF esta en el mismo arbol del DCO pero en otra rama** (`06 Indices CTF` en vez de
`01 Indices CPF`), y el **CSF no esta en el DCO en absoluto** -vive en otro servidor, en una
carpeta donde estan TODOS los meses juntos-.

**Lo que cambio en el codigo:**

- `SUBCARPETAS_CPF` y `SUBCARPETAS_CTF`: ahora se baja por los nombres reales en vez de buscar a
  ciegas. Se mantiene la busqueda recursiva **como respaldo** por si el DCO cambia el anidamiento:
  primero la ruta que dio el usuario, y si ahi no esta, se busca desde la carpeta de version.
- `traer_agc_face()`: copia a `FD y FMA/agcface/` **solo los archivos del mes** (en la carpeta de
  red estan todos), salteando los que ya estan al dia. El nombre de la subcarpeta es `agcface`,
  sin guion bajo, tal cual lo escribio el usuario -ojo, el script original usaba `agc_face`-.
- El nombre de los reportes del AGC en esa carpeta de red no lo vimos nunca, asi que se prueban
  dos criterios en orden: primero `csf_<AAAAMMDD>` (el del script original) y, si en todo el mes
  no aparece ninguno, cualquier Excel cuyo nombre **contenga** `<AAAAMMDD>`. El log dice con cual
  de los dos los encontro. **Es lo unico de esta entrada que puede necesitar un ajuste al correrlo
  contra la carpeta real.**
- `traer_fma()` paso a ser **`generar_fma(..., tipos=...)`**, que arma solo las pedidas. Los tres
  botones "Generar" del arbol mandan un tipo cada uno. Consecuencia util: **el CSF no necesita que
  el DCO tenga el mes publicado** (su origen es otro servidor), asi que su boton anda igual aunque
  todavia no haya indicadores; se probo explicitamente apuntando la raiz del DCO a una carpeta
  inexistente.
- El CTF ademas se **copia a la carpeta del caso** antes de usarlo, para que quede registrado con
  que archivo se armo la salida (igual que se hace con los Access de subastas y con el FD).

**Verificacion:** un arbol del DCO simulado con las **dos ramas reales** (`01 Indices CPF` y
`06 Indices CTF`) y una carpeta del SCADA con archivos de junio, julio y agosto mezclados. Se
genero **de a un tipo por vez**, como lo van a hacer los botones, y se comprobo: que el CPF
encuentre los reportes por la ruta nombrada, que a `agcface/` lleguen **solo los de julio** (no
junio ni agosto), que el CTF salga de `06 Indices CTF` conservando la hora local, que las tres
salidas las lea despues `cargar_tablas_fma()` dando el 0,3201 esperado, y que el CSF funcione con
el DCO caido. **Falta correrlo contra las carpetas reales**, sobre todo por el nombre de los
archivos del AGC.

---

## 2026-09-12 (6) — La version del DCO es la mas alta QUE TENGA EL ARCHIVO

Correccion del usuario sobre lo de la entrada anterior: no alcanza con quedarse con la carpeta de
version mas alta, porque **puede existir la carpeta y no estar adentro el documento que se busca**
(recien creada, a medio subir, o esa version no incluye esa entrega). Tiene que ser la mas alta
**que tenga disponible el archivo**.

`Indicadores_DCO.buscar_en_versiones(carpeta_publicacion, buscar, ...)` recorre las versiones **de
mayor a menor** y devuelve la primera en la que la funcion `buscar` encuentre algo, junto con la
lista de las que reviso (para poder decirlo en el error). Los tres usos pasan por ahi:

- **FD**: busca los `SSCC_Disponibilidad_CSF*` / `SSCC_Desempeño*` del año.
- **CPF** (`buscar_reportes_cpf`): no le alcanza con que exista la carpeta `*Respuesta_CPF*` —
  exige que tenga adentro **al menos un `tabla_resumen` del periodo**. Ese "al menos uno" es
  justo el caso que planteo el usuario.
- **CTF** (`buscar_ctf`): busca el `CTF_<AAAA><MM>.csv` bajo `01 Respuesta/06 Indices CTF`.

Consecuencia de diseño: **cada tipo elige su version por separado**. Puede pasar perfectamente que
el CPF salga de V1 y el CTF de V2, asi que `generar_fma()` ya no devuelve una carpeta de version
sino un **dict por tipo**, y el log de cierre dice de donde salio cada uno. El log tambien avisa
cuando bajo de version ("se usa V1: en V3, V2 no estaba el archivo"), que es informacion que el
usuario necesita ver: si esperaba la definitiva y salio la preliminar, tiene que enterarse.

**Verificacion:** un arbol del DCO con tres versiones armado a proposito para esto — `V3` existe
pero esta **vacia**, `V2` tiene la carpeta `Respuesta_CPF` **sin reportes adentro** y si tiene el
CTF, y `V1` tiene los reportes de CPF y el FD. Resultado: el FD baja a V1, el CPF baja a V1
(salteando la carpeta vacia de V2, que es el caso fino), el CTF se queda en V2, y forzar una
version que no lo tiene da un error que nombra las versiones revisadas.

---

## 2026-09-12 (7) — El nombre de los reportes del AGC, confirmado

El usuario confirmo el formato: **`csf_20260301`**, o sea `csf_<AAAA><MM><DD>` — exactamente el
que espera el script original.

Con eso **se saco el segundo criterio** que se habia dejado en la entrada anterior ("cualquier
Excel cuyo nombre contenga la fecha"), que era una suposicion mientras no supieramos el nombre.
Queda solo el criterio confirmado, que ademas es mas seguro: un archivo que apenas contenga la
fecha en el medio del nombre ya no se cuela. Tambien se saco `PLANTILLA_FECHA_DIARIA`, que solo
existia para ese respaldo, y el mensaje de error ahora dice que nombre se esta buscando
(`'csf_20260301' y siguientes`), que es lo util si algun mes no aparece nada.

**Verificacion:** una carpeta del SCADA con cinco archivos a proposito — dos de marzo con el
nombre real, uno de abril, uno que **contiene** la fecha pero no empieza con `csf_`
(`reporte_20260303.xlsx`) y uno con sufijo despues de la fecha (`csf_20260304_v2.xlsx`). Se copian
los tres de marzo que empiezan con `csf_` (el del sufijo incluido), no se copia el de abril ni el
que solo contenia la fecha, y el `fma_csf` resultante tiene las 72 filas de los tres dias.

---

## 2026-09-12 (8) — La subcarpeta del FD dentro del arbol del DCO

El usuario paso la ruta que faltaba: los **factores de desempeño** (el FD) estan en

    <version>\04 Desempeño para transferencias

Hasta ahora el boton "Traer FD" los buscaba **recursivamente** desde la carpeta de version, que
funcionaba pero recorria todo el arbol publicado del mes -que tiene adentro los reportes diarios
de CPF, o sea cientos de carpetas- para encontrar un archivo que esta en una sola. Ahora se busca
primero en la subcarpeta nombrada (`SUBCARPETAS_FD`) y la busqueda recursiva queda solo como
respaldo, mismo criterio que ya se habia usado para el CPF y el CTF.

Se agrego algo util para el unico caso que puede fallar: si en ninguna version aparece un archivo
con los nombres conocidos (`SSCC_Disponibilidad_CSF*` / `SSCC_Desempeño*`), el error **lista lo que
si hay** en esa carpeta, version por version. Si algun mes le cambian el nombre al archivo, se ve
de una y se corrige el patron sin tener que ir a mirar el servidor.

`bajar_por_subcarpetas()` se mudo de `Indices_FMA` a `Indicadores_DCO` (lo usan los dos modulos, y
el segundo es el de mas abajo); en `Indices_FMA` quedo reexportado para no tocar sus llamados.

**Verificacion:** un arbol con `V2` que tiene la carpeta `04 Desempeño para transferencias` pero
**vacia** y `V1` que si tiene el zip. Baja a V1 (la version mas alta que TIENE el archivo, como se
corrigio en la entrada anterior), lo copia, lo descomprime y el Excel queda donde la etapa FD lo
busca. Y renombrando el archivo a algo que no matchea, el error muestra
`V1: Factores_desempeno_agosto.zip`, que es exactamente el dato que haria falta para corregirlo.

---

## 2026-09-12 (9) — FD y Vector de Participación CSF: se cierran los dos pendientes

Con el documento de trazabilidad de FD (`docs/Trazabilidad_FD_a_DB_Y_planilla3.md`) se cerraron
**los dos** pendientes que quedaban de la hoja `Subastas`, porque los dos salen del mismo archivo,
el `SSCC_Desempeño_*` que ya trae el boton "Traer FD":

- **`Subastas!FD`** (columna `P`, antes `DB!Y`), y
- el **Vector de Participación CSF** (antes `DB!AC`), que multiplica al FMA de las filas CSF y era
  el unico supuesto que podia dar un numero distinto del de la planilla sin avisar.

**`Script/Fd/Desempeno_Horario.py`** (modulo nuevo) normaliza las tres hojas horarias:

| Hoja | Columnas | El FD es |
|---|---|---|
| `CPF Horario` | B:J | `I` (Fd_CPF) |
| `CSF Horario` | B:H | `H` (Fd_CSF) |
| `CTF Horario` | B:I | `I` (Fd_CTF) |

Encabezados en la fila 11 y datos desde la 12, que es **el mismo criterio que ya usaba
`nucleo.construir_fd()`** para armar la hoja `FD` del consolidado desde las dos primeras (la
tercera, `CTF Horario`, no la leia nadie hasta ahora). Se dejaron las dos lecturas separadas
a proposito: arman cosas distintas y la de `construir_fd` ademas filtra por BESS/SAE.

**Tres detalles del documento que no son deducibles mirando el archivo:**

- la `Hora` de estas hojas va de **0 a 23**, asi que `Hora_Mes = (dia-1)*24 + hora + 1`. Ese "+1"
  es lo que la deja en la misma escala 1..24 por dia que usa `Subastas` — sin el, el cruce entero
  se corre una hora;
- **CPF prueba una segunda nomenclatura**: si no encuentra la unidad, intercambia el sufijo
  `TG` <-> `TV` y busca de nuevo. CSF y CTF buscan una sola vez (asi es la formula original, y asi
  quedo: se probo que CSF NO cae a la alternativa);
- el **Indicador de Participación CSF** es 0 solo si la unidad figura como `"No Participó"` **y**
  su alternativa TG/TV tampoco participo. No alcanza con mirar la propia fila.

Y una que importa aunque parezca menor (§25 del documento): **el FD no se recalcula** a partir de
las respuestas, se toma tal cual viene. Puede venir `Respuesta = "No Participó"` con `FD = 1`, y
asi tiene que quedar.

**La nomenclatura** (`Configuración` -> unidad del archivo de desempeño) NO necesito un bloque
nuevo en el `Diccionario`: es el bloque **`FD`** que esa hoja ya tenia, el mismo que usa
`Calculo E Costos!AM:AR`. Se reusa `construir_dic_bloque_diccionario()` con respaldo a
`construir_dic_mapeo_diccionario()` (columnas A:B).

**Una diferencia deliberada con la planilla:** cuando la busqueda no encuentra nada, la formula
original escribe el texto `"ERRORCPF"` / `"ERRORCSF"` / `"ERRORCTF"` en la celda. Aca la columna
queda **vacia** y el log dice cuantas filas fueron, por familia: meter texto en una columna
numerica rompe cualquier cuenta posterior. Para el Vector de Participación, si la fila no aparece
se usa **1** (`VECTOR_PARTICIPACION_CSF_SIN_DATO`) y se avisa: la formula original ahi daria #N/A,
y dejar el FMA en su valor base es mas prudente que ponerlo en 0, que seria no pagar.

**Verificación:** un `SSCC_Desempeño_*` sintetico con las tres hojas en su layout real (columna A
vacia, encabezados en la fila 11), una unidad que solo existe como `TV` para probar el salto
`TG`<->`TV`, y una central con `"No Participó"`. Se comprobo: las tres tablas toman la columna de
FD que corresponde, `Hora_Mes` da 1 para el dia 1 hora 0 y 25 para el dia 2 hora 0, el CPF
encuentra por la alternativa y el CSF **no**, la columna FD sale por familia y la hora inexistente
queda vacia, y el FMA de la central que no participo queda en 0 mientras la que si participo
conserva su valor base. Ademas, un caso end-to-end que escribe `Consolidado_entradas.xlsx` con las
seis filas completas: `FD` con dato en todas y `FMA` = 0,3201 / 0,5 / 0 segun corresponda.
**Falta compararlo contra un `DB!Y` y un `DB!AC` reales** (§30 del documento).

---

## Sesión 2026-09-14 — alertas para cruces que antes fallaban en silencio

- Se agregó un diagnóstico común que agrupa y nombra centrales sin barra,
  Pmax, capacidad o eficiencia en `Resumen BESS`, incluyendo también valores
  existentes pero vacíos. El aviso aclara que los resultados dependientes
  pueden terminar vacíos o en cero.
- `Calculo E Costos` ahora marca explícitamente como `[AVISO]` las filas sin
  CMg y reporta centrales que no aparecen en `Diccionario!A:B`, además de las
  claves CPF/CSF homologadas que no existen en FD y que se completan con cero.
- `Calculo RE545` ahora alerta por barra, CMg, CMg Promedio, capacidad y
  eficiencia faltantes. Se conserva el resultado compatible con la planilla;
  cambia la visibilidad del problema, no la fórmula.
- Se agregaron pruebas unitarias para el agrupamiento de alertas y para los
  dos caminos de FD faltante (vacío por diccionario y cero por clave FD).

---

## Sesión 2026-09-14 (segunda pasada) — los cruces que quedaron sin aviso

Revisión del commit anterior (`Alertar cruces faltantes antes de completar con
cero`). Lo que hacía está bien y los dos tests pasan; lo que sigue son los
huecos que quedaron y cómo se cerraron.

- **`tests/` no era importable**: `python -m unittest discover` desde la raíz
  devolvía `Ran 0 tests ... OK` — un falso verde, justo en el commit que iba
  sobre errores silenciosos. Se agregó `tests/__init__.py`.
- **Pmax faltante solo se avisaba en `Calculo E Costos`**. `Calculo RE545` usa
  el mismo `dic_factor` en `calcular_componentes_re545()` (BN): sin Pmax, BN
  queda vacío y `BQ = BS + BN` lo pasa a 0 con `fillna(0.0)`. Ahora avisa, y el
  aviso va al principio de la función para que salga aunque algo más adelante
  falle.
- **Pmax presente pero en 0** (o no numérico) deja `AE`/`AF` vacías en
  `calcular_ae_af()` y no lo cubría `_avisar_claves_sin_mapeo()`, que solo mira
  ausente/vacío. Aviso propio con las centrales afectadas.
- **Prorrata SSCC** (`calcular_prorratas()`, AG/AH): sin match, 0. Se distingue
  el caso legítimo (una hora suelta sin SSCC → aviso por filas) del que no lo es
  (una central sin **ninguna** hora en la prorrata → la homologación contra
  `Subastas!Configuración` no está cruzando y se cae todo el prorrateo de SSCC
  de esa central).
- **Reservas de RE545** (`calcular_reservas_re545()`): un SUMIFS sin
  coincidencias da 0 y eso es correcto hora a hora, pero una central que no
  aparece en ninguna clave de `Subastas` se queda con las 18 reservas y `AU` en
  0 — se paga como si no hubiera tenido reservas. Aviso por central.
- **Rendimiento**: `_avisar_claves_sin_mapeo()` llamaba a `normalizar()`
  (unicodedata + regex) una vez por fila, o sea decenas de miles de veces por
  aviso para unas pocas centrales distintas. Ahora deduplica antes de
  normalizar.
- **README**: decía que se avisa por "central sin propietario"; ese aviso no
  existe. Se corrigió la lista y se documentó cómo correr las pruebas.

Queda a la vista, sin tocar (son agregaciones internas, no homologaciones):
los `dic_bc` / `dic_bf` / `dic_bg` de `calcular_componentes_re545()` usan
`.get(clave, 0.0)`; si una central+ventana faltara ahí sería una inconsistencia
interna del propio cálculo, no un cruce contra un archivo de entrada.

---

## Sesión 2026-09-14 (tercera pasada) — `nucleo.py` pasa a ser un paquete

`Script/__init__.py` venía diciendo hace meses que la idea era "ir sacando de
`nucleo.py` un módulo por etapa, como ya se hizo con `Cmg/`". Se hizo: el
archivo de 8.360 líneas y 193 símbolos es ahora `Script/nucleo/`, 27 módulos.

**Qué se movió.** Nada de lógica. El corte fue por bloques de líneas, así que
cada función viajó con sus comentarios de sección y de encabezado intactos. Se
verificó comparando el AST de los 193 símbolos antes y después: los únicos seis
que cambian son los que se tocaron a propósito (ver más abajo).

**La fachada.** `nucleo/__init__.py` re-exporta todo con un `__all__` de 205
nombres — los de guion bajo incluidos, porque las pruebas los usan. Ni
`Balance_BESS.py` (que usa 20 nombres de `nucleo`) ni las pruebas cambiaron una
línea.

**Sin ciclos.** Los imports van en una sola dirección: `parametros`/`utiles`
hacia las etapas, y las etapas hacia `proceso`. Para lograrlo hubo que sacar
dos cosas de donde estaban:

- `_texto_seguro`, `_tiene_valor`, `_es_numero`, `_valor_clave`,
  `_entero_a_texto`, `_normaliza_valor_vba` y `_columna_clave_vba` vivían
  dentro de la sección "Ofertas SSCC" y de la etapa 2 de E Costos, pero las
  usan cinco o seis etapas: ahora están en `utiles.py`.
- `calcular_l`, `calcular_m` y `calcular_n_o` son las MISMAS para las dos hojas
  de cálculo. Estaban en la etapa 2 de E Costos, así que RE545 tenía que
  importar de E Costos para calcular sus propias columnas — una dependencia
  falsa. Ahora son `columnas_compartidas.py`.
- `SECCIONES_CONSOLIDADO`/`SECCIONES_PAGOS` se movieron a `estructura.py`, que
  es quien las recorre (`proceso.py` las usaba solo de paso).
- `externos.py` concentra el `try/except` que importa los paquetes hermanos
  (`Cmg/`, `Fd/`, `Medidas/`, `Subastas/`): estaba escrito una vez y ahora lo
  usan siete módulos sin repetirlo.

**Redundancia eliminada.** `construir_mapa_barra()` y
`construir_dic_resumen_factor()` repetían, cada una, el buscador de columna y
el bucle `iterrows()` que `_mapa_resumen_bess_por_nombre()` ya hacía para
capacidad y eficiencia. Los cuatro diccionarios de "Resumen BESS" pasan ahora
por el mismo helper, con `_columna_resumen_bess()` / `_exigir_columna()` para
la búsqueda y un conversor por parámetro (la barra es texto, el resto números).
El error de columna faltante ahora **nombra cuál falta** en vez de listar las
tres juntas. `iterrows()` se reemplazó por `zip()` de las dos columnas.
Equivalencia comprobada contra la implementación vieja (misma salida en el caso
normal y con las columnas en orden invertido) y fijada en
`tests/test_diccionarios_resumen.py`.

**Limpieza menor** que salió de pasar pyflakes por todo: dos f-strings sin
placeholders en `estructura.py`, la variable muerta `descartadas` en
`extraer_soc()`, y un `import re` sin uso en `Script/Fd/Indices_FMA.py`.
pyflakes queda limpio sobre todo el repo.

**Cómo verificar que esto no rompió nada** (por si hay que repetirlo):

    python -m py_compile Balance_BESS.py Script/nucleo/*.py Script/*/*.py
    python -m unittest discover     # 14 pruebas

y, dentro de Python, que `dir(nucleo)` siga teniendo los mismos nombres que
antes y que los 20 `nucleo.<algo>` de `Balance_BESS.py` resuelvan.

**Pendiente, a la vista:** `proceso.py` importa de 17 módulos. Es lo esperable
en un orquestador, pero si crece más conviene partirlo en
`proceso_consolidado.py` / `proceso_pagos.py`, que son dos caminos
independientes que hoy solo comparten el archivo.

---

## Sesión 2026-09-14 (cuarta pasada) — las claves de las APIs salen del código

Pedido del usuario: las dos `user_key` (PRMTE y Generación real) van a
`config.json`, en una sección que **no depende del usuario** — el valor es el
mismo para todo el equipo.

**Lo que estaba mal antes** (y que este cambio corrige de paso): había **una
sola** constante `USER_KEY` en `Script/Medidas/comun.py`. La sesión que la
unificó lo hizo creyendo que las dos APIs pedían la misma clave ("antes estaba
repetida en dos archivos, y con valores distintos" — los valores distintos eran
lo correcto, no el error). El usuario confirmó ahora que **son distintas**:
`prmte` es la de `medidas.coordinador.cl` y `generacion_real` la de
`operacion.coordinador.cl`.

**Cómo quedó.** `Script/config.py` es ahora el único módulo que toca
`config.json`. El archivo tiene dos clases de sección:

- `"<hostname>_<usuario>"` — carpeta base y AAMM recordados, por PC/usuario.
- `"claves_api"` — compartida, con las dos claves. Nombre reservado.

`Balance_BESS.py` dejó de leer y escribir el JSON a mano: sus `leer_config()` /
`guardar_config()` ahora delegan en `config.seccion()` /
`config.actualizar_seccion()`, que mezclan sin pisar el resto del archivo. O
sea: guardar la carpeta base **no puede** borrar las claves (hay una prueba que
lo fija).

`comun.leer_clave_api(cual)` traduce `ErrorConfig` a `ErrorMedidas`, que es lo
que el resto de Medidas ya sabe convertir en `ErrorEntrada` para la ventana.
La clave se lee **en el momento de usarla**, no al importar: así se puede
completar el `config.json` con el programa ya abierto.

**El error cuando falta** trae la ruta absoluta del archivo y el JSON exacto
para pegar, y aclara cuál clave es de cuál API. Está fijado en las pruebas
(`tests/test_config_claves.py`, 7 casos: cada clave por separado, archivo
ausente, JSON roto, el `PEGAR_AQUI_LA_CLAVE` del ejemplo sin reemplazar, una
puesta y la otra no, y el que las secciones no se pisan entre sí).

**`config.ejemplo.json`** se versiona (no tiene ninguna clave adentro) y es lo
que hay que copiar como `config.json`. `config.json` sigue en `.gitignore`.

**Consecuencia buscada:** el repositorio ya no tiene ni un lugar donde poner
credenciales. La nota de METODOLOGIA §5 que decía "queda versionada, así que el
repositorio no puede volverse público sin rotarla antes" quedó sin efecto. Se
revisó el historial completo (`git log --all -p` buscando cualquier
`user_key`/`api_key` con un literal de 6+ caracteres): **nunca se commiteó una
clave real** — `USER_KEY` siempre estuvo en `""`. Así que no hay nada que rotar
por este motivo. Si en algún momento se hubiera commiteado una, sacarla del
código no la saca del historial y habría que rotarla igual.

---

## Sesión 2026-09-14 (quinta pasada) — el registro de alertas, la conciliación y el manifiesto

El usuario trajo un catálogo de controles para el traspaso (ahora en
`docs/Alertas_y_Controles_Traspaso_Python_BESS.md`). Se revisó contra el código
y se implementó la parte de la Fase 1 con mejor relación costo/beneficio.

**Lo que el catálogo detectó y estaba mal:**

- **`Pagos_BESS.xlsx` no tenía hoja de log.** Todos los `[AVISO]` de la etapa de
  cálculo —FD, prorrata, reservas, Pmax, CMg: los que tocan plata— salían solo a
  la caja de texto de la ventana, que no se guarda en ningún lado.
- **`_avisar_claves_sin_mapeo()` mostraba 15 faltantes y perdía el resto**, que
  es literalmente lo que `FD-005` del catálogo prohíbe.
- **No existía la conservación de energía** (`TRA-001…009`), el control más
  barato y más potente que hay: el reparto por `Ventana_No_Completa` es
  justamente donde una fila se puede perder.
- **No había estado de corrida**: todo era "aviso" plano, sin id ni severidad.

**Lo que se hizo:**

- `nucleo/alertas.py` — `Alerta` (id, severidad, etapa, central, clave, acción,
  origen del control) y `Registro`, que junta las alertas de una corrida y
  calcula su estado con las reglas de la sección 21 del catálogo (`APROBADA`
  solo sin CRÍTICAS ni ALTAS). El truco para no tocar 10 firmas: **un `Registro`
  ES un `registrar`** — se llama como `print` y además sabe guardar. `anotar()`
  funciona con los dos, así que las pruebas y los scripts sueltos siguen andando
  sin armar una corrida.
- `nucleo/conciliacion.py` — `Medidores = E Costos + RE545`, con tolerancia
  **escrita** (relativa `1e-9`, piso absoluto `1e-6`) y las dos guardadas en el
  libro junto con la diferencia observada. Detecta fila perdida (`TRA-007`),
  energía en la hoja equivocada (`TRA-005`/`TRA-006`) y filas de más o de menos
  (`TRA-001`). Ojo: **concilia contra `df_re545_base`**, no contra `df_re545`,
  que ya pasó por `renombrar_calculo_re545()` y no tiene `Energia_Positiva`.
- `nucleo/manifiesto.py` — nombre, ruta, tamaño, fecha y `sha256` de cada archivo
  que alimentó la corrida. Sin esto, `APROBADA` no es reproducible.
- Hojas **`Alertas`** y **`Ejecucion`** en `Pagos_BESS.xlsx`. La regla de volumen
  quedó definida: detalle completo al archivo **sin tope**, resumen con 15
  ejemplos a la pantalla.
- Ids en todos los cruces que ya avisaban: `MAE-001..005` (barra, Pmax, Pmax=0,
  capacidad, eficiencia), `CMG-004`, `FD-005`, `DIC-001`, `PRO-001/002`,
  `SUB-011`, y `PAG-001` (hoja del libro de pagos que quedó vacía).
- `PER-001` en la etapa de pagos: si la hoja `Medidores` del consolidado trae más
  de un mes, el libro quedó mezclado entre corridas y es CRÍTICA.

**Una consecuencia que conviene entender antes de que asuste:** una corrida
parcial (solo `Calculo RE545`) sobre un libro que no existía deja la otra hoja
vacía → `PAG-001` → `NO APROBADA`. Es correcto: el libro tiene una hoja de pagos
vacía. Por eso `Ejecucion` escribe siempre `hojas_recalculadas`.

**Pendiente, anotado en las secciones 25-27 del catálogo:** unificar el `Log` del
consolidado con estas hojas; escribir un libro de diagnóstico cuando la corrida
muere por `ErrorEntrada` (hoy `FALLIDA` no llega a ningún archivo); el sello de
período por hoja (`CTX-001`); la regla de la hora repetida del cambio de horario
(`DST-001`); los controles de unidades (`UNI-001`) y de supuestos hardcodeados
(`SUP-001`).

33 pruebas, incluida una que corre `generar_pagos_bess()` de punta a punta sobre
un caso sintético y verifica que el libro salga con las dos hojas nuevas.


## Sesión 2026-09-14 (sexta pasada) — PRORRATA_RETIROS y Resumen

Se cerró la asignación económica por empresa. El caso ahora reconoce la carpeta
`Prorrata retiros/` y el archivo `Prorrata_Retiros_AAMM_pre/def.xlsx`; usa
exclusivamente `Prorrata 15min`, sin reconstruir la prorrata desde las hojas
mensual u horaria.

Se agregó `nucleo/prorrata_retiros.py`, que valida tipos, vacíos, negativos,
duplicados y suma uno por cuarto (`RET-001`, `RET-004..007`), cruza la
compensación de `Calculo E Costos` y `Calculo RE545`, calcula `Pago =
Compensación × Prorrata` y verifica conservación por cuarto y mensual
(`RET-002/003/008/009`). `Pagos_BESS.xlsx` recibe las hojas
`PRORRATA_RETIROS` (detalle más consolidado mensual) y `Resumen` (`RECIBE`,
`PAGA`, `NETO`). Las cuatro hojas de negocio conservan el mismo comportamiento
de actualización independiente que ya tenían las dos hojas de cálculo.

La ventana muestra **Traer prorrata** en la fila de `PRORRATA_RETIROS` y
**Asignar pagos** en `Resumen`. Se añadieron cuatro pruebas unitarias; la suite
completa quedó en 37 pruebas.

---

## 2026-09-14 — Ocho pedidos del usuario sobre la corrida real

El usuario corrió el programa de punta a punta por primera vez sobre un
caso real y mandó la lista de lo que anduvo y lo que no. Esta sesión
resuelve los siete puntos que pedían un cambio de código.

### 1. La planilla 3 se fue del programa

`3_REMUNERACIÓN_SUBASTAS_E_ID_*` era el respaldo de la hoja `Subastas`
para los casos que todavía no tenían los Access copiados. El usuario
confirmó que **ya no se usa**. Se sacó la fila del diagrama de la ventana,
el camino de respaldo de `generar_consolidado()` (ahora, sin Access del
período, se corta con un error que dice qué botón apretar) y todo lo que
colgaba de eso: `construir_subastas()`, `buscar_archivo_subastas()`,
`PATRON_NOMBRE_SUBASTAS`, `HOJA_SUBASTAS_ORIGEN`.

### 2. FMA CPF: 6 minutos que eran el mismo árbol recorrido 60 veces

Reporte del usuario: *"se demora más de 6 minutos en correr, lo tuve que
parar. Debe tener algún loop"*. No era un loop infinito.
`buscar_tabla_resumen()` hacía un `rglob("*")` COMPLETO de la carpeta de
respuesta del DCO **cada vez que se la llamaba**, y se la llama una vez
por día del mes: primero desde `buscar_reportes_cpf()` (hasta 31 veces
por cada versión del DCO que se revise) y después otras 31 desde
`construir_fma_cpf()`. Sobre una unidad de red, 60-120 recorridas
completas del árbol.

Ahora el árbol se recorre **una vez por carpeta** (`_indice_excels()`,
`os.walk` en vez de `rglob` para no pagar un `stat` por entrada) y las 62
búsquedas se resuelven contra esa lista en memoria. El caché se vacía al
empezar cada `generar_fma()`, para que dos apretadas seguidas del botón no
se pisen si el usuario copió archivos en el medio.
`buscar_carpeta_respuesta_cpf()` también pasó a `os.walk`, con corte
apenas encuentra la carpeta.

### 3. El `Diccionario` nuevo (y las diferencias de FMA CPF y CSF)

El usuario adjuntó `Centrales_Propuesta_de_mejora.xlsx` con un formato
nuevo para la hoja `Diccionario`: **una sola tabla** con encabezados
`Balance_BESS | FD | Subastas | Ofertas | FMA_CPF`, en vez de las varias
tablas sueltas puestas lado a lado y separadas por columnas vacías. Su
diagnóstico era correcto: el formato viejo no tenía **dónde** poner la
nomenclatura de FMA CPF (el bloque "FMA CPF" nunca existió), así que
`construir_dic_bloque_diccionario()` devolvía `{}`, el FMA de las filas
CPF se buscaba con la `Configuración` tal cual y no encontraba nada.

Se aceptan **los dos formatos** (`encabezado_diccionario()` detecta cuál
es; `filas_diccionario()` y `mapa_diccionario()` dan acceso por nombre de
columna). Con el nuevo, además, las homologaciones de FD y de FMA CPF se
buscan por el nombre de **Subastas** y no por el canónico — que es la
segunda mitad del problema: la `Configuración` que trae el Access para
Tocopilla es `BAT_TOCOPILLA`, y contra un diccionario con clave
`SAE-TOCOPILLA` nunca iba a cruzar. Medido contra el
`Consolidado_entradas.xlsx` real que mandó el usuario: la nomenclatura de
FMA CPF pasó de homologar **0 de 9** `Configuración` a **7 de 9** (las dos
que faltan son las que la propuesta dejó con la celda `FMA_CPF` vacía).

Lo que este cambio **NO** explica es el reporte de CSF: en ese mismo
archivo las 9 `Configuración` ya cruzaban 9/9 contra el bloque `FD` del
`Diccionario` viejo, así que la homologación de la unidad no era el
problema ahí. Queda como pendiente, con el Vector de Participación CSF
como sospechoso.

Las cuatro lecturas de la hoja (`construir_homologacion`,
`construir_dic_mapeo_diccionario`, `_mapas_homologacion_fge`,
`construir_dic_bloque_diccionario`) se verificaron una por una contra
`docs/Centrales_real.xlsx` (formato viejo) y contra la propuesta (formato
nuevo): dan lo mismo para las centrales que ya funcionaban.

**Dos cosas de la propuesta quedaron como pendiente**, no se tocaron
porque son datos del usuario: el `FMA_CPF` de Andes 3 y Andes 4 está
cruzado, y Nuevo Quillagua 2 y Víctor Jara no tienen `FMA_CPF`.

### 4. `Subastas` vuelve al orden del origen

*"Al final que no esté ordenado por hora_mes, mala mía yo lo pedí pero
no."* `_ordenar_subastas_por_hora_mes()` quedó como el único lugar donde
se decide el orden de esa hoja (hoy, un `reset_index` y nada más), en vez
de borrar los llamados: ninguna columna de más abajo depende del orden de
las filas (todas cruzan por clave), así que si mañana hay que volver a
ordenar se cambia una función y no cinco llamados.

### 5. `Medidores` ya no depende de Ofertas SSCC

*"Para construir Medidas se leen las ofertas, me gustaría sacar lo de
ofertas de esa hoja y dejarlas en la hoja de ofertas."* Hecho, y la
dependencia quedó **dada vuelta**: ahora `Ofertas SSCC` necesita
`Medidores` (de ahí salen las centrales y las ventanas) y no al revés.

- La hoja `Medidores` pasó de `A:U` a `A:Q + U`: R
  (`Oferta_Completa_Dia`), S (`Indicador_Ventana_Oferta`) y T
  (`Ventana_No_Completa`) ya no se escriben.
- Las dos tablas de las que se derivan esas tres columnas ya estaban en la
  hoja `Ofertas SSCC`; no hizo falta agregar ninguna.
  `completar_ofertas_en_medidores()` las reconstruye en memoria cuando
  hacen falta, que es en `generar_pagos_bess()`: **T es la que reparte
  cada fila entre `Calculo E Costos` y `Calculo RE545`**, así que sin ella
  no hay cálculo posible.
- `leer_ofertas_sscc_consolidado()` lee las dos tablas ubicándolas por su
  título, no por una posición fija de columna.
- Consecuencia práctica: el botón **Actualizar** de `Medidores` ya no abre
  el archivo `*OfertasSSCC*` ni lo exige.

### 6. `Calculo E Costos` toma el FD del consolidado

*"Ecostos: se leen los sscc_desempeño, ¿no debería apuntar al consolidado
de entradas?"* Sí. `AM:AR` se armaba releyendo el `SSCC_Desempeño_*`, lo
que significaba que la hoja `FD` del consolidado y el FD que usaba E
Costos podían no ser el mismo dato (bastaba con dejar un archivo más
nuevo en la carpeta después de generar el consolidado). Ahora sale de la
hoja ya generada (`leer_fd_consolidado()`), igual que `Medidores` y
`Subastas`: el consolidado es la única foto de las entradas.

### 7. El `KeyError: 'Energia_Positiva'` y el archivo que no se guardaba

Dos bugs en el mismo reporte.

**El KeyError.** `completar_calculo_e_costos_grupos()` devolvía la hoja
**ya renombrada** a los nombres del Excel, así que cuando
`conciliar_energia()` pedía `Energia_Positiva` esa columna se llamaba
"Descarga kWh". Y como `NOMBRES_CALCULO_E_COSTOS` tiene nombres repetidos
a propósito (AG:AL y AM:AR comparten los seis CPF/CSF/CTF, y "Total" es U
y AX), pandas ni siquiera avisaba "columna renombrada": tiraba un
`KeyError` pelado desde `_get_loc_duplicates`. RE545 ya tenía resuelto
esto (`renombrar_calculo_re545()` aparte, y `df_re545_base` con los
nombres internos); E Costos no. Se le dio la misma forma
(`renombrar_calculo_e_costos()` + `df_ecostos_base`), y `_energia_total()`
ahora explica el problema en vez de tirar el `KeyError` a secas.

**El archivo que no se guardaba.** *"Además no se guarda nada de lo
progresado como para revisar."* La conciliación corre justo antes de
escribir, así que cualquier excepción ahí se llevaba puesto todo lo
calculado. Ahora va dentro de un `try`: si revienta, queda una alerta
`TRA-010` (crítica) y el libro **se escribe igual**. Lo único que se
pierde es la conciliación.

### Verificación

- `python -m py_compile` sobre todo y `python -m unittest discover`: **49
  pruebas** (eran 37), todas verdes, sin avisos de `pyflakes`.
- La prueba de punta a punta `PagosBessEndToEndTest` **dejó de saltearse**:
  antes el caso sintético no alcanzaba y el test se auto-skipeaba (un
  verde que no probaba nada). Ahora corre de verdad y se le agregó un
  segundo caso con las **dos** hojas juntas, que es exactamente el camino
  donde se rompía la conciliación — sin el arreglo, ese test falla.
- `tests/test_hojas_del_consolidado.py` (nuevo): los dos formatos del
  `Diccionario` lado a lado, el ida y vuelta de las hojas `FD` y
  `Ofertas SSCC`, R/S/T reconstruidas, y el mensaje de error de la
  conciliación.
- **Contra el `Consolidado_entradas.xlsx` real que mandó el usuario**:
  `leer_fd_consolidado()` devuelve los dos bloques (6.696 filas cada uno) y
  `leer_ofertas_sscc_consolidado()` las dos tablas (310 y 288 filas). Y lo
  más importante: `completar_ofertas_en_medidores()` reproduce
  **exactamente** las columnas R, S y T que ese archivo ya tiene escritas
  en `Medidores` — cero filas distintas en las tres.
- El índice de carpetas del FMA CPF se probó con un árbol sintético:
  31 búsquedas, **1** `os.walk`.

Lo que NO se probó: nada de esto se corrió todavía contra el caso real del
usuario. En particular, el número real de la mejora del FMA CPF y si con
el `Diccionario` nuevo desaparecen del todo las diferencias de CSF.

---

## 2026-09-14 (2) — La unidad de la generación real y las 2.232 alertas FD-005

Segunda tanda de la misma corrida real. Dos correcciones, y las dos
resultaron ser otra cosa de lo que parecían a primera vista.

### La generación que viene de la API de operación real estaba ×1000

Reporte del usuario: *"la generación que viene de Generación real está por
1000, o sea en MWh, y creo que hay que corregir el factor. En canal ahora
le puse MWh pero no he probado si afecta"*.

Tenía razón, y **el `Canal` no afectaba nada**: esa columna se leía sólo
para descartarla (la API de operación real no expone canales). Confirmado
con su `Consolidado_entradas.xlsx` real, comparando `Medidores!Gen_Unidad`
por central:

| central | Pmax | máximo por cuarto de hora | camino |
|---|---|---|---|
| `SAE-TOCOPILLA` | 116 MW | 29.493 | punto de medida (kWh) |
| `SAE-CRCA-PFV-ANDES3` | 170,78 MW | **44,07** | Gen real (MWh) |
| `SAE-CRCA-PFV-ANDES4` | 129,72 MW | **17,81** | Gen real (MWh) |

170,78 MW × 0,25 h = 42,7 — o sea los 44 son MWh y los 29.493 son kWh:
exactamente el factor 1000.

La corrección **le da sentido a la columna `Canal`**, que era un pendiente
abierto de hace varias sesiones: en la hoja `Gen real` esa columna es
ahora la **unidad** de la medida. `MWh` (o vacía, o cualquier otro texto)
= ×1000; `kWh` = ×1. El default tiene que ser MWh porque es lo que
devuelve la API: un default de "no convertir" dejaría el bug en pie para
quien no escriba nada. Qué unidad se le aplicó a cada central queda dicho
en el log — un factor de 1000 no se ve a simple vista en la hoja
`Medidores`, sólo al comparar una central contra otra.

### Las 2.232 alertas FD-005 del CPF

Reporte del usuario: *"el cálculo RE545, el CPF me dice 2.232 alertas
FD-005. Está buscando en el archivo original, pero debería buscar en el
consolidado. No sé si es eso pero por ahí va, porque en la hoja FD no
tengo diferencias en el consolidado"*.

**No era eso** (y la hoja `FD` del consolidado está bien, como él decía).
Dos cosas:

1. `FD-005` sale de **`Calculo E Costos`** (`AM:AR`), no de RE545 — RE545
   no usa el FD.
2. Lo de "busca en el archivo original" ya se había arreglado en la tanda
   anterior; y de todos modos no cambiaba nada, porque las claves que se
   buscan son idénticas vengan del archivo o del consolidado.

Reproducido contra su archivo real, las 2.232 se explican enteras:

| central | homologada a | falta en |
|---|---|---|
| `SAE-CRCA-PFV-NUEVO-QUILLAGUA-2` | `SAE-CRCA-PFV-NUEVO-QUILLAGUA-2` (a sí misma) | CPF (744) y CSF (744) |
| `SAE-CRCA-PFV-ANDES4` | `BESS PFV ANDES SOLAR IV` | CSF (744) |

744 × 3 = 2.232. Y la hoja `FD` trae una unidad que **ninguna** central
reclama: `BESS PFV MARIA ELENA`. Casi seguro es Nuevo Quillagua 2 (su
barra es `PEQ___________220`) — queda como pendiente para que el usuario
lo confirme.

**El cambio de código** no es arreglarle el diccionario, es dejar de
gritar 2.232 veces la misma frase. `calcular_fd_prorrateado()` ahora
separa dos cosas que informaba igual:

- a una unidad que **sí está** en el bloque le falta una hora suelta →
  `FD-005`, una alerta por clave, como pide el catálogo;
- una unidad **no aparece nunca** en el bloque → `FD-007` (control nuevo),
  **una alerta por central**, con la unidad a la que está homologada,
  cuántas filas quedan en 0 y **la lista de unidades que sí trae ese
  bloque** — que es justo donde aparece `BESS PFV MARIA ELENA`.

Lo segundo no es un dato faltante: es una homologación que no cruza, o una
central que no presta ese servicio. Sobre el archivo real, las 2.232
alertas pasan a ser **3**, y las 3 dicen qué hacer. Cuando se emite
`FD-007` para una unidad, no se emiten además las 744 `FD-005` de sus
horas: es una excepción deliberada a "guardar todos los faltantes" del
catálogo, anotada ahí mismo.

### Y el `FMA_CPF` vacío

El usuario confirmó que las celdas vacías de `FMA_CPF` (Nuevo Quillagua 2
y Víctor Jara) **están bien**, y pidió tolerar pero advertir. El aviso
pasó de una línea por central diciendo "se probó con el nombre tal cual" a
una sola que dice cuántas son, cuáles, y que su FMA CPF **queda en 0**.

### Verificación

- 57 pruebas (eran 49), todas verdes, sin avisos de `pyflakes`.
- `tests/test_unidades_y_fd.py` (nuevo): la conversión MWh→kWh (incluido
  el default y la combinación con el signo de `Flujo`), la lectura de la
  unidad desde `Canal`, y los tres casos de FD (unidad ausente → una
  `FD-007` por central; hora suelta → `FD-005`; sin la lista de unidades →
  se comporta como antes).
- Contra el `Consolidado_entradas.xlsx` real: las 2.232 alertas quedan en
  3, y el mensaje lista `BESS PFV MARIA ELENA` entre las unidades
  disponibles.

Lo que NO se probó: la corrida completa con el `Canal` corregido (no hay
acceso a las APIs del Coordinador desde acá).

---

## 2026-09-14 — PRORRATA_RETIROS rearmada: repartir, no validar

El usuario corrió la hoja con el archivo real del período y no obtuvo hoja
sino un error de entrada: `RET-004/005/006: Prorrata negativa: 14`. Pidió dos
cosas: dejar de lado por ahora las alertas de ese tipo y rearmar la prorrata.

**Qué estaba mal, además de las alertas.** El monto de cada cuarto de hora se
armaba sumando `Bloque Mes Descarga` (columna `Y` de `Calculo E Costos`) con
`Bloque horario` de `Calculo RE545`. `Bloque Mes Descarga` no es el cuarto de
hora del mes: es la posición del bloque dentro de la curva monótona de CMg. O
sea, se sumaba plata de dos numeraciones distintas y después se repartía como
si fuera un mismo cuarto. Ahora las dos hojas se agrupan por `Bloque horario`,
que sí es el "Cuarto de Hora" cronológico del mes renombrado.

**Cómo reparte ahora.** Para cada cuarto de hora: monto del cuarto × peso
relativo de la empresa dentro de ese cuarto (`prorrata / suma de prorratas del
cuarto`). Dividir por la suma es lo que hace que sea un reparto "según peso":
si la columna `C` ya viene normalizada la división no cambia nada, y si no
viene normalizada el cuarto igual se reparte entero en vez de caerse.

**Las alertas duras se fueron.** `leer_prorrata_retiros()` ya no levanta
`RET-001/004..007` ni `construir_prorrata_retiros()` `RET-002/003/008/009`.
Prorratas negativas, cuartos que no suman 1 y filas repetidas (estas últimas
se suman, que es lo que significan dos retiros de la misma empresa en el mismo
cuarto) se informan por el log y la corrida sigue. Quedan como error de
entrada sólo tres cosas: que el archivo no se pueda abrir, que le falte la
hoja `Prorrata 15min` y que no quede ninguna fila utilizable.

**La fuente se lee por posición.** `A` cuarto de hora, `B` suministrador, `C`
prorrata, primera fila encabezado, sin mirar el texto del encabezado (venía
exigiendo los nombres exactos `Cuarto de Hora`/`Suministrador`/`Prorrata`).

**La hoja quedó con tres cuadros**, en el orden en que se leen: `B:C` el monto
a compensar de cada cuarto de hora; `F:I` la prorrata leída (cuarto,
suministrador, peso) con el monto que le toca pagar a esa empresa en ese
cuarto; `L:M` el total del mes de cada empresa. Antes el detalle iba primero y
el monto por cuarto al medio.

**Verificación:** `python -m unittest discover` en 60 pruebas (antes 56; las
de prorrata se reescribieron y son seis) y una corrida sintética de punta a
punta que escribió la hoja y se revisó celda por celda con `openpyxl`, con
pesos negativos y cuartos que no suman 1 adentro para ver que no corta. Falta
correrla contra el archivo real del período.

---

## 2026-09-14 — Planillas ordenadas y auxiliares afuera

Pedido del usuario: *"Está funcionando y los resultados dan igual, sin
modificar el cálculo, necesito que ordenes las planillas, quita los
auxiliares innecesarios"*. Nada de esto toca un número: se verificó
corriendo el caso sintético completo antes y después y comparando las dos
hojas de cálculo celda por celda — **idénticas salvo las columnas que se
sacaron**.

### Qué salió de las hojas

| Hoja | Fuera | Por qué | Cómo se recupera |
|---|---|---|---|
| `Medidores` | M, P, Q, U | las cuatro columnas deliberadamente vacías del original | en Python no hay letra de Excel que alinear |
| `Medidores` | N `Clave_Dia_HoraMes` | clave auxiliar `Dia & Hora Mes` | no la lee nadie; `calcular_clave_auxiliar()` sigue estando |
| `Medidores` | K `Copia_Ventana` | copia fila a fila de `Ventana` | `reponer_auxiliares_medidores()` la repone al leer la hoja |
| `Calculo E Costos` | X `Ciclo` | repetía `Copia_Ventana` ("Ciclo de Carga del mes"), dos columnas con el mismo número una al lado de la otra | se sigue calculando; la hoja ya lo muestra una vez |
| `Calculo RE545` | BL | columna **sin nombre**: la suma de CMg que sólo existe para que BM saque su k-ésimo mayor | se sigue calculando; BM no cambia |
| `Calculo RE545` | BR `Ventana de Valorizacion` | repetía `T` ("Ventana de valorizacion") | se sigue calculando |

La hoja `Medidores` pasa de 18 a 12 columnas. Las que quedan mantienen el
orden de siempre (el de `LETRA_A_CAMPO`).

**Lo que NO se sacó**, aunque sea intermedio: las curvas monótonas (`W`,
`Y`, `AB`, `AC`, `AD`), el `ranking cmg`, las energías con FD y todo el paso
a paso de los Componentes 1 y 2 de RE545. El usuario lo puso así: *"si es
importante para que los coordinados entiendan y vean parte del cálculo no
hay que sacarlo, si es trivial sí"*. Tampoco las CTF en 0 (`AI`, `AL`, `AO`,
`AR`): que el CTF sea 0 es un dato, no relleno.

La lista de lo que se escribe vive en un solo lugar por hoja
(`COLUMNAS_MEDIDORES_SALIDA`, `COLUMNAS_SALIDA_E_COSTOS`,
`COLUMNAS_SALIDA_RE545`), y los encabezados de grupo se ubican contra esa
misma lista — antes se ubicaban contra `NOMBRES_CALCULO_*`, que ahora tiene
columnas que no se escriben. El grupo "Componente 1" de RE545 dejó de
nombrar a BL; sigue quedando en celdas contiguas (`BK`, `BM`, `BN`, `BO`).

### El orden de las hojas

`Pagos_BESS.xlsx` abría por `Calculo E Costos` (47 columnas de detalle) y
dejaba el `Resumen` cuarto. Ahora abre por el `Resumen` — quién paga y quién
recibe — y sigue con `Calculo E Costos`, `Calculo RE545`,
`PRORRATA_RETIROS` y las dos hojas de control (`Alertas`, `Ejecucion`) al
final. `Consolidado_entradas.xlsx` ya salía en su orden de lectura.

### El formato (`Script/nucleo/formato.py`, nuevo)

Las hojas salían tal cual las deja pandas: encabezados sin negrita, todo de
ancho 8 (los montos como `####`), sin panel fijo. Ahora, en los dos libros y
también en las hojas que se preservan de una corrida anterior:

- filas de título y de nombres de columna en negrita y centradas;
- panel inmovilizado justo debajo del encabezado (fila 1, 2 o 3 según la
  hoja: las de cálculo llevan arriba los encabezados de grupo, y
  `PRORRATA_RETIROS` el título de cada cuadro);
- ancho de columna según lo que hay adentro, con tope para que un nombre de
  central largo no empuje el resto fuera de la pantalla;
- separador de miles, dos decimales cuando la columna los tiene, y fecha
  legible en las columnas de fecha.

El formato de número se escribe celda por celda (openpyxl no tiene formato
por columna que Excel respete): medido, ~1 segundo cada millón y medio de
celdas, sobre una escritura que ya tarda varias veces eso. Hay un tope
(`MAXIMO_CELDAS_FORMATO`) para un caso disparatado; si se cruza, el libro
sale igual, sólo que sin separador de miles.

### Verificación

- 72 pruebas (eran 60), todas verdes, sin avisos de `pyflakes`.
- `tests/test_planillas_ordenadas.py` (nuevo, 12 pruebas): las columnas que
  salen de `Medidores` y el orden de las que quedan, la reposición de
  `Copia_Ventana` (incluido un libro viejo que todavía la trae, que se
  respeta), los auxiliares fuera de las dos hojas de cálculo y los
  intermedios que se quedan, los grupos cayendo en celdas contiguas, el
  `Resumen` primero, y que formatear no cambia ni un valor.
- Corrida sintética de punta a punta (`generar_pagos_bess` con las dos
  hojas) antes y después: las dos hojas de cálculo dan exactamente los
  mismos valores, columna por columna, salvo las quitadas; los encabezados
  de grupo caen sobre los mismos nombres de columna.

Lo que NO se probó: la corrida contra el archivo real del período.

---

## 2026-09-14 — Que no se abra de mas, y un boton que corre todo

Tres pedidos del usuario en la misma tanda: *"1. Que no se abran planillas
innecesarias. 2. Que si alguna información está en el consolidado que se
saque de ahí, quitar redundancias, etc. Que quede optimizadito. 3. Quiero un
botón que ejecute todo teniendo la información inicial necesaria [...] que el
botón se bloquee si falta algo [...] que se calcule solo lo restante pero que
yo pueda seleccionar si quiero repetir algún cálculo [...] Hay cosas que
pueden ir en paralelo y cosas que dependen de otras. Con cuidado"*.

Ningún número cambia: la corrida sintética de punta a punta da las mismas
hojas celda por celda antes y después.

### 1 y 2 — lo que se dejó de abrir

| Antes | Ahora |
|---|---|
| `Pagos_BESS.xlsx` abría el consolidado **cinco veces** (una por hoja: cada `pd.read_excel(ruta, sheet_name=...)` parsea el libro entero) | una sola apertura (`pd.ExcelFile`) para las cinco (`_leer_entradas_del_consolidado`) |
| ...y además reabría `cmg.xlsx` | el CMg sale de la hoja `CMg` del consolidado (`leer_cmg_consolidado`) |
| Recalcular solo `PRORRATA_RETIROS` o el `Resumen` abría igual Medidores, Ofertas SSCC, Subastas, CMg y Centrales | esas dos hojas salen de las hojas de cálculo ya escritas; no se abre el consolidado (ni se exige que exista) |
| `Centrales.xlsx` se abría dos veces por corrida del consolidado (una por "medidores", otra por "subastas") | una sola vez |
| La ventana reabría Centrales, el Excel de homologación y las dos salidas **en cada repintado** (al cambiar el AAMM, al terminar cualquier botón) | se acuerda de lo leído mientras el archivo no cambie (clave: ruta + mtime + tamaño) |

Lo del CMg es además una **redundancia peligrosa**, no solo lentitud: bastaba
con dejar un `cmg.xlsx` más nuevo en la carpeta después de generar el
consolidado para que los pagos usaran un CMg distinto del de la foto de las
entradas. Es el mismo criterio que ya se había aplicado a `FD` en la tanda
anterior. `cmg.xlsx` salió también del manifiesto de entradas de
`Pagos_BESS.xlsx`: ya no es una entrada de esa etapa.

Lo que NO se tocó: la hoja `Subastas` sigue leyendo el `SSCC_Desempeño_*`
aunque la hoja `FD` del consolidado salga del mismo archivo. No es el mismo
dato: de ahí saca el CTF y el Vector de Participación CSF, que la hoja `FD`
no guarda.

### 3 — "Ejecutar todo"

Módulo nuevo, `Script/nucleo/orquestador.py`: 17 tareas agrupadas en 8 pasos,
con sus dependencias. No calcula nada nuevo — llama a las mismas funciones
que los botones sueltos.

```
Medidas_SAE ─┐
cmg_csv → cmg.xlsx ─┤
FD → FMA ────┼→ Consolidado (5 hojas, UNA escritura) → Pagos (4 hojas, UNA escritura)
subastas ────┘
```

- **Se hace solo lo que falta.** Lo que está al día no se rehace salvo que se
  tilde; al tildarlo se tilda solo todo lo que sale de ahí
  (`propagar_seleccion`), porque rehacer `Medidores` sin rehacer los pagos
  deja el libro mezclado entre dos corridas. Si se destilda algo de lo que
  otra cosa depende, esa otra queda `bloqueada` y lo dice, en vez de calcular
  con datos viejos.
- **El botón se bloquea** si falta una entrada inicial (`Centrales.xlsx` y sus
  dos hojas, el Excel de homologación con su hoja `homol`, el `*OfertasSSCC*`,
  el SoC del período, o el `AAMM`), con el nombre de lo que falta. El Excel de
  prorrata de retiros —que llega después— **no** bloquea: sus dos hojas quedan
  fuera del plan, a la vista y con el motivo.
- **Paralelismo, con tres seguros**: (a) dos tareas que escriben el mismo
  archivo comparten `recurso` y nunca corren a la vez (por eso "Traer FD" y
  "Generar FMA", que escriben en la misma carpeta, se turnan); (b) las hojas
  de cada salida se mandan JUNTAS en una sola llamada, que además escribe el
  libro una sola vez en vez de cinco; (c) si un paso falla, no se corre nada
  que dependa de él (y el resumen final dice qué corrió y qué no).

La ventana nueva (`ventana_ejecutar_todo` en `Balance_BESS.py`) solo dibuja el
plan que devuelve `planificar()`: una fila por tarea con su checkbox, su
estado y el motivo si no puede correr, más "Solo lo que falta" / "Rehacer
todo" y el botón `Ejecutar`, que está `disabled` mientras haya bloqueos.

### Verificación

- 93 pruebas (eran 72), todas verdes, sin avisos de `pyflakes`.
- `tests/test_orquestador.py` (nuevo, 18 pruebas): el plan de cero, el de
  todo al día, el de "solo falta el Resumen", los bloqueos por entrada
  inicial y por dependencia, la propagación al rehacer algo del medio, el
  aviso de lo que queda viejo, el orden topológico, y la corrida real (con
  grupos falsos) mirando paralelismo, recurso compartido, agrupación de hojas
  en una escritura y corte de la rama que falla.
- `tests/test_control_corrida.py`: una corrida de `prorrata_retiros` +
  `resumen` **después de borrar** `Consolidado_entradas.xlsx` y `cmg.xlsx`,
  que pasa — es la prueba de que no se abren.
- La ventana se probó de verdad (Xvfb): abre, dibuja los 17 pasos con sus
  estados, el botón queda habilitado cuando se puede y bloqueado al destildar
  una dependencia.
- Corrida sintética completa antes/después: las hojas de `Pagos_BESS.xlsx`
  dan exactamente los mismos valores.

Lo que NO se probó: la corrida real contra las APIs y la unidad de red (no
hay acceso desde acá), así que el paralelismo de las cuatro bajadas está
probado con funciones falsas, no contra el Coordinador.

---

## 2026-09-14 — COMPENSACION_CENTRAL: el otro lado de la plata

La prorrata dice quién paga. Faltaba la hoja que dice quién recibe y por qué,
y verificar que el `Resumen` cruce bien los dos lados.

**Hoja nueva `COMPENSACION_CENTRAL`**, con tres cuadros: `B:E` la compensación
de `Calculo E Costos` por central y `Ciclo de Carga del mes`; `H:K` la de
`Calculo RE545` por central y `Ventana de valorizacion`; `N:O` el total que
recibe cada empresa.

**Por qué cada hoja va con una agrupación distinta.** No es una decisión de
presentación: es cómo se calcula el monto. `AZ` de E Costos es
`(suma AX - suma U) / filas` por grupo **(central, `Copia_Ventana`)**, repetido
en todas las filas del grupo; `CE` de RE545 reparte
`max(suma BO - suma CC, 0)` por grupo **(central, `T` = ventana de
valorización)** en proporción a `AU`. En los dos casos sumar las filas del
grupo devuelve el total del grupo, así que agrupar y sumar es correcto para
las dos — pero cada una por SU columna.

**La empresa sale del `Propietario` de `Resumen BESS`** (`Centrales.xlsx`).
Una central sin propietario mapeado queda a su propio nombre y se avisa por el
log, en vez de perder la plata en una fila con la empresa vacía.

**Bug del `Resumen`, que es lo que se pidió verificar.** Los dos lados vienen
de fuentes distintas: `RECIBE` del `Propietario` de `Resumen BESS`, `PAGA` del
`Suministrador` de la prorrata del CEN. El merge era por el texto crudo, así
que `"COLBUN S.A."` y `"colbun  s.a."` no cruzaban: la misma empresa aparecía
en dos filas, cada una con la mitad de la historia y un `NETO` que no era su
neto. Ahora el cruce es por nombre normalizado (minúscula, sin tildes, sin
espacios de más) y el nombre visible es el del `Propietario` cuando la empresa
recibe. Además el log dice cuántas empresas reciben y pagan a la vez, y avisa
si el total recibido no es igual al total pagado (son la misma plata; la
diferencia es lo que no se repartió).

**Reorganización menor.** `construir_compensacion_total` y `construir_resumen`
se fueron de `prorrata_retiros.py` a un `compensacion.py` nuevo: un módulo por
lado de la transacción (`prorrata_retiros.py` = quien paga, `compensacion.py` =
quien recibe). La llamada a `escribir_pagos_bess()` pasó a ser toda por nombre:
son once tablas y el orden posicional ya se prestaba a confusión.

**Verificación:** `python -m unittest discover` en 66 pruebas (eran 60; seis
nuevas en `tests/test_compensacion_central.py`), más una corrida sintética que
escribió la hoja y se revisó celda por celda con `openpyxl`, y un caso con el
nombre de la empresa escrito distinto en cada lado para ver que el `Resumen`
la deja en una sola fila. Falta correrla contra el archivo real del período.

---

## 2026-09-14 — La rueda del mouse: el registro se desplaza solo

Dos cosas que el usuario reportó de la ventana: que desplazarse "se ve como
pegado", y que el registro no tiene su propio desplazamiento (poniendo el
mouse encima se movía toda la ventana).

**Las dos salían de la misma línea**, el binding que había:

```python
canvas.bind_all("<MouseWheel>",
                lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
```

1. `bind_all` es global: la rueda movía la ventana estuviera donde estuviera
   el puntero, incluido encima del registro.
2. `int(-delta / 120)` trunca hacia cero. Un touchpad de precisión de Windows
   manda deltas **menores a 120** (40, 60...), que son fracciones de muesca, y
   todos daban 0: no se movía nada hasta que el gesto era grande y ahí saltaba
   de golpe. Eso es lo "pegado".
3. Y como yapa, una "unidad" de `Canvas` sin `yscrollincrement` es un décimo
   del alto visible: cada muesca era un salto enorme.

**Cómo quedó.** La rueda la atiende un `rueda()` que mira qué widget está
**debajo del puntero** (`winfo_containing`) y sube por los padres hasta
encontrar uno anotado en `desplazables`. El registro está anotado: con el
puntero encima se desplaza el registro y nada más, ni siquiera cuando ya está
en un extremo (encadenar ahí es justo lo que hacía que recorrer el registro
terminara moviendo la ventana). Fuera del registro, se desplaza la ventana.

El resto fraccionario de cada evento se acumula (`_acumular`), así que los
deltas chicos del touchpad suman en vez de perderse, y el resto se descarta al
cambiar de sentido. El `Canvas` va con `yscrollincrement=1`: desplaza de a
píxeles (45 por muesca), no de a décimos de pantalla. El registro va de a
líneas (3 por muesca), que es lo natural en un widget de texto.

**Un detalle que no es obvio:** la rueda además se ata al widget mismo
(`registrar_desplazable`), no solo al diccionario. Las ataduras de widget
corren ANTES que las de clase, así que el `"break"` evita que la atadura de
clase de `Text` —que también desplaza— lo mueva una segunda vez. Sin eso, una
muesca sobre el registro movía el doble.

**Verificación:** `tests/test_ventana_rueda.py` (nuevo) abre la ventana de
verdad y le manda eventos `<MouseWheel>` reales: que sobre el registro se mueva
solo el registro, que fuera se mueva solo la ventana, que el registro al final
no arrastre la ventana, que tres deltas de 40 sumen exactamente una muesca, y
que una muesca sobre el registro no mueva el doble. La suite quedó en 71
pruebas. Las cinco de la ventana se saltean si no hay tkinter o no hay display
(acá corrieron con `xvfb-run`); en Windows corren solas.

---

## 2026-09-15 — Un mes que todavia no existe: crear la carpeta con todo adentro

Pedido del usuario: *"cuando yo elija un mes que no exista, me permita elegir
y crear la carpeta con las carpetas dentro"*.

**Cuando se ofrece.** Al escribir un período nuevo arriba, la ventana mira la
carpeta que está abierta y pregunta solo cuando está segura: o no existe, o su
nombre trae un AAMM (el del mes anterior) distinto del que se acaba de
escribir. Si el nombre no tiene ningún AAMM no se puede saber y no se
pregunta nada — mejor callarse que molestar en cada `FocusOut`. También está
el botón fijo **Crear carpeta del caso**, para cuando se quiere hacer a mano.

**Qué propone.** No se impone ninguna convención de nombre: se toma el nombre
de la carpeta que se estaba usando y se le cambia SOLO el AAMM
(`Balance BESS 2607` → `Balance BESS 2608`, `nombre_caso_sugerido()`); si no
trae ninguno, se propone el AAMM pelado. La ventana muestra ese nombre y la
carpeta donde crearla (por defecto, al lado de la del mes anterior) en dos
campos editables, más la lista de lo que va a crear. Recién ahí se crea, y el
caso queda abierto en ese período.

**Qué crea** (`crear_estructura_caso()`, `SUBCARPETAS_CASO`): la carpeta base
y `Medidas/`, `Auxiliares/`, `Ofertas/`, `Cmg/`, `FD y FMA/`, `Subastas/`,
`Subastas/DB subastas/` y `Prorrata retiros/`. NO crea `Medidas/_trabajo`
(son los andamios de la descarga, los arma `generar_medidas_sae`).

Tres cuidados:

- **Es idempotente y no toca nada**: crea solo las carpetas que faltan, nunca
  borra ni mueve. Por eso sirve igual para completar un caso al que le falta
  una subcarpeta — lo que ahora también se ofrece al elegir carpeta con
  "Examinar" y al cambiar de período sin cambiar de carpeta.
- **Un caso viejo con `SSCC_Desempeño/`** (el nombre anterior de `FD y FMA/`)
  no recibe una `FD y FMA/` vacía al lado: se respeta la que ya está usando,
  que es la misma regla de `resolver_rutas()`.
- Si el nombre elegido ya existe como ARCHIVO, se dice y no se hace nada.

### Verificación

- 103 pruebas (eran 93), todas verdes, sin avisos de `pyflakes`.
- `tests/test_caso_nuevo.py` (nuevo, 10 pruebas): la carpeta que nace con
  todo adentro, la segunda corrida que no hace nada, completar solo lo que
  falta sin tocar un archivo que ya estaba, el caso viejo que conserva su
  carpeta de FD, el nombre ocupado por un archivo, y que
  `revisar_estructura()` sobre el caso recién creado no marca NINGUNA carpeta
  en falta (las que se crean son exactamente las que el programa busca).
  Más el nombre sugerido: cambia el AAMM y conserva el resto, no se come un
  número de 6 dígitos, y avisa si el período no es válido.
- La ventana se probó de verdad (Xvfb): se escribe `2608` con un caso
  `Balance BESS 2607` abierto, aparece la pregunta, la ventana propone
  `Balance BESS 2608` en la carpeta de al lado, se crea con sus 7
  subcarpetas + `DB subastas`, y la ventana queda abierta en ese caso con el
  período guardado.

---

## 2026-09-15 — El FD sale de `03 Desempeño para publicar` (unidad `F:`), y la ventana es toda links

**Lo que pidió el usuario**, textual: que los FD se saquen de
`F:\11 SSCC\05 Verificación SSCC\02 Cálculo indicadores\2026\08. Agosto\Indicadores Publicar\V1\03 Desempeño para publicar`
("genérico, si po, te mando agosto v1 de ejemplo"), que si encuentra V2 se
quede con V2 y no vaya a buscar V1; que en el detalle de cada archivo con
botón **"Traer"** diga `Origen: DCO` con `DCO` como link a la ruta exacta, y
que los FMA —que no son "traer" pero tienen inputs que sí se traen— digan
`Origen inputs: ...`, también con link; y que cada archivo y cada carpeta de
la estructura sea link a su ruta (rutas, no abrir archivos).

**La ruta del FD cambió en dos tramos.** `RAIZ_DCO_INDICADORES` pasó del UNC
`\\nas-cen1\DCO\11 SSCC\05 Verificación SSCC\02 Cálculo indicadores` a
`F:\11 SSCC\05 Verificación SSCC\02 Cálculo indicadores` (es el mismo árbol
montado de otra forma), y `SUBCARPETAS_FD` de
`04 Desempeño para transferencias` a `03 Desempeño para publicar`. La carpeta
anterior NO se borró: quedó como `SUBCARPETAS_FD_ANTIGUA` y se prueba después
de la nueva (`CADENAS_FD`), porque los meses ya cerrados siguen teniendo el FD
ahí y el botón tiene que servir igual para volver a un período viejo. Recién
si en ninguna de las dos hay nada se cae a la búsqueda recursiva de siempre.

**Lo de V2 sobre V1 ya estaba** y no se tocó: `buscar_en_versiones()` recorre
las versiones de mayor a menor y se queda con la primera que TENGA el archivo.
Con V1 y V2 publicadas usa V2 sin mirar V1; sólo baja a V1 si la carpeta V2
existe pero está vacía (recién publicada, a medio subir). Eso es exactamente
"la mayor que tenga disponible el archivo" y hay dos pruebas nuevas que lo
fijan.

**`Script/nucleo/origenes.py` (módulo nuevo).** Un `id -> (título, etiqueta,
resolver)` para las siete filas que vienen de afuera del caso: `fd` (Origen:
DCO), `cmg_csv` (Origen: CMg Reales), `subastas` (Origen:
progdiar_adjudicaSEN) y, como **"Origen inputs"**, `cmg_xlsx`, `fma_cpf`,
`fma_csf` y `fma_ctf`. La distinción es a propósito: el FMA no se copia hecho,
se construye — lo que viene de afuera son sus insumos.

**La ruta se resuelve al hacer click, no al pintar.** Resolver el origen
implica mirar el servidor (qué versión está publicada, si existe la carpeta
del mes) y el diagrama se repinta en CADA revisada: con la unidad de red
desconectada eso congelaría la ventana varios segundos por repintado. Así que
en la fila viaja sólo la etiqueta, y `abrir_origen()` resuelve y abre en un
hilo aparte. Las funciones que resuelven (`ruta_origen_fd`,
`ruta_origen_cpf/csf/ctf`, `carpeta_origen_csv`) **no levantan**: si no se
puede leer el servidor arman igual la ruta que le correspondería al período
(con `VERSION_POR_OMISION = V1`), para poder abrir el árbol y mirar; sin AAMM
válido devuelven la raíz.

**Cada fila del diagrama trae ahora su ruta.** `revisar_estructura()` agrega
tres campos a cada fila: `ruta`, `es_carpeta` y `origen`. La ventana convierte
el nombre en link (subrayado, azul, `hand2`) y el click abre **la carpeta**:
la propia si la fila es una carpeta, la que contiene al archivo si es un
archivo — nunca se abre el archivo, para no arrancar Excel sin que se lo
pidan, que es lo que pidió el usuario ("no abrir archivos sino rutas"). Si la
ruta todavía no existe (una carpeta que falta, una salida sin generar, el mes
que el DCO no publicó), `carpeta_a_abrir()` sube hasta el primer ancestro que
sí exista: el click siempre lleva a algún lado. Las filas de hoja (`hoja
'Medidores'`, etc.) no llevan link: no son archivos.

Detalle de dibujo: el prefijo del árbol (`├── `) se separó en su propia
etiqueta para que el subrayado del link tape sólo el nombre. Las dos son
Consolas 9 y juntas miden lo mismo que la columna de antes
(`ANCHO_ESTRUCTURA`), así que las columnas no se movieron.

**Verificación:** `python -m py_compile` de todo y `python -m unittest
discover` en 77 pruebas (antes 60; las 17 nuevas están en
`tests/test_origenes_fd.py`: la raíz `F:`, la carpeta nueva, que el FD viejo
se siga encontrando en la carpeta anterior, V2 sobre V1, la caída a V1 cuando
V2 no tiene el archivo, las rutas de origen con y sin servidor, y que cada
fila del diagrama traiga su ruta/origen). Además se pintó la ventana entera
una vez bajo Xvfb y se volcó fila por fila lo que queda dibujado, para
confirmar que cada archivo y carpeta salió como link y que los "Origen:" /
"Origen inputs:" quedaron donde tenían que quedar. **Falta** abrirla en
Windows con la unidad `F:` conectada: que la ruta del ejemplo (agosto 2026)
resuelva de verdad y que el click abra el explorador es lo único que no se
puede probar desde acá.

---

## 2026-09-15 (2) — La unidad de "Gen real" se lee del PRINCIPIO del canal (`MWhD`/`MWhR`)

**El reporte del usuario:** "cambié lo de los MWhD MWhR de la homologación y no
cambia; esa unidad debe ser la que indica si multiplicar por mil o no, y tiene
R y D al final, pero lee lo primero".

**Qué pasaba.** `leer_gen_real()` comparaba el texto ENTERO de la columna
`Canal` contra el diccionario (`texto in UNIDADES_GEN_REAL`, o sea exactamente
`"mwh"` o `"kwh"`). En el archivo real el canal no viene pelado: viene `MWhD` /
`MWhR` — la unidad con el tipo de medida pegado atrás. Ninguno de los dos
coincidía, así que todas las filas caían en `UNIDAD_GEN_REAL_POR_DEFECTO`
(`mwh`) y la columna quedaba de adorno: cambiarla no cambiaba nada. Con `MWhD`
el resultado igual era el correcto por casualidad (el default ES MWh), pero un
`kWhD` / `kWhR` se multiplicaba por mil igual — el error silencioso que la
columna existe para evitar.

**Lo que se hizo.** `unidad_desde_canal(valor)` (nuevo, en `Homologacion.py`):
normaliza el texto y se queda con la unidad con la que **empieza**. La `D` y la
`R` del final no entran en la cuenta: lo único que decide esta columna es si se
multiplica por mil o no. Vacío, o un texto que no empieza con ninguna de las
dos, sigue valiendo MWh, que es lo que devuelve la API de operación real.

`MWhD`/`MWhR` → `mwh` (x1000) · `kWhD`/`kWhR` → `kwh` (x1) · `MWh`/`kwh`
sueltos siguen funcionando igual · `""`/`None`/`Potencia` → `mwh`.

**Verificación:** `python -m unittest discover` en 79 pruebas (antes 77). Las
dos nuevas están en `tests/test_unidades_y_fd.py`: la tabla de canales con
sufijo, y que la MISMA respuesta de la API entra x1000 con `MWhR` y tal cual
con `kWhR` — que es la prueba de que ahora el cambio en el archivo se nota.
---
## 2026-09-15 (3) — Traer a main la rama que habia quedado afuera (COMPENSACION_CENTRAL + la rueda)

Al revisar qué ramas se podían borrar aparecieron **tres commits del 14 que
nunca volvieron a `main`**: la rama `claude/gallant-einstein-jmunn6` siguió
recibiendo trabajo *después* de que su PR (#22) se mergeara. Lo que traía:
la hoja `COMPENSACION_CENTRAL` (módulo `Script/nucleo/compensacion.py`) con el
cruce por nombre normalizado en `Resumen`, el arreglo de la rueda del mouse
(el registro se desplaza solo y sin saltos, con `tests/test_ventana_rueda.py`)
y la nota de `REGLAS.md` sobre cómo correr las pruebas de la ventana sin
pantalla.

**Los dos conflictos:**

- `escritura.py`, `_HOJAS_PAGOS`: las dos ramas tocaron el orden de las hojas
  del libro de pagos. Una puso el `Resumen` **primero** ("lo primero que se
  mira") y la otra agregó `COMPENSACION_CENTRAL` manteniendo el `Resumen` al
  final. Quedó el orden nuevo con la hoja nueva adentro: `Resumen`,
  `Calculo E Costos`, `Calculo RE545`, `COMPENSACION_CENTRAL`,
  `PRORRATA_RETIROS` (y atrás las dos de control).
- `BITACORA.md`: entradas agregadas al final por las dos. Quedaron todas, en
  orden de fecha: las cuatro del 14 y después las tres del 15.

**El problema de verdad no era un conflicto, era un hueco.** Las dos ramas no
se vieron nunca: `COMPENSACION_CENTRAL` se agregó en una y el grafo de
"Ejecutar todo" (`orquestador.py`) en la otra. Git mezcló las dos sin
quejarse y el resultado tenía la hoja con su botón de fila **pero afuera del
grafo**: "Ejecutar todo" no la generaba nunca y quedaba PENDIENTE para
siempre. Se agregó su `Tarea` (`pagos:compensacion_central`, depende de las
dos hojas de cálculo, requiere `Centrales.xlsx`/`Resumen BESS` por el
Propietario) y ahora sale en la misma escritura que las otras cuatro.

Para que no se repita: `TestGrafoCompleto` (nuevo, en
`tests/test_orquestador.py`) recorre `SECCIONES_CONSOLIDADO` y
`SECCIONES_PAGOS` y exige que **cada hoja tenga su tarea** en el grafo. La
próxima hoja que se agregue en otra rama va a hacer fallar esa prueba en vez
de desaparecer en silencio.

**Verificación:** `py_compile` de todo y **136 pruebas** (antes 122 + las 11
que traía la rama + 3 nuevas del grafo). Las 5 de la ventana corrieron de
verdad con `xvfb-run` (con el intérprete sin tkinter se saltean). Además se
volcó la ventana entera: quedó con **25 botones** — el que faltaba era
**"Resumir compensación"**, el de la fila `hoja 'COMPENSACION_CENTRAL'` —, y
la ventana del plan ahora lista las 18 tareas, con la compensación adentro.

---

## 2026-09-15 (4) — "Traer FD" traía media publicación: se pega a una sola carpeta

**El reporte:** *"SSCC_Desempeño se están descargando de otra parte. La ruta es
`…\Indicadores Publicar\V2\03 Desempeño para publicar`. Si no está en V2 se
reemplaza por V1, esa es la lógica, no descargar nada más. Cuando corro Traer
FD me trae muchos que vienen de otras rutas. Y los links de la ventana tienen
que apuntar a la ruta final a la que se ocupó, V1 o V2 como sea."*

**Por qué traía de más.** `buscar_archivos_fd()` tenía dos escalones de
tolerancia que en el árbol real se comen media publicación:

1. dentro de la carpeta del FD buscaba con `rglob` (o sea, también en sus
   subcarpetas);
2. si ahí no encontraba, se caía a un `rglob` **desde la carpeta de la
   versión entera** — cualquier `SSCC_Desempeño_*` o
   `SSCC_Disponibilidad_CSF*` con el año en el nombre, colgara de donde
   colgara (`01 Respuesta`, `02 …`, lo que sea), entraba a la lista y se
   copiaba al caso.

Esa tolerancia la habíamos puesto nosotros "por si el DCO cambia el
anidamiento". La regla real es más simple y es la que pidió el usuario: esa
carpeta, sin recursión, en V2 y si no en V1. Nada más.

**Lo que quedó.** `buscar_archivos_fd()` mira sólo los archivos **sueltos** de
`<version>/03 Desempeño para publicar` (`carpeta_fd_de_la_version()`, nueva) y
devuelve lista vacía si esa versión no tiene la carpeta. La elección de
versión no cambió: `buscar_en_versiones()` ya recorría de mayor a menor y se
queda con la primera que TENGA el archivo.

También se sacó la carpeta anterior (`04 Desempeño para transferencias`) de la
búsqueda: ya no se busca ahí. `SUBCARPETAS_FD_ANTIGUA` queda sólo para el
mensaje de error — si una versión no tiene la carpeta nueva pero sí la vieja,
el error lo dice con todas las letras, así un mes viejo falla explicando por
qué en vez de traer cualquier cosa.

**Los links, a la ruta que se ocupó.** `ruta_origen_fd()` resolvía la versión
más alta que EXISTIERA (`elegir_version`), así que con una V2 publicada pero
vacía el botón copiaba de V1 y el link apuntaba a V2. Ahora
`carpeta_version_usada()` recibe la **misma función de búsqueda que usa el
botón**, así que link y carpeta de origen son siempre la misma. Lo mismo para
los "Origen inputs" de CPF y CTF (`ruta_origen_cpf/ctf` pasan
`buscar_reportes_cpf`/`buscar_ctf`): cada entrada elige su versión por
separado, y cada link sigue a la suya.

**Verificación:** 140 pruebas (antes 136; 4 nuevas en
`tests/test_origenes_fd.py`: que no busca en la carpeta vieja, que no trae
nada de otras ramas del árbol, que ignora las subcarpetas de la carpeta del
FD, y que el link apunta a V1 cuando V2 está vacía). Además dos corridas de
`traer_fd()` de punta a punta contra un árbol armado como el real —V2 con el
zip bueno y cuatro ramas con archivos de nombre parecido— : copió **un solo
archivo**, descomprimió el Excel de adentro y el link quedó en
`…/V2/03 Desempeño para publicar`; con la V2 vacía, copió de V1 y el link
quedó en V1.

**Ojo, no se tocó:** `buscar_reportes_cpf()` y `buscar_ctf()` (los insumos del
FMA) siguen teniendo su caída a búsqueda recursiva desde la carpeta de la
versión. No traen archivos al caso —se leen en el lugar—, pero si aparece el
mismo síntoma (un CPF/CTF que sale de donde no corresponde), es el mismo
patrón y se arregla igual.

---

## 2026-09-15 (5) — El `SyntaxWarning: invalid escape sequence '\S'` del arranque

Aviso que salía en la terminal al correr el programa (con Python 3.12; en 3.11
no se ve porque ahí todavía es `DeprecationWarning`). No rompía nada —el
programa corría igual—, pero conviene no acostumbrarse a ver avisos.

**Qué era.** El docstring de `_extraer_nombre_desde_ruta_scada()`
(`Script/nucleo/soc.py`) muestra como ejemplo la ruta SCADA real
`\\SERVIDOR\SEN\Generación\SEN\<region>\<central>|<sufijo>`. En una cadena
normal de Python, `\S` no es un escape válido: hoy Python lo interpreta como
las dos letras y avisa, y en alguna versión futura va a ser error. El aviso
apuntaba a la línea del docstring, no a código que se ejecute.

**Arreglo:** el docstring pasó a ser crudo (`r"""`), que es lo que corresponde
cuando el texto tiene barras invertidas de verdad. Nada de lógica cambió.

**Verificación:** importar `Balance_BESS` entero con Python 3.12 ya no imprime
ningún aviso, y se revisó que no quedara otro `SyntaxWarning` en ningún `.py`
del repo. 140 pruebas, igual que antes.

---

## 2026-09-15 (6) — Una sola planilla (de fin a inicio), el control aparte y la ventana derecha

Cuatro pedidos del usuario en la misma tanda: *"puedes hacer que las hojas de
Alertas, Ejecución y agregar log queden en una planilla diferente, y combinar
el consolidado entradas con pagos bess pero ordenados de fin a inicio, el fin
es el resumen y el inicio las entradas"*, *"en la ventana se ve desordenado la
columna de estados y los botones quiero que se vean rectos"*, *"los botones de
resumir y traer que digan solo eso"*, *"quita los detalles, deja solo los que
dan el origen de entradas y esos links"*.

**1. Una sola planilla, ordenada de fin a inicio.**
`Consolidado_entradas.xlsx` + `Pagos_BESS.xlsx` = **`Balance_BESS.xlsx`**
(`ARCHIVO_SALIDA`). Las hojas quedan en `ORDEN_HOJAS_SALIDA`
(`parametros.py`): `Resumen`, `PRORRATA_RETIROS`, `COMPENSACION_CENTRAL`,
`Calculo RE545`, `Calculo E Costos`, `Subastas`, `FD`, `CMg`, `Ofertas SSCC`,
`Medidores`.

Las dos mitades se siguen escribiendo por separado (`escribir_salida()` /
`escribir_pagos_bess()`: cada hoja tiene su botón y su cálculo detrás), así
que lo nuevo es que **cada una preserva las hojas de la otra**
(`_preservar_ajenas()`) y reordena el libro al terminar (`_ordenar_hojas()`).

**Trampa que hay que tener presente:** el `ExcelWriter` **trunca** el archivo.
Por eso ahora el libro anterior se lee SIEMPRE antes de abrirlo
(`_abrir_existente()`), no solo cuando la corrida es parcial: si eso se
saltea, escribir una hoja se lleva puestas las otras nueve. También por eso
los grupos `consolidado` y `pagos` del orquestador comparten el recurso
`"salida"`: escriben el mismo archivo y no pueden correr a la vez.

**2. El control, en otra planilla.** `Alertas`, `Ejecucion` y `Log` salieron
de la planilla de trabajo y viven en **`Control_corrida.xlsx`**
(`ARCHIVO_CONTROL`), que escribe la nueva `escribir_control()` — pública, con
el mismo criterio de preservar lo que esa pasada no reescribe (la corrida de
entradas deja el `Log` sin tocar `Alertas`/`Ejecucion`, y al revés).

**3. La ventana derecha.** Las columnas del diagrama eran `width=N` en
*caracteres*: una fila en negrita (las de nivel 0) mide más que la misma fila
en redonda aunque las dos digan 52 caracteres, y por eso el estado y los
botones de esas filas quedaban corridos. Ahora cada celda es un `Frame` de
ancho fijo **en píxeles** con `pack_propagate(False)`, y el botón ocupa su
celda entera: medido con la ventana real (`xvfb`), las 33 filas tienen la
columna `Estado` en x=420, la de `Acción` en x=506 y **todos** los botones
miden 96x22.

**4. Botones de una palabra y sin detalle.** `Traer cmg_15min`/`Traer FD`/
`Traer subastas`/`Traer prorrata` → **Traer**; `Resumir compensación` →
**Resumir**; `Asignar pagos` → **Asignar**; `Actualizar todo`/`Calcular todo`
→ **Actualizar** (una sola fila de archivo: hace las dos mitades seguidas,
`actualizar_planilla_entera()`). La columna `Detalle` se sacó entera: a la
derecha del botón queda solo el `Origen: ...` con su link, que es lo que el
usuario pidió conservar. El motivo de un error al revisar la carpeta ahora va
al registro, que es donde se puede leer entero.

**Verificación:** 144 pruebas (4 nuevas: orden de las hojas, que cada mitad
preserve la otra, que el control salga aparte y que conserve sus hojas).
Además se abrió la ventana de verdad con `xvfb-run` sobre un caso sintético
para medir las columnas y mirar la captura.

**Ojo:** lo único que NO se probó contra un caso real es la migración de un
caso viejo: una carpeta que ya tenga `Consolidado_entradas.xlsx` y
`Pagos_BESS.xlsx` no se lee ni se convierte — el programa empieza una
`Balance_BESS.xlsx` nueva y los dos archivos viejos quedan donde están, sin
que nadie los toque. Si hace falta arrastrar el contenido viejo, hay que
volver a generar las hojas (o copiarlas a mano).

## 2026-09-15 (7) — Un periodo, una carpeta: cambiar de mes cambia de carpeta

Reporte del usuario: *"cuando cambio el mes en la casilla se mantiene en la
carpeta; dos meses no pueden tener la misma carpeta; si cambio el año y el mes
no tiene carpeta debe pedirme examinar y seleccionar o crear"*.

**Qué estaba mal.** La ventana sí preguntaba... pero solo cuando el nombre de
la carpeta abierta traía un AAMM distinto del nuevo. El viejo
`_es_de_otro_periodo()` decía, textualmente, *"si el nombre no tiene ningún
AAMM no se puede saber, y entonces no se pregunta nada: mejor callarse que
molestar"*. O sea: con una carpeta llamada "Balance BESS" (o cualquier nombre
sin 4 dígitos sueltos), cambiar de mes seguía trabajando sobre la carpeta del
mes anterior, en silencio. Eso es exactamente lo que el usuario vio.

**El arreglo, en dos partes.**

1. `nucleo.carpeta_corresponde_al_periodo()` (en `rutas.py`, con pruebas)
   devuelve **tres** respuestas, no dos: `CARPETA_DEL_PERIODO`,
   `CARPETA_DE_OTRO_PERIODO` y `CARPETA_SIN_PERIODO`. "No se sabe" deja de
   ser un sí: obliga a preguntar.
2. La ventana recuerda, por PC/usuario en `config.json`, **qué carpeta usó
   cada período** (`carpetas_por_periodo: {aamm: carpeta}`). Eso es lo que
   hace cumplible la regla aunque el nombre no diga nada: una vez que una
   carpeta quedó asociada a un mes, otro mes ya no la puede reusar. El par
   (carpeta, período) con el que arranca la ventana se anota solo.

**Qué pasa ahora al cambiar el AAMM:**

- El período ya tuvo carpeta → se abre esa, sola, sin preguntar.
- La carpeta abierta es la de otro mes → ventana con **Examinar…** /
  **Crear la carpeta** / **Cancelar**.
- No se puede saber de qué mes es (nombre sin AAMM y nunca anotada) → lo
  mismo, más un tercer botón **"Esta es la de AAMM"**, que la deja anotada.
- **Cancelar vuelve al período anterior**: la ventana nunca queda con un mes
  escrito arriba apuntando a la carpeta de otro.

**Dos detalles de tkinter que costaron.** `ventana_nuevo_caso()` ahora es
modal y **devuelve** si el caso se creó: antes se abría y se seguía de largo,
así que cancelarla dejaba el período nuevo sobre la carpeta vieja. Y mientras
se pregunta, el campo del AAMM pierde el foco, con lo que `<FocusOut>` vuelve
a llamar a `aamm_cambiado()` y se abría una segunda ventana encima de la
primera: la marca `preguntando` lo corta.

**Verificación:** 151 pruebas (7 nuevas sobre
`carpeta_corresponde_al_periodo`). Además se abrió la ventana real con
`xvfb-run` y se recorrieron los cuatro caminos apretando los botones de
verdad: cambiar de mes con la carpeta del mes anterior abierta (pregunta),
cancelar (vuelve el período anterior), Examinar (cambia y anota), volver al
mes anterior (vuelve solo), carpeta sin AAMM en el nombre (aparece el tercer
botón) y Crear la carpeta (queda creada con sus 7 subcarpetas y el caso
abierto ahí).

---

## 2026-10-06 — Septiembre: cambio de hora en el FMA CTF y en Medidas_SAE; bitácora separada

**Nota:** en esta sesión los arreglos se hicieron y se mergearon a `main`
(PR #1 y #2) **sin leer `REGLAS.md` ni la bitácora**; el usuario lo hizo
notar y esta entrada se escribió después. Las reglas 5 (compilar + suite)
sí se cumplieron de hecho en cada cambio.

### 1. "Generar fma_ctf_2609.xlsx": `AttributeError: 'datetime.datetime' object has no attribute 'tz_localize'`

Con agosto andaba. El CSV del CTF de septiembre trae en `t0`/`tfin`
ofsets `-04:00` y `-03:00` mezclados (cambio de hora). Con ofsets
mezclados pandas no arma una columna tz-aware: en 2.x entrega objetos
`datetime.datetime` de Python sueltos (sin `tz_localize`) y en 3.x lanza
`ValueError`. `_sacar_zona_horaria()` (`Script/Fd/Indices_FMA.py`) ahora,
si la columna no sale homogénea, convierte valor por valor con
`pd.Timestamp` y le saca la zona **conservando la hora escrita** (mismo
criterio de siempre, no UTC). Vacíos e ilegibles → `NaT`.

### 2. "Traer Medidas_SAE.xlsx": "no quedó ningún registro principal"

Log del usuario: 270.720 registros / 47 puntos = 2 canales × **2.880**
filas, pero `cuartos de hora del mes: 2,876` → los 47 puntos incompletos.
El día en que se adelanta la hora (6-09-2026) la hora local 00:00-00:59 no
existe, y la API igual entrega esos 4 cuartos de hora con un
`intervaloUtc` repetido con el de la hora real.

`Claves_Balance.descartar_hora_inexistente()` (nueva) los saca antes de
contar. El usuario pidió explícitamente que fuera **genérico** (el día
del cambio lo fija un decreto y puede moverse; si no, había que buscarlo
en páginas oficiales). Primera versión usaba la tabla `America/Santiago`;
se reemplazó por una que **deduce el cambio de la propia descarga**: el
ofset de cada fila es `intervalo - intervaloUtc`; si un UTC aparece con
más de una hora local, queda la que trae el ofset del siguiente UTC sin
repetir. Si no se puede decidir, no se toca. Abril (se repite la hora
local, no la UTC) y los meses normales no cambian. Sin fechas ni zonas
horarias en el código.

**Bug encontrado de paso (no pedido):** `parse_fecha_mixta()` usaba
`dayfirst=True` con `format="mixed"`, que lee una fecha ISO `2026-09-06`
como **9 de junio**: el calendario se partía en varios "períodos" y el
`Cuarto de Hora` salía mal numerado, sin error. Ahora `dayfirst` solo se
usa si los textos no son ISO; además tolera ofsets mezclados. Ver
pendiente sobre agosto.

El error de "ningún registro principal" ahora muestra los cuartos
esperados y los conteos de los primeros puntos descartados.

### 3. Bitácora separada en `BITACORA_BESS.md` y `BITACORA_CRA.md`

Pedido del usuario. `BITACORA.md` se partió moviendo el texto **tal
cual** (chequeado: ninguna línea perdida): pendientes del BESS + entradas
hasta 2026-09-15 (7) → BESS; pendientes del CRA + entradas desde
2026-09-30 → CRA. Se actualizaron las referencias en `REGLAS.md`
(regla 2: leer la de la herramienta que se toca, las dos si es código
compartido; regla 7: entrada en la que corresponda), `METODOLOGIA.md`,
`README.md`, `MAPA.md`, `docs/` y comentarios del código.

### Verificación

`tests/test_claves_balance.py` (nuevo, 6 pruebas): datos con ofsets
manuales (sin tabla de zonas) y el cambio en días/horas arbitrarios
(6-09-2026, 5-09-2027, 13-09-2026, 18-10-2026 02:00) → siempre
`días×96−4` y sin filas en la hora inexistente; atraso (2.884) y mes
normal (2.976) sin descartes; parseo ISO / día primero / ofsets
mezclados. `py_compile` y suite completa en verde: 184 pruebas (178 + 6), 5 salteadas (ventana, sin tkinter). Falta la
corrida con datos reales (pendiente arriba).

## 2026-10-06 (2) — Medidas_SAE de septiembre: se descartaba la hora equivocada y la descarga vieja quedaba pegada

Sesión leída con `REGLAS.md` y esta bitácora. El usuario volvió a correr
"Traer Medidas_SAE.xlsx" con el arreglo de la entrada anterior y obtuvo
otro error:

```
filas descartadas por la hora inexistente ...: 376 (hora local 05-09 23:00, ...)
cuartos de hora del mes: 2,876
puntos de medida incompletos: 47
  ARENA_220_JT1_ARE: canalVal1=1,240 canalVal3=1,240
```

**Dos problemas distintos:**

1. **Se descartaba la hora que sí existió.** El supuesto de la entrada
   anterior (la hora falsa repite el UTC de la hora *siguiente*) era
   incorrecto: la API le pone a la hora inexistente (00:00-00:45 del 6-09)
   el UTC de la hora *anterior* al salto (23:00-23:45 del 5-09). 376 =
   47 puntos × 2 canales × 4. Con las fechas solas las dos lecturas son
   igual de coherentes (un salto de 1 h está en los dos lados), así que la
   regla del ofset del siguiente UTC elegía al revés. Regla nueva en
   `descartar_hora_inexistente()`: por cada UTC repetido gana la hora local
   con más valores medidos (sumando todos los puntos) y, si empatan, la más
   temprana. Sigue sin fechas fijas ni tabla de zonas horarias.

2. **1.240 cuartos con valor por punto = datos hasta el 13-09 22:45.**
   No era el cambio de hora: la descarga guardada en
   `Medidas/_trabajo/` traía valores nulos desde el 13-09 (con los dos
   problemas juntos el cálculo da exactamente 1.240; reproducido en
   sintético). `Descarga_PRMTE.descargar()` reusaba para siempre una
   descarga terminada ("reanudando: 47 punto(s) ya descargados ...,
   quedan 0"), así que una bajada hecha con el mes a medio publicar no se
   volvía a consultar nunca. Ahora solo reanuda una descarga **cortada**
   (quedan puntos pendientes); si la anterior estaba completa, borra sus
   lotes y la marca y baja todo de nuevo (son 2 llamadas por punto). Los
   puntos fallidos no se anotan como procesados, así que un reintento
   sigue pidiendo solo esos. Además, si el mes queda con puntos
   incompletos, el error dice hasta qué hora local llegan los valores.

**Sin confirmar:** no se sabe si la API hoy ya tiene septiembre completo.
Si después de volver a descargar el error dice "valores solo hasta el
…", es la API y no el programa.

**Verificación:** `tests/test_claves_balance.py` pasa a 10 pruebas: el
generador arma la hora falsa como la API real (UTC de la hora anterior)
y la prueba exige que la hora anterior al salto se conserve; gana la hora
con valores en los dos sentidos; mes a medio publicar → el error trae la
fecha; descarga completa → se vuelve a bajar sin los lotes viejos;
descarga cortada → se reanuda. Las 2 de descarga se saltean si no hay
`pyarrow` (en el contenedor no estaba; se instaló para correrlas).
Suite: 188 pruebas (184 + 4), 5 salteadas (ventana). Reproducido el
log del usuario en sintético (1.240 / 1.240 con valores
hasta el 13-09).

## 2026-10-06 (3) — `probar_api_medidas.py`: diagnóstico aparte de la API de medidas

Con el arreglo de la entrada (2), "Traer Medidas_SAE.xlsx" volvió a
descargar y el error dijo que los valores llegan solo hasta el 13-09. El
usuario pidió un código aparte para comprobar si eso es de la API o de la
descarga. `probar_api_medidas.py` (raíz, junto a `Balance_BESS.py`)
consulta la API en vivo para un punto (por defecto `ARENA_220_JT1_ARE`),
una llamada por canal sin reintentos (para ver el HTTP real), y muestra
`fechaUltimaLectura`, filas / con valor / vacías, hasta qué hora hay
valores, los tramos vacíos y los `intervaloUtc` repetidos del cambio de
hora; opcionalmente compara contra los lotes de `_trabajo`. Deja un CSV
con lo que devolvió la API (`probar_api_*.csv`, en `.gitignore`).

**Verificación:** corrido contra una API simulada (`requests.Session`
reemplazada) con valores hasta el 13-09 y un lote guardado: muestra
`hasta 2026-09-13 22:45`, el tramo vacío y los 4 pares 23:xx / 00:xx del
6-09. No se probó contra la API real (sin clave en el contenedor).
Compila; suite sin cambios (188).

**Pendiente:** que el usuario lo corra y confirme si la API tiene
septiembre solo hasta el 13-09.

## 2026-10-06 (4) — `probar_api_medidas.py` sale del repo

El usuario aclaró que la prueba de la entrada (3) es de una sola vez y la
quiere para "apretar play y que me diga". Se sacó `probar_api_medidas.py`
del repo (y su sección de `MAPA.md` y la línea de `.gitignore`); en el
chat se le dejó un script suelto, sin argumentos, que consulta la API para
`ARENA_220_JT1_ARE` / 202609 y termina con un veredicto: "LA API TIENE EL
MES COMPLETO" (→ la descarga guardada era vieja) o "ES LA API: tiene
valores solo hasta …". Probado con la API simulada en los dos casos.
El pendiente de la entrada (3) sigue: confirmar con ese resultado.

## 2026-10-07 — Sin advertencia en Medidas_SAE y botón "Actualizar" para las carpetas

Dos pedidos del usuario sobre la ventana (`Balance_BESS.py`):

1. **Se sacó la confirmación previa de "Medidas_SAE.xlsx"** (el `askyesno`
   "Es el proceso mas lento del programa… ¿Seguir?" de
   `actualizar_medidas_sae()`). El botón arranca directo; el avance ya se
   ve en el registro y la barra.
2. **Botón "Actualizar" junto a "Examinar"** (`actualizar_vista()`). El
   diagrama solo se repintaba al elegir carpeta, cambiar de mes o terminar
   un proceso: un archivo pegado a mano no aparecía hasta cambiar de mes y
   volver. El botón llama a `revisar()` y lo anota en el registro. Si hay
   un proceso corriendo no hace nada, porque `revisar()` recrea los botones
   del árbol y los volvería a habilitar a mitad de la corrida.

**Verificación:** `tests/test_ventana_actualizar.py` (nuevo, abre la
ventana real con un caso temporal): pegar `Homologacion ClavesTF y
PRMTE.xlsx` en `Auxiliares/` no cambia la fila hasta apretar "Actualizar",
que la pasa de FALTA a OK; el botón de Medidas_SAE llega a
`generar_medidas_sae` sin llamar a `askyesno`. Las dos fallan con el
`Balance_BESS.py` anterior. Por primera vez en este contenedor corrieron
las pruebas de ventana: se instaló `python3-tk` (queda para Python 3.12)
y `requirements.txt` en ese Python, y `xvfb-run -a python3.12 -m unittest
discover` da 190 pruebas, 0 salteadas (con el Python 3.13 sin tkinter: 190,
7 salteadas). Compila. Falta abrirla en Windows (pendiente de siempre).

## 2026-10-07 (2) — Medidas_SAE incompleto: se genera igual, ⚠ en la fila y `Puntos_fallidos.xlsx`

Pedido del usuario: la API tiene septiembre solo hasta el 13-09, y
"Traer Medidas_SAE.xlsx" cortaba con error porque descartaba todos los
puntos incompletos. Pidió: generar igual con lo que haya; un ⚠ al lado
que abra un cuadro diciendo si hay puntos no encontrados o incompletos,
con un botón "detalle" que abra el Excel; y un archivo "puntos fallidos"
con punto, fechas desde/hasta sin información, que se cree siempre
(vacío si no hubo problemas).

- **`Claves_Balance.construir_por_clave()`** ya no descarta los
  incompletos: entran con lo que traen (cuartos sin valor = 0).
  `detallar_huecos()` (nuevo) da los tramos seguidos sin valor por punto
  y canal, sobre el mes de `intervaloUtc` distintos (sin la hora
  inexistente). Un canal que la API no devolvió sale como el mes entero.
  El error "no quedó ningún registro principal" queda solo para una
  descarga sin filas principales.
- **`Medidas/Puntos_fallidos.xlsx`** (`ARCHIVO_PUNTOS_FALLIDOS`,
  `medidas_sae.armar_puntos_fallidos()` / `escribir_puntos_fallidos()`),
  siempre: `Punto de Medida | Clave | Problema | Canal | Desde | Hasta |
  Cuartos de hora`. "No encontrado en la API" = punto de la homologación
  que no está en la descarga (mes entero); "Sin informacion" = tramo de
  `detallar_huecos()`. Hasta = inicio del último cuarto sin valor. La
  parte de la API de operación real (`Gen real`) no entra: sus faltantes
  siguen solo en el log.
- **Árbol:** `estructura.aviso_puntos_fallidos()` lee el archivo
  (cacheado por versión) y, si tiene renglones, la fila
  `medidas_sae` lleva `aviso` ({titulo, mensaje, ruta}). `_fila()` tiene
  el campo nuevo `aviso`. `Puntos_fallidos.xlsx` aparece como fila propia
  (nivel 1, OK) solo cuando existe, para que no cuente como "falta".
- **Ventana:** ⚠ (`SIMBOLO_AVISO`, U+26A0 sin el selector de emoji, que
  Tk en Windows dibuja como cuadrito) pegado al botón; al apretarlo,
  `ventana_aviso()`: el mensaje, **Ver detalle** (abre el Excel con
  `abrir_archivo()`, `os.startfile` en Windows; única excepción a "nunca
  se abre el archivo", porque lo pide un botón) y **Cerrar**.

**Verificación:** `tests/test_claves_balance.py` (mes a medio publicar se
genera igual con huecos 13-09 23:00 → 30-09 23:45 por punto y canal;
hueco en medio de 8 cuartos; canal faltante = mes entero; mes completo
sin huecos), `tests/test_puntos_fallidos.py` (nuevo: `generar_medidas_sae`
de punta a punta con la API simulada y un punto de la homologación que no
llega → archivo con el no encontrado + 4 tramos, aviso en el árbol; sin
problemas → archivo vacío con encabezados y sin aviso) y
`tests/test_ventana_actualizar.py` (ventana real: aparece el ⚠, el cuadro
dice lo que falta, "Ver detalle" abre `Puntos_fallidos.xlsx` y cierra; sin
renglones no hay ⚠). Capturas de la ventana y del cuadro con xvfb, se le
mostraron al usuario. 195 pruebas, 0 salteadas con tkinter (8 sin él).
Compila. Falta: corrida real y ver el ⚠ / "Ver detalle" en Windows.

**Visto de paso, sin tocar:** `Homologacion.leer_homologacion()` abre un
`pd.ExcelFile` que no cierra (salen `ResourceWarning` en las pruebas).
En Windows podría dejar el archivo de homologación tomado mientras el
proceso corre; no se cambió porque no es parte del pedido.

## 2026-10-07 (3) — Descarga de medidas contra la API v2 (`medidas-v2/measurement`)

El usuario le preguntó al responsable de la API por qué septiembre llega
solo hasta el 13-09 y le dieron una ruta nueva:
`https://medidas.api.coordinador.cl:443/medidas-v2/measurement?channelId=1%2C3&measurePointId=ARENA_220_JT1_ARE&period=202609150000`,
y el esquema de la respuesta (de Swagger, con valores de ejemplo, no una
respuesta real). No se pudo consultar desde el contenedor (la red no
llega a esa API); se le dejó al usuario un script suelto para ver una
respuesta real, que todavía no corrió.

- **`Descarga_PRMTE.extraer_datos_api_v2()` + `traducir_v2()`**: la
  respuesta v2 se traduce a las columnas de la v1 (correspondencia uno a
  uno según el esquema), así que `Claves_Balance`, `Puntos_fallidos.xlsx`,
  el ⚠, etc. no cambian. `USAR_API_V2 = True`; en `False` vuelve a la v1.
- **Una llamada por canal**, como antes, aunque la v2 acepta `1,3`: el
  `slugCanal` de cada fila sale del canal pedido (la homologación cruza
  por punto + slug) y se toma solo `channel<N>` del canal pedido (si la
  v2 devuelve todos los canales en cada fila, tomar los dos en las dos
  llamadas duplicaría la energía).
- **`period`**: `FORMATO_PERIODO_V2 = "{periodo}010000"` (desde el día 1
  00:00). Supuesto, no confirmado: el ejemplo traía `202609150000`.
- **Errores**: un 4xx ya no se reintenta 10 veces (con 94 llamadas eran
  ~15 minutos para nada); las primeras respuestas de error de la API se
  muestran en el log y, si no llega nada, en el error de la ventana. Eso
  es lo que va a decir rápido si el `period` o la clave están mal.

**Verificación:** `tests/test_api_medidas_v2.py` (nuevo, 4 pruebas):
traducción a columnas v1 tomando solo el canal pedido (con `channel2`
lleno y `channel1`/`channel3` juntos en cada fila); `descargar()` +
`construir_por_clave()` con respuestas v2 sintéticas de septiembre (cambio
de hora y valores hasta el 20-09) dan **exactamente** lo mismo que con la
v1, huecos incluidos; un 400 sale en el error con su texto; un 403 se pide
una sola vez por punto y canal. 199 pruebas, 0 salteadas con tkinter.
Compila. **Sin probar contra la API real**: ver pendiente.


## 2026-10-13 — Cada paso se corre solo: hoja `Centrales`, columna `Central` y dos errores de COMPENSACION_CENTRAL

El usuario corre los pasos a medida que le llega cada entrada (E Costos un
día, RE545 al otro, la compensación después) y pidió que nada falle por
correrlos por separado ni abra planillas que no hacen falta. Propuso
copiar el `Resumen BESS` de `Centrales.xlsx` a una hoja de la planilla y
dejar escrito, al importar, el nombre nuestro de cada central.

**Dos errores al correr COMPENSACION_CENTRAL sola** (commits de la misma
sesión, antes de lo demás):
- `'NoneType' object has no attribute 'columns'`: `Centrales.xlsx` solo
  se leía si se pedía E Costos, RE545 o el Resumen; la compensación sola
  le pasaba `None` a `construir_mapa_propietario`.
- `TRA-010 CRITICA ... 'NoneType' object is not subscriptable`: la
  conciliación de energía corría siempre, también sin Medidores leído, y
  dejaba la corrida NO APROBADA. Ahora solo corre si se recalcula E Costos
  o RE545.

**Hoja `Centrales`** (`HOJA_CENTRALES`, última del libro, sección
`"centrales"` de `SECCIONES_CONSOLIDADO`): `Resumen BESS` con su título
y, al lado, el `Diccionario` crudo celda por celda (así los dos formatos
del Diccionario se siguen leyendo igual; prueba de ida y vuelta con los
dos). Su botón "Actualizar" es lo único que abre `Centrales.xlsx`. Todo
lo demás (`generar_consolidado`, `generar_pagos_bess`, `generar_cmg`) usa
`obtener_centrales()`: la hoja si está; si el libro es de antes, lee
`Centrales.xlsx`, avisa, y `generar_consolidado` deja la hoja escrita de
paso. Los pasos de cálculo la leen con la misma apertura del libro que el
resto de las hojas.

**Columna `Central`** (`COLUMNA_CENTRAL`): el nombre Balance_BESS,
homologado una vez al importar.
- "Ofertas SSCC por día": al lado de `Nombre` (`agregar_central_ofertas`).
  `calcular_r` busca por ahí (`centrales_ofertas`); sin la columna (libro
  viejo) homologa con el Diccionario como antes.
- Hoja `FD`: al final de cada bloque (`agregar_central_fd`, desde
  `mapa_unidad_fd_a_central`, el par Balance_BESS→FD leído al revés).
  `leer_fd_consolidado` acepta los bloques con y sin la columna. E Costos
  `AM:AR` arma el cruce central→unidad desde esa columna
  (`dic_mapeo_desde_fd`), con el Diccionario solo de respaldo para lo que
  la hoja no cubra (así FD-007 y DIC-001 siguen distinguiéndose igual).
  Las unidades sin central se avisan en el log al importar.

**`Ofertas SSCC` sola** ya no rehace Medidores desde `Medidas_SAE.xlsx` +
SoC: lee la hoja `Medidores` escrita (`_leer_medidores_del_libro`). En
"Ejecutar todo" pasa a depender de `consolidado:medidores` en vez de
`medidas_sae`. `consolidado:centrales` es dependencia **opcional** de
todas las hojas (ordena y deja viejo, no bloquea: cada paso sabe caer a
`Centrales.xlsx`).

**De paso:** `leer_centrales`, `leer_cmg`, `construir_fd` y
`Desempeno_Horario.construir_tablas_fd` abrían un `pd.ExcelFile` solo para
mirar los nombres de hoja y no lo cerraban (en Windows puede dejar el
archivo tomado): ahora con `with`.

**No cambió:** la hoja `Subastas` sigue abriendo el `SSCC_Desempeño_*`
para su FD y el Vector de Participación CSF: usa `CTF Horario` y la
alternativa TG/TV, que la hoja `FD` no guarda. Moverlo exigiría agregar
otro bloque a la hoja `FD`.

**Verificación:** `tests/test_pasos_sueltos.py` (nuevo, 13 pruebas): con
la hoja `Centrales` copiada y `Centrales.xlsx` borrado, E Costos, RE545,
COMPENSACION_CENTRAL, PRORRATA_RETIROS y Resumen corren de a uno sin
error, sin abrir `Centrales.xlsx` y sin TRA-010; E Costos y RE545 dan
exactamente lo mismo leyendo la hoja que leyendo el archivo; libro viejo
cae al archivo con aviso; sin hoja ni archivo, error que lo dice; ida y
vuelta de los dos formatos del Diccionario; `Ofertas SSCC` sola sin
`Medidas_SAE.xlsx` ni SoC; columna `Central` en FD (ida y vuelta) y en
Ofertas, y E Costos igual a la referencia con un Diccionario **sin**
columna FD. Se ajustaron `test_orquestador` (la sección nueva) y
`test_planillas_ordenadas` (la última hoja es `Centrales`). 212 pruebas,
13 salteadas (tkinter). Compila. **Sin probar contra un libro real.**

## 2026-10-13 (2) — FD y FMA salen de la hoja Subastas y se aplican en RE545

Pedido del usuario: *"revisa lo del FD porque se aplica más adelante,
hay que evitar que se genere un doble descuento: quitarlo de la hoja
subastas y calcularlo y aplicarlo en los cálculos cuando corresponda"*, y
*"lo mismo con el FMA"*.

**Dónde se aplicaban (revisado):** `Subastas!P` (FD) y `Subastas!Q`
(FMA) se calculaban al importar Subastas, y el único consumidor era
RE545: `AI:AN`/`AO:AT` son el SUMIFS de esas columnas y
`AU = Σ reserva × FD × FMA`. E Costos aplica su FD desde la hoja `FD`
(`AM:AR`) y nunca leyó esas dos columnas; el FMA no se aplica en E Costos
(igual que la planilla 11). En el código no había un FD aplicado dos
veces, pero el dato vivía en dos lugares (hoja FD y Subastas!P), que es
justo lo que permite el doble descuento si alguien lo usa de los dos.

**Cambio:**
- `Subastas` llega hasta `Energía SSCC` (B:O). `construir_subastas_desde_accdb`
  ya no recibe tablas de FD/FMA, y la sección `subastas` ya no abre el
  `SSCC_Desempeño_*` ni las salidas de FMA.
- Hoja nueva **`FMA`** (sección `"fma"`, entre `Subastas` y `FD`): las
  cuatro tablas de `cargar_tablas_fma()` (CPF, CSF, CTF por unidad y por
  configuración), una al lado de la otra con su título (`TITULOS_FMA`).
  No se aplica nada al importarla.
- `factores_subastas.py` (nuevo): `tablas_fd_desde_hoja()` arma las
  tablas de FD por unidad y hora desde la hoja `FD` (mismas claves y
  mismo Vector de Participación CSF que `construir_tablas_fd`);
  `leer_fma_consolidado()` lee la hoja `FMA`; `subastas_con_fd_y_fma()`
  agrega en memoria las columnas `FD` y `FMA` a Subastas con las mismas
  `calcular_fd_subastas`/`calcular_fma_subastas` de siempre. Si la hoja
  es de antes y trae FD/FMA escritos, se reemplazan.
- `construir_dic_reservas_subastas` suma por nombre (`Energía SSCC`,
  `FD`, `FMA`), no por posición.
- RE545 lee las hojas `FD` y `FMA`; sin la hoja `FMA`, error que dice
  que hay que generarla (sin eso el FMA quedaría en 0 en silencio).
- "Ejecutar todo": tarea `consolidado:fma` (las salidas de FMA son
  dependencia opcional); `consolidado:subastas` ya no depende de
  `fd_sscc` ni de FMA; `pagos:re545` depende de `consolidado:fd` y
  `consolidado:fma`.
- `leer_tabla_bajo_titulo()` (lectura.py): las tablas con título se
  releen sin `header=` de pandas, que renombraba un encabezado repetido
  en la fila (`Año` de CPF y `Año` de CSF → `Año.1`). Lo usan las hojas
  `FMA` y `Centrales`.

**Verificación:** `tests/test_pasos_sueltos.py` +4 pruebas: con un
`SSCC_Desempeño_*` sintético (BESS, SAE y una térmica TG, dos horas "No
Participó"), las tablas CPF, CSF y de participación armadas desde la hoja
`FD` (ida y vuelta por Excel) son **idénticas** a las de leer el archivo,
para todas las unidades BESS/SAE; una Subastas vieja con `FD`/`FMA` = 99
no se usa (salen los de las hojas); la hoja `FMA` va y vuelve igual; RE545
sin hoja `FMA` da error claro. El caso de `test_control_corrida` ganó su
hoja `FMA`. 216 pruebas, 13 salteadas (tkinter). Compila. **Sin probar
contra un libro real.**

## 2026-10-13 (3) — Actualizar una hoja ya no reescribe el libro entero

Pedido del usuario: *"la hoja centrales se demora mucho en armar,
debería ser rápido [...] que se copien, se cierre y se peguen en el
documento de salida"*.

**Medido** (libro sintético de 61 MB con hojas de ~27.000 filas, como
uno real lleno): actualizar `Centrales` tardaba **430 s**, y casi todo
era de la escritura: `openpyxl.load_workbook` del libro entero para
preservar las hojas que no cambiaban (182 s) y volver a guardarlo
completo (119 s), más la copia celda por celda. Leer `Centrales.xlsx`
era despreciable. Le pasaba a **cualquier** botón de una hoja sola.

**Cambio:** `Script/nucleo/xlsx_rapido.py` (nuevo). Las dos escrituras
escriben solo las hojas de la pasada en un libro temporal (`.~nuevas_…`,
con el mismo código y formato de siempre) y `pegar_hojas()` arma el
libro final copiando el zip viejo entrada por entrada **comprimida tal
cual** (no se descomprime ninguna hoja que no cambia) y poniendo el XML
de las nuevas en su lugar:
- textos compartidos del temporal → texto en línea (`inlineStr`), así no
  se toca el `sharedStrings.xml` del libro;
- estilos: cada estilo de la hoja pegada se busca en el `styles.xml` del
  libro y, si no está, se agrega **como texto** (no se reescribe el XML:
  un libro guardado por Excel declara espacios de nombres que un parser
  descartaría);
- hojas nuevas: entrada en `workbook.xml`, sus relaciones y
  `[Content_Types].xml`; orden según `ORDEN_HOJAS_SALIDA`, y
  `localSheetId` acomodado si hay nombres definidos;
- se escribe a `.~Balance_BESS.xlsx` y recién al final `os.replace`: si
  algo falla, el libro anterior queda intacto.
`escritura.py` ve el libro existente solo por los nombres de sus hojas
(`_LibroEnZip`); el archivo de control sigue con openpyxl (es chico).

**Resultado:** el mismo caso, **0,8 s**. Las 7 hojas que no se tocaron
quedan idénticas byte a byte; zip válido; abre con pandas, openpyxl
completo y LibreOffice; la hoja pegada conserva negrita, formato de
número y panel fijo. Probado también sobre un libro guardado por
LibreOffice (otro `styles.xml`, prefijos en la raíz) y después
recalculando E Costos encima.

**Verificación:** `tests/test_xlsx_rapido.py` (nuevo, 5 pruebas):
reemplazar una hoja deja las demás idénticas y lee bien textos con
`< & "` y tildes; agregar y ordenar; estilos de la hoja pegada y de las
no tocadas; un `workbook.xml` "estilo Excel" (prefijo en la raíz); y
`escribir_salida` con una sola hoja no reescribe las otras ni deja
temporales. 221 pruebas, 13 salteadas (tkinter). **Sin probar con Excel
de Windows**: ver pendiente.

## 2026-10-13 (4) — "Ejecutar todo": el botón Ejecutar se bloqueaba por el Excel de prorrata

Reporte del usuario (captura): en "Ejecutar todo", con las hojas tildadas
("Rehacer todo", o tildando una hoja, que arrastra todo lo que sale de
ella), el botón **Ejecutar** quedaba deshabilitado: "hoja
'PRORRATA_RETIROS' / 'Resumen': falta el Excel de prorrata de retiros".
*"Quiero correr lo seleccionado, no todo"*.

`planificar()` solo dejaba afuera lo que espera una entrada tardía
(`ENTRADAS_TARDIAS`) en la selección por defecto ("Solo lo que falta");
en una selección a mano lo marcaba "bloqueada" y eso bloqueaba toda la
corrida. Ahora `_sacar_las_que_esperan_entradas_tardias()` aplica el
mismo criterio a cualquier selección: esas hojas (y lo que sale de ellas)
quedan fuera con un aviso ("queda fuera de esta corrida: falta … Se puede
hacer después con su botón") y el resto se ejecuta. Lo que falta por otro
motivo (una entrada inicial, una dependencia sin tildar) sigue
bloqueando.

**Verificación:** `tests/test_orquestador.py` +2 pruebas (todo tildado sin
el Excel de prorrata → se puede ejecutar, PRORRATA_RETIROS y Resumen
afuera con aviso; tildar una hoja sola tampoco se bloquea; sin el SoC
sigue bloqueando). 223 pruebas, 13 salteadas (tkinter).

## 2026-10-15 — COMPENSACION_CENTRAL: total por central de cada hoja de cálculo

Pedido del usuario: un cuadro con el total por central para cada tipo de
cálculo (E Costos y RE545), intermedio entre el detalle por ciclo/ventana
y el total por empresa.

`compensacion.total_por_central(detalle)` suma el detalle de cada hoja por
(central, empresa); `construir_compensacion_central` sigue devolviendo sus
tres tablas (no cambia la firma), y `proceso` arma los dos cuadros nuevos y
se los pasa a `escribir_pagos_bess`. La hoja queda con cinco cuadros, cada
uno separado por una columna en blanco: `B:E` E Costos por central y ciclo,
`G:I` E Costos total por central, `K:N` RE545 por central y ventana, `P:R`
RE545 total por central, `T:U` total recibido por empresa (antes `H:K` y
`N:O` para RE545 y empresa; nada lee esas posiciones).

**Verificación:** `tests/test_compensacion_central.py` +2 pruebas (suma por
central y cierra con el total por empresa; sin detalle queda vacío con sus
columnas); `tests/test_pasos_sueltos.py` revisa los cinco títulos de la
hoja. 225 pruebas, 13 salteadas (tkinter).

## 2026-10-15 (2) — Ofertas SSCC: la hora 1 del cambio de hora no se exige

Pedido del usuario: en septiembre hay cambio de hora; la hora 1 del día 6
no existe en las ofertas, así que no tiene que contar para decidir si la
oferta del día está completa.

`construir_resumen_ofertas_sscc` daba un servicio por completo solo con
**24** periodos ofertados; el 6-09-2026 (23 horas) nunca llegaba y el día
quedaba con `Oferta completa = 0`. Ahora exige los periodos que existen ese
día local: `ofertas_sscc.horas_del_dia(anio, mes, dia)` los saca de
`America/Santiago` (zoneinfo; un periodo `p` existe si `p-1:00` local hace
ida y vuelta por UTC sin moverse). Si la máquina no tiene base de zonas
horarias, cae a la regla vigente (primer domingo de septiembre sin hora 1).
El día del cambio de vuelta (abril, 25 horas) se siguen exigiendo los 24
periodos: las ofertas vienen en 1..24. Si se oferta la hora 1 del día 6
igual, no molesta (se exige que estén las requeridas, no que sean
exactamente esas).

**Verificación:** `tests/test_ofertas_cambio_hora.py` (nuevo, 5 pruebas):
horas del 6-09 y de días normales; el día 6 sin hora 1 queda completo, el
5 sin hora 1 no, y el 6 al que le falta otra hora tampoco. Probada también
la regla de respaldo sin zoneinfo. 230 pruebas, 13 salteadas (tkinter).

## 2026-10-15 (3) — Cambios de hora detectados solos (`cambio_hora.py`)

Pedido del usuario: que los cambios de hora se detecten automáticamente
(pasó un script que recorre las horas en UTC y avisa donde cambia el
desfase de `America/Santiago`), y que al elegir el AAMM en la ventana se vea
si el mes tiene cambio y cuándo. Por ahora lo usan solo las ofertas; hay
otros casos del cálculo que el usuario está revisando.

**Módulo nuevo `Script/nucleo/cambio_hora.py`**, con el método del usuario:
recorre el mes (un día antes y uno después, para no perder un cambio en el
borde) hora a hora en UTC y, donde cambia el desfase, arma un `CambioHora`
con el día afectado, el desfase anterior/nuevo, el tipo (`adelanta` /
`atrasa`) y los periodos 1..24 que no existen o que se repiten.
- Septiembre (adelanta): el domingo tiene 23 horas, no existe la hora 1
  (6-09-2026, 5-09-2027, 2-09-2029...).
- Abril (atrasa): el **sábado** tiene 25 horas, la hora 24 se repite
  (4-04-2026, 3-04-2027, 7-04-2029...).
- `horas_del_dia(anio, mes, dia)` (las ofertas) salió de `ofertas_sscc.py`
  y vive acá. El día que se atrasa exige las 24 (los archivos vienen 1..24).
- Sin base de zonas horarias (Windows sin `tzdata`) cae a la regla vigente
  (primer sábado de septiembre/abril a las 24:00) y lo dice en el texto.
  Se agregó `tzdata` a `requirements.txt`. La primera versión de la regla
  usaba "primer domingo", que fallaba en abril 2029: la prueba compara la
  regla contra tzdata en 2026-2035.

**Ventana:** debajo del recuadro AAMM, una línea con el cambio del mes (en
naranja si hay) o "Sin cambio de hora en el mes"; se actualiza al tipear y
al confirmar el AAMM se escribe también en el log. **Ofertas SSCC:** el log
del resumen dice el cambio del mes y qué hora no se exige.

**Verificación:** `tests/test_cambio_hora.py` (nuevo, 6 pruebas). 236
pruebas, 13 salteadas (tkinter). **La ventana no se probó**: en esta
máquina no hay tkinter; falta abrirla en Windows y mirar la línea nueva con
2609, 2604 y 2607.

## 2026-10-15 (4) — Medidores: faltaba la hora 24 del 5-09 y del 6-09

Reporte del usuario: en la hoja `Medidores` de septiembre falta la hora 24
del día 5 y del 6. Las dos salían de `Claves_Balance` (de ahí viene `Hora`
de `Medidas_SAE.xlsx` → `Medidores`):

1. **6-09 numerado 1..23.** `construir_calendario()` contaba las horas del
   día (`cumcount // 4 + 1`): el día de 23 horas empezaba en la 01:00 con
   `Hora = 1` y terminaba en la 23. Ofertas SSCC, Subastas y FMA usan el
   periodo de la hora local (00:00 = 1 … 23:00 = 24), donde ese día no
   existe la 1. Ahora `Hora = hora local + 1`: el 6-09 va de 2 a 24. En
   abril la hora local que se repite (23:00 del sábado) toma 24 la primera
   vez y 25 la segunda, igual que antes y que la planilla.
2. **5-09 sin la 24 cuando los valores venían en la hora que no existe.**
   `descartar_hora_inexistente()` deja, por cada UTC repetido, la hora local
   con más valores; si ganaba la falsa (00:xx del 6-09), se quedaba con esa
   etiqueta y el 5-09 perdía sus 23:xx (y el SoC de las 23:xx no cruzaba).
   Ahora conserva esos valores pero con la hora local que sí existió (la
   más temprana del par, que es la del UTC).

Sigue sin fechas fijas: todo sale de la descarga. **Hay que volver a
generar `Medidas_SAE.xlsx` y después `Medidores`** para que el libro tome
el cambio. `Hora Mes` (cuartos acumulados / 4) no se tocó.

**Verificación:** `tests/test_claves_balance.py` +2 pruebas (5-09 1..24
con valor en la 24 y 6-09 2..24, ganen los valores la hora real o la
falsa; abril 1..25). Reproducidos los dos síntomas con el código anterior.
238 pruebas, 13 salteadas (tkinter). **Sin datos reales de septiembre en
el contenedor**: confirmar en el libro del usuario.

## 2026-10-15 (5) — SoC en los días de cambio de hora

Pedido del usuario: verificar que el SoC no tenga problemas con el cambio
de hora. El SoC del SCADA viene en hora local sin zona y se cruza con
Medidores por `clave + intervalo` (`construir_medidores`).

- **Septiembre:** con el arreglo de la entrada (4) cruza completo: el 5-09
  tiene las 23:xx con su SoC y el 6-09 empieza en la 01:00, como el SCADA.
  Con el código anterior (si los valores venían en la hora que no existe)
  quedaban 4 cuartos sin SoC por central (00:xx del 6-09, aviso "4 de
  2,876 intervalos sin SoC") y el SoC de las 23:xx del 5-09 no se usaba.
- **Abril (ya existía, arreglado):** (1) Medidores se ordenaba por
  `clave, intervalo` (hora local) y la hora repetida quedaba intercalada
  24, 25, 24, 25…; las columnas recursivas (Ventana, ciclos) dependen del
  orden. Ahora se ordena por `clave, Cuarto de Hora` (numerado en UTC).
  (2) Las dos pasadas de las 23:xx tomaban el mismo SoC (el último del
  SCADA). Ahora, si el SCADA trae la hora dos veces, la primera pasada va
  con la primera y la segunda con la segunda; si la trae una vez, las dos
  usan ese valor. El aviso de timestamps duplicados de `extraer_soc` dice
  que en abril los de la hora repetida son normales.

**Supuesto sin confirmar:** cómo trae el SCADA real la hora repetida de
abril (una o dos veces) y si en septiembre salta la 00:xx. Cubiertos los
dos casos.

**Verificación:** `tests/test_soc_cambio_hora.py` (nuevo, 3 pruebas). 241
pruebas, 13 salteadas (tkinter).

## 2026-10-15 (6) — CMg: la hora que no existe y la FECHA con separador de miles

Reporte del usuario sobre los CMg de septiembre/abril: (a) la FECHA
`AAAAMMDD` se ve como número con separador de miles; (b) el CSV trae la
hora que se elimina, toda en cero ("no creo que afecte, verifica"); (c) la
hora 25 de abril ya viene como 25.

**(b) sí afectaba, y mucho.** El CMg se cruza con E Costos / RE545 por
`barra + Cuarto de Hora` del mes (`_buscar_cmg`). `construir_cmg_desde_csv`
numera el Cuarto de Hora con los bloques que trae el CSV: con la hora 1 del
6-09 adentro, septiembre quedaba con 2.880 cuartos y Medidores con 2.876, así
que **desde el 6-09 00:00 todo el resto del mes tomaba el CMg de una hora
antes**. Ahora `generar_cmg` saca de `cambio_hora` las horas que no existen
y `construir_cmg_desde_csv(..., horas_inexistentes=...)` las borra antes de
numerar: el 6-09 empieza en la hora 2 con el cuarto 481, igual que
Medidores, y el mes cierra en 2.876. El log dice cuántas filas se sacaron y
si venían en cero (si alguna trae CMg ≠ 0, avisa con "OJO"). Además, si el
día del cambio el CSV no trae los cuartos que corresponden (92 / 100),
avisa que no va a calzar con Medidores. `Extrae_CMG_barras` sigue sin
importar `nucleo`: las horas se las pasa quien llama.

**(c) abril:** con HORA 25 el sábado queda con 100 cuartos, 24 y después 25
en orden, igual que Medidores (entrada (4)). Sin cambios.

**(a) formato:** `formato.formatear_hoja` ponía `#,##0` a toda columna
entera. Ahora una columna de fechas `AAAAMMDD` (todos los valores) o con
título `Año`/`FECHA`/`AAMM`… va con formato `0`. Solo aspecto, el valor no
cambia.

**Verificación:** `tests/test_cmg_cambio_hora.py` (nuevo, 5 pruebas):
septiembre 2.876 cuartos, el 6-09 arranca en la hora 2 = cuarto 481 y el
7-09 calza; sin las horas queda en 2.880 (el bug); aviso si la hora sacada
traía valores; abril con hora 25 sin cambios; FECHA y Año con formato `0`.
Corrido además `generar_cmg` sobre un caso sintético. 246 pruebas, 13
salteadas (tkinter). **Hay que regenerar `cmg.xlsx` y la hoja `CMg`** (y
después E Costos / RE545) de septiembre.

## 2026-10-15 (7) — Hoja FD ordenada, encabezados con color y FD en el cambio de hora

Pedido del usuario: (1) ordenar la hoja FD, quitar las auxiliares (A, M,
N, Q, AE, AF), separar bien las tablas CSF y CPF; (2) en **todas** las hojas,
encabezados "Azul, Énfasis 1, Oscuro 50%" `#244062`, letra blanca en negrita,
y enmarcar ("si aumenta mucho el tiempo, dejalo sin enmarcar"); (3) FD en
el cambio de hora: la hora 0 del 6-09 viene ("No participó", una unidad con
valores) → descartarla y dejarla en 0; en abril las horas van de 0 a 24.

**(1) Hoja FD.** Se preguntó por N y AF: son `Central`, que E Costos usa
para cruzar sin homologar; el usuario eligió dejarla al final. Salen `id`
(Hora Mes & Unidad) y la copia de `Hora Mes` de cada tabla
(`hojas_entrada.fd_para_hoja`), y CPF va a una columna de CSF (antes fijo
en Q). `leer_fd_consolidado` lee las dos formas (la de antes empieza con
`id`, la nueva con `Hora Mes`; un CSF viejo y un CPF nuevo miden lo mismo y
se distinguen por eso) y **repone** `id` y la copia: el cálculo ve los
mismos bloques que antes.

**(2) Formato** (`formato.formatear_hoja`, todas las hojas de los dos
libros): las filas de encabezado (títulos de cuadro, grupos y nombres de
columna) con relleno `#244062`, letra blanca en negrita, centradas y con
ajuste de texto; cada tabla (columnas contiguas con nombre) con su
**contorno** enmarcado hasta su última fila. Se probó enmarcar celda por
celda: 30.000 × 60 pasaba de 3 s a 28 s, así que quedó solo el contorno
(4,5 s).

**(3) Cambio de hora — y un error de cruce que no se había visto.** El
`Hora Mes` de FD era `(día-1)*24 + hora + 1` (días de 24 horas) y E Costos
busca el FD por `Hora Mes & Unidad` con el `Hora Mes` de Medidores, que es
correlativo. Desde el 6-09 el FD cruzaba una hora corrida (y en abril, al
revés). Ahora `_hora_mes_fd_correlativa` cuenta igual que Medidores usando
`cambio_hora`: el 6-09 la hora 1 es la 121; en abril la hora 24 del sábado
(periodo 25) es la 97 y el domingo 0 la 98. La hora que no existe queda
**sin Hora Mes ni id** (no cruza con nada) y con sus valores en 0 (CSF
G:L; CPF W:AA, AC, AD; no se toca "Cuenta con equipo registrador"); el log
dice cuántas filas y cuántas traían valores.

**Verificación:** `tests/test_fd_hoja_y_cambio_hora.py` (nuevo, 5
pruebas): septiembre CSF y CPF, abril, mes normal igual que la fórmula;
hoja sin auxiliares, `Central` al final, una columna de separación, color,
letra, marco y lectura con `id` rearmado. Revisada a ojo convertida a PDF
con LibreOffice. 251 pruebas, 13 salteadas (tkinter). **Hay que regenerar
FD** (y después E Costos / RE545) de septiembre.

## 2026-10-15 (8) — Hoja Subastas sin auxiliares y Hora_mes en el cambio de hora

Pedido del usuario: en Subastas, quitar las auxiliares (B, C, L, M de la
hoja; "M no estoy seguro, me sale vacío"); y en el cambio de hora, en los
Access la hora 25 de abril ya viene como 25 y la 1 de septiembre no existe
(desde ahí, -1).

**Hoja.** En la hoja (que empieza en A) B = `Control`, C = `Sub_Baj`,
L = `Clave horaria`, M = `Ciclo` (vacía: el ciclo se calcula en E Costos).
`Control` y `Sub_Baj` sí los usa el cálculo (prorratas, FD/FMA de
subastas, ciclo), pero salen de `Concepto` (=LEFT(C,3) y el signo).
`subastas_para_hoja` las saca al escribir y `reponer_auxiliares_subastas`
las vuelve a armar al leer la hoja en `proceso` (único lector), en el
orden de siempre; una hoja de antes, que las trae, queda igual.

**Hora_mes.** Era `(DIA-1)*24 + HORA`, días de 24 horas, mientras
Medidores es correlativo: desde el cambio, el cruce por Hora_mes quedaba
corrido una hora. El cálculo correlativo que se hizo para FD pasó a
`cambio_hora.hora_mes_correlativa(fechas, periodos)` y lo usan FD
(periodo = hora + 1) y Subastas (periodo = HORA). Septiembre: 6-09 hora 2
= 121, 7-09 hora 1 = 144; abril: sábado hora 25 = 97, domingo hora 1 = 98.
El aviso "el día trae N horas" ahora compara contra lo que ese día tiene
(25 el sábado de abril) en vez de 24 fijo, y el log dice el cambio del
mes. `dia_cambio_hora` (el ajuste de la planilla 3) queda solo si se pasa
explícito.

**Verificación:** `tests/test_subastas_hoja_y_cambio_hora.py` (nuevo, 6
pruebas). 257 pruebas, 13 salteadas (tkinter). **Hay que regenerar
Subastas** (y después E Costos / RE545) de septiembre.

## 2026-10-15 (9) — FMA en el cambio de hora (CPF y CTF)

Pedido del usuario: ver cómo trataba el cambio de hora el script original
de FMA (`entradas_sscc.py`). Respuesta: no lo trataba. CPF: `Hora = fila
+ 1` y el operador cambiaba a mano el nombre del archivo (líneas
comentadas `..._utc-3.xlsx`, `tabla_resumen_5_4_2025_UTC-4.xlsx`); CSF:
concatena; CTF: `tz_localize(None)`, que borra el desfase (lo único que
traía la información) y en abril junta las dos pasadas de las 23:xx.

**Reportes reales que pasó el usuario** (`tabla_resumen_6_9_2026`,
`tabla_resumen_4_4_2026` y `..._UTC-4`). Las columnas T-/T+ (frecuencia
del sistema, iguales en todas las unidades) sirven de huella: en abril la
fila k del `UTC-4` es la k+1 del sin sufijo en todo el día. Conclusión: el
sin sufijo va en el desfase vigente **al empezar el día** (sáb. 4-04:
UTC-3 → filas 0..23 = horas 1..24; dom. 6-09: UTC-4 → filas 0..22 = horas
2..24 y la 23 ya es el 7-09), y la última fila del `UTC-4` es la segunda
pasada de las 23:00 = **hora 25**. Esto cierra el pendiente del FMA CPF
de septiembre (la hipótesis UTC-4 era correcta).

- **CPF** (`Indices_FMA.construir_fma_cpf`): lee todos los reportes del día
  (`buscar_tablas_resumen`: el sin sufijo primero y las variantes
  `_UTC±N`), lleva cada fila a la hora local real (`America/Santiago`,
  desfase del nombre o el del inicio del día) y descarta las que caen en
  otro día (ese día tiene su reporte; el log lo dice). Entre reportes del
  mismo día manda el sin sufijo; los otros solo agregan lo que falta (la
  25). Sin tzdata: `fila + 1` como antes, con aviso.
- **CTF**: antes de borrar el desfase, `construir_fma_ctf` agrega la
  columna `Hora t0` (1..24, 25 para la segunda pasada) y
  `Subastas/Fma.tablas_ctf` la usa si está.
- **CSF**: sin cambios. El 6-09 no trae la hora 0, así que `Hora Día + 1`
  ya da 2..24. Abril: pendiente (no hay archivo).

**Verificación:** con los tres reportes reales: abril 25 horas por
unidad, la 25 con la huella de la última fila del `UTC-4`; septiembre
2..24. `tests/test_fma_cambio_hora.py` (nuevo, 4 pruebas, reportes
sintéticos con la misma forma; los reales no se suben al repo). 261
pruebas, 13 salteadas (tkinter). Hay que regenerar el FMA de abril y
septiembre.


## 2026-10-15 (10) — Medidores: faltaba la hora 22 del 5-09 (utcRange corrido en la API v2)

Reporte del usuario: a Medidores le falta la hora 22 del 5-09, en todas
las centrales. Con un script de prueba de una vez (`probar_hora_22.py`,
fuera del repo) se consultó la API v2 real (ARENA_220_JT1_ARE, 202609):

- `dateRange` viene bien: cada fila con su desfase (-04:00 hasta el 5-09,
  -03:00 desde el 6-09 01:00) y **sin** la hora que no existe (la v1 sí
  la traía);
- `utcRange` viene corrido una hora en las 20:xx del 5-09: le aplica el
  horario de Chile a la hora UTC, y la 00:xx UTC del 6-09 (que en Chile
  no existe) la pasa a 01:xx. Las 20:xx y las 21:xx del 5-09 quedan con
  el mismo `utcRange`; `descartar_hora_inexistente` las tomaba por la
  hora fantasma de la v1 y descartaba las 21:xx (hora 22): 2.872 cuartos
  en vez de 2.876.

**Arreglo** (`Claves_Balance.normalizar_fechas` / `utc_desde_local`): si
todos los `intervalo` traen desfase (y no es 0/'Z', que en Chile no
existe), el UTC se calcula de ahí y no se usa el `intervaloUtc` de la API;
el log dice cuántas filas difieren. Sin desfase (o 'Z'), como antes. La
hora fantasma de la v1 se sigue resolviendo igual. De paso se silencia el
FutureWarning de pandas por ofsets mezclados (ya se cubría valor por
valor).

**Verificación:** `tests/test_api_v2_utc_corrido.py` (nuevo, 2 pruebas)
reproduce la respuesta real: con el código anterior da 2.872 (falla), con
el nuevo 2.876, 5-09 1..24 con la 22 en las 21:00, 6-09 2..24 y Hora Mes
correlativo (118 / 121). 263 pruebas, 13 salteadas (tkinter). Hay que
volver a traer `Medidas_SAE.xlsx` y después Medidores.

## 2026-10-15 (11) — "Ejecutar todo" con el árbol, y subastas consolidadas afuera

Pedidos del usuario: (1) en la ventana de "Ejecutar todo" tienen que
aparecer todas las cosas con botón de la ventana principal y las hojas del
Excel como sub-ítems dentro del libro, con cuadro selector; (2) las
subastas se consolidan afuera y después el botón de su hoja se las lleva;
(3) para después: hojas de cálculo sin auxiliares (anotado en pendientes).

**(2) Subastas consolidadas.** Paso nuevo, como CSV de CMg → `cmg.xlsx`:
botón **Consolidar** en la fila nueva `Subastas/subastas_AAMM.xlsx`
(`nucleo.consolidar_subastas`): junta los Access de `DB subastas/` con
`Ofertas_Adjudicadas.construir_crudo` (PO + PID desde su hora, sin
CANTIDAD MW = 0; el mismo archivo que dejaba `entradas_sscc.py`). La hoja
`Subastas` ahora se arma desde ese Excel
(`construir_subastas_desde_consolidado` → `construir_subastas_desde_crudo`)
y ya no abre los Access; sin el consolidado, el error dice que hay que
consolidar. `construir_subastas_desde_accdb` queda para pruebas. En el
orquestador: grupo/tarea `subastas_xlsx` (recurso "subastas", depende de
`subastas_db`) y la hoja `Subastas` pasa a depender de `subastas_xlsx`.

**(1) La ventana de "Ejecutar todo"** se arma con el orden y la sangría
del árbol (`revisar_estructura`): cada paso bajo el título de su carpeta
(solo carpetas que tienen algo con botón), y `Balance_BESS.xlsx` con su
propio cuadro que tilda/destilda todas sus hojas ("N de 12 hoja(s)
tildada(s)"), con las hojas debajo, en el orden del libro. Tildar sigue
arrastrando lo que sale de ahí, y lo que espera el Excel de prorrata sigue
quedando fuera con su aviso.

**Verificación:** `tests/test_subastas_hoja_y_cambio_hora.py` +2
(consolidar escribe `Subastas/subastas_2609.xlsx`, la hoja que sale de ahí
es igual a la del crudo, Hora_mes 121 el 6-09, fila del árbol "ok"; sin
consolidado el error dice "Consolidar"); `tests/test_orquestador.py`
ajustado al grafo nuevo; `tests/test_ventana_ejecutar_todo.py` (nuevo,
ventana real): botón "Consolidar" en su fila, todas las tareas en la
lista, el orden del árbol, y el cuadro del libro tilda y destilda las
hojas. En el contenedor se instaló `python3-tk` para Python 3.12: con
`xvfb-run -a python3.12 -m unittest discover` corren las 267 sin saltear
ninguna. Captura de la ventana revisada a ojo. Falta verla en Windows.


## 2026-10-15 (12) — Lo que quedó viejo pasa a "pendiente" en la ventana

Pedido del usuario: *"si yo modifico las medidas, todo lo que está ok pase
a pendiente, si es que depende de medidas. Así con todo."*

- **`Script/nucleo/vigencia.py`** (nuevo), llamado al final de
  `revisar_estructura`: con el **mismo grafo de "Ejecutar todo"**
  (`orquestador.TAREAS`: requisitos, depende y depende_opcional), una fila
  "ok" pasa a "pendiente" si algo de lo que usa es más nuevo que ella, o si
  algo de lo que usa quedó viejo (en cadena; TAREAS está en orden de
  dependencia, así que sale en una pasada). El detalle dice el motivo:
  "desactualizado: cambió cmg.xlsx después de generarlo" o "usa hoja
  'CMg', que está desactualizado". Como `planificar` toma "hecho" = fila
  "ok", "Ejecutar todo" propone rehacer justo eso.
- **Fechas:** archivos, su fecha de modificación; `DB subastas/`, el Access
  más nuevo del período; sub-hojas de un archivo de entrada (Centrales,
  homologación), la del archivo; **hojas del libro**, cuándo se escribieron:
  **`Script/nucleo/sellos.py`** (nuevo) anota la hora de cada hoja escrita
  en `.sellos_Balance_BESS.json`, al lado del libro (`escribir_salida` y
  `escribir_pagos_bess`, solo las que esa pasada escribió). Solo cuentan
  filas que existen ("ok"). Margen de 2 s.
- **Libros de antes:** una hoja sin sello no tiene fecha y no avisa hasta
  que se vuelva a generar. Se probó usar la fecha del libro y daba falsas
  alarmas (cambia con cualquier hoja que se escriba).

**Verificación:** `tests/test_vigencia.py` (nuevo, 4 pruebas): se sellan las
hojas escritas; todo al día no marca nada; tocar `cmg.xlsx` deja viejas
justo `hoja 'CMg'` → E Costos, RE545 y COMPENSACION_CENTRAL (y no
Medidores ni Subastas), "Ejecutar todo" las propone, rehacer la hoja CMg
la deja ok pero el cálculo sigue viejo, y rehacer el cálculo deja todo al
día; un libro sin sellos no avisa. `test_xlsx_rapido` ignora el archivo de
sellos. 271 pruebas, 0 salteadas con tkinter.

## 2026-10-16 — Registro: control de tiempo y colores

Pedido del usuario: control de tiempo en el log (va a correr todo y mandar
el log para ver cuánto se demora cada cosa) y colores en el Registro:
verde ok, amarillo avisos, rojo errores.

- **Hora en cada línea** (`Balance_BESS.py`, `log`): `[HH:MM:SS +mm:ss]`,
  hora del reloj y tiempo desde que arrancó el proceso; al empezar, una
  línea "Inicio: … - <proceso>", y al terminar "Terminado - tiempo total …"
  (o "ERROR: terminó con problemas").
- **Duración de cada paso de "Ejecutar todo"** (`orquestador.ejecutar_plan`):
  "[grupo] Listo (2 min 14 s)." / "[grupo] ERROR (12,4 s): …", y el resumen
  final dice el total y, por paso, cuánto tardó y a qué altura de la
  corrida empezó (para ver qué esperó a qué). `formatear_duracion` en
  `nucleo`.
- **Colores** (`nivel_del_mensaje`): rojo `ERROR`, `Traceback`, "NO se
  corre", ": error"; ámbar `[AVISO]`, `OJO`, omitido, desactualizado,
  cambio de hora, incompleto…; verde lo que empieza con "Listo"/
  "Terminado", ": ok", "correctamente". El amarillo es ámbar oscuro
  (`#b8860b`): amarillo puro no se lee sobre blanco.
- **Archivo:** al terminar cada proceso el registro queda en
  `<caso>/Registro_ultima_corrida.txt` (se pisa en cada corrida), para
  mandarlo sin copiar a mano.

**Verificación:** `tests/test_ventana_registro.py` (nuevo, ventana real:
hora en cada línea, tags de color, archivo guardado) y
`tests/test_orquestador.py` +2 (duración por paso y en el resumen;
`formatear_duracion`). 275 pruebas, 0 salteadas con tkinter. Captura del
Registro revisada a ojo.

## 2026-10-16 (2) — Primera corrida real con tiempos: análisis y un arreglo de velocidad

El usuario corrió "Ejecutar todo" de 2609 con el control de tiempo (12 min
27 s). **Camino crítico:** Medidas_SAE (5:36) → entradas (2:18) → cálculo
(4:34) = 12:27 exactos; todo lo demás (CMg, FD, FMA, subastas) corrió en
paralelo y terminó a los 4:44, así que acelerarlo no acorta la corrida.

- **Medidas_SAE 5:36:** API por punto ~2:30; armado ~1 min, con **50 s
  entre "Armando calendario" y la línea siguiente**; Generación Real
  ~1:34 (API). Los 50 s eran míos: con desfases mezclados (`-04:00` /
  `-03:00`), `parse_fecha_mixta` caía al camino valor por valor (dos
  columnas) y `utc_desde_local` (entrada (10)) también iba fila por fila.
  **Arreglado:** camino rápido vectorizado para ISO con desfase (los
  primeros 19 caracteres = hora tal cual escrita) y `utc_desde_local`
  vectorizado (`to_datetime(utc=True, format="ISO8601")`). 356.624 filas:
  21,1 s → 2,6 s aquí (en su PC eran ~50 s). Mismo resultado (pruebas de
  cambio de hora y API v2 sin cambios).
- **Entradas 2:18:** leer el OfertasSSCC ~56 s (`iterrows` sobre todas las
  hojas) y escribir el libro ~56 s.
- **Cálculo 4:34:** lectura de hojas ~30 s (FMA 14 s), cálculo ~1:20
  (RE545 reservas 26 s), **escritura 3 min 14 s** — lo más grande de la
  corrida. Candidatos: carpeta en OneDrive (sincroniza mientras se
  escribe), formato/contorno de 2 hojas de ~37 mil filas × 47/59
  columnas, y el pegado en el zip. Pendiente medir por partes.
- Fuera del camino crítico: FD 2:18, de los cuales 1:42 es copiar el `.zip`
  del DCO, que trae nada ("sin Excel adentro").
- **Generación Real:** el aviso de filas fuera del calendario ahora dice
  qué hora local, de qué central y cuánta energía traían (ver pendiente).

**Verificación:** `tests/test_gen_real_cambio_hora.py` (nuevo). 276
pruebas, 0 salteadas con tkinter.


## 2026-10-16 (3) — Tiempos dentro de la escritura del libro

Para encontrar en qué se van los 3 min 14 s de la escritura del cálculo
(entrada (2)): `escribir_salida` y `escribir_pagos_bess` registran cada
tramo con `_Cronometro` ("  escritura: abrir el libro existente (x s)",
"armar las hojas", "formato (encabezados, anchos, numeros, marco)",
"guardar el archivo temporal", "pegar las hojas en el libro", y en el
cálculo "Control_corrida.xlsx (Alertas y Ejecucion)", más el total).
Pendiente: con el próximo log real, atacar el tramo más largo. 276
pruebas.

## 2026-10-16 (4) — Generación Real (opreal): la hora 25 de abril iba al domingo

Pregunta del usuario: opreal puede traer formatos horarios distintos,
¿está cubierto? No lo estaba. Con un script de una vez
(`probar_opreal_horas.py`, fuera del repo) el usuario bajó la API real para
3-5/04 y 5-7/09 de 2026 (`prueba_opreal_horas.xlsx`). Columnas:
`topologyTimeDateMeasure` ("2026-04-04Z", solo fecha), `topologyTimeHour`,
`topologyTimeLevel` = "hour". Resultado:

- días normales: 1..24 (1 = 00:00), como se suponía;
- **6-09 (23 h): 1..24**, con la hora 1 (las 00:00, que no existen) **en
  cero** en todas las centrales (en ANDES IV, que inyecta ~50 parejo, se ve
  que es relleno). El código ya la dejaba fuera del calendario: eran las 8
  filas del aviso de la corrida real, sin energía perdida;
- **4-04 (25 h): 1..25**, la 25 es la segunda pasada de las 23:00. **Bug:**
  la 25 caía en las 00:00 del domingo y se sumaba a su hora 1 (ANDES IV con
  ~101.700 kWh en vez de ~50.850), y la segunda pasada de las 23:00 del
  sábado quedaba sin energía.

**Arreglo** (`Generacion_Real`): `expandir_a_cuartos` lleva cada hora a su
hora local con una columna `vez` (0 = primera pasada, 1 = la 25), y
`pegar_calendario` cruza por `intervalo + vez` contra el calendario
(ordenado por Cuarto de Hora, la repetida numerada con cumcount). Ya no se
toma "la primera ocurrencia". Con los datos reales de abril: sáb 24 =
50.847, sáb 25 = 50.850, dom 1 = 50.848 kWh, y el total cruzado igual al
de la API.

**Verificación:** `tests/test_gen_real_cambio_hora.py` +2 (abril con 1..25
contra el calendario real de `Claves_Balance`; septiembre con la hora 1 en
cero: queda fuera y el aviso dice "venian en cero"). 278 pruebas, 0
salteadas con tkinter. Hay que volver a traer `Medidas_SAE.xlsx` de abril.

## 2026-10-21 — Revisión de observaciones de la reliquidación de enero (sin cambios de código)

El usuario está reliquidando enero (2601) y trajo observaciones hechas a
`11_PAGOS_BESS_2601_*.xlsm` para ver si el cálculo actual en Python las
corrige. Resultado: obs. 1 (FD aplicado dos veces en la descarga de E
Costos) **corregida** (`calcular_au_av` usa la energía a Pmax sin FD; el FD
se aplica una vez en el Descuento FD); obs. 3 ("SSCC última hora" sin
referencia a la central) **corregida** (usa la propia fila y agrupa por
clave); obs. 2 y obs. 4 y los hallazgos de la revisión quedan en
"Pendientes abiertos". También se armaron páginas explicativas del cálculo
(fuera del repo): paso a paso de E Costos y de RE545.

## 2026-10-22 — Repo ordenado: `desarrollo/` y `explicacion/`

Pedido del usuario: dejar en una carpeta todo lo que es bitácora,
comunicación entre IAs y pruebas, y en otra lo que se arma ahora (las
páginas que explican E Costos y RE545). `REGLAS.md`, `METODOLOGIA.md`,
`MAPA.md`, `BITACORA_BESS.md`, `BITACORA_CRA.md` y `tests/` pasaron a
`desarrollo/` con `git mv` (se conserva el historial). Las pruebas importan
ahora `desarrollo.tests.*` y calculan la raíz con `parents[2]`; se agregó
`desarrollo/__init__.py` para que `python -m unittest discover` desde la raíz
las siga encontrando. README y REGLAS actualizados con las rutas nuevas.

**Verificación:** 278 pruebas, 12 salteadas, antes y después del movimiento.


## 2026-10-22 (2) — `explicacion/`: páginas paso a paso con contenido y diseño separados

Pedido del usuario: trabajar las páginas de explicación con ChatGPT (diseño)
y Claude (teoría) vía GitHub. Se armó `explicacion/` con `re545.html` y
`ecostos.html`, que se abren con doble clic. Contenido en `contenido/*.js`
(textos con `{placeholders}`), diseño en `estilos.css`, `pagina.js` y
`figuras.js`. El ejemplo (`datos/ejemplo.js`) lo genera
`generar_ejemplo.py` corriendo las funciones reales de `Script/nucleo`, así
que si cambia el cálculo cambian los números. Contrato y reparto de archivos
en `explicacion/README.md`. Sin letras de columnas de Excel en los textos.
Se aclaró en RE545 que la energía almacenada suma solo cargas (pregunta del
usuario en el artefacto).

**Verificación:** las dos páginas renderizan sin errores de consola ni
placeholders sin reemplazar; 278 pruebas OK (12 salteadas).

## 2026-10-22 (3) — Obs. 4: curva descendente de RE545 por central + ventana

`calcular_bk_bl_bm_bs_re545` buscaba el k-ésimo CMg de cada puesto (BM)
entre todas las filas de la hoja con el mismo BK (suma de CMg promedio),
como el `LARGE(IF(BK=BK(i), BL), k)` del .xlsm. Dos BESS en la misma barra
tienen el mismo BK y sus bloques se mezclaban (curva 135, 135, 128, 128…).
Ahora agrupa por central + ventana + BI, la misma clave G + T + BI que el
usuario puso en la macro. Prueba nueva `desarrollo/tests/test_re545_curva.py`
(una central y dos en la misma barra); falla con el código anterior.

Nota: BI se reinicia solo cuando cambia la ventana, no la central. En un mes
real no importa (la ventana pasa de la última a 1 al cambiar de central).

**Verificación:** 280 pruebas OK (12 salteadas); el ejemplo de
`explicacion/` no cambia (una sola central).

## 2026-10-26 — Obs. reliquidación: remuneración por E Costos y RE545 a la vez

Observación: en "Compensación Total" algunos ciclos aparecían pagados por los
dos métodos. Venía de la planilla usada en febrero. En Python no pasa: el
ciclo de E Costos es la misma ventana de RE545, cada ventana va a un solo
método según su oferta completa y en la otra hoja queda con energía 0
(comprobado con el caso de ejemplo: ventana completa → monto E Costos 0).
**Cerrada: corregida.**

## 2026-10-26 (2) — Obs. 4 revertida temporalmente

A pedido del usuario se devolvió `Script/nucleo/re545_componentes.py` a su
estado anterior a `b19e1b6` y se sacó `desarrollo/tests/test_re545_curva.py`:
tiene que aplicar y comparar otro cambio primero, y la obs. 4 movería el
resultado. Queda en Pendientes abiertos con cómo volver a aplicarla.

## 2026-11-02 — Obs. 4 reaplicada y última ventana del mes pagada

- **Obs. 4:** vuelven `Script/nucleo/re545_componentes.py` y
  `desarrollo/tests/test_re545_curva.py` tal como quedaron en `b19e1b6`
  (BM por central + ventana + BI).
- **Última ventana del mes:** se quitó el `(AX<>31)` de la Energía
  Disponible en `construir_resumen_ventanas_re545`. Criterio del usuario:
  la primera ventana (0) y la última se pagan parciales en el mes, como ya
  pasaba en meses de 28 a 30 días. Responde la observación de marzo 2026
  (planillas 2603 Definitivo 01-03). Se aparta de la letra de la RE545
  ("ventanas cuyo término haya ocurrido dentro del periodo de
  facturación"). La macro `Calcular_RE545` se corrige igual (quitar el
  bloque "AX <> 31" del cálculo de BC). Prueba nueva
  `desarrollo/tests/test_re545_ultima_ventana.py`: la ventana 31 da la misma
  Energía Disponible que la 30; falla con el código anterior.

**Verificación:** 281 pruebas OK (12 salteadas). Página RE545 actualizada.

## 2026-11-02 (2) — Cierre de pendientes con el usuario

- **Eficiencia de RE545** (usar la de la central completa): no se acoge.
- **Obs. 2** (tope de capacidad en la Energía Disponible): no se acoge.
- **FD en E Costos y dirección del FD/umbrales:** el usuario indica que ya
  está aplicado: lo hizo otro chat en `main` (commit `87c31a7`, "metodo
  nuevo del FD"), traído a esta rama con un merge de `main`.
- **Regla de los 10 kWh:** sigue en el tintero.
- Inyección real por puesto (BS) y oferta completa por día: siguen abiertos,
  en explicación al usuario.

## 2026-10-26 — Medidas (API v2): la hora 25 de abril no aparecía

Reporte del usuario: al correr las medidas de abril 2026 no toma la hora
25. Revisado `Claves_Balance`: con `dateRange` bien marcado (-03:00 la
primera pasada de las 23:xx del 4-04, -04:00 la segunda) el calendario sí
da 1..25. Pero desde el arreglo de septiembre el UTC se saca de la hora
local con su desfase; si la API marca **las dos pasadas con el mismo
desfase**, las dos quedaban con el mismo UTC, el calendario no veía hora
repetida y la segunda pasada se sumaba en la 24 (doble).

**Arreglo** (`normalizar_fechas`): donde el UTC de la hora local choca
entre filas distintas y el `intervaloUtc` de la API no, se usa el de la
API (en septiembre es al revés y sigue igual). Además
`avisar_hora_repetida` deja un **AVISO** en el log si el día que se atrasa
la hora el calendario no trae la 25 (con cuántos cuartos trae), por si la
API directamente no entrega la segunda pasada.

**Verificación:** `tests/test_api_v2_abril.py` (nuevo: desfases correctos,
misma marca en las dos pasadas, sin la segunda pasada). 281 pruebas.
Pendiente: confirmar con el log real de abril cuál de los casos es
(líneas "choca con otra" o "AVISO ... hora repetida").

## 2026-10-26 (2) — Ofertas SSCC: la hora 25 del sábado de abril

Pregunta del usuario: en el OfertasSSCC del mes con cambio de hora la
columna E va de 1 a 25, ¿está considerado? **No lo estaba:**
`_normalizar_periodo` solo aceptaba 1..24 (la 25 se descartaba) y
`horas_del_dia` del sábado de abril devolvía 1..24, así que la oferta del
día quedaba completa aunque faltara la 25.

**Arreglo:** `_normalizar_periodo` acepta el entero 25 y
`cambio_hora.horas_del_dia` del día que se atrasa la hora devuelve 1..25
(la repetida numerada después de la 24, como en Medidas, CMg, FMA y
Subastas). Para la oferta completa del sábado se exigen las 25; el log de
ofertas lo dice. Septiembre sin cambios (2..24).

**Verificación:** `tests/test_ofertas_cambio_hora.py` +4 (sábado con 25
horas; con la 25 completo; sin la 25 incompleto; la 25 no reemplaza a
otra hora), `test_cambio_hora` ajustada. 285 pruebas.

## 2026-11-02 — Calculo E Costos: método nuevo del FD (macro SSCC_Calcular_Integrado)

Antes del cambio se creó la rama **`Definitivo-Agosto`** con el estado de
`main` usado para el definitivo de agosto (base para reliquidar agosto).
`main` sigue como continuación.

El usuario entregó la macro activa de Calculo E Costos: conserva el
cálculo histórico hasta AF y reemplaza AG:AZ por un método integrado
(AG:BC). **Cambio de fondo:** el FD se aplica a la energía medida de cada
cuarto de hora, en su propia hora, antes de acumular y repartir en la
curva; ya no hay "Descuento FD".

- **Prorrata (AG:AL):** tabla dinámica de Subastas por **Concepto**
  (CPF(-), CPF(+), CSF(-), CSF(+)) en vez de Control, dividida por el total
  de la fila; (-) y (+) por separado. Solo filas con Adj SSCC = 1.
  Supuesto (sin confirmar contra el libro): la hoja "Prorrata SSCC" de la
  macro es esa misma dinámica en % del total de la fila (su control exige
  que las prorratas sumen 100%).
- **FD (AM:AR):** clave = Hora Mes de la fila + unidad (antes: la hora
  reordenada de la curva, Y / AC). Solo si la prorrata del servicio <> 0;
  lo que falta o no es numérico, 0 con alerta.
- **AS / AT** = I / J × Σ(prorrata × FD). **AU / AV** = acumulados como N/O
  sobre AS/AT. **AW / AX** = la asignación de AE/AF con máx(AU/AV) y Pmax.
  **AY / AZ** = promedio de la curva AB/AD (la de siempre) en las filas con
  asignación <> 0, por AW/AX, con los umbrales globales ΣI > 10 / ΣJ < -10.
  **BA** = AY + AZ. **BC** "Monto a compensar" = MAX(0, (ΣBA − ΣU)/n).
- Se eliminaron el descuento FD, la tabla de umbrales de Subastas!S:W y el
  Ciclo de Subastas (`ecostos_ciclo.py` → `ecostos_valorizacion.py`).
- Alertas nuevas: `PRO-003`, `FD-008`, `VAL-001`.

**Verificación:** `tests/test_ecostos_fd_nuevo.py` (nuevo, 8 pruebas, caso
a mano: 50 kWh × (0,5×0,9 + 0,5×0,8) = 42,5; asignación 100+70 / −100−4;
monto 177,25). Pruebas de FD y prorrata adaptadas. 293 pruebas.

## 2026-11-02 (2) — Ventana del cambio de hora: "Oferta Completa" exigía 96 cuartos

Reporte del usuario: en RE545, la "EalmT" (energía almacenada en el
periodo) de la tabla por central y ventana sale en 0 en la ventana 5 para
todas las centrales; en el Excel con la macro sí hay valores.

**Causa:** `construir_resumen_ventana_oferta` marca una ventana como
completa si la suma de "Oferta completa del día" de sus cuartos llega a 96
(24 h × 4). La ventana 5 de septiembre (5-09 10:00 → 6-09 09:59) cruza el
cambio de hora: no existe la hora 1 del 6-09, tiene 92 cuartos y nunca
llegaba a 96. Ninguna central quedaba completa → Medidores!T = 1 → toda su
energía iba a Calculo E Costos y RE545 quedaba sin energía en esa ventana.
En abril pasaba lo mismo al revés con la ventana 4 (100 cuartos, hora 25).

**Arreglo:** `_ajuste_ventanas_cambio_hora` (desde `cambio_hora`) suma o
resta 4 cuartos por cada periodo repetido o inexistente a la ventana donde
cae (periodo ≥ hora de inicio → ventana del mismo día; si no, la del día
anterior). `construir_ofertas_sscc` pasa año y mes. Agosto no tiene cambio
de hora: `Definitivo-Agosto` no se ve afectado.

**Verificación:** `tests/test_ofertas_cambio_hora.py` +4 (septiembre 92,
abril 100, una hora sin ofertar sigue incompleta, mes normal igual). 297
pruebas. Hay que volver a generar Medidores/Ofertas SSCC del mes y los
cálculos.

## 2026-11-02 (3) — FMA CPF del 6-09: el reporte del DCO va en hora local (se corría una hora)

Reporte del usuario (comparando con el cálculo antiguo en Excel): en el
nuevo, el FMA CPF(-) del día 6 queda en 0 en varias BESS donde el antiguo
trae 0,1344; y el CSF(-) del día 8 en Del Desierto.

**CPF día 6 — era nuestro.** El 2026-10-15 (9) se supuso que el
`tabla_resumen` sin sufijo del 6-09 iba en UTC-4 (fila 0 = 01:00 = hora 2).
Con los reportes reales del 5, 6 y 7-09 y `subastas_2609.xlsx` se cruzó la
participación de cada BESS del reporte (columnas indic CPF+/-: "NP" = no
participa) contra sus subastas CPF(+)/(-) adjudicadas: con **fila + 1**
calzan los tres días (0 descalces el 5 y el 7; el 6 solo la fila 0, que es
la hora que no existe); con fila + 2, 14 a 17 descalces por día. El mismo
cruce con el `SSCC_Desempeño` (CPF Horario) da hora + 1 todo el mes. O
sea: el reporte va en hora local y el 6-09 la fila 0 es la 00:00
inexistente. **Arreglo** (`_periodos_del_reporte`): el desfase del día se
toma con `fold=1` (el que rige después del salto), así la fila 0 cae en el
día anterior y se descarta, y el resto queda en fila + 1. Abril no cambia.
Con el reporte real: La Cabaña 6-09 hora 20 = 0,1344, como el antiguo.

**CSF(-) día 8 en Del Desierto — no es un error del programa.** El FMA CSF
se multiplica por el Vector de Participación del desempeño, por Hora Mes.
El programa cruza la hora correcta (hora del desempeño + 1, Hora Mes
correlativa en los dos lados): Del Desierto "No Participó" a las 20:00 y
21:00 → las subastas de las horas 21 y 22 quedan en 0. El Excel antiguo
sumaba 1 a la Hora_mes de Subastas después del día del cambio
(`IF(F9>$F$2,1,0)`) y en septiembre leía la participación de la hora
siguiente (la 22 tomaba las 22:00, que sí participa; la 20 tomaba las
20:00, que no).

**Verificación:** `tests/test_fma_cambio_hora.py` ajustada al reporte en
hora local. 297 pruebas. Hay que volver a generar el FMA de septiembre.

## 2026-11-02 (3) — Merge de `main` (FD nuevo de E Costos) en esta rama

Se trajo `main` (método nuevo del FD en E Costos, hora 25 de abril en
medidas/ofertas, FMA CPF). Las pruebas nuevas de `main`
(`test_api_v2_abril.py`, `test_ecostos_fd_nuevo.py`) quedaron en
`desarrollo/tests/`. 300 pruebas OK (12 salteadas).

La página de E Costos quedó desactualizada con el merge; se rehízo en la
entrada siguiente.

## 2026-11-02 (4) — RE545: la inyección real de cada puesto sale del bloque correcto

`calcular_bk_bl_bm_bs_re545`: BS (inyección real del puesto) ahora sale del
mismo bloque que BM (el k-ésimo de mayor CMg de la hora), no del bloque en la
posición k en el tiempo. Antes, si la inyección cambiaba dentro de la hora,
la caja libre (Pmax/4 − BS) se calculaba con la inyección de otro bloque y el
Componente 1 (y el 2) salían corridos. Prueba nueva en
`desarrollo/tests/test_re545_curva.py`; falla con el código anterior.
La macro `Calcular_RE545` tiene el mismo problema (BS por BR+S+G+E).

Cerrados con el usuario: oferta completa por día (ventanas 24/25) **no se
acoge**, queda como está.

**Verificación:** 301 pruebas OK (12 salteadas).

## 2026-11-02 (5) — Página de E Costos con el método nuevo del FD

`explicacion/`: `generar_ejemplo.py` lee las columnas nuevas (energía
ajustada, asignación, valorización, monto) y ya no genera el escenario "sin
subasta en la hora 1". `contenido/ecostos.js` pasa a 9 pasos: filtrar → ajustar
la energía de cada hora por prorrata × FD → Pmax → bloques → ordenar CMg →
puestos → Componente 1 (sin descuento FD) → Componente 2 → monto, con una nota
de qué cambió respecto del método anterior. `figuras.js`: nueva `ajuste`,
fuera `dual` y `precios_descuento`; `puestos`, `bloques` y `wf_c1` usan la
energía ajustada. Ejemplo: factor 0,9, descarga y carga ajustadas 5.400 kWh,
C1 583.200, C2 494.000, monto 89.200.

**Verificación:** las dos páginas renderizan sin errores ni placeholders.

## 2026-11-03 — Formato de PRORRATA_RETIROS y COMPENSACION_CENTRAL

Pedido del usuario (las dos hojas): fila 1 vacía (sin el título de la hoja),
filas 1 y 2 de alto 14,5; el título de cada cuadro (fila 2) combinado sobre su
cuadro, sin fondo, en negrita y en el azul del encabezado, en una sola línea;
la columna del cuarto de hora al ancho de su nombre.

- `formato.formatear_hoja(..., fila_titulos_cuadro=2)` (desde
  `escritura._FILAS_TITULO_CUADRO`): combina cada título sobre las columnas de
  su cuadro y, si no cabe, ensancha la **última** columna del cuadro. Un texto
  combinado sobre varias columnas ya no decide el ancho de la primera (vale
  para todas las hojas, también los grupos de Calculo E Costos/RE545).
- PRORRATA_RETIROS: comentario con la fórmula en `I3` (`Pago(e,q) = M(q) ×
  p(e,q) / Σ_k p(k,q)`) y `M3` (`Total(e) = Σ_q Pago(e,q)`).
  `xlsx_rapido.pegar_hojas` ahora pasa los comentarios (comments + VML y las
  relaciones de la hoja) al pegar; antes solo pasaba el XML de la hoja. Los
  comentarios de la versión anterior de la hoja se sacan.
- COMPENSACION_CENTRAL: fila 3 con el formato de encabezado (no estaba en
  `_FILAS_ENCABEZADO`). Quedan tres cuadros: `B:F` detalle por central y
  ciclo/ventana (sin Empresa; Ecostos, RE545 y Total), `H:L` por central
  (con Empresa; Ecostos, RE545 y Total), `N:O` total por empresa (sin
  cambios). `compensacion.detalle_combinado` / `por_central_combinado`.
- Autofiltro en el detalle, ya aplicado (`Total ≠ 0`, filas ocultas). Un
  filtro oculta filas enteras, así que las filas en cero van al final del
  detalle: quedan debajo de los otros dos cuadros, que son más cortos. Si no
  lo fueran, el filtro queda puesto sin aplicar (antes que tapar filas de otro
  cuadro). Se agregó la columna Total para poder filtrar "cero en los dos".

**Verificación:** `tests/test_compensacion_central.py` +4 pruebas (cuadros
combinados; títulos, alto, comentarios, filtro y filas ocultas en el libro
escrito dos veces); `test_pasos_sueltos` revisa los tres títulos. 305
pruebas, 17 salteadas.

## 2026-11-03 (2) — FMA sin CTF; fila vacía arriba en Subastas y FMA

Pedido del usuario: sacar el CTF de la hoja FMA y de la ventana (no se usa:
las BESS no prestan CTF), **sin borrar el programa**; una fila vacía al
inicio de Subastas y de FMA, y en FMA cada tabla con su "Cuadro N° …" en el
formato de PRORRATA_RETIROS (letra azul, sin fondo).

- `parametros.FMA_CON_CTF = False` es el único interruptor. Apagado: la fila
  `fma_ctf` sale de `revisar_estructura` (ventana), la tarea `fma_ctf` sale de
  `orquestador.TAREAS` (y de la dependencia opcional de la hoja FMA),
  `cargar_tablas_fma` no lee el `fma_cft` ni avisa que falta, y
  `TITULOS_FMA` queda con CPF y CSF. `Indices_FMA.py`, `construir_fma_ctf`,
  `generar_fma(tipos={"ctf"})` y el cálculo del CTF en `fma.py` quedan como
  estaban: con `True` vuelve todo. Las filas CTF de Subastas (si hubiera)
  quedan con FMA 0, igual que cuando faltaba el archivo.
- Hoja FMA: fila 1 vacía, `Cuadro N° 1 — FMA CPF (fma_cpf)` /
  `Cuadro N° 2 — FMA CSF (fma_csf)` en la fila 2 (combinado sobre su tabla),
  encabezados en la 3. `leer_fma_consolidado` busca la fila de títulos
  (`lectura.fila_de_titulos`) y acepta también los títulos de antes, así que
  un libro viejo se sigue leyendo sin regenerar la hoja.
- Hoja Subastas: fila 1 vacía (alto 14,5), encabezados en la 2. Se lee con
  `lectura.leer_hoja_con_fila_vacia` (encabezado en la 1 si el libro es de
  antes).

**Verificación:** `test_pasos_sueltos` +2 (FMA con cuadros y sin CTF; FMA de
antes se sigue leyendo); `test_subastas_hoja_y_cambio_hora` y
`test_origenes_fd` ajustadas. 307 pruebas, 17 salteadas.

## 2026-11-03 (3) — Títulos de cuadro a la izquierda; Resumen y Subastas con cuadro; sin filtro

Pedido del usuario:
- Títulos de cuadro (fila 2) alineados a la izquierda (`formato.formatear_hoja`).
- Hojas `Resumen` y `Subastas`: fila 1 vacía, `Cuadro N° 1 — …` en la fila 2,
  encabezado en la 3 (las dos en `_FILAS_TITULO_CUADRO`). Se leen con
  `lectura.leer_hoja_con_fila_vacia`, que toma como encabezado la primera
  fila con más de una celda con algo (libros de antes: la fila 1).
- COMPENSACION_CENTRAL: **sin autofiltro** (se quitó
  `_filtrar_sin_compensacion`); el detalle vuelve a ir ordenado por central
  y ciclo/ventana, con las ventanas de cada central juntas. Se mantiene la
  columna `Compensación Total [$]`.

**Verificación:** pruebas ajustadas (`test_compensacion_central`,
`test_subastas_hoja_y_cambio_hora`, lecturas del Resumen). 307 pruebas, 17
salteadas.

## 2026-11-03 (4) — Mismo formato en todas las hojas de la planilla

Pedido del usuario: en todas las hojas, fila 1 vacía y `Cuadro N° …` en la
fila 2 (sin fondo, letra azul, a la izquierda), columna A de margen (el primer
cuadro empieza en la B) y **una** columna vacía entre cuadros.

- Nuevas con título de cuadro: `Medidores`, `CMg`, `FD` (CSF y CPF),
  `Ofertas SSCC` (títulos sin el paréntesis "equivalente a …"), `Centrales`
  (`Cuadro N° 1 — Resumen BESS`, `Cuadro N° 2 — Diccionario`).
- Margen en A en todas: también `Calculo E Costos` / `Calculo RE545` (sin
  título de cuadro, siguen con encabezados de grupo en la fila 1),
  `Subastas`, `Resumen`, `FMA`. `escritura.COLUMNA_MARGEN`;
  `_escribir_tabla_con_titulo` separa con una columna (antes dos).
  PRORRATA_RETIROS queda `B:C`, `E:H`, `J:K` (comentarios ahora en `H3` y
  `K3`). `Control_corrida.xlsx` no cambia.
- Centrales: el Diccionario se escribe sin sus filas vacías de arriba, así
  sus encabezados caen en la fila de encabezados (antes la primera fila de
  la tabla salía vacía y los encabezados como dato). No cambia ninguna
  lectura: la fila de encabezados del Diccionario se busca.
- FD: `Central` es la primera columna de cada bloque (la lectura la vuelve a
  dejar al final, como espera el resto); las columnas `Respuesta …` (antes F,
  S y T) van a la izquierda con formato `0.00`; las unidades sin central en
  el Diccionario de la hoja Centrales **no se traen** (antes se avisaba y
  quedaban con `Central` vacía).
- Lecturas: `lectura.fila_de_encabezado` (salta la fila vacía y la de
  "Cuadro N°"), `leer_hoja_con_fila_vacia` y `sin_margen_izquierdo` (quita la
  columna A vacía). Ofertas, Centrales y FMA buscan los títulos en la fila 2
  o, en un libro de antes, en la 1, y aceptan también los títulos de antes.

**Verificación:** pruebas de formato ajustadas (FD, Subastas, FMA,
PRORRATA_RETIROS, Calculo E Costos). Corrida de punta a punta con todas las
hojas de entrada reescritas en el formato nuevo: Calculo E Costos, Calculo
RE545, COMPENSACION_CENTRAL, PRORRATA_RETIROS y Resumen dan idénticos al
libro de antes. 307 pruebas, 17 salteadas.

## 2026-11-03 (5) — Cada cruce busca con todos los nombres del Diccionario; formato de Control_corrida

Pedido del usuario: "para subastas, ofertas y todo, que se busque con todos
los nombres del diccionario [...] y que se indique tipo 'central conejo no
coincide con nombre de subastas del diccionario, pero sí se encuentra por el
nombre de FD'".

`nucleo/equivalencias.py` (`Equivalencias`): las filas del Diccionario
(formato nuevo) buscables por cualquiera de sus nombres. Cada cruce prueba
**primero** el nombre de su columna; si no está en la tabla de destino,
prueba los demás de la misma fila (orden Balance_BESS, Subastas, FD, Ofertas,
FMA_CPF) y, si alguno cruza, lo usa y avisa una vez por central y cruce:
`[AVISO] DIC-002: central 'X': su nombre FD del Diccionario ('…') no coincide
con las unidades de la hoja FD, pero sí se encuentra por su nombre Subastas
('…').` Va al log (y a la hoja Log de Control_corrida).

Dónde se aplica:
- Importar FD: unidad sin central por la columna FD → se busca en las otras
  columnas (`proceso`, antes de dejar afuera las que no tienen central).
- Importar Ofertas: lo que no cruza por Subastas ni Ofertas
  (`agregar_central_ofertas`).
- Calculo E Costos: central → unidad del FD
  (`ecostos._completar_mapeo_con_otros_nombres`).
- Calculo RE545: Configuración → unidad del FD (FD y participación CSF) y →
  central de FMA CPF (`factores_subastas._completar_con_otros_nombres`).

Un Diccionario en el formato viejo (bloques) no tiene filas: nada cambia.

Control_corrida.xlsx con el formato de la planilla: fila 1 vacía, `Cuadro N°
…` en la fila 2, margen en A; Ejecucion con dos cuadros lado a lado (estado y
entradas de la corrida), Alertas y Log con uno.

**Verificación:** `tests/test_equivalencias.py` (9 pruebas: búsqueda,
aviso único, formato viejo, RE545 FD y FMA CPF, Ofertas, E Costos); lecturas
del control ajustadas. Corrida de punta a punta igual que antes. 316
pruebas, 17 salteadas.

## 2026-11-03 (6) — Unidades de medida entre corchetes

Pedido del usuario: "agregar unidad de medida [...] entre corchetes []. Si
es CLP o USD igual".

`nucleo/unidades.py`: `NOMBRES_CON_UNIDAD = {hoja: {nombre interno: nombre
visible}}`. La escritura pone el nombre visible en la fila de encabezados
(`escritura._poner_unidades`, antes del formato) y las lecturas lo devuelven
al interno (`leer_hoja_con_fila_vacia`, `leer_tabla_bajo_titulo`,
`calculo_existente`): el cálculo sigue con los nombres de siempre y un libro
de antes se lee igual. Los `[$]` se muestran como `[CLP]`.

Unidades (revisadas en el código): `Gen_Unidad` kWh; CMg CLP/kWh
(`CMg[CLP/KWh]` de cmg_15min); `Energía SSCC` de Subastas MW (RE545 la pasa a
kWh del cuarto con /4·1000); SoC p.u. (RE545: SoC × Capacidad × 1000);
`Pmax [MW]`, `Capacidad [MWh]`; energías de E Costos/RE545 kWh; montos,
valorizaciones, C1/C2, RECIBE/PAGA/NETO CLP. Factores (FD, FMA, prorratas,
Eficiencia) sin corchetes.

Cerrado con el usuario (2026-11-03 (7)): `Energía mínima` sale de la hoja
Centrales (no la usa ningún cálculo; todo se busca por nombre de columna);
`intervalo` de Medidores es la fecha con hora:minuto → `intervalo [fecha
hh:mm]`; `Margen ultima hora` queda sin unidad; en E Costos `U` "Total" (grupo
Componente 2) se muestra `Total C2 [CLP]` y `BA` "Total [CLP]" (AY + AZ, el
Componente 1) `Total C1 [CLP]`.

**Verificación:** `tests/test_unidades.py` (+2); punta a punta con unidades
en todas las hojas: cálculos idénticos. 318 pruebas, 17 salteadas.

## 2026-11-03 (8) — Calculo E Costos en tres cuadros

Pedido del usuario, armado en conjunto en `desarrollo/notas_orden_ecostos.md`.

- `ecostos.CUADROS_CALCULO_E_COSTOS`: (1) Información y energía con
  FD-prorrata, (2) Componente 1, (3) Componente 2 y monto a compensar.
  `COLUMNAS_SALIDA_E_COSTOS` es su concatenación; `escritura.
  _escribir_cuadros_e_costos` los escribe lado a lado (margen en A, una
  columna entre cuadros, fila 1 vacía, título en la 2, nombres en la 3).
- Fuera de la hoja (siguen calculándose): CTF AI/AL/AO/AR y M, N, O, AE, AF
  (método anterior, no llegan al monto). `GRUPOS_CALCULO_E_COSTOS = ()`;
  prorratas y FD con prefijo ("Prorrata CPF(-)", "FD CPF(-)"), así los 41
  nombres de la hoja son únicos.
- `ecostos.ORIGEN_COLUMNAS_E_COSTOS`: comentario de origen en el encabezado.
- Panel fijo en `I4` (C:H, pedido del usuario).
- `calculo_existente` (proceso) detecta la fila de nombres: 3 en el formato
  nuevo de E Costos, 2 en RE545 y en un E Costos de antes.

**Verificación:** pruebas de la hoja ajustadas (tres cuadros, panel,
comentario de origen, columnas que salen). Caso completo antes/después:
COMPENSACION_CENTRAL, PRORRATA_RETIROS, Resumen y el monto de E Costos
idénticos. 319 pruebas, 17 salteadas.

## 2026-11-03 (9) — Calculo E Costos: fórmulas por fila, comentarios, Monto aparte con totales

Pedido del usuario sobre la hoja de 2026-11-03 (8):

- Sin comentario en B:H (Mes … Configuracion).
- `ecostos.FORMULAS_E_COSTOS`: lo que se calcula con datos de la misma fila
  va a la hoja como fórmula de Excel (AS, AT = energía × Σ prorrata·FD; S, T =
  energía × CMg; U = Adj × (S + T); BA = AY + AZ). El valor de Python sigue
  siendo el que alimenta el monto; verificado en LibreOffice con datos
  aleatorios: misma cifra (dif ≤ 4e-14). Costo en 30.000 filas: +3 s de
  escritura, +0,2 MB.
- Comentario en lo que mira otras filas (R, W, Y, AB, AC, AD, AU, AV, AY, AZ,
  BC) con cómo se obtiene y su condición.
- AU / AV: "Energía descargada / cargada por remunerar [kWh]".
- Monto a compensar en su propio cuadro (N° 4) y en verde; total del mes en la
  fila 1 sobre Total C1, Total C2 y Monto (`=SUM(...)`, formato `"Total: "#,##0`).
- Fórmulas sin valor guardado: el libro pide recalcular al abrir
  (`fullCalcOnLoad`), también cuando la hoja se pega en un libro existente
  (`xlsx_rapido._calcular_al_abrir`).
- `lectura.fila_de_encabezado` busca la fila de "Cuadro N°" en las primeras
  filas (la fila 1 de E Costos ya no está vacía una vez que Excel guarda los
  totales).

**Verificación:** prueba de la hoja ampliada (totales, fórmulas, verde,
cuadro 4, B:H sin comentario). 319 pruebas, 17 salteadas.

## 2026-11-03 (10) — Calculo E Costos: guion en las curvas monótonas sin fila

Pedido del usuario: en "Curva monotona CMg Descarga / Carga", el puesto que ya
no tiene una fila que cumpla (Adj SSCC = 1 y energía ≠ 0) se ve con "–" en vez
de vacío (`ecostos.SIN_PUESTO_E_COSTOS`, en `escritura._terminar_e_costos`).
Solo en la hoja: el cálculo sigue con el vacío y ninguna fórmula mira esas
columnas. "Bloque Mes Descarga / Carga" queda con su nombre. El Monto a
compensar se queda como valor (sin fórmula) y repartido en partes iguales en
el ciclo, como la macro (decidido con el usuario; ver notas).

**Verificación:** prueba nueva (puestos sin fila con guion); caso completo:
COMPENSACION_CENTRAL, PRORRATA_RETIROS y Resumen idénticos. 320 pruebas, 17
salteadas.

## 2026-11-03 (11) — Calculo RE545 en cinco cuadros

Pedido del usuario, armado en `desarrollo/notas_orden_re545.md` con el
mismo criterio que E Costos.

- `re545.CUADROS_CALCULO_RE545`: (1) Información y reservas, (2)
  Componente 1, (3) Componente 2, (4) Monto a compensar (verde); la tabla
  por central + ventana va como (5) "Resumen por central y ventana" (su
  primera columna ahora se llama "Central"). Fila 1 vacía (totales del mes
  sobre Total C1, Total C2 y Monto), título en la 2, nombres en la 3, margen
  en A, una columna entre cuadros, panel en I4.
- Fuera de la hoja (siguen calculándose): CTF ×6, M, N, O, BK y BY.
  `GRUPOS_CALCULO_RE545 = ()`; prefijos "Reserva / FD / FMA"; renombradas
  AU "Reserva con FD y FMA", BN "Energía asignada", BO/CC "Total C1/C2".
- `FORMULAS_RE545` (misma fila): AU, BO, BQ, BV, BW, CA, CC. AU solo como
  fórmula si el aporte de las CTF (que no se escriben) es 0 en todas las
  filas (`attrs["ctf_en_cero"]` en `renombrar_calculo_re545`; el FMA CTF(+)
  es la constante 1). Verificado en LibreOffice: mismas cifras, incluidas
  las celdas vacías (BO / CC con `IF(COUNT(...)<2,"",...)`).
- `ORIGEN_COLUMNAS_RE545` / `ORIGEN_RESUMEN_RE545`: comentario de origen y
  condición (B:H sin comentario).
- `escritura._escribir_cuadros` / `_terminar_cuadros`: lo común de las dos
  hojas de cálculo (E Costos los usa igual que antes).

**Verificación:** +2 pruebas (cinco cuadros, fórmulas, totales, verde,
comentarios; reserva como valor si hay aporte CTF). Caso completo:
COMPENSACION_CENTRAL, PRORRATA_RETIROS y Resumen idénticos; la reserva sale
como fórmula (aporte CTF = 0). 322 pruebas, 17 salteadas.

## 2026-11-03 (12) — Ventana "Ejecutar todo": parpadeo y rueda; estilos vacíos en xlsx_rapido

Pedido del usuario (video): al tildar una casilla la ventana "parpadea", y la
rueda del mouse sobre el diálogo mueve la ventana principal.

- Parpadeo: cada tilde destruía y volvía a crear todas las filas (y volvía a
  correr `revisar_estructura` sobre la carpeta). Ahora la lista se arma una
  vez al abrir y `repintar()` solo actualiza casillas, estado, motivo y el
  contador del libro.
- Rueda: el `bind_all` caía en la ventana principal para todo lo que no
  estuviera anotado. La lista y los avisos del diálogo se anotan como
  desplazables (y se olvidan al cerrar), y la rueda sobre otra ventana ya no
  mueve la principal.
- `xlsx_rapido._agregar_a_lista`: una lista de estilos vacía con atributos
  (`<fills count="0"/>`, como la guarda Excel) no se reconocía como vacía y
  pegar hojas caía con ValueError. Apareció corriendo las pruebas en otro
  entorno (Python 3.12); ya existía.

**Verificación:** +2 pruebas de ventana (fallan con el código anterior) y +1
de estilos. Pruebas de ventana corridas con `xvfb-run` en un entorno con
tkinter (python3.12 + venv): 325 pruebas, 0 salteadas; en el entorno normal
325, 19 salteadas (tkinter).

## 2026-11-03 (13) — Totales del Resumen; fórmula de prueba en los comentarios

- Resumen: total del mes en la fila 1 sobre RECIBE, PAGA (azul) y NETO
  (`=ROUND(SUM(...),0)`: verde si da 0, rojo si no — el rojo por el formato
  de número, el verde por la letra; `[Color10]` LibreOffice lo muestra casi
  blanco). `escritura._totales_resumen`.
- Comentarios de E Costos y RE545: en las columnas que se calculan mirando
  otras filas, la fórmula de Excel equivalente para la fila de ejemplo, con
  las letras reales ("para que los coordinados puedan probar"). Plantillas
  `FORMULAS_PRUEBA_E_COSTOS`, `FORMULAS_PRUEBA_RE545`,
  `FORMULAS_PRUEBA_RESUMEN_RE545` (cuadro 5); `escritura._formula_de_prueba`.
  No se escriben en las celdas. Las que necesitan otra hoja (Pmax,
  Capacidad, Eficiencia, Subastas) quedan solo con la explicación.
  Verificado en LibreOffice pegando cada fórmula en todas las filas de un
  caso calculado con las funciones reales: E Costos 9/9, RE545 15/15
  iguales al programa (un ajuste: el rango "filas siguientes" termina una
  fila después de la tabla, si no en la última fila se daba vuelta).

**Verificación:** +2 pruebas. 327 pruebas (19 salteadas en el entorno sin
tkinter; 0 en el de ventana).

## 2026-11-03 (14) — Alto fijo en la fila de nombres de columna

Pedido del usuario: con el panel inmovilizado, al volver a subir por la hoja
el encabezado aparecía con su color y su comentario pero sin las letras,
hasta hacer clic o zoom. La fila de nombres tenía texto ajustado y alto
automático: Excel lo recalcula al dibujar y, en el panel fijo, a veces pinta
el fondo sin el texto. `formato._alto_fijo_encabezado` le pone un alto fijo
(15 pt por línea, según el nombre más largo, el ancho de su columna y los
saltos de línea; tope 5 líneas). No se pudo reproducir en este entorno (no
hay Excel): queda por confirmar con el usuario.

## 2026-11-03 (15) — Rendimiento: escritura rápida, lector calamine, RE545 y Ofertas

Pedido del usuario: "mucho más rápido [...] que no cague la planilla, mismos
resultados". Tiempos del usuario (mes real, 37.388 filas): entradas 1 min
27 s, cálculo 4 min 29 s (escritura 195 s, de ella formato 63 s y guardar
89 s; Ofertas 36 s; RE545 27 + 12 s).

- **Escritura** (`relleno_rapido.py` + `escritura._volcar` +
  `xlsx_rapido._partir_para_relleno`): toda tabla de más de FILAS_MUESTRA
  filas se escribe con openpyxl solo hasta ahí (el esqueleto: encabezados,
  formato, comentarios, anchos, totales, con el código de siempre y la misma
  muestra) y sus filas de datos las genera `RellenoHoja` directo en XML con
  las mismas reglas (pandas + openpyxl + formatear_hoja + `_terminar_*`),
  ya con los estilos del libro final, en el momento de pegar. Medido con
  datos de tamaño real: escribir el libro de cálculo 387 s → 11 s (mismo
  tamaño de archivo, compresión de siempre). `test_relleno_rapido`: el libro
  sale igual celda por celda (valor, formato, fuente, relleno, borde,
  alineación, comentario, combinadas, panel, anchos, altos) que con
  `ESCRITURA_RAPIDA = False`; se comprobó que la prueba falla si se rompe el
  relleno.
- **Lectura** (`lector.py`): motor calamine de pandas (python-calamine,
  agregado a requirements.txt) para Balance_BESS.xlsx, Ofertas y Prorrata;
  verificado idéntico (valores y tipos) hoja por hoja; 4-6× más rápido. SOC,
  Medidas_SAE y SSCC_Desempeño (fechas de otros sistemas) siguen con
  openpyxl. Sin python-calamine instalado, todo con openpyxl como antes.
- **Ofertas**: se filtra BESS/SAE/BAT y _RS de una vez antes de recorrer
  fila por fila (antes `iterrows` sobre todas las centrales del sistema).
  194 mil filas: 18 s → 2,6 s, resultado idéntico (valores y tipos).
- **RE545**: `calcular_s_re545` vectorizado (14 s → 0,14 s) y
  `calcular_bk_bl_bm_bs_re545` con listas y memoria de `_normaliza_valor_vba`
  (Componentes 34 s → 1,8 s); idénticos fila por fila (incl. vacíos y
  empates).
- Comentarios con la fórmula de prueba: en español y con ";".

**Verificación:** 328 pruebas (19 salteadas en el entorno sin tkinter; 0 en
el de ventana, que además no tiene calamine y prueba el respaldo).

## 2026-11-03 (16) — Rendimiento (2): cálculo, paralelo y ventana

- E Costos: `calcular_fd_prorrateado` sin pd.Series por fila
  (`ecostos_prorratas._numero_de`), `calcular_n_o` vectorizado (con cumsum
  de numpy por grupo: el de groupby usa suma compensada y difería en el
  último decimal) y `calcular_y_ab_ac_ad` por posición. RE545: bucles de
  C1/C2 con listas. Todo idéntico (comparado contra el código anterior con
  vacíos y empates).
- Paralelo (`proceso.Bitacora`, `_lanzar_aparte`, `_resultado_aparte`):
  RE545 corre en otro proceso mientras se calcula E Costos (desde
  FILAS_PARA_PARALELO filas); en el consolidado, SSCC_Desempeño y Ofertas se
  leen en otros procesos mientras se leen SoC y Medidas_SAE (desde
  BYTES_PARA_LECTURA_APARTE). El registro (líneas y alertas) se repite en
  el mismo orden que en serie. Si el otro proceso no arranca o se cae, se
  hace en serie (probado con 'spawn', el modo de Windows); un error de los
  datos se levanta igual. `CALCULO_EN_PARALELO = False` lo apaga.
- Caso sintético del tamaño de un mes real (37.440 filas, 236 mil de
  prorrata): cálculo completo 196 s (código antes de hoy) → 17-18 s;
  comparado hoja por hoja con el código de antes: 0 celdas distintas.
- Ventana: sin barra de progreso (queda el tiempo); cada paso abre con un
  encabezado destacado (`ENCABEZADO_REGISTRO`) y cierra con su tiempo
  (`FIN_REGISTRO`); los mensajes del hilo llegan por una cola y se escriben
  de a tandas cada 100 ms, sin `update_idletasks` por línea (era lo que
  hacía que "Estructura del caso" se viera con filas repetidas al
  desplazarla durante una corrida).

**Verificación:** `test_paralelo` (+4), `test_relleno_rapido`; pruebas de
ventana con xvfb. 332 pruebas.

## 2026-11-03 (17) — Ofertas SSCC por central; matriz de centrales en Control_corrida

- Ofertas SSCC por día (`ofertas_sscc._ofertas_por_central`, Diccionario en
  el formato nuevo): cada nombre del archivo de ofertas se busca en la
  columna Ofertas del Diccionario y, si no está, en la de Subastas; si no
  está en ninguna NO se agrega (aviso con los descartados). Antes las
  equivalencias se tomaban por posición (Diccionario!E:F:G del formato
  viejo), que en el nuevo son otras columnas: salían nombres sin central y
  centrales repetidas (la de Medidores no se reconocía bajo su nombre de
  ofertas). Las centrales de Medidores sin ofertas se agregan una vez con
  oferta 0. La tabla trae la columna Central ya puesta. El formato viejo
  del Diccionario sigue igual.
- `matriz_centrales.construir_matriz_centrales` → hoja "Centrales por
  origen" de Control_corrida.xlsx: centrales (Resumen BESS + Medidores) por
  origen (Resumen BESS, Diccionario, Medidores, SoC, CMg por barra, Ofertas
  SSCC, Subastas, FD CSF, FD CPF, FMA CPF), con los mismos cruces del
  cálculo; "Sí (…)" en verde, "No (…)" en rojo. Se arma en el cálculo con
  lo ya leído.

**Verificación:** `test_ofertas_por_central` (+4), `test_matriz_centrales`
(+2).

## 2026-11-03 (18) — Cursor del AAMM y parte superior al estilo Revisor_Relq_15min

- Pedido: "el cursor de texto se queda parpadeando siempre en el cuadro de
  AAMM... que se quite cuando se hace clic en otra parte" y guiarse por la
  ventana del Revisor_Relq_15min (repo abby).
- `Balance_BESS.py`: `soltar_foco` (bind_all `<Button-1>`) le quita el foco a
  un campo de texto cuando se hace clic fuera de uno; el `<FocusOut>` sigue
  aplicando el AAMM. Enter tambien suelta el foco.
- Parte superior como en el Revisor: ruta de la carpeta alineada a la
  izquierda, marcos mas juntos (padx 14, pady 4), AAMM en Consolas 11 y
  boton azul "Ir a este mes".

## 2026-11-03 (19) — Obtencion de datos mas rapida, de punta a punta

- Pedido: "optimiza como puedas igual de como hiciste con la planilla
  principal, la obtención de datos y todo eso, de punta a punta... lo de
  hacerlo en paralelo". Mismos resultados: cada cambio se comparo contra
  el codigo anterior con datos del tamaño de un mes real.
- Escritura: `escritura.escribir_tabla_rapida` (esqueleto + relleno, como
  las hojas grandes) para Medidas_SAE.xlsx, Cmg/cmg.xlsx y
  subastas_AAMM.xlsx. 120 mil filas: 21 s -> 3.5 s; celda por celda igual
  que `to_excel` (test_tabla_rapida). `relleno_rapido` ya no escribe las
  celdas vacias sin estilo (openpyxl tampoco las escribe).
- Lectura con el motor rapido (calamine): Medidas_SAE.xlsx (8.7 s -> 2 s),
  cmg.xlsx, subastas_AAMM.xlsx y el SoC (real: 2.1 s -> 0.35 s), todos
  comprobados iguales. SSCC_Desempeño: las dos hojas desde un solo libro.
- APIs en paralelo: Descarga_PRMTE pide 8 puntos a la vez y
  Generacion_Real 8 dias a la vez (`HILOS_DESCARGA`; 1 = como antes). Los
  resultados, lotes, fallidos y avisos se procesan en el orden de siempre
  (test_descarga_paralela).
- Claves_Balance: fechas convertidas una vez por valor distinto y caminos
  directos para 'aaaa-mm-dd hh:mm:ss' y '...Z'; huecos con groupby.
  120 puntos x mes: 10.8 s -> 3.4 s, salida identica.
- CMg desde el CSV (todas las barras del sistema): se filtran las barras
  antes de lo que es por fila. 2.9 M filas: 15.4 s -> 5.7 s, identico.
- FMA CPF y CSF: los reportes diarios se leen en varios procesos, en
  orden y con sus avisos en orden; si los procesos no corren, en serie
  (`LEER_EN_PARALELO`; test_fma_paralelo).

## 2026-11-04 (20) — Operacion real vuelve a pedir un dia a la vez

- Corrida real del usuario: la descarga de medidas en paralelo bajo 62
  puntos en 20 s, pero la API de operacion real (hoja 'Gen real') con 8
  dias a la vez respondio HTTP 504 a los 30 dias (6,5 min perdidos y la
  corrida fallo). `Generacion_Real.HILOS_DESCARGA = 1`: uno por uno, como
  antes. Descarga_PRMTE sigue con 8.

## 2026-11-04 (21) — Generacion_Real.py vuelve al codigo original

- Pedido: "Opreal me da errores, puedes hacer que vuelva al formato
  original, para probar". `Script/Medidas/Generacion_Real.py` queda
  exactamente como antes de la optimizacion (commit 2e257d9): un dia a la
  vez, una sola sesion, sin hilos. Se saco su prueba de paralelo.

## 2026-11-04 (22) — Matriz de centrales: FD cuenta solo las horas que existen

- Usuario: "En el FD me sale 720 horas y son 719". La hoja FD guarda la
  hora que no existe del cambio de hora (en 0, sin Hora Mes) y la matriz
  'Centrales por origen' la contaba. Ahora FD CSF / FD CPF cuentan solo
  filas con Hora Mes.

## 2026-11-04 (23) — 11_PAGOS_BESS_AAMM.xlsx, carpeta Log/ y el CSV SAE_AAMM.csv

- Pedidos: "El archivo de salida ya no se debe llamar Balance_BESS si no
  que 11_PAGOS_BESS_AAMM", "debe haber un botón final que genere el
  siguiente documento" (SAE_2609.csv), "que es el json que apareció en la
  carpeta?" y "el control de corrida y el registro de ultima corrida deben
  quedar en una carpeta... Log quizás".
- Planilla: `rutas.nombre_salida(aamm)` -> 11_PAGOS_BESS_AAMM.xlsx;
  `resolver_rutas(base, aamm)`. Sin AAMM valido se usa la que haya en la
  carpeta. Un caso de antes se renombra solo (nunca pisa un archivo; si
  la planilla esta abierta se sigue usando la vieja y se reintenta).
- Log/: Control_corrida.xlsx, Registro_ultima_corrida.txt y los sellos
  (`Log/sellos_11_PAGOS_BESS_AAMM.json`; antes `.sellos_Balance_BESS.json`
  al lado del libro: es cuando se escribio cada hoja, para que la ventana
  marque lo desactualizado). Se leen tambien de donde estaban antes.
- `csv_sae.generar_csv_sae`: replica la macro C_Exporta_pagos.Generar_CSV_SAE
  (AZ de E Costos = nuestro "Monto a compensar", CE de RE545 = "Monto a
  compensar"): sin ceros, suma por bloque + configuracion, Fecha_Hora =
  dia + (Hora-1) h + Minuto, Pago con dos decimales, UTF-8 con BOM y CRLF,
  ordenado por bloque y configuracion. Saltos de hora y totales por
  configuracion al registro (era la hoja Verificacion_CSV). Fila
  "SAE_AAMM.csv" con boton "Generar" y tarea `sae_csv`, el ultimo paso de
  "Ejecutar todo". Mes de 13 centrales: 6 s.

## 2026-11-04 (24) — Configuracion en __config__ (modo_bess, modo_cra, tks.json)

- Regla del usuario: "ese tipo de documentos json deben quedar en la
  carpeta __config__ > AAAA > MM mes, si es especifico de un mes, no en las
  carpetas de trabajo". __config__ es la carpeta hermana de la del programa
  (la misma del Revisor; repo abby, __comun__/salidas.py).
- `Script/config.py`: __config__/config.json compartido, seccion
  "modo_bess" (Balance_BESS.py) y "modo_cra" (Balance_CRA.py) con un bloque
  por <equipo>_<usuario>, como "modo_15min". Reglas de abby: nunca borra lo
  ajeno, no escribe sobre un archivo roto, escritura atomica. La primera
  vez copia el bloque del config.json de antes.
- Tokens: __config__/tks.json {"coordinador": {"prmte", "generacion_real"}}
  (`migrar_tokens` copia los de "claves_api"; tks.ejemplo.json reemplaza a
  config.ejemplo.json).
- Sellos: __config__/AAAA/MM Mes/Balance BESS/<caso>_<marca>/ (marca = 8
  caracteres del sha1 de la ruta del caso: un mes puede tener mas de un
  caso con el mismo nombre de carpeta). Los que quedaron en el caso (.sellos
  o Log/) se mueven solos. Control y registro siguen en <caso>/Log/.
- Pruebas: desarrollo/tests/__init__.py usa BESS_CARPETA_CONFIG temporal.

## 2026-11-05 (25) — Fuera "SoC sobre el minimo" y las columnas de Centrales que no se usan

- Pedido: el usuario quita de Centrales.xlsx '% Energía sobre mínima
  (indicador nuevo ciclo)', 'Energía mínima', 'Ciclos max diarios' y 'Horas
  para descarga forzada'; "si no se usa modifica el código para que no
  falle. si soc sobre el mínimo no se usa hay que sacarlo igual del calculo".
- `construir_dic_resumen_factor` devuelve solo Pmax (ya no exige ni lee el %
  de energia sobre minima). Se saco la columna M "SoC sobre el minimo" de E
  Costos y RE545 (`calcular_m`): no llegaba a ningun monto.
- Comprobado: caso grande sin esas columnas -> SAE_2609.csv identico byte a
  byte al del codigo anterior.

## 2026-11-05 (26) — Buscar_Barras_CMg.py

- Pedido: "un código para buscar las barras en los cmg ... una ventana
  selecciono el archivo csv y indico el nombre de la barra aproximado".
- Ventana aparte en la raiz. Lee solo la columna BARRA del CSV (pyarrow si
  esta: 2,9 M filas en ~1 s; sin pyarrow ~4 s) y busca mientras se escribe:
  nombres limpios (sin tildes ni guiones bajos), palabras en cualquier
  orden, numeros por valor (12 = 0012) y parecido para lo mal escrito.
  Doble clic / Enter / "Copiar nombre" copia el nombre exacto.
- Prueba: desarrollo/tests/test_buscar_barras.py (barras reales de
  Centrales.xlsx entre 1.000 de relleno).

## 2026-11-09 (27) — Herramientas/: buscar barras de CMg y puntos PRMTE

- Pedido: "que quede en el repo, en una carpeta hermana a la de los scripts.
  Donde esté este y el de cmg".
- Carpeta `Herramientas/` (hermana de `Script/`): `Buscar_Barras_CMg.py`
  (movido desde la raiz) y `Buscar_Puntos_PRMTE.py` (nuevo). Los dos son
  sueltos: no importan nada del resto del programa.
- Buscar_Puntos_PRMTE: sin archivo; baja la lista de puntos de la API una
  vez, la guarda en `__config__/puntos_prmte.json` (el __config__ mas
  cercano hacia arriba) y busca por nombre aproximado. Token de
  `__config__/tks.json` o pegado en la ventana. La ruta de la lista esta SIN
  CONFIRMAR (no hay acceso a la API desde el desarrollo): `RUTAS_LISTA`
  prueba cuatro y la ventana muestra la respuesta de cada una.
- Pruebas: test_buscar_barras, test_buscar_puntos_prmte.

## 2026-11-09 (28) — Errores con boton "Copiar"; quinta ruta para la lista PRMTE

- Pedido: "los mensajes de error que tengan un boton de copiar para mandarlo
  escrito y no con foto". `Script/dialogos.mostrar_error` reemplaza a
  messagebox.showerror en Balance_BESS.py y Balance_CRA.py (texto
  seleccionable + "Copiar", que copia titulo y mensaje). Herramientas/ trae
  su propia copia (son sueltas).
- Buscar_Puntos_PRMTE: las cuatro rutas respondieron "HTTP 404 No Mapping
  Rule matched" (no existen en la API). Se agrega primero la ruta de medidas
  v2 que si existe, sin measurePointId, por si devuelve todos los puntos.
  La respuesta de error ahora muestra hasta 300 caracteres.

## 2026-11-09 (29) — Buscar_Puntos_PRMTE con la ruta real de la lista

- El usuario mando del portal de la API: GET /medidas-v2/measurement-point/all,
  paginado ({page, pageSize, totalElements, totalPages, content:[{subStation,
  region, tension, coordinatorId, measurePointId}]}).
- `bajar_puntos` usa solo esa ruta y baja todas las paginas (page desde 0,
  pageSize 1000; corta si la pagina viene vacia o repetida, o al llegar a
  totalPages). Fuera las rutas adivinadas. La tabla muestra Subestacion,
  Tension, Region y Coordinado.

## 2026-11-09 (30) — Fórmula de prueba en la primera fila; Energía SSCC = CANTIDAD MW

- Pedido: la fórmula equivalente de E Costos y RE545, en vez de solo en el
  comentario, "en la primera fila con valores [...] y todos los demás valores
  para abajo que sean valores pegados desde el Python", para que los
  coordinados la extiendan y comparen. `escritura._formulas_de_prueba_en_fila`
  (antes `_comentar_formulas_de_prueba`): la fórmula va en la fila 4 (o en la
  primera donde aplica si mira filas de arriba: Bloque ordenado en la 5,
  BI/BJ de RE545 en la 8), como fórmula de matriz si es matricial; el
  comentario queda con la explicación y la fórmula en español. La celda
  guarda también el valor del programa como valor calculado
  (`relleno_rapido.celda_formula_xml` en las hojas grandes,
  `xlsx_rapido._poner_guardados` en las chicas), así la compensación y el
  CSV, que releen la hoja con pandas, ven el número sin abrir Excel.
- Subastas: `Energía SSCC` sale de `CANTIDAD MW` (columna H del
  consolidado), no de `CANTIDAD PONDERADA MW` (J).
  `COLUMNA_ENERGIA_SSCC_ACCDB`.
- Pruebas: test_planillas_ordenadas (fórmula en la fila 4, valores abajo,
  valor guardado, lectura con pandas), test_relleno_rapido (valores guardados
  iguales en los dos caminos), test_subastas_hoja_y_cambio_hora (H, no J).

## 2026-11-09 (31) — Columnas de totales con ancho suficiente

- Pedido: que las columnas con el total de la fila 1 (Resumen: RECIBE, PAGA,
  NETO; E Costos y RE545: Total C1, Total C2, Monto) se vean enteras al abrir
  la planilla, sin "#####". `escritura._ancho_para_total`: calcula la suma
  con los datos completos (`_suma_de_columna`, también en hojas cortadas) y
  ensancha la columna para "Total: 1.234.567" en negrita; nunca la angosta
  y no tiene el tope de 38 de las columnas de datos.
- Prueba: test_planillas_ordenadas.test_la_columna_del_total_alcanza_para_el_numero
  (falla con el código anterior: 18 < 21).

## 2026-11-09 (32) — Anchos con todas las filas; totales con más margen

- El usuario seguía viendo "#####" en C1/D1 del Resumen. Con un libro nuevo
  el ancho alcanza (verificado en LibreOffice): lo más probable es que la
  hoja no se haya regenerado ("Ejecutar todo" no reescribe las hojas al día,
  quedan con el ancho viejo). Igual:
  - `formato._ensanchar_con_todos_los_datos`: el ancho de las columnas de
    números se calcula con TODAS las filas (los DataFrame de _volcar), no
    solo con las primeras 200 de la muestra, y las columnas que van como
    fórmula se miden por su valor (antes por el texto de la fórmula). Solo
    ensancha; sin el tope de 38.
  - `_ancho_para_total`: más margen (+20 % y 4).
- Prueba: test_el_ancho_mira_todas_las_filas_no_solo_la_muestra (falla con el
  código anterior: 15 < 19).

## 2026-11-10 (33) — Matriz "Centrales por origen": corrida parcial y cuatro colores

- Pedido: la matriz del control no salía corriendo parcial (octubre, antes de
  la prorrata): solo se armaba al calcular E Costos/RE545. Ahora
  `proceso.matriz_desde_consolidado` la arma con lo que HAYA en
  Balance_BESS.xlsx (las hojas que faltan quedan "Aún no se corre", en gris)
  y `actualizar_matriz_en_control` la escribe al final de cada generación de
  hojas de entrada (`generar_consolidado`), además de en el cálculo.
- Colores (`matriz_centrales`, estados en `attrs["estados"]`;
  `escritura._pintar_matriz`, con leyenda a la derecha): verde se encontró;
  amarillo no está pero puede no estar; rojo no está y debería; gris aún no
  se corre.
- Subastas manda sobre FD, FMA y Ofertas, por servicio (Concepto CPF/CSF):
  adjudicada CPF sin FD CPF o sin FMA CPF -> rojo; sin CSF en Subastas, no
  estar en FD CSF -> amarillo (presta solo CPF). Adjudicada y sin oferta ->
  rojo. Sin adjudicación en el mes -> amarillo. Sin Subastas corrida, lo que
  falta en FD/FMA/Ofertas queda amarillo. Medidores, SoC, CMg, Diccionario y
  Resumen BESS que faltan, rojo.
- Pruebas: test_matriz_centrales (5 nuevas).

## 2026-11-10 (30) — Antecedentes SAE: codigo para que los coordinados recalculen

- Pedido: adjuntar al 11_ un codigo que "al darle play se recalculen las
  hojas de calculo", uno solo, generado automatico y recortado, con ventana
  (aviso corto, 11_ automatico si se corre desde la carpeta, si no
  Examinar) y que deje el resultado en una copia. En la ventana propia, un
  boton "Generar antecedentes SAE" que cree '03 Antecedentes SAE' al lado del
  11_ con el codigo y el SAE_AAMM.csv por defecto, y la opcion de sumar
  otros archivos del caso. El zip lo arma otra persona.
- `nucleo/recalculo.py`: recalcula sobre una copia en una carpeta temporal,
  con el 11_ como unico dato; la prorrata de retiros sale del cuadro 2 de
  PRORRATA_RETIROS. Resultado: 11_..._recalculado.xlsx y SAE_..._recalculado.csv
  al lado del 11_.
- `ventana_recalculo.py`: la ventana de los coordinados.
- `nucleo/antecedentes.py`: arma Recalcular_11_PAGOS_BESS_AAMM.py con los
  modulos del calculo como texto (46 de nucleo + Subastas/Fma,
  Ofertas_Adjudicadas, Fd/Desempeno_Horario) y un externos recortado sin
  APIs/descargas; un cargador los importa como paquete 'calculo_sae'.
- Comprobado con el caso grande: el codigo generado, corrido con Python
  aislado y solo con el 11_ (sin repo ni otros archivos), dio las 12 hojas
  con 0 celdas distintas y el SAE_2609.csv identico, con y sin calamine.

## 2026-11-10 (34) — Matriz: columnas repetidas de la hoja FD

- Con el libro real la matriz caía: "[AVISO] no se pudo armar la matriz de
  centrales: arg must be a list, tuple, 1-d array, or Series". La hoja FD
  trae "Hora Mes" dos veces a propósito; `bloque["Hora Mes"]` daba una tabla
  y `pd.to_numeric` reventaba. `matriz_centrales._col` toma la primera
  columna cuando viene repetida; se usa en todas las columnas que lee la
  matriz.
- Pruebas: test_columnas_repetidas_como_en_la_hoja_fd y
  test_con_la_hoja_fd_real_del_libro (FD escrito y releído como en la
  corrida); las dos fallan con el código anterior con el mismo error.

## 2026-11-10 (35) — Subastas sin columna Propietario

- El usuario notó que el Propietario de Subastas se buscaba en Resumen BESS
  con el nombre de Subastas (sin pasar por el Diccionario), y preguntó si la
  columna hacía falta. No: ningún cálculo la leía; el propietario ya se
  homologa en COMPENSACION_CENTRAL y el Resumen, por el nombre Balance BESS
  (`compensacion._con_empresa` + `construir_mapa_propietario`). Opción
  elegida: sacarla.
- `subastas_accdb.construir_subastas_desde_*`: sin `mapa_propietarios` ni la
  columna L, ni el aviso "sin Propietario". `NOMBRES_SUBASTAS` sin "L".
  `subastas_para_hoja` la saca de una hoja de antes al reescribirla.
  `proceso.generar_consolidado` ya no lee Centrales para esto.
- Pruebas: test_subastas_hoja_y_cambio_hora (test_sin_propietario y la hoja
  del consolidado sin la columna).

## 2026-11-10 (36) — Subastas con otro nombre que Balance_BESS

- Pedido: salió una central que en Subastas se llama distinto que en la
  columna Balance_BESS del Diccionario (hasta ahora siempre iguales), y el
  cálculo la buscaba en Subastas con el nombre Balance BESS. Los cruces
  contra Subastas que comparaban `Configuración` directo con la central de la
  hoja: L (Adj SSCC) de E Costos y RE545, la prorrata SSCC de E Costos y las
  reservas (AC:AT) de RE545.
- `hojas_entrada.subastas_con_nombre_balance_bess`: copia de Subastas con
  `Configuración` traducida por el Diccionario (Subastas -> Balance_BESS);
  sin entrada en el Diccionario queda igual. Se aplica al entrar a
  `completar_calculo_e_costos_grupos` y en `calcular_hoja_re545` DESPUÉS de
  `subastas_con_fd_y_fma` (FD y FMA traducen desde el nombre de Subastas). La
  hoja Subastas no cambia. Cada traducción se anota en el registro.
- Pruebas: test_subastas_nombre_balance (5; las dos de cableado fallan con el
  código anterior).

## 2026-11-10 (37) — Totales en COMPENSACION_CENTRAL

- Pedido: los totales del mes arriba, como en el Resumen y las hojas de
  cálculo. `escritura._totales_compensacion`: `=SUM` en la fila 1 sobre cada
  columna "Compensación ..." de los tres cuadros (cada uno con su largo, de
  `ws._balance_bloques`), formato `"Total: "#,##0`, en negrita; azul, salvo
  el cuadro 3 (total por empresa) en verde. La columna se ensancha para el
  total (`_ancho_para_total`).
- Prueba: test_compensacion_central.test_titulos_y_comentarios_sin_filtro.

## 2026-11-10 (38) — Reporte de la corrida y comparación entre planillas

- Pedido: (1) en Herramientas, comparar los resultados de COMPENSACION con
  el mes o la versión anterior "tipo reporte" ("tal central aumentó su
  ingreso por RE545 dado que las ofertas aumentaron tanto"), con el
  resultado en Log/; (2) en el control, un botón "Generar reporte" que diga
  por qué una central no recibe ("según FD no tuvo participación"). "Que
  estén ordenados sin mucho ruido".
- `Script/nucleo/reporte.py` (común a los dos): `resumen_por_central` lee la
  planilla (Monto a compensar, Descarga/Carga, CMg y Adj SSCC de E Costos;
  Reserva con FD y FMA de RE545; Subastas por servicio con el nombre
  Balance_BESS; FD promedio; días con oferta completa; Propietario).
  `explicar_central`: el primer motivo que aplica, en una frase.
  `comparar_resumenes`: por lado (RE545, E Costos) la diferencia y hasta dos
  entradas que se movieron ≥10 % en el mismo sentido; cambios < $1.000 no se
  comentan; las centrales sin cambio van en una sola línea.
- Control: hoja `Reporte` (`HOJA_REPORTE`, `escribir_control(df_reporte=)`),
  botón "Generar reporte" en la fila `control` (Balance_BESS.py,
  `generar_reporte_corrida`).
- `Herramientas/Comparar_Meses.py`: dos planillas (sugiere la del mes
  anterior en las carpetas vecinas; recuerda las rutas en
  `__config__/comparar_meses.json`), escribe
  `Log/Comparacion_<AAMM>_vs_<AAMM>.xlsx` (hojas Comparacion y Detalle).
  Usa Script/ (a diferencia de las otras herramientas).
- Verificado: ventana corrida con xvfb (python3.12 + tk) y las dos hojas
  renderizadas con LibreOffice. Pruebas: test_reporte (15).

## 2026-11-10 (39) — Columna NUP de Resumen BESS se descarta

- El usuario agregó "NUP" en 'Resumen BESS' de Centrales.xlsx; no va a la
  11_. `escritura.COLUMNAS_DESCARTADAS_RESUMEN` ("energia minima", "nup"),
  usada en `_escribir_hoja_centrales`. Ningún cálculo la busca (todo se lee
  por nombre de columna).
- Prueba: test_unidades.test_tampoco_trae_nup.

## 2026-11-10 (40) — Comparación: días en el mes, horas adjudicadas y "Datos"

- Casos reales del usuario: SAE-CRCA-PFV-GABRIELA (E Costos +2.209 %, "sin un
  cambio grande en sus entradas": el mes anterior estuvo solo una parte del
  mes) y SAE-LILE ("Nueva... Recibe $0": adjudicada, pero FD = 0 todo el mes).
- `resumen_por_central`: "Días en el mes" (días con medidas en las dos hojas
  de cálculo, o en Medidores) y "Horas adjudicadas" (horas distintas en
  Subastas). Las dos entran primero en lo que explica un cambio (RE545 y E
  Costos).
- Columna "Datos (anterior → actual)": las cifras clave que cambiaron (≥1 %;
  días, horas adjudicadas, adjudicado CPF/CSF, días con oferta completa, FD,
  descarga, horas con Adj SSCC). Nueva / ya no está: solo los valores de la
  planilla que la tiene.
- Una central nueva o que queda en $0 lleva el motivo de `explicar_central`
  ("Según FD no tuvo participación...").
- Pruebas: test_reporte (+3, y días/horas leídos de una planilla completa).

## 2026-11-10 (41) — Reporte: "No participó" del FD, Total C1/C2 y fórmulas con su valor

- El caso de GABRIELA seguía "sin un cambio grande" con los días y las horas.
  El usuario: "el valor de los FD puede ser 1 en L:M y AA:AB, pero en H y V
  son 'No participó', ese 'No participó' explica que sea cero el monto". La
  trazabilidad del FD lo confirma (sección 25: Respuesta = "No Participó" con
  FD = 1), así que el promedio del FD no lo ve.
- `resumen_por_central`: horas con "No participó" en las columnas Respuesta
  de cada bloque del FD (CPF y CSF) sobre sus horas; Total C1 y C2, ciclos
  (E Costos) y ventanas (RE545) con monto, y la descarga ajustada FD-prorrata.
- `explicar_central`: adjudicada en un servicio y "No participó" en todas sus
  horas -> "Según FD no tuvo participación en CSF (... aunque el FD diga 1)";
  en la mitad o más, "casi no participó".
- Comparación: esas cifras explican el cambio (las horas "No participó" y el
  Total C2 empujan en contra del monto). "Datos" muestra siempre el FD (igual
  / sin dato) y "N de M" en ciclos, ventanas y horas "No participó".
- Las columnas con fórmula de E Costos y RE545 (Total C1/C2, descarga/carga
  ajustada, Reserva con FD y FMA, ...) se escribían sin valor calculado: un
  libro recién generado las leía vacías hasta abrirlo y guardarlo en Excel.
  Ahora llevan el valor del programa (el mismo que da la fórmula):
  `relleno_rapido` en las hojas grandes y `_terminar_cuadros` +
  `xlsx_rapido._poner_guardados` (ahora en una sola pasada) en las chicas.
- Pruebas: test_reporte (+4, una con una hoja FD real con "No participó" y FD
  = 1; otra que las fórmulas traen su valor).

## 2026-11-10 (42) — Comparación revisada con las planillas reales de sept y oct

- El usuario subió 11_PAGOS_BESS_2609 y _2610 (bajados por Drive con
  `drive.usercontent.google.com` agregado a la red del entorno).
- Encontrado con los datos reales:
  - Total C1/C2, descarga ajustada y Reserva se leían 0: esas planillas son de
    antes de guardar el valor de las fórmulas. `reporte.completar_formulas`
    calcula una columna con fórmula vacía con la MISMA plantilla de la hoja
    (FORMULAS_E_COSTOS / FORMULAS_RE545; aritmética y el IF(COUNT(..)<2,"",x)).
    Y una suma sin ningún valor es "sin dato", no 0.
  - GABRIELA (+$217 MM en E Costos): C1 $518 MM → $471 MM, C2 $653 MM → $244
    MM (el CMg promedio baja de 22,1 a 6,8), ciclos con monto 4 → 30 de 32.
    LILE y ELENA: "No participó" en todas sus horas del servicio adjudicado.
  - El CMg bajó ~69 % para todas: va una vez arriba y no en cada central
    (`_cambio_general`, `_GENERALES`).
  - La carga se guarda positiva (su % salía al revés).
  - "Solo recibe por E Costos" con 0 días de oferta completa: ese es el motivo
    (sin oferta completa la energía no va a RE545).
- Visualización (pedido: "es difícil de ver así como con párrafo"):
  - Hoja "Comparacion": columnas "Qué pasó" (una línea por lado: cuánto, y
    ciclos/ventanas con monto y C1/C2) y "Lo que más cambió" (hasta 4
    entradas, una por línea, con anterior → actual y %).
  - Hoja nueva "Cambios por central" (reemplaza "Detalle"): un renglón por
    central y concepto, Anterior / Actual / Diferencia / Variación % / Cambio
    (▲ Sube, ▼ Baja, Igual, Sin dato, Nuevo, Ya no está), con filtro, franja
    por central, verde/rojo solo en la plata y flechas en gris para el resto.
- Pruebas: test_reporte reescrito (28).

## 2026-11-10 (43) — "Horas con Adj SSCC" solo si no coincide; tablas enteras en el control

- El usuario: "horas adjudicadas y horas con adjudicación es lo mismo". En
  sept/oct coinciden en todas las centrales. La sub tabla muestra solo "Horas
  adjudicadas"; "Horas con Adj SSCC" va únicamente cuando no coincide (la
  central no cruza con Medidores: el caso del nombre distinto en el
  Diccionario). Fuera el código muerto de la columna "Datos".
- Bug encontrado al contar la sub tabla real (355 renglones; el archivo tenía
  200): `_volcar` corta las tablas a FILAS_MUESTRA y solo `_pegar_en_salida`
  repone el resto. `escribir_control` (Alertas, Log, la matriz, Reporte) y
  los reportes guardan el libro tal cual, así que quedaban en 200 filas desde
  el commit bf6ccab. `escritura.escribir_entero(writer)`: esos libros no se
  cortan.
- Pruebas: test_reporte (Log de 500 líneas en el control, sub tabla de 355
  renglones; las dos fallan con el código anterior).

## 2026-11-10 (44) — Responsables en pesos del cambio de ingreso

- Pedido: "que se entienda claramente el principal responsable del aumento o
  bajada de ingresos por central [...] me preguntan por qué en sept eran 1000
  y ahora son 1800".
- `Script/nucleo/responsables.py`. El ingreso de cada lado es
  Σ max(0, C1 − C2) por ciclo (E Costos) o ventana (RE545), y C1, C2 se
  escriben como productos de factores, razones entre sumas de la planilla
  (el producto da el total exacto):
  - E Costos (descarga y carga): C1 = E_total·w·s·F·p1, C2 = E_total·w·s·p2
    (energía medida, parte en E Costos por ofertas, parte en horas con Adj
    SSCC, factor FD × prorrata, precio de la curva / CMg).
  - RE545: C1 = A·w·φ·a·p1, C2 = A·w·φ·b·p2 (adjudicado en Subastas, parte en
    RE545, factor FD × FMA, energía asignada / disponible por kWh de reserva,
    precio).
  Shapley entre los factores y el "reparto entre ciclos y ventanas" (los
  ciclos de un mes o del otro); cada escenario escala C1 y C2 de cada ciclo y
  aplica el max ciclo por ciclo, así no hay un "piso" artificial. Exacto por
  construcción. Un factor 0/0 en un mes (C1 = 0 porque FD CPF = 0) toma el
  valor del otro mes.
- Con sept/oct reales: el mes +$772 MM = FD y prorrata +$329 MM,
  adjudicación +$288 MM, CMg −$214 MM, FD y FMA +$175 MM, reparto +$127 MM,
  ofertas −$99 MM, ... GABRIELA +$217 MM: FD y prorrata +$215 MM (factor 0,56
  → 0,99: en sept tenía CPF adjudicado con FD CPF 0). Descuadre máximo por
  central: 3e-8 pesos.
- Reporte: Comparacion con "Principal responsable" y "Desglose en $" (hasta 5
  líneas con % del cambio y lo que se movió); hoja "Responsables" (el del mes
  con su total y el por central/lado, con filtro).
- Pruebas: test_responsables (9).

## 2026-11-11 (45) — Reporte de la corrida con lo que se pierde por FD y una ficha

- Pedido: "mejora el reporte del control de corrida [...] ve si puedes tomar
  algunas cositas de eso" (de la comparación).
- `responsables.perdida_por_fd`: cuánto MÁS habría recibido cada central con
  FD = 1, con los mismos escenarios (C1 escalado por el factor sin FD, y en
  RE545 la reserva sin FD; max(0, C1 − C2) ciclo por ciclo). Sumas nuevas: la
  energía ajustada solo con prorrata y la reserva con solo FMA. "Sin dato" si
  el factor es casi 0 (< 0,1: SAE-LILE oct 0,013 -> x77, sería inventar); 0
  si el lado no aplica (sin horas adjudicadas, sin reserva, sin energía
  asignada, FMA 0). Oct real: $519 MM en el mes (ARENA $153 MM, ESTEPA $85
  MM, DON-HUMBERTO $63 MM).
- Hoja `Reporte`: cuadro del mes (total, las que más reciben, lo perdido por
  FD, sin ingreso, alertas) y por central: E Costos, RE545, total, ciclos y
  ventanas con monto "N de M", "Dejó de recibir por FD", Observación.
- Hoja nueva `Reporte ficha` (`HOJA_REPORTE_FICHA`): un renglón por central y
  concepto con su alerta.
- "No participó" se cuenta ahora DENTRO de las horas adjudicadas de cada
  servicio (cruce FD × Subastas por hora del mes). Con oct real, en CPF lo
  normal es "No participó" en el 85-95 % de las horas adjudicadas y reciben
  igual: solo es alerta/motivo si es en NINGUNA (LILE 29 de 29, ELENA 197 de
  197). Fuera "casi no participó".
- Pruebas: test_reporte y test_responsables (+6).

## 2026-11-11 (46) — "No participó" no se paga, por dirección; reportes por dirección

- Decisión del usuario, tras el experimento de la rama
  `claude/experimento-no-participo` (por dirección −$11 MM en oct; estricto
  −$268 MM): "pasa al main la corrección [...] la que va por dirección, porque
  ese es el que vale. Si estás adjudicado por control de bajada y no
  prestaste control de subida [...] el control de bajada te lo tienen que
  pagar".
- `Script/nucleo/no_participo.py`: la dirección cuya Respuesta dice "No
  participó" va a FD = 0 (CPF+ → CPF(+), CPF− → CPF(−), CSF → las dos).
  - E Costos: `fd_por_direccion` antes de los diccionarios del FD (AM:AR).
  - RE545: cada fila de Subastas mira la Respuesta de SU dirección (Concepto):
    `tablas_fd_desde_hoja` arma las claves "No participó" y
    `calcular_fd_subastas` deja esa fila en FD = 0. Más fino que el
    experimento (que ponía en 0 el Fd del servicio solo si ninguna dirección
    participaba): en oct difiere solo en ESTEPA (−$167 mil).
  - La hoja FD no se toca (muestra el archivo). El cálculo anota cuántas
    filas quedaron en 0.
  - Oct real recalculado: $1.841 MM → $1.829 MM (−$11 MM).
- Reportes, por dirección:
  - "FD CPF/CSF en horas adjudicadas": el FD de la dirección adjudicada en
    cada hora, ya con la regla (antes, el promedio del mes: LILE 0,96 cuando
    en sus horas adjudicadas era 0).
  - Horas adjudicadas con "No participó": solo en la dirección adjudicada
    (antes contaba si lo decía cualquiera: inflaba; mi respuesta del 56 % /
    86 % estaba mal por eso).
  - Textos: "no se pagan" en vez de "aunque el FD diga 1"; "FD = 0 en sus
    horas adjudicadas" en vez de "en todo el mes".
  - Comparación: si una planilla se calculó antes de la regla (filas
    adjudicadas "No participó" con FD > 0 en E Costos; oct de Drive: 340), una
    línea ATENCIÓN pide recalcularla, para que la regla no aparezca como un
    cambio de FD de las centrales.
- Pruebas: test_no_participo (6) y test_reporte actualizado.

## 2026-11-11 (47) — Auditoría de la ventana y plan para hacerla más rápida

- Pedido: "revises y audites los BESS. Y crea un plan en un .md con el
  objetivo de optimizar el programa, las ventanas hacerlas más fluidas y que
  abran más rápido. Planifica pensando que otro modelo va a ejecutar los
  cambios". **No se cambió código del programa**: solo se midió y se escribió
  el plan.
- `desarrollo/PLAN_OPTIMIZACION_VENTANAS_BESS.md`: 18 hallazgos y 7 fases,
  cada una con archivos, pasos, pruebas y criterio de aceptación.
- `desarrollo/medir_ventana.py` (nuevo): mide importar, revisar la carpeta
  (con las llamadas al disco por origen y una latencia de red simulada) y la
  ventana real (arranque, "Actualizar", "Ejecutar todo"). Es la vara del
  plan: se corre antes y después de cada fase.
- Lo principal que salió (Linux, disco local, Python 3.12; no se pudo medir
  en Windows ni en red):
  - nada se dibuja hasta importar pandas/openpyxl/`nucleo`: 0,5–0,8 s acá;
  - cada repintado hace ~880 llamadas al disco en el hilo de la ventana, 721
    de ellas en `accdb_presentes` (pregunta por los 24 × días nombres
    posibles); simulando 3 ms por llamada son 2,9 s de ventana congelada;
  - el árbol (396 widgets) se destruye y se recrea en cada repintado.
- El cálculo no entra en el plan: ya se optimizó en (15), (16) y (19).

**Verificación:** 437 pruebas, 0 salteadas (con tkinter y xvfb), sin cambios.

## 2026-11-11 (48) — Ventana más rápida: fases 1 a 5 del plan

- Pedido: "hay un plan de optimización en el repo para que lo tomes y
  apliques". Se ejecutaron las fases 1 a 5 de
  `desarrollo/PLAN_OPTIMIZACION_VENTANAS_BESS.md`, un commit por fase. Las
  decisiones D1–D5 no se preguntaron: van sus valores por defecto (fase 6
  sin hacer, cartel "Cargando…", diálogos centrados, `Balance_CRA.py` sin
  tocar). Fase 7 (opcional) sin hacer.
- **Fase 1** (`Ofertas_Adjudicadas.py`, `estructura.py`, `vigencia.py`):
  `accdb_presentes` lee `DB subastas/` con un `os.scandir` (nombres con
  `casefold` en Windows, tal cual en el resto: igual que `is_file()`);
  `accdb_presentes_con_fecha` da además el `st_mtime` del más nuevo, que
  `revisar_estructura` deja en `rutas["accdb_subastas_mtime"]` y
  `vigencia._fechas` usa en vez de un `stat` por Access. Sin `is_file()`
  repetidos en `revisar_estructura`.
- **Fase 2** (`Balance_BESS.py`): `nucleo` ya no se importa arriba; `main()`
  muestra la ventana con "Cargando…" y lo importa en un hilo
  (`_importar_con_la_ventana_viva`, con `root.update()` mientras tanto:
  `main()` sigue síncrona). Se usó el hilo (no el plan B). Cerrar la ventana
  durante la carga termina sin traceback (ojo: tras un `destroy`, un
  `root.update()` no siempre falla; se mira `winfo_exists`); si la carga
  falla, `mostrar_error`. `ARCHIVO_REGISTRO` por `__getattr__` (PEP 562).
- **Fase 3**: `pintar_arbol` reusa las filas si la forma del árbol es la
  misma (`filas_vivas`, `_actualizar_fila`); `terminar` rehabilita los
  botones. La jerarquía de widgets de la fila no cambió.
- **Fase 4**: `ajustar` partido en dos (ancho solo si cambió / región);
  la rueda hace un `yview_scroll` por cuadro (`after_idle`); el registro
  escribe la cola por tandas de 400 (`MENSAJES_POR_TANDA`), baja al final
  solo si ya estaba al final, y `terminar` la vacía entera
  (`vaciar_cola_log(todo=True)`) antes de cerrar y guardar.
- **Fase 5**: `presentar()` (y `_centrar` en `Script/dialogos.py`); "Ejecutar
  todo" revisa la carpeta antes de abrir su ventana; instancia única de
  "Ejecutar todo" y "Generar antecedentes SAE"; `filas_plan` /
  `COLOR_ESTADO_PLAN`; `recordar_carpeta(..., ademas=)` no escribe si no
  cambió nada y `usar_carpeta` escribe una vez; títulos "Planilla
  11_PAGOS_BESS".
- Pruebas nuevas: `test_accdb_presentes` (5), `test_arranque_liviano` (4),
  `test_config_carpetas` (5), y en `test_ventana_actualizar` (3),
  `test_ventana_registro` (1) y `test_ventana_ejecutar_todo` (2). Las clases
  que heredan de `TestVentanaActualizar` anulan las 3 nuevas para no
  correrlas dos veces. A mano bajo xvfb: "Crear la carpeta del caso",
  "Carpeta del periodo" y `mostrar_error` aparecen visibles, centrados y con
  el grab puesto (no hay prueba automática de esos tres).

| Qué (`medir_ventana.py`, caso sintético, Linux) | Antes (47) | Después |
|---|---|---|
| `import Balance_BESS` (`-X importtime`) | 490–760 ms | ~34 ms, sin pandas |
| Llamadas al disco por `revisar()` | 877 | 89 |
| `revisar()` con 3 ms simulados por llamada | 2,85 s | 0,29 s |
| Botón "Actualizar" (revisar + pintar) | 66 ms | 4 ms |
| Widgets recreados al "Actualizar" sin cambios | 396 | 0 |
| Abrir "Ejecutar todo" | 42–53 ms | 31 ms |

**Verificación:** `py_compile` OK; 457 pruebas, OK, 0 salteadas (Python 3.12
+ tkinter + xvfb; antes 437). No se pudo probar en Windows: queda en
"Pendientes abiertos".


## 2026-11-11 (49) — El SoC se trae desde PI AF, en tres columnas

- Pedido: "necesitamos sacar los SOC con python" (referencia: el script
  `PruebaPI.py` del usuario, que comparaba el Excel de DataLink contra AF).
  "El formato actual muere, ahora que sean 3 columnas, central, fecha y soc".
  "Los SoC van a tener su propio botón". Las rutas: "hazlo tú" con el SoC
  antiguo; "hay unos AF1 que hay que buscar en AF2 porque es el acceso que
  tengo".
- `Script/Medidas/Soc_PI.py` (nuevo): conexión a `SRV-SCADA-AF2`/`SEN` con el
  AF SDK (pythonnet, importado recién al usarse), ubicación de cada central
  (1. ruta de la columna `SoC_PI` del Diccionario, sin el `|atributo` y con
  AF1 cambiado por AF2; 2. si no hay ruta o no existe, búsqueda `Name:SAE*`
  por el atributo `Nombre PCP/PID` contra todos los nombres de la central en
  el Diccionario, como hacía PruebaPI) y lectura de `Porc Carga Disponible`
  interpolado cada 15 min / 100, en hora local del PC.
- `nucleo.soc.generar_soc`: centrales de `Resumen BESS` (de Centrales.xlsx,
  no de la foto de la planilla: es donde se pegan las rutas), rango día 1
  00:00 → día 1 del mes siguiente 00:00 incluido (igual que el Excel de
  DataLink), escribe `Medidas/SOC_AAMM.xlsx` hoja `SoC` (central | fecha |
  soc) + hoja `Rutas PI` (estado, ruta usada, origen, registros, sin dato).
  Avisa en el registro las centrales no encontradas y las rutas halladas por
  búsqueda (para pegarlas en el Diccionario).
- `extraer_soc` lee el formato nuevo (y sigue leyendo el de bloques, para
  casos viejos). El Diccionario tiene un rol nuevo `soc_pi` (encabezado
  `SoC_PI` o `Ruta SoC`) que NO entra en la homologación.
- Ventana: botón **Traer** en la fila del SoC. "Ejecutar todo": tarea nueva
  `soc` (recurso propio, corre en paralelo con las APIs); la hoja
  `Medidores` depende de ella y el SoC dejó de ser entrada inicial que
  bloquea el botón.
- Centrales.xlsx del usuario con la columna `SoC_PI` llenada desde
  `SOC_2610.xlsx` (12 rutas; las 3 de AF1 pasadas a AF2). Sin ruta en el SoC
  antiguo: MANZANO (la fila traía solo "07 Region RM"), ARICA2, ANDES2B,
  ELENA, ALFALFAL-VR2 y LILE — quedan para la búsqueda por Nombre PCP/PID.

**Verificación:** `py_compile` OK; 470 pruebas OK (36 salteadas: sin tkinter
en esta máquina). Pruebas nuevas en `desarrollo/tests/test_soc_pi.py` con
una conexión AF falsa. PI no se pudo probar acá: queda en "Pendientes".

## 2026-11-12 (1) — Herramienta para buscar rutas de PI AF

- Pedido: "¿cómo puedo buscar las rutas de las centrales que faltan? podrías
  agregar un buscador a las herramientas… que permita navegar por la
  jerarquía del scada".
- `Herramientas/Buscar_Rutas_PI.py` (suelta, no importa el programa, igual
  que Buscar_Puntos_PRMTE): lista de elementos `SAE*` guardada en
  `__config__/elementos_sae_pi.json` con búsqueda aproximada offline (palabras
  comunes SAE/CRCA/PFV/BESS no cuentan; romanos = números, así "arica 2"
  encuentra "Arica II"); "Buscar en toda la base" (`Name:'*texto*'`, máx.
  300); panel con las centrales de Centrales.xlsx sin ruta en `SoC_PI`;
  pestaña Navegar (árbol con carga perezosa, "Ver en el árbol"); atributos
  del elemento elegido y "Copiar ruta".

**Verificación:** pruebas nuevas `desarrollo/tests/test_buscar_rutas_pi.py`
(búsqueda y lectura del Diccionario); la ventana se probó con un AF falso en
xvfb (Python 3.12 + tkinter): busca, muestra atributos y abre el árbol en el
elemento. Contra el AF real no se pudo probar.

## 2026-11-12 (2) — Buscar_Rutas_PI: guardar la ruta en Centrales.xlsx

- Pedido: al elegir una central de Centrales.xlsx ver su ruta o la posible
  ruta, y "si encuentro la ruta poder agregarla con un botón a
  centrales.xlsx".
- Clic en una central: si ya tiene `SoC_PI`, se muestra esa ruta con sus
  atributos; si no, se busca y queda elegido el resultado más parecido.
  Botón **Guardar en Centrales.xlsx** (`guardar_ruta_en_centrales`): pide
  confirmación (muestra la ruta que reemplaza, si había), escribe en la hoja
  Diccionario con openpyxl (sin el `|atributo`), agrega la columna `SoC_PI`
  si falta y avisa si el archivo está abierto en Excel. La lista se refresca.

**Verificación:** 3 pruebas nuevas en `test_buscar_rutas_pi.py` (columna
existente, columna nueva leída por `nucleo` sin entrar en la homologación,
central inexistente). Ventana probada en xvfb con AF falso y una copia del
Centrales.xlsx real: elegir SAE-LILE → posible ruta → Guardar → queda ✓.

## 2026-11-12 (3) — Buscar_Rutas_PI: la ruta se guarda sin negrita

- Pedido: "se agrega en negrita, que se agregue sin negrita". La celda nueva
  copiaba el formato de la columna Balance_BESS, que en el Centrales.xlsx
  real va en negrita. Ahora copia el de la celda de su izquierda y siempre
  queda con `bold=False` (también al reescribir una que ya estaba en
  negrita). Prueba nueva `test_la_ruta_queda_sin_negrita`; verificado sobre
  una copia del Centrales.xlsx real.

## 2026-11-16 (1) — Verificadores SOC-019 y CMG-007 (observación 2610, ELENA)

- Pedido: agregar al balance BESS un verificador (alerta) para la
  observación a `11_PAGOS_BESS_2610` sobre SAE-CRCA-PFV-ELENA: (1) en la
  hoja Medidores la descarga coincide con subidas del SoC y la carga con
  bajadas (CRCA con PFV y BESS medidos juntos); (2) la hoja Centrales le
  asigna KIMAL_________220 y la hoja CMg no trae esa barra, así que C1/C2
  dan 0 y la compensación queda en 0 sin aviso por central.
- `Script/nucleo/verificaciones.py` (nuevo), llamado desde
  `generar_pagos_bess` apenas se arma `dic_cmg` (una vez, sirve a E Costos
  y RE545). Solo avisa, no cambia ningún número:
  - `SOC-019`: por central, signo de `Gen_Unidad` contra el cambio de
    SoC (se prueban SoC siguiente−actual y actual−anterior, gana la más
    favorable; energía < 1 % de la máxima de la central no cuenta; mínimo
    20 bloques). ≥ 50 % contrarios → ALTA, 25–50 % → MEDIA. Si la central
    es CRCA el mensaje lo dice.
  - `CMG-007`: central con barra asignada y sin ningún bloque con CMg
    (barra ausente de la hoja CMg, o presente sin cruce de cuartos), ALTA,
    con la barra en `clave`. Sin barra lo sigue avisando `MAE-001`; CMg
    parcial lo sigue contando `CMG-004`.
- Catálogo (`docs/Alertas_y_Controles…`, "Controles nuevos") y `MAPA.md`
  actualizados.

**Verificación:** `py_compile` OK; 486 pruebas OK (36 salteadas: sin
tkinter). 8 nuevas en `desarrollo/tests/test_verificaciones.py`. No hay
caso real de 2610 acá: falta correrlo con la planilla real y ver que
ELENA salga con las dos alertas y las demás BESS no (si alguna sana
saliera con SOC-019, ajustar los umbrales al inicio del módulo).

## 2026-11-16 (2) — SOC-020/021, control de la homologación y "SoC vs medida"

- Contexto: la corrida real de 2610 dio SOC-019 para ARICA2, ALFALFAL-VR2
  y ELENA. El usuario sospecha más centrales con el signo cambiado y pidió
  ver si hay un patrón canal↔signo. Revisado su
  `Homologacion_ClavesTF_y_PRMTE.xlsx`: **no hay regla fija** (kWhD/kWhR
  son desde el medidor). Hay dos convenciones: kWhD +1 / kWhR −1
  (LA-CABANA, DON-HUMBERTO, MANZANO, NUEVO-QUILLAGUA(-2), VICTOR-JARA,
  TOCOPILLA) y kWhD −1 / kWhR +1 (ARENA, ARICA2, ALFALFAL-VR2, ELENA,
  ESTEPA, GABRIELA, DEL-DESIERTO, LILE). Las tres alertadas son del
  segundo grupo. LILE tiene sus 4 filas repetidas.
- Pedido: "2 y 3" (avisar lo que no se pudo verificar + prueba de
  mediodía para PFV; alerta de filas repetidas en la homologación) y en
  Control_corrida, matriz de centrales, "una columna de soc vs medida" con
  el % de coincidencia.
- `nucleo/verificaciones.py`: `evaluar_soc_central` (siempre devuelve
  motivo), `evaluar_mediodia_pfv`, `signo_por_central` (base común).
  Alertas nuevas `SOC-020` (MEDIA, no se pudo verificar) y `SOC-021` (sin
  SoC, PFV que al mediodía sale como retiro).
- `Medidas/Homologacion.revisar_homologacion` → `HOM-001` (punto+canal
  repetido) y `HOM-002` (dos canales del punto con el mismo signo), ALTA,
  al traer Medidas_SAE (`nucleo/medidas_sae.py`). Solo avisa: no borra
  filas.
- Matriz de centrales: columna nueva `SoC vs medida` después de `SoC`:
  "97 % coincide (n de m bloques)" o "Sin SoC; mediodía PFV: x % inyecta".
  Verde ≥ 75 %, amarillo 50–75 % o no verificable, rojo < 50 % ("signo
  invertido?").

**Verificación:** `py_compile` OK; 494 pruebas OK (36 salteadas: sin
tkinter). `revisar_homologacion` sobre el archivo real del usuario da las 4
HOM-001 de LILE y nada más.

## 2026-11-16 (3) — Buscar_Puntos_PRMTE: lista incompleta y "Comprobar en la API"

- El usuario busca un punto con el id exacto, que sí trae medidas, y no le
  aparece aunque acababa de actualizar la lista. O `/measurement-point/all`
  no trae todos los puntos, o la paginación se cortó (antes se confiaba solo
  en `totalPages`).
- `bajar_puntos`: sigue pidiendo páginas mientras lleguen menos registros
  que `totalElements` (por si la API recorta el pageSize) y al final dice
  cuántos llegaron contra cuántos informa la API ("OJO: ... la lista quedó
  incompleta" si faltan).
- Botón **Comprobar en la API**: el id escrito se consulta en
  `/medidas-v2/measurement` (canales 1 y 3, mes anterior, igual que la
  descarga). Si tiene medidas se agrega a la lista y se guarda en
  `encontrados_por_medidas` de `puntos_prmte.json`, que se vuelve a unir
  al actualizar.

**Verificación:** 6 pruebas nuevas en `test_buscar_puntos_prmte.py` (API
falsa); suite completa OK. La ventana no se pudo abrir aquí (sin tkinter);
falta probarla en Windows contra la API real y ver qué dice el aviso de
cantidad: eso dirá si es el endpoint o la paginación.

## 2026-11-16 (4) — La matriz de Control_corrida perdía los colores

- Aviso del usuario: "quitaste los colores de la matriz de la hoja de
  centrales por origen". No venía de los cambios del día: cuando una pasada
  reescribe `Control_corrida.xlsx` sin la matriz (el Log de las entradas,
  el Reporte), `_preservar_ajenas` copia la hoja **solo con valores**
  (`_copiar_hoja_existente`), y los colores se perdían.
- `escribir_control`: si la matriz no se reescribe en la pasada, se le
  copia el formato del libro anterior (`_copiar_formato_hoja`: relleno,
  letra, bordes, alineación, formato de número y panel congelado), después
  de `formatear_libro` para que el panel quede en C4.

**Verificación:** prueba nueva `test_control_matriz_colores.py` (matriz y
después Log: mismos colores y panel); suite completa OK.

## 2026-11-16 (5) — Buscar_Puntos_PRMTE: seguir pidiendo hasta que la API diga que no hay más

- Pedido: que no se fíe del número de páginas y siga bajando "hasta que dé
  error y se detenga". `bajar_puntos` ya no usa `totalPages` ni
  `totalElements` para parar: pide la página siguiente hasta que venga
  vacía, repita la anterior, traiga solo puntos ya bajados o dé error. Un
  error en la primera página sigue siendo error (token, red); en las
  siguientes, se queda con lo bajado. El aviso final dice por qué paró.
- Dato real del usuario (con la versión anterior): "la API informa 6,886
  puntos y llegaron 5,000". 5 páginas de 1.000 y la sexta no trajo nada
  nuevo: parece un tope de la API (ventana de 5.000 resultados), no del
  programa. Pendiente: ver con la versión nueva por qué para, y buscar en
  el portal de la API si `/measurement-point/all` acepta filtros (región,
  coordinado, subestación) u orden, para pedir en tandas de menos de 5.000.

**Verificación:** 3 pruebas nuevas en `test_buscar_puntos_prmte.py`; suite
completa OK.

## 2026-11-16 (6) — Buscar_Puntos_PRMTE: la API entrega de a 10 por página

- Con la versión (5) el aviso dijo "5,000 puntos en 500 página(s); se paró
  porque tope de páginas". No era un tope de la API: la API ignora
  `pageSize=1000` y entrega **10 por página**, y el programa cortaba en su
  propio `MAXIMO_PAGINAS = 500` (6.886 puntos son 689 páginas). La
  hipótesis de la entrada (5) de una ventana de 5.000 de la API queda
  descartada.
- Arreglo: el tope crece solo con `totalElements` / puntos por página + 5
  (máximo absoluto `TOPE_ABSOLUTO_PAGINAS = 5000`), y se manda también
  `size` (el nombre de Spring) además de `pageSize`, por si así la API
  entrega páginas grandes. El aviso de avance muestra los puntos bajados.

**Verificación:** prueba nueva con 6.886 puntos de a 10 (llegan todos);
suite completa OK.

## 2026-11-16 (7) — El control de signo también al armar Medidores

- Pedido: que la alerta salga "cuando se arma la hoja" Medidores, no recién
  al pagar. `generar_entradas` (botón Actualizar de Medidores) llama a
  `verificar_soc_vs_energia` apenas `construir_medidores` junta energía y
  SoC; SOC-019/020/021 van al Log de Control_corrida como `[AVISO]`.
- Se mantiene en el pago (`verificar_medidores`) para que la corrida quede
  NO APROBADA si el signo sigue mal. CMG-007 queda solo en el pago (necesita
  la hoja CMg).

**Verificación:** 2 pruebas nuevas en `test_verificaciones.py`; suite
completa OK. Sin caso real para correr el botón de punta a punta.

## 2026-11-16 (8) — La carpeta del mes se comparte con el CRA: lo propio del BESS va en `BESS/`

- Pedido del usuario: "al ejecutar el balance CRA de un mes voy a
  seleccionar una carpeta que será la misma que balance BESS [...] que
  quede BESS>Auxiliares y CRA>Auxiliares. Las propias igual irían dentro de
  su respectiva carpeta", "sin que se rompan los BESS que están funcionando
  perfecto".
- `Script/nucleo/carpetas.py` (nuevo, lo usan los dos): `CARPETA_BESS`,
  `CARPETA_CRA`, las comunes (`FD y FMA`, `Prorrata retiros`, que se
  mudaron ahí desde `parametros.py` y se re-exportan),
  `raiz_herramienta()`, `es_caso_antiguo()`, `carpeta_fd()`, `relativa()`.
- `rutas.resolver_rutas`: Medidas, Auxiliares, Ofertas, Cmg, Subastas, la
  planilla, `SAE_AAMM.csv` y `Log/` en `<mes>/BESS/` (clave nueva
  `raiz_bess`); `FD y FMA` y `Prorrata retiros` en la raíz.
- **Casos de antes, sin cambios:** si no hay `BESS/` y hay suelta alguna de
  `Medidas`, `Ofertas`, `Cmg`, `Subastas` (no `Auxiliares`, que puede ser
  de un CRA de antes) o la planilla (`11_PAGOS_BESS_*.xlsx` /
  `Balance_BESS.xlsx`), la raíz del BESS es la carpeta misma, como siempre.
  No se mueve nada.
- `SUBCARPETAS_CASO` es la lista de un caso nuevo (`BESS/Medidas`, ...,
  `FD y FMA`, `Prorrata retiros`); `CARPETAS_PROPIAS`,
  `subcarpetas_del_caso(base)` y `faltan_subcarpetas(base)` dan las de
  ESTE caso (las de antes si es de antes), y las usan
  `crear_estructura_caso` y la ventana, para no crearle un `BESS/` vacío a
  un caso viejo.
- Ventana: `guardar_registro` usa `rutas["registro"]` (antes armaba
  `base/Log` a mano); `antecedentes` toma `rutas["csv_sae"]`. El árbol
  muestra las carpetas relativas al mes (`BESS/Medidas/`, `FD y FMA/`).
- Pruebas: las que armaban el caso con `SUBCARPETAS_CASO` y después usaban
  `base / "Subastas"` a mano ahora toman la ruta de `resolver_rutas`; nuevas
  en `tests/test_carpetas_mes.py`. 513 pruebas, 36 salteadas (sin tkinter).

## 2026-11-16 (9) — `Cmg/` pasa a común (raíz del mes)

Pedido del usuario: "Déjalo afuera. El cmg.xlsx igual." `Cmg/` sale de
`BESS/` y va a la raíz del mes, como `FD y FMA/` y `Prorrata retiros/`:
`carpetas.CARPETA_CMG` (re-exportada por `parametros`), fuera de
`CARPETAS_PROPIAS` (y de las que delatan un caso de antes: un mes nuevo con
`Cmg/` en la raíz no se confunde con uno viejo). `rutas["cmg_dir"]` y
`rutas["cmg"]` = `<mes>/Cmg/...`; en un caso de antes ya estaba ahí, no
cambia nada. 513 pruebas en verde.

## 2026-11-16 (10) — Sellos por carpeta del mes; herramienta Reorganizar_Carpetas

- `sellos.ruta_sellos`: la carpeta del caso en `__config__` es la del MES
  (`_carpeta_del_mes`: si la planilla está en `<mes>/BESS/`, la de arriba).
  Antes de este arreglo, con la estructura de (8), todos los meses nuevos
  quedaban como `BESS_<marca>`; y un caso de antes que se reorganice
  conserva sus sellos (misma carpeta).
- `Herramientas/Reorganizar_Carpetas.py`: pasa un mes de antes a `BESS/` /
  `CRA/` (detalle en `BITACORA_CRA.md` 2026-11-16 (4)). 518 pruebas.

## 2026-11-16 (11) — Aspecto de la ventana en `Script/ventana_estilo.py`; pruebas de ventana con `BESS/`

- Para que la ventana del CRA tenga el mismo formato (pedido del usuario),
  los colores, símbolos, anchos del diagrama, rueda, colores del registro,
  `nivel_del_mensaje`, `formatear_reloj`, `formato_tiempo`,
  `carpeta_a_abrir`, `abrir_en_explorador` y `abrir_archivo` pasaron tal
  cual a `Script/ventana_estilo.py` (solo stdlib: el arranque sigue
  liviano). `Balance_BESS.py` los importa con los mismos nombres; no cambia
  nada de lo que se ve.
- Por primera vez corrieron acá las pruebas de ventana (xvfb + tkinter del
  sistema en un venv). Tres fallaban desde (8), por la carpeta `BESS/`: el
  registro se busca en `resolver_rutas(caso)["registro"]` y los títulos del
  diálogo "Ejecutar todo" son `BESS/Medidas/`, `BESS/Subastas/`. Se
  ajustaron las pruebas (el comportamiento es el pedido). 520 pruebas, 0
  salteadas con pantalla.

## 2026-11-18 — Se devuelve la regla "No participó" -> FD = 0

- Decisión del usuario, a raíz de las observaciones al preliminar 2610
  (EMOAC O2026-0052605 y O2026-0052606: FD CSF 0 en la hoja y 1 en la base;
  probablemente también Enel O2026-0052716, FD distinto en subida y bajada):
  "devolvamos el cálculo". Se deshace la parte de pago de la entrada
  2026-11-11 (46).
- Por qué: el FD lo calcula el DCO y viene listo (trazabilidad del FD, §25:
  "No participó" con FD = 1 es normal); en CPF "No participó" es el 85-95 %
  de las horas adjudicadas y reciben igual (2026-11-10), y en CSF el Vector de
  Participación ya pasa el FMA a 0 (era un doble descuento).
- Código: `ecostos.py` arma los diccionarios del FD con la hoja FD tal cual
  (sin `fd_por_direccion`); `fma.calcular_fd_subastas` ya no pone FD = 0
  según el Concepto; `factores_subastas.tablas_fd_desde_hoja` ya no junta las
  claves "No participó". `no_participo.py` queda solo con lo que usa el
  Reporte (`mascaras_no_participo`, `sentido_de_concepto`).
- Reporte: el FD en las horas adjudicadas es el del archivo (antes 0 en las
  "No participó"); los conteos de "No participó" siguen igual; el texto ya no
  dice "no se pagan". El aviso de la comparación se dio vuelta: ahora avisa si
  una planilla se calculó CON la regla (filas adjudicadas "No participó" con
  FD 0 en E Costos y FD > 0 en el archivo), p. ej. el preliminar 2610 si se
  corrió entre el 11 y el 18 de noviembre.
- Pendiente: recalcular E Costos y RE545 de 2610 y confirmar con el
  `SSCC_Desempeño_2610` que las horas 31-32 (E Costos) y 345 (RE545) de
  EMOAC eran "No participó"; preguntar al DCO qué significa exactamente
  "No participó" con FD = 1.

**Verificación:** `py_compile` OK; suite completa 507 pruebas OK (36 salteadas), igual que antes del cambio. Prueba nueva: CSF "No participó" conserva el FD del archivo en RE545.

## 2026-11-18 (2) — Ventana: el balance del caso es año _ mes _ proceso

- Pedido del usuario: en vez del AAMM, tres casillas desplegables
  `año _ mes _ proceso` (`2026_Marzo_Definitivo`): años 2025..hoy, meses
  escritos, procesos Preliminar y Definitivo de fábrica y un "+ Agregar
  otro..." para sumar R01P, R01D, etc. (quedan en `"procesos"` del config).
  Debajo `NOMBRE - RUTA` y dos botones: **Ir a este balance** (azul si el
  balance tiene carpeta, bloqueado si no) y **Examinar** (naranja cuando no
  la tiene), y la línea de cambio de hora. El marco pasa a llamarse
  "Balance del caso". Se quitó el comentario de los 4 dígitos.
- Se quitaron el marco "Carpeta base del caso" (con sus Examinar y
  Actualizar), "Crear carpeta del caso" y "Abrir carpeta del caso" (con
  `ventana_nuevo_caso`, `ventana_carpeta_del_periodo` y `aamm_cambiado`).
  **Ejecutar todo** y **Generar antecedentes SAE** van debajo del árbol,
  justo arriba del registro; abajo quedan **Actualizar estado** y **Salir**.
- Las casillas no cambian el caso abierto: lo cambian los dos botones
  (`usar_carpeta`). El AAMM del cálculo sale de año + mes; nada del núcleo
  cambió.
- Una carpeta por balance: `carpetas_por_periodo` se anota con
  `"AAMM_Proceso"`. Compatibilidad: una carpeta anotada solo con el AAMM
  vale para el proceso que diga su nombre, y sin `"proceso"` en el config
  se toma del nombre de la carpeta. Examinar avisa si la carpeta ya era de
  otro balance. `Balance_CRA.carpetas_del_bess` vuelve las claves nuevas al
  AAMM (el CRA no tiene proceso).
- Para ver la ventana acá: `apt-get install python3-tk` (queda para
  `/usr/bin/python3.12`) y `xvfb-run`; capturas revisadas (balance abierto,
  mes sin carpeta, lista de procesos con el "+", abajo).

**Verificación:** `desarrollo/tests/test_ventana_balance.py` nueva (11
pruebas: funciones, botones, Examinar, el "+", lo que se quitó, CRA);
`test_ventana_actualizar` usa "Actualizar estado". Suite completa con
python 3.12 + tkinter + xvfb: 531 OK, ninguna salteada; sin tkinter, las de ventana se
saltean.

## 2026-11-18 (3) — Botón Bloquear/Desbloquear caso

- Pedido del usuario: "un botón de Bloquear/Desbloquear caso, para no correr
  un caso anterior por error"; "que esté arriba y bloquee todos los botones
  del caso"; "sin comentario, el botón solamente".
- `Script/nucleo/bloqueo.py`: el bloqueo es `CASO_BLOQUEADO.txt` en la raíz
  del BESS del caso (`<mes>/BESS/`, o la carpeta en un caso de antes), con
  quién y cuándo. Viaja con la carpeta (cualquier PC lo ve); no usa
  config.json.
- Ventana: botón al lado de Examinar. Bloqueado: pasa a "Desbloquear caso"
  en rojo y se apagan todos los botones que corren procesos (árbol, Ejecutar
  todo, Generar antecedentes SAE); también tras repintar el árbol. Además
  `caso_listo()` y `lanzar()` se niegan con un aviso (por si alguien lo
  bloqueó desde otro PC). Bloquear y desbloquear preguntan antes. Ir a este
  balance, Examinar, Actualizar estado y los links siguen andando.
- El CRA no mira el bloqueo (no se pidió).

**Verificación:** `desarrollo/tests/test_bloqueo_caso.py` (5 pruebas: el
archivo; la ventana apaga y vuelve a prender todo; cancelar no bloquea; un
bloqueo hecho afuera no deja correr). Captura revisada.



## 2026-11-18 (4) — Última ventana del mes pendiente; simulación de la C2 de AES

- **Obs. O2026-0052718 (Tamakaya), acogida.** La RE545 paga "las ventanas
  cuyo término haya ocurrido dentro del periodo de facturación". Decisión
  del usuario (opción 1, híbrido por única vez en octubre 2026): la ventana
  0 de octubre queda parcial (septiembre ya pagó su parte final) y la
  última ventana del mes queda pendiente, para pagarse completa el mes
  siguiente. Se descartó la opción 2 (ventana 0 completa restando lo pagado
  en septiembre).
  - `parametros.VENTANA_FINAL_PENDIENTE = True`.
  - RE545 (`construir_resumen_ventanas_re545`): Edisp_T = 0 en la última
    ventana (el mayor número de ventana de la tabla, 30 o 31). Vuelve el
    `(AX<>31)` del .xlsm, pero con la ventana que de verdad es la última.
    Deshace lo del 2026-11-02 (última ventana pagada parcial).
  - E Costos (`calcular_monto_a_compensar`): monto 0 en el mayor
    Copia_Ventana de la hoja (trae todas las filas de Medidores).
  - Notas de columna (Edisp_T, Monto a compensar) y página RE545.
  - Falta (Pendientes): la ventana 0 completa con el mes anterior desde
    noviembre.
- **Obs. O2026-0052689 (AES), en evaluación.** `C2_SOLO_INYECCION` en
  `re545_componentes.py` (False: el programa no cambia) y el experimento
  `desarrollo/experimentos/c2_solo_inyeccion.py <11_>`: recalcula RE545 y
  COMPENSACION_CENTRAL con las dos reglas y da la diferencia por central.
  Probado con el caso sintético de test_control_corrida (corre de punta a
  punta). El 11_PAGOS_BESS_2610 real está en Drive (48 MB), pero la
  descarga del conector tiene tope de 10 MB.

**Verificación:** pruebas nuevas `test_re545_c2_solo_inyeccion.py` (4) y
`test_re545_ultima_ventana.py` (3, rehecha); `test_ecostos_fd_nuevo` prueba
la fórmula del monto sin la regla. Suite completa con Python 3.12 + tkinter
+ xvfb: 542 OK.

## 2026-11-18 (5) — C2 contando solo la inyección, encendida en la rama

- Pedido del usuario: "mergea al main lo que hay ahora y haz el cambio en la
  rama y lo corro con el cambio que propones". Se mergeó la PR #44 (con la
  regla apagada) y en `claude/trusting-lamport-ysd1r4` queda
  `re545_componentes.C2_SOLO_INYECCION = True`: la "Asignacion
  Edisponible" cuenta solo la inyección real del bloque, con el mismo orden
  y tope (obs. O2026-0052689, AES). Nota de la columna actualizada.
- El usuario corre el programa en la rama y compara contra main. La macro
  no se tocó.

**Verificación:** `test_re545_c2_solo_inyeccion` ahora espera la regla
encendida; suite completa 542 OK (52 salteadas sin tkinter).

## 2026-11-18 (6) — Herramienta de actualizar desde GitHub, más simple

- Pedido del usuario: "más simple, con jerarquía, y lo que ocupo para
  correr, los py de las ventanas, Herramientas y Script, con sus casillas;
  que si aprieto las carpetas se desplieguen los archivos, pero si no no;
  al seleccionar la carpeta se actualiza solo lo que cambia y lo nuevo; que
  venga seleccionado por defecto lo que cambié", y "una lista desplegable
  con las ramas, desde la ventana".
- `Herramientas/Actualizar_desde_GitHub.py` rehecha: alcance `en_alcance()`
  (.py/.txt de la raíz, `Script/`, `Herramientas/`); árbol solo con lo que
  cambió, carpetas cerradas, casillas ☑/☐/▣ (parcial); todo marcado; la
  lista de ramas se carga sola al abrir y elegir una revisa sola; "Volver a
  revisar"; "Actualizar lo marcado (N)". Se quitó el aviso de "ya no está
  en GitHub" (fuera del alcance era ruido).

**Verificación:** `desarrollo/tests/test_actualizar_github.py` (4: alcance,
comparar/aplicar con respaldo, ventana marcada y cerrada, la carpeta marca
lo de adentro). Capturas revisadas.

## 2026-11-18 (7) — Comparación: el texto de los responsables de RE545 muestra C2

- El usuario comparó octubre main vs. rama (C2 solo inyección): total
  +$77 MM, todo en RE545; C1 igual en todas las centrales, solo cambia C2.
  El reporte repartía el cambio entre "Tope de energía disponible (Edisp)"
  y "CMg" (C2 = energía contada × precio promedio, Shapley), pero el texto
  "Qué se movió" mostraba los factores de C1 ("0,58 → 0,58", "22,7 → 22,7"),
  y parecía que los CMg habían cambiado.
- `responsables._texto_movimiento` (RE545): muestra el factor de C1 y el de
  C2 que cambiaron ("energía contada en C2 / reserva", "precio de lo contado
  en C2"); si ninguno cambió, el de C1 como antes.
- Lectura del resultado: "CMg" ahí no es un cambio de los CMg, es que la C2
  ahora cuenta otros bloques (de otro precio). Que ESTEPA y DEL-DESIERTO
  bajen es esperable: contando solo lo inyectado, el tope de Energía
  Disponible se alcanza más arriba en la curva y entran inyecciones de
  bloques más caros que antes quedaban fuera.

**Verificación:** prueba nueva en `test_responsables.py`.

## 2026-11-18 (8) — Al main: actualizador sin respaldo; C2 de AES apagada

- Decisión del usuario sobre la obs. O2026-0052689: "parece que no la vamos
  a acoger o la dejaremos pendiente". `C2_SOLO_INYECCION` vuelve a False y
  la nota de la columna "Asignacion Edisponible" vuelve a la de siempre. El
  interruptor, el experimento y las notas en `docs/` quedan.
- `Herramientas/Actualizar_desde_GitHub.py`: "que no se respalde". `aplicar`
  escribe encima, sin copia en `__config__/respaldos_actualizacion`.
- Además: "al principio cuando abro la ventana se pone a cargar, tiene que
  cargar después de que selecciono la rama". Al abrir solo se carga la lista
  de ramas; la revisión parte al elegir una (o con "Revisar").
- Pasa a main con lo demás de la rama: el texto de responsables de RE545
  (2026-11-18 (7)) y las notas de la observación.

**Verificación:** suite completa con Python 3.12 + tkinter + xvfb: 547 OK.

## 2026-11-19 (2) — test_actualizar_github se saltea sin tkinter

- La herramienta importa tkinter al cargar, así que `TestComparar` daba
  ERROR en un Python sin tkinter (la suite de `REGLAS.md` sin xvfb). Ahora
  se saltea igual que las pruebas de ventana. Mismo arreglo que en la rama
  `2609-Definitivo-Obs-AES`.

**Verificación:** suite completa sin tkinter OK (con las de ventana
salteadas) y con Python 3.12 + tkinter + xvfb OK.

## 2026-11-19 (1) — Reemplazos de SSCC (7_Reasignaciones) en Subastas, E Costos y RE545

- Observación sobre SAE-CRCA-PFV-ELENA (2610): las horas en que una BESS es
  **reemplazante** de otra unidad (asignación directa del Coordinador, en el
  `7_Reasignaciones_SSCC_AAMM` y en el RIO) no estaban en Subastas, que sale
  solo de los Access adjudicados: Adj SSCC = 0 y su energía fuera de C1/C2.
  Revisando el 11_ de octubre salió lo contrario también: de 136 horas en
  que una BESS adjudicada fue **reemplazada**, 134 seguían en Subastas y 97
  con FD = 1 (muchas "No Participó" con FD = 1).
- Pedido del usuario: el 7_ queda en la carpeta Subastas; en la hoja
  Subastas, columna bandera "Reemplazado" en el Cuadro N° 1 y un Cuadro N° 2
  con la misma información pero de los reemplazos, solo los que involucran
  BESS; incorporarlo también a RE545.
- Nuevo `Script/nucleo/reasignaciones.py`:
  - lee la hoja "Consolidado SSCC" del 7_ (tramos con Inicio/Fin,
    Instrucción, Configuración, Disponibilidad MW, Reemplazado 1..8) y la
    reparte por hora (periodo = hora que termina, como Subastas; 23:59 =
    24:00). MW de la hora = promedio ponderado por minutos; columna
    "Minutos" con lo cubierto.
  - nombres: columna opcional "Reasignaciones" del Diccionario
    (`ROL_REASIGNACIONES` en lectura.py), cualquier otro nombre de la fila,
    el nombre tal cual y, si no, la BESS que termina igual ("PFV-ELENA" →
    "SAE-CRCA-PFV-ELENA", con aviso). Las que se reemplazan a sí mismas no
    cuentan.
  - Cuadro N° 2: Concepto … Energía SSCC + "Reemplaza a", "Minutos", "Rol
    BESS" (Reemplazante / Reemplazada / las dos).
  - `subastas_para_calculo`: Cuadro N° 1 sin `Reemplazado = 1`
    (`QUITAR_REEMPLAZADAS`) + horas de BESS reemplazante
    (`SUMAR_REEMPLAZANTES`); si la hora y servicio ya estaban adjudicados se
    suma el MW a esa fila (la prorrata SSCC cuenta filas). Lo usan E Costos,
    RE545, la matriz de centrales y el reporte.
- `proceso.py` (armar Subastas: busca el 7_, marca y arma el Cuadro N° 2;
  calcular: `leer_subastas_consolidado` lee los dos cuadros),
  `escritura.py` (Cuadro N° 2 a la derecha), `reporte.py`, `unidades.py`
  ("Minutos [min]"), `estructura.py` (texto de la sección).
- Octubre 2610 (11_ "Sin_tama_AES", solo E Costos + RE545, recalculado acá):
  134 adjudicadas fuera, 93 horas de reemplazante agregadas y 29 sumadas.
  Monto a compensar E Costos 765,55 → 769,10 MM (+3,55); RE545 1.325,82 →
  1.321,46 MM (−4,36). ELENA +2,99 MM, ANDES2B +3,79, NUEVO-QUILLAGUA −3,59,
  MANZANO −2,08, TOCOPILLA −1,47, ARENA +1,38.

**Verificación:** `desarrollo/tests/test_reasignaciones.py` (7). Suite: 554,
2 errores de siempre por falta de tkinter (test_actualizar_github). Corrida
real de E Costos + RE545 sobre el 11_ de octubre con y sin reemplazos.

## 2026-11-19 (2) — Reemplazos: MW horario sin ponderar y nombres exactos

- El usuario: "megawatt reemplazante es todo, no hagáis ponderaciones, da lo
  mismo si es parcial, que sea horaria, los 75 son". `Energía SSCC` del
  Cuadro N° 2 es el MW del tramo. Si en la hora hay varios tramos de la
  misma reemplazante y servicio, los simultáneos se suman (reemplaza a dos
  unidades a la vez, cada fila con su MW) y los sucesivos no (gana el
  mayor). "Minutos" queda solo como información (unión de los tramos).
- "El nombre Elena tiene que ser exactamente SAE-CRCA-PFV-ELENA: esa es la
  batería; PFV-ELENA es solo el parque fotovoltaico, medidores distintos y
  se pagan por separado". Fuera la búsqueda por terminación del nombre y por
  los otros nombres de la fila del Diccionario: solo el nombre exacto, o la
  columna opcional "Reasignaciones" si se llena. Que se reemplace a sí misma
  es solo con el mismo nombre exacto (SAE ELENA por PFV-ELENA sí es
  reemplazo).
- Consecuencia en octubre: en el 7_ todas las horas de ELENA como
  reemplazante son de "PFV-ELENA" (el parque), así que la batería no suma
  nada como reemplazante; sí aparece reemplazada (PEHUENCHE, RALCO, etc.,
  días 17 y 31) y PFV-ELENA reemplazando a ESTEPA y DEL-DESIERTO (días 15 y
  18). Cuadro N° 2: 253 filas; cálculo: 134 fuera, 73 agregadas, 29 sumadas.
  Monto a compensar: E Costos 765,55 → 766,11 MM (+0,56), RE545 1.325,82 →
  1.321,46 MM (−4,36); total −3,80 MM. ELENA sin cambio.

**Verificación:** `test_reasignaciones.py` actualizado (nombres exactos,
parque vs. batería, tramos sucesivos y simultáneos). Corrida real de
octubre repetida.

## 2026-11-19 (3) — Confirmado: lo reemplazado no se paga

- El usuario: "está bien que no se pague más. Si está reemplazada, no se
  paga". `QUITAR_REEMPLAZADAS` queda en True, incluidas las "(Parcial)". Sin
  cambios de código.

## 2026-11-19 (4) — Ofertas SSCC: la última ventana del mes no aparece

- Pedido del usuario: "vamos a pagar meses por separado; la última ventana
  parcial del mes se paga el mes siguiente [...] quita esa ventana, que salga
  solamente la ventana hasta la 30, y si son 30 días hasta la 29". La
  ventana 0 queda como está (parcial).
- `construir_resumen_ventana_oferta` (con `VENTANA_FINAL_PENDIENTE`): saca
  del Cuadro N° 2 de Ofertas SSCC la última ventana (la mayor de Medidores).
- `completar_ofertas_en_medidores`: las filas de esa ventana quedan con
  T = 0, sin el aviso de "no encontraron su grupo".
- `construir_resumen_ventanas_re545`: la ventana pendiente es la última del
  MES (la mayor de la hoja RE545 / Medidores), no la mayor de la tabla; si
  no, con la 31 fuera del resumen, se habría dejado en 0 la 30.
- Octubre real (11_ con reemplazos): monto a compensar igual, E Costos
  766,11 MM y RE545 1.321,46 MM (la 31 ya no se pagaba). Cambian solo el C1 y
  el C2 de E Costos de la ventana 31 (que tenían monto 0).
- Un 11_ ya armado sigue con la 31 en Ofertas SSCC hasta regenerar esa hoja
  ("Medidores + Ofertas SSCC"); el cálculo da lo mismo con o sin ella.

**Verificación:** `test_re545_ultima_ventana.py` (8, +5). Suite: 559, los
2 errores de siempre por falta de tkinter.

## 2026-11-19 (5) — El 7_Reasignaciones en la ventana principal

- Pregunta del usuario: "¿agregaste a la ventana principal el 7_?". No
  estaba. Ahora el árbol (`estructura.revisar_estructura`) muestra, dentro
  de `Subastas/`, la fila `reasignaciones_7`: "ok" con el nombre del archivo
  si está, o "pendiente" con "opcional: déjalo aquí" si no. No bloquea nada
  (no es requisito de ninguna tarea).
- `vigencia.USOS_OPCIONALES`: si el 7_ es más nuevo que la hoja Subastas, la
  hoja (y lo que sale de ella) queda desactualizada.
- Falta ver la ventana en Windows (acá no hay tkinter).

**Verificación:** prueba nueva en `test_vigencia.py`. Suite: 560, los 2
errores de siempre por falta de tkinter.

## 2026-11-20 (1) — Comparador: reemplazos como responsable y Lado > Componente > Responsable

- Pedido del usuario, con la comparación 2610 Definitivo vs Preliminar:
  "agrega el tema de los reemplazos a ver si cuadra con los montos de
  diferencia" y "listas desplegables en los responsables, tipo E Costos >
  Componente 1 > FD, CMg".
- **Reemplazos, exacto:** si una planilla trae reemplazos (columna
  "Reemplazado" o Cuadro N° 2 en Subastas), `reporte.resumen_sin_reemplazos`
  la recalcula (E Costos y RE545) en una carpeta temporal con
  `QUITAR_REEMPLAZADAS` y `SUMAR_REEMPLAZANTES` en False. El cambio se arma en
  dos partes: lo de siempre entre las dos planillas sin reemplazos, y
  "Reemplazos (7_Reasignaciones)" = lo que suman en la actual menos lo que
  sumaban en la anterior, por lado. La suma sigue dando exacto la diferencia.
  Si no se puede recalcular, queda el aproximado (abajo) y se avisa.
  Cuesta ~70 s más por planilla con reemplazos.
- **Aproximado (respaldo):** `responsables` separa en E Costos s = s0 + d
  (s0 horas adjudicadas solo con el Cuadro N° 1, `X_EC_L0`) y en RE545
  A = A0 + dA (`X_RE_A0`); d y dA van a "Reemplazos".
- **Componentes:** cada responsable es un grupo de factores y adentro se
  reparte con el valor de Owen (`responsables.owen`): el total de cada
  responsable es el de siempre y además se ve de qué componente sale (CMg de
  C1 = precio de la curva, CMg de C2 = CMg en horas adjudicadas; Edisp C1 /
  C2 en RE545; FD y prorrata en C1; los demás "C1 y C2"; el reparto aparte).
  `descomponer_detalle` → {lado: {(responsable, componente): $}};
  `descomponer` suma los componentes (igual que antes).
- **Hoja Responsables:** Cuadro N° 1 = el mes por Lado, Componente y
  Responsable (`mes_por_componente`); Cuadro N° 2 = por central con la misma
  columna Componente. Los dos son Tablas de Excel con filtro en cada
  encabezado (las listas desplegables) y debajo "Total de lo filtrado"
  (SUBTOTAL, cambia con el filtro).
- **Comparación / Cambios por central:** línea "Reemplazos de SSCC" con el
  aporte del mes y las horas reemplazadas / como reemplazante; aviso si una
  de las planillas no trae reemplazos. Conceptos nuevos: horas adjudicadas
  reemplazadas, horas como reemplazante y MW como reemplazante.
- Prueba con octubre (el 11_ con reemplazos contra el mismo sin): diferencia
  −$3,8 MM, toda en "Reemplazos" (E Costos +$0,56 MM, RE545 −$4,36 MM).
  ANDES2B +$3,8 MM: le sacaron 12 horas CPF reemplazadas con FD CPF 0 y la
  prorrata de esas horas pasó entera al CSF (FD ~1).

**Verificación:** `test_responsables.py` (+5) y `test_reporte.py`. Suite:
565 OK (56 salteadas sin pantalla).

## 2026-11-20 (2) — Hoja Responsables en árbol (sin listas desplegables)

- El usuario: "da igual que no sea desplegable, que sea jerárquico, porque
  desplegable es difícil en Excel". Fuera las Tablas con filtro y el "Total
  de lo filtrado".
- `responsables.arbol_mes`: Lado > Componente > Responsable, cada nivel con
  el subtotal de lo de abajo y al final el total (= diferencia del mes).
  `arbol_por_central`: Central (su cambio) > Lado > Componente > Responsable
  (con "Qué se movió"), peso sobre el cambio de la central. El nivel de cada
  fila va en `df.attrs["niveles"]`; `reporte.formato_arbol` indenta, pone en
  negrita y con fondo los niveles de arriba.
- `tablas_responsables` sigue igual (lo usan los textos de la hoja
  Comparacion).

**Verificación:** `test_responsables.py` (árbol y formato) y
`test_reporte.py`. Suite: 565 OK (56 salteadas sin pantalla).

## 2026-11-20 (3) — Comparador: el % de los responsables sobre lo movido

- El usuario, con la comparación 2610 Definitivo vs Preliminar: "cuando la
  variación es muy baja pone números enormes". El "Peso en el cambio [%]"
  era aporte / |diferencia neta|: con efectos que se compensan la diferencia
  es chica y salían miles de % (GABRIELA: +$1,2 MM netos, CMg +$43,8 MM =
  3.601 %, energía −$42,1 MM = −3.466 %; ESTEPA y DEL-DESIERTO igual). Los
  montos estaban bien; la base del % no.
- Ahora `PESO = "Peso sobre lo movido [%]"` = aporte / suma de los aportes
  sin signo (por central, o del mes): cada uno entre −100 % y 100 % y, sin
  signo, suman 100 %. La fila de la central (y el total del mes) muestra la
  diferencia neta sobre lo movido. Lo mismo en el "Principal responsable" y
  el "Desglose en $" de la hoja Comparacion (GABRIELA: CMg 48 %, energía
  −46 %), que además agrega "(Se compensan: ...)" cuando la diferencia neta
  es menos del 25 % de lo movido.

**Verificación:** `test_responsables.py` (+2). Suite: 567 OK (56 salteadas).

## 2026-11-20 (4) — Comparador: Componente 1 = cambio de C1; hoja "Resumen por central"

- El usuario (2610 Definitivo vs Preliminar): "ANDES3 tiene 0 % de
  variación, pero en el desglose sale −11 millones y en Cambios por central
  el C1 cambia 2,5 millones; me hace falta un resumen de diferencias por
  central sin el detalle". Dos problemas reales:
  1. Con Owen sobre max(0, C1 − C2), "Componente 1" no era el cambio de C1:
     lo compartido iba a "C1 y C2" y el max por ventana se mezclaba con todo.
  2. Con el CMg igual, el precio promedio de la curva se movía porque
     entraban otros bloques, y se partía en −$21 MM de Edisp y +$9,5 MM de
     "CMg" que se cancelaban.
- Ahora (`responsables._por_componente`): por lado, cambio del monto =
  cambio de C1 (Componente 1, repartido entre sus factores) − cambio de C2
  (Componente 2) + Reparto (lo que el max(0, ·) por ciclo/ventana recorta).
  Componente 1 y 2 dan exacto los "Total C1/C2" de Cambios por central
  (verificado en las 18 centrales de octubre). Si el CMg promedio de la
  central es igual en las dos planillas, el precio va junto con la energía
  que lo mueve (FD y prorrata en C1 de E Costos, Horas en C2, Edisp en
  RE545) y el texto lo dice. Los reemplazos (planilla recalculada sin ellos)
  también se parten en C1, C2 y reparto. Se sacaron Owen y el aproximado de
  reemplazos (X_EC_L0 / X_RE_A0). `_repartir`: lo que aparece o desaparece
  va al factor que pasó de 0 a algo.
- Hoja nueva "Resumen por central" (`reporte.resumen_diferencias`): recibe
  antes / ahora, diferencia y %, diferencia E Costos y RE545, cambio de C1 y
  C2 de cada lado, cuánto es de reemplazos y lo que más movió
  (lado · componente · responsable), con fila de total.

**Verificación:** `test_responsables.py` (reescritas las de componentes) y
`test_reporte.py`. Suite: 567 OK (56 salteadas).

## 2026-11-20 (5) — Responsables: lo que recibe, al lado del nombre

- El usuario: "que en la hoja Responsables también salgan los totales, al
  menos el total total al lado del nombre, no como columna sino que se vea".
  La fila de cada central dice "SAE-X  ·  recibe $138 MM → $139 MM (+$1 MM)";
  en el árbol del mes, lo mismo en E Costos, RE545 y el total
  (`responsables._con_total`, `reporte._totales_central` / `_totales_mes`).

**Verificación:** prueba nueva en `test_responsables.py`. Suite: 568 OK.

## 2026-11-20 (6) — "Resumen por central" más simple

- El usuario: "el resumen más resumen, más simple: totales y diferencia
  general, y totales y diferencia por E Costos y RE545". La hoja queda con
  Central y, para Total, E Costos y RE545: anterior, actual y diferencia; al
  final "Total del mes". Fuera C1/C2, reemplazos y "lo que más movió" (eso
  sigue en Responsables y Cambios por central).

**Verificación:** `test_reporte.py` (encabezados exactos). Suite: 568 OK.

## 2026-11-20 (7) — El "Reparto" dice dónde cambió C1 − C2

- El usuario: "ANDES3 tiene diferencia cero en su total pero C1 − C2 sí
  tiene diferencia". Es correcto: el pago es, ventana por ventana,
  max(0, C1 − C2) y solo en las que pagan; si C1 y C2 cambian en ventanas
  que no pagan (C1 < C2, sin reserva o la última del mes), cambian los
  totales de la planilla pero no lo que recibe. Verificado con octubre: en
  las 576 ventanas/ciclos que pagan, el monto es exacto C1 − C2.
- Nuevos agregados `X_EC_MARGEN` / `X_RE_MARGEN` ({ciclo/ventana: (C1 − C2,
  monto)}) y `_texto_reparto`: "C1 − C2 cambia X; Y en ventanas que pagan;
  Z en ventanas que no pagan (...), que no cambia lo que recibe; W en las que
  empiezan o dejan de pagar". Ej. ARENA: C1 − C2 −$20 MM, +$1 MM en ciclos
  que pagan y −$21 MM en ciclos que no pagan.

**Verificación:** prueba nueva en `test_responsables.py`. Suite: 569 OK.

## 2026-11-20 (8) — Comparador lento: "Explicar por causas"

- El usuario: la idea es responder por qué cambió entre el pre y el def, "como
  el precio de una cuerda: la bencina 200 más cara, el hilo 100 más caro, la
  luz 100 más barata [...] en total 1000". La hoja Responsables descompone
  fórmulas y mete ruido. Decisión: dejar el comparador rápido como está y
  agregar uno lento, aparte.
- Nuevo `Script/nucleo/puente.py` (`explicar_planillas`): copia la anterior a
  una carpeta temporal, la recalcula con el programa de hoy ("Cambios en el
  cálculo"), le pasa de a una las hojas de la actual (Medidores, Ofertas SSCC,
  CMg, FD+FMA, Subastas, Centrales; `xlsx_rapido.pegar_hojas`) recalculando
  E Costos y RE545 cada vez, y mide los reemplazos aparte (los pasos van sin
  reemplazos y al final se encienden). Si la actual guardada no da lo del
  último paso, la diferencia va como "se guardó con otra versión". La suma
  da exacto la diferencia de cada central. Se salta lo que no cambia (hojas
  byte a byte iguales, planilla sin reemplazos): aporta $0 sin recalcular.
- Reporte aparte: `Log/Causas_<actual>_vs_<anterior>.xlsx`, hojas "Por causa"
  (el mes por causa y, por central, "SAE-X · recibe A → B (±d)" con sus
  causas) y "Matriz" (central × causa).
- `Herramientas/Comparar_Meses.py`: botón "Explicar por causas (lento)" al
  lado de "Comparar".
- Octubre (con vs sin reemplazos): todo a "Reemplazos", −$3,8 MM; 3
  recálculos, 234 s (sin saltar pasos fueron 9 y 591 s).
- También va el cambio del "Reparto" de 2026-11-20 (7) en el rápido.

**Verificación:** `test_puente.py` (2). Suite: 571 OK (56 salteadas). La
ventana no se pudo ver acá (sin tkinter).

## 2026-11-20 (9) — Ofertas SSCC: detalle horario jerárquico (Cuadro N° 3)

- Pedido del usuario: "agregar en la hoja de ofertas SSCC un detalle horario
  de las ofertas, de forma jerárquica y mostrando cómo un cero en una hora
  puede tocar dos ventanas, por la condición ventana ^ día".
- La regla de siempre: la oferta completa es por DÍA (todos los servicios
  _RS en todas las horas) y la ventana T usa el día T desde el periodo
  INICIO_VENTANA (09:00) y el día T+1 hasta las 09:00. Un día incompleto,
  aunque sea por una hora, deja incompletas las ventanas T−1 y T.
- `construir_resumen_ofertas_sscc` guarda en `attrs["faltantes"]` las horas
  que le faltan a cada servicio incompleto (por nombre y día);
  `ofertas_sscc.construir_detalle_horario` arma el árbol por columnas
  Central > Ventana > Día > Horas (periodo 1–24): la ventana completa en una
  fila; la incompleta con sus dos días; el día sin oferta completa dice qué
  ventanas deja incompletas, y debajo cada servicio con las horas que faltan
  (en rangos) y de qué ventana son esas horas. Va en `df_wxy.attrs` y lo
  escribe `escribir_salida` como Cuadro N° 3 a la derecha (solo informa, no
  se lee para el cálculo).
- Falta: probar con un OfertasSSCC real (regenerar "Medidores + Ofertas
  SSCC" en Windows).

**Verificación:** `test_detalle_horario_ofertas.py` (2). Suite: 573 OK.

## 2026-11-20 (10) — Ofertas SSCC: el detalle horario, simple, en el Cuadro N° 1

- El usuario: "más simple, 1 y cero no más, todas las horas del mes de cada
  central, en la primera tabla; es para que los coordinados vean el
  detalle". Fuera el Cuadro N° 3 en árbol (2026-11-20 (9)).
- `ofertas_sscc.agregar_horas`: el Cuadro N° 1 (central × día) lleva H01..H24
  (H25 si algún día la tiene) entre "Dia" y "Oferta completa": 1 si esa hora
  tiene todos los servicios _RS ofertados, 0 si a alguno le falta (o la
  central no está en el archivo ese día), vacía si la hora no existe (cambio
  de hora). Lo llama `medidores.construir_ofertas_sscc`; el cálculo no usa
  esas columnas (la lectura de la hoja las trae y no molestan).

**Verificación:** `test_detalle_horario_ofertas.py` reescrito (2). Suite:
573 OK. Falta verlo con un OfertasSSCC real.

## 2026-11-20 (11) — Ofertas SSCC: listado horario por central (sin matriz)

- El usuario (con un dibujo: SAE | Día | Ventana | Hora | Oferta completa):
  "lo de las ofertas quedó mal, no es necesaria una matriz, déjame solo el
  listado horario por central". Fuera las columnas H01..H24 de 2026-11-20 (10).
- `ofertas_sscc.listado_horario`: una fila por central, día y hora del mes
  (Central, Dia, Ventana, Hora, Oferta completa = 1 si esa hora tiene todos
  los servicios _RS). La ventana de la hora es la del día desde el periodo
  INICIO_VENTANA y la del día anterior antes. La hora que no existe (cambio
  de hora) no va.
- Es el Cuadro N° 1 de la hoja; "Ofertas SSCC por dia" pasa a N° 2 y
  "Resumen ventana oferta" a N° 3 (`TITULO_OFERTAS_POR_HORA`; la lectura
  acepta también los títulos de antes, así un 11_ ya armado se sigue
  leyendo). Solo informa: el cálculo no lo lee.

**Verificación:** `test_detalle_horario_ofertas.py` reescrito (2), y una
hoja escrita y vuelta a leer. Suite: 573 OK. Falta un OfertasSSCC real.

## 2026-11-23 (1) — El recalculador entregable ya no hace el SAE_AAMM.csv

- El usuario: "del py de recálculo quita el cálculo de SAE_AAMM, ese es
  interno". `recalculo.recalcular(ruta, secciones)` ya no tiene `con_csv` y
  devuelve solo el 11_ recalculado; la ventana (`ventana_recalculo.py`) ya no
  muestra la casilla del CSV.
- El código que va en "03 Antecedentes SAE" ya no lleva `csv_sae.py`:
  `antecedentes._NO_VA`, y `orquestador` lo importa adentro de
  `_correr_csv_sae` (antes, al importarse arriba, el rastro de imports lo
  metía igual por estructura → vigencia → orquestador).
- Después, el usuario confirmó: tampoco va en los antecedentes.
  `generar_antecedentes` ya no tiene `incluir_csv` y la ventana "Generar
  antecedentes SAE" ya no muestra la casilla del SAE_AAMM.csv (ni lo ofrece
  en "Otros archivos del caso").

**Verificación:** `test_antecedentes_sae.py` (el código no trae csv_sae y el
recálculo de punta a punta termina sin error). Suite: 573 OK.

## 2026-11-26 — Funciones del balance en `Script/balance_caso.py`; bloqueo con `raiz=`

- Para que la ventana del CRA tenga el mismo "Balance del caso", las
  funciones puras del balance (meses, `aamm_de`, `ano_mes_de`,
  `nombre_balance`, `clave_balance`, `limpiar_proceso`,
  `proceso_en_el_nombre`, `nombre_de_clave`, `anos_disponibles` y las
  constantes) pasaron tal cual a `Script/balance_caso.py`; `Balance_BESS.py`
  las importa con los mismos nombres (no cambia nada de lo que se ve).
- `nucleo/bloqueo.py`: cada función acepta `raiz=` (por defecto la del
  BESS, como antes) y `bloquear(..., herramienta=)`; el CRA usa
  `<mes>/CRA/`. El bloqueo del BESS sigue igual. 576 pruebas.

## 2026-11-26 (2) — Varios paños en una línea de la homologación (BESS y CRA)

Pedido del usuario: "el formato de los puntos de medida es
NOMBRE_TENSIÓN_paño_algomas. El que necesito es poder en una misma línea
incluir más de un paño con este formato: ALFALFAL_220_J1_AES+J2,
LSQUILOS_006_G1_CLB+G2+G3, CPLMAIQN_006_U1_EPP+U2+U3+U4+U5, ..." (para CRA y
BESS) y "que la salida de CRA tenga el mismo formato que [...] los SAE".

- `Script/Medidas/Homologacion.py`: `expandir_punto(texto)` y
  `expandir_paños(df)`; `leer_homologacion` devuelve una fila por punto
  real (mismo Canal, clave y Flujo) y el texto escrito en
  `COLUMNA_PUNTO_ORIGINAL`. Se descargan por separado y se suman en la
  clave. El paño de cada `+` va tal como está escrito
  (`CQLTHUES_012_CG1_AES+G2+G3` -> CG1, G2, G3). Un primero sin
  `NOMBRE_TENSION_paño`, un `+` vacío o un paño con `_` cortan con un
  error que dice el texto.
- `nucleo/medidas_sae.py`: los pasos 1-4 salen a `armar_medidas(...)` (y el
  resumen final a `informar_escritura`); `generar_medidas_sae` hace lo
  mismo que antes. El registro dice cuántas líneas traen varios paños.
- `cra/medidas_cra.py`: `Medidas_CRA.xlsx` ahora es **el mismo proceso y el
  mismo formato que `Medidas_SAE.xlsx`** (`COLUMNAS_AI`, hoja `Medidas`, suma
  por clave con el Flujo, y la hoja `Gen real` si hay). Se quitó la forma
  de comparación con kWhD/kWhR de la entrada anterior.
- `docs/Estructura_Archivos_Reales.md` §3.b con el formato `+`.
- `tests/test_cra_medidas.py` (6): los ejemplos del usuario, mal escritos,
  la hoja expandida, Medidas_SAE sumando los dos paños y Medidas_CRA con el
  formato del SAE. 582 pruebas.

## 2026-12-09 — Ofertas SSCC: la ventana 0 es la última ventana del mes anterior, completa

- Pedido del usuario: "en octubre fue parcial [...] para noviembre tiene
  que tomar la última ventana de octubre y dejar pendiente la última
  ventana de noviembre [...] las ofertas de octubre van a estar en la misma
  carpeta donde están las ofertas de noviembre".
- `parametros.PRIMER_MES_VENTANA_0_COMPLETA = (2026, 11)`. Octubre 2026
  sigue con su ventana 0 parcial; la última ventana del mes sigue pendiente
  (`VENTANA_FINAL_PENDIENTE`, sin cambios).
- `rutas`: con dos *OfertasSSCC* en `Ofertas/` cada uno se reconoce por el
  año y mes que trae adentro (columnas B y C, `mes_de_archivo_ofertas`, con
  memoria por fecha del archivo), no por el nombre ni por cuál es más
  nuevo. `buscar_archivo_ofertas(carpeta, anio, mes)` toma el del mes;
  `buscar_archivo_ofertas_anterior` el del mes anterior.
- `construir_resumen_ventana_oferta(..., ofertas_dia_anterior=)`: la
  ventana 0 espera 96 cuartos (36 del día 1 + 60 del último día del mes
  anterior, de la hora 10 a la 24) y suma a su Oferta los 60 si ese día la
  central tuvo oferta completa (`ofertas_ultimo_dia_anterior`, homologado
  con el Diccionario igual que el mes). Completa solo con los dos días. La
  oferta completa sigue siendo del DÍA: si al 31 le falta la hora 3, la
  ventana 0 tampoco queda completa. De ahí sale T de Medidores y la
  "Oferta Completa" (AY) de RE545, sin otros cambios.
- Cuadro N° 1 (listado horario): cada central parte con las horas 10-24
  del último día del mes anterior (Dia 31, Ventana 0 en noviembre).
- Sin el archivo del mes anterior: aviso en la hoja y la ventana 0 se
  evalúa como antes (solo el día 1). En el árbol, fila `ofertas_anterior`
  dentro de `Ofertas/` ("pendiente" sin él, no bloquea); si cambia después
  de armar la hoja Ofertas SSCC, la deja desactualizada (vigencia).
- Solo ofertas: la energía, SoC, CMg, etc. de la ventana 0 siguen siendo
  las del mes (pendiente abierto).

**Verificación:** `test_ofertas_ventana_0.py` (10). Suite: 591 OK (59
saltadas por falta de tkinter).

## 2026-12-09 (2) — Ventana 0 completa con el 11_ del mes anterior (energía, SoC, CMg, Subastas, FD, FMA, ofertas y prorrata)

- Pedido del usuario: "sacar el FMA, el FD, el SoC y todo lo demás del otro
  lado [...] que lo único que tenga que tomar el código sea el último
  archivo 11". Decisiones (preguntadas): el 11_ va en `BESS/Mes anterior/`
  con un botón "Traer" en la jerarquía que trae el **Definitivo** del mes
  anterior; la plata de los cuartos del mes anterior se reparte con la
  **prorrata de ese mes** (Cuadro N° 2 de su PRORRATA_RETIROS).
- Revisado el 11_ de un mes: ya trae todo lo de su última ventana aunque
  no la pague (Medidores con sus filas y SoC, la oferta completa por día
  con el último día en el Cuadro N° 2 de Ofertas SSCC, CMg, Subastas, FD y
  FMA del mes entero, y la prorrata de todos los cuartos). No hizo falta
  cambiar el mes anterior: solo el Cuadro N° 3 la saca (pedido del
  2026-11-19) y ese cuadro no se usa acá.
- `Script/nucleo/ventana_anterior.py` (nuevo). Las filas del último día
  desde la hora 10 entran al principio de cada central como ventana 0. Sus
  horas y cuartos del mes se corren hacia atrás (la última hora del mes
  anterior queda en Hora Mes 0 y su último cuarto en Bloque horario 0; el
  31-10 de 10:00 a 24:00 queda en -59..0); Año, Mes, Día y Hora quedan los
  de verdad. Así cruzan solas con el CMg (barra + cuarto), Subastas
  (Hora_mes), FD (Hora Mes + unidad, con su id rehecho), FMA (fecha y
  hora) y la prorrata (cuarto).
- `proceso._con_ventana_anterior` (Calculo E Costos y RE545): R y T de
  esas filas salen de la oferta del último día del 11_ anterior y de la
  ventana 0 del Cuadro N° 3 del mes. `_con_prorrata_anterior`: los cuartos
  <= 0 se reparten con la prorrata del 11_ anterior.
- `calcular_w_x` (Bloque ordenado): con esas filas al principio, el primer
  bloque arranca en 1 (antes tomaba la Hora de la primera fila).
- Ofertas SSCC: la oferta del último día ya no sale del *OfertasSSCC* del
  mes anterior (entrada 2026-12-09) sino del 11_ anterior (Cuadro N° 2; el
  Cuadro N° 1 da sus horas para el listado horario). Se quitó la búsqueda
  del archivo de ofertas anterior y su fila del árbol.
- Árbol: `BESS/Mes anterior/` y la fila `mes_anterior_11` con botón
  "Traer" (`traer_11_anterior`: busca la carpeta anotada del Definitivo del
  mes anterior; si no la hay, pide elegir el archivo). No bloquea. Si
  cambia, deja desactualizadas Ofertas SSCC, E Costos, RE545 y
  PRORRATA_RETIROS (vigencia). El manifiesto anota el 11_ usado.
- Sin el 11_ anterior: aviso y la ventana 0 queda solo con las horas del
  mes (como antes).

**Verificación:** `test_ofertas_ventana_0.py` (11): con dos 11_ sintéticos
(octubre día 31, noviembre días 1-2, días iguales) la ventana 0 queda
idéntica a la ventana 1 en RE545 (EalmT 11.520, reservas 24.000, Edisp
24.000; sin octubre: 0 / 9.000 / 9.000); 60 filas del 31-10 en las dos
hojas, al principio y con su CMg; concilia; la prorrata reparte esos
cuartos con las empresas de octubre. Suite: 592 OK (59 saltadas por falta
de tkinter). Falta la ventana en Windows y un mes real.

## 2026-12-09 (3) — Ventana 0: que el último día del mes anterior no se confunda con un día del mes

- Pregunta del usuario: "cuando hagamos agosto y tomemos lo de julio, el
  día 31 se va a repetir porque van a haber dos 31 [...] revisa en todos
  lados las claves". Revisado cada cruce y agrupación con las filas del mes
  anterior adentro:
  - Ya estaban bien: CMg (barra + cuarto corrido), Subastas y FD (Hora Mes
    corrida), E Costos por central + Hora Mes, FMA (año, mes, día y hora),
    columna L (central, mes, día y hora), R de Medidores (se calcula aparte
    para esas filas), agrupaciones por central + ventana y la prorrata
    (cuarto corrido).
  - **Arreglado:** el 11_ anterior trae al principio SU propia ventana 0
    (el 31-07 en el de agosto). Al leer sus ofertas por hora para
    septiembre se tomaba también el 31-07. Ahora se queda con las de su
    propio mes. Por las dudas, lo mismo en Medidores y en la prorrata (ahí no
    pasaba).
  - **Arreglado:** el Cuadro N° 1 de Ofertas SSCC (listado horario) lleva
    ahora la columna **Mes**. Un libro de antes, sin ella, se lee igual.
  - **Arreglado:** SAE_AAMM.csv: en enero las filas de diciembre salían con
    el año del caso. Ahora salen con el año anterior.
  - **Arreglado:** Reporte, "días con medidas": contaba el último día del
    mes anterior como un día más. Ahora no lo cuenta.
- En SAE_AAMM.csv esos cuartos van con su fecha real y Bloque_15min <= 0.
  Confirmado por el usuario: el CSV los tiene que incluir. Pendiente
  (fuera de este repositorio): el código de la persona que recibe el CSV
  tiene que aceptar los Bloque_15min <= 0.

**Verificación:** `test_ofertas_ventana_0.py` (14, +3: el 11_ de agosto con
el 31-07 adentro, la prorrata de agosto y el CSV de enero). Suite completa OK.

## 2026-12-09 (4) — Alerta VAN-001: el 11_ anterior contra el calendario

- Pedido del usuario: "la alerta por si acaso". La ventana 0 corre los
  cuartos del mes anterior restando el último `Cuarto de Hora` de
  `Medidores` del 11_ anterior. Si ese libro viniera incompleto (o el mes
  tuviera mal el cambio de hora), CMg, Subastas, FD y prorrata quedarían
  corridos sin que nada lo dijera.
- Nuevo `VAN-001` (ALTA) en `nucleo/ventana_anterior.revisar_calendario`:
  compara ese último cuarto con 4 × las horas del mes según
  `cambio_hora.horas_del_dia` (2976 en octubre; ±4 en abril y septiembre).
  Se revisa al leer la ventana 0 y, si no salió antes en la misma corrida,
  al leer la prorrata (que puede correr sola). Agregada a la tabla de
  controles nuevos del catálogo.

**Verificación:** `test_ofertas_ventana_0.py` (17, +3: cuartos del
calendario con y sin cambio de hora, sin alerta cuando cuadra, alerta
cuando faltan cuartos; y la corrida de noviembre sin VAN-001). Suite
completa OK.

## 2026-12-10 — Reporte: "Las horas con Adj SSCC no coinciden con las adjudicadas" en muchas centrales

- Lo vio el usuario en el reporte de noviembre. Causa: con la ventana 0
  completa, `Calculo E Costos` trae las filas del 31-10 desde las 10:00
  (Bloque horario <= 0) con su `Adj SSCC` de las Subastas de octubre. El
  reporte sumaba esas 15 horas a "Horas con Adj SSCC", pero "Horas
  adjudicadas" sale de la hoja Subastas de noviembre, que no las tiene:
  toda central adjudicada el 31-10 quedaba con 15 horas de más.
- Arreglo (`nucleo/reporte.py`): "Horas con Adj SSCC" cuenta solo las
  filas con Bloque horario > 0, igual que "días con medidas". La plata y la
  energía de esas filas siguen contando (se pagan este mes).

**Verificación:** `test_ofertas_ventana_0.py` (18, +1: sin el arreglo da
63 h contra 48; con él, iguales y sin alerta). Suite completa OK.

## 2026-12-10 (2) — SAE: la ventana del mes anterior va aparte, ya prorrateada; v11 del prorrateo

- Pedido del usuario: "la prorrata de la ventana parcial del último mes la
  voy a calcular yo por mi lado [...] en otra hoja va a ir la prorrata de la
  ventana parcial del mes anterior [...] modificar el [programa de
  prorrateo] para que sume lo de la hoja [...] todo va con la clave AAMM del
  mes de facturación". Entregó `Prorratea_Sobrecostos_CO_modificado_v10.py`,
  el `4_REMUNERACIÓN_SC_CO_Y_Pagos_Retiros_2610_R01P.xlsx` y el
  `9_Pagos_Retiros_2610.csv` de octubre.
- Por qué no podían seguir en SAE_AAMM.csv: el paso 01 del prorrateo cruza
  cada pago con la prorrata de retiros del mes por cuarto (INNER): los
  Bloque_15min <= 0 se perdían sin aviso (y en septiembre el cruce se cae por
  fechas fuera del mes).
- **Balance_BESS (`nucleo/csv_sae.py`):** SAE_AAMM.csv queda solo con los
  cuartos del mes. Los del mes anterior van a
  `SAE_AAMM_ventana_mes_anterior.csv` (un CSV no tiene hojas): Clave_Anio_Mes
  (AAMM del caso), Fecha_Hora real, Bloque_15min (<= 0),
  Bloque_15min_mes_anterior (su número en ese mes), CONFIGURACION,
  Suministrador, Prorrata, Pago (6 decimales), Tipo_pago (BESS). El pago de
  cada cuarto y configuración se reparte por peso con la prorrata del
  Cuadro N° 2 de PRORRATA_RETIROS del 11_ anterior (la misma que usa la
  hoja PRORRATA_RETIROS). Sin el 11_ anterior, o con cuartos sin prorrata,
  no se genera ninguno de los dos CSV (error con el monto).
- **Prorrateo v11:** paso 00, el SAE principal con Bloque_15min <= 0 se
  rechaza. Paso 01 (`CSV_SAE_MES_ANTERIOR`, opcional), lo ya repartido se
  suma sin volver a prorratear: (a) a PAGO_RETIRO / 9_Pagos_Retiros, una fila
  por Suministrador y Tipo_pago, con Clave_Anio_Mes = AAMM y Retiro/clave =
  `VENTANA_0_MES_ANTERIOR` (sin detalle por medidor: la prorrata viene por
  suministrador); (b) a pagos_prorrateados, una fila por cuarto,
  configuración y suministrador, que alimenta PAGO_EMPRESAS_BESS (RECIBE la
  empresa de la central, PAGA el suministrador). Controles: clave del mes,
  suministradores en coordinados y total conservado.

**Verificación:** `test_ofertas_ventana_0.py` (21, +3: reparto por peso,
sin prorrata, y la corrida de noviembre: CSV principal sin bloques <= 0, el
aparte con el 31-10 de 10:00 a 24:00 repartido 25/75 y con el mismo total
que las dos hojas). Prorrateo: corrida sintética de 2611 con v10, v11 sin el
archivo (mismo resultado salvo redondeos 1e-11 de DuckDB) y v11 con el
archivo (+60.000 exactos en PAGO_EMPRESAS_BESS y 9_Pagos_Retiros); un SAE
viejo con bloque 0 se rechaza. Suite completa OK.

## 2026-12-10 (3) — Parquet de retiros por medidor del mes anterior: botón Traer y reparto por medidor

- Pedido del usuario: "hay que agregar el parquet de entrada a la ventana
  con un botón de traer. T:\\Facturacion\\Plabacom\\2026\\2610\\02
  Definitivo\\01 PAGO LATERAL POR MEDIDOR [...] siempre se toma def. Después
  lo vemos para reliquidación."
- **Árbol:** fila nueva bajo `Mes anterior/` (`ID_FILA_RETIROS_ANTERIOR`),
  desde noviembre 2026. Botón Traer: busca el
  `retiros_y_prorrata_por_medidor*.parquet` en
  `CARPETA_PAGO_LATERAL_MEDIDOR` (parametros.py, con `{anio}` y `{aamm}` del
  mes anterior); si no está, se elige a mano. Revisa que su `Clave_Anio_Mes`
  sea el mes anterior y lo copia como
  `retiros_y_prorrata_por_medidor_<AAMM anterior>.parquet`.
- **SAE:** la prorrata de la ventana del mes anterior ya no sale del 11_
  anterior sino del parquet, igual que la calcula el paso 01 del prorrateo:
  por suministrador, Medida_kWh del suministrador / la del cuarto
  (`SAE_AAMM_ventana_mes_anterior.csv`); por medidor, la columna Prorrata
  de cada fila por el pago del cuarto (`SAE_AAMM_ventana_mes_anterior_retiros.csv`,
  mismas columnas que PAGO_RETIRO, Clave_Anio_Mes = AAMM). Se leen solo los
  cuartos de la ventana (filtro de pyarrow). Sin el parquet no se genera
  ningún CSV.
- **Prorrateo v11:** PAGO_RETIRO / 9_Pagos_Retiros toman las filas por
  medidor (ya no la fila por suministrador `VENTANA_0_MES_ANTERIOR`). Un
  medidor con BESS en el mes y en la ventana queda en UNA fila (se suman):
  (clave, Suministrador, Tipo_pago) sigue único. Columnas en el orden de
  siempre.

**Verificación:** `test_ofertas_ventana_0.py` (25, +4: Traer y árbol, otro
mes rechazado, la ruta de T: para enero 2027 -> 2612, y el SAE sin parquet
no genera nada). La corrida de noviembre reparte 25/75 por suministrador y
25/50/25 por medidor con el mismo total que las dos hojas. Prorrateo con los
CSV generados por Balance_BESS: +60.000 exactos en PAGO_EMPRESAS_BESS y en
9_Pagos_Retiros (por medidor); sin los archivos, igual que la v10. Suite
completa OK.

## 2026-12-10 (4) — Mes anterior: "Origen" en la ventana, Traer liviano del parquet y el SAE queda viejo si cambia

- Pedidos del usuario: "en la ventana pon el origen como en el cmg, fd,
  etc"; "se demora mucho en traer, es por el peso? [...] 904.484 KB"; "si
  cambia, debe afectar la linea del csv sae".
- **Origen:** las dos filas de `Mes anterior/` dicen "Origen: ..." con link
  (origenes.py): el parquet, a la carpeta `01 PAGO LATERAL POR MEDIDOR` del
  Definitivo del mes anterior; el 11_, a la carpeta del balance Definitivo
  del mes anterior anotada en la ventana.
- **Traer:** ya no copia el parquet entero. Lee de T: solo los cuartos del
  último día con 4 horas de margen (lo único que usa el SAE) y las columnas
  que usa, y escribe un parquet chico. Con el archivo ordenado por cuarto
  (lo normal), en una prueba de 9 M filas leyó el 6 % del archivo.
- **Vigencia:** la fila del CSV SAE usa el parquet y el 11_ anterior: si
  cualquiera es más nuevo que el CSV, pasa a pendiente ("desactualizado").

**Verificación:** `test_ofertas_ventana_0.py` (27, +2). Suite completa OK.

## 2026-12-10 (5) — SAE: vuelve a llevar todo; aparte va la PRORRATA del mes anterior (reemplaza (2) y (3))

- El usuario aclaró: "el csv sae que sale hoy, con fecha y bloques negativos
  [...] ahí irían los datos para la planilla 4 y la prorrata de noviembre. En
  el otro csv con la prorrata de la ventana del mes anterior, para sumar a la
  prorrata actual"; "al otro csv ponle igual 2610, pero que al sumarse en la 9
  queden todos con 2611"; "fíjate que los bloques negativos del mes anterior
  no confundan el prorrateo".
- **Balance_BESS (`csv_sae.py`):** SAE_AAMM.csv vuelve a ser el de siempre,
  con los cuartos del mes anterior (fecha real, Bloque_15min <= 0). Se
  quitaron los dos CSV de pagos ya repartidos de (2)/(3). Va un solo CSV
  aparte, `SAE_AAMM_prorrata_mes_anterior.csv`: las filas del parquet de
  retiros por medidor del mes anterior para esos cuartos, con sus columnas
  (Clave_Anio_Mes real = mes anterior, barra, tensión, Suministrador, Retiro,
  clave, Tipo, Medida_kWh, Prorrata), `Cuarto de Hora` corrido (el mismo
  Bloque_15min del SAE) y `Cuarto de Hora mes anterior` (su número en ese
  mes). Sin el parquet no se genera ninguno de los dos.
- **Prorrateo v11 (rehecha desde la v10):** paso 01, una vista `ret_all` =
  parquet del mes + ese CSV con Clave_Anio_Mes = AAMM; todos los cruces usan
  esa vista, así que los bloques <= 0 se reparten con el mismo cálculo que el
  resto (PAGO_EMPRESAS por Medida_kWh, PAGO_RETIRO por Prorrata) y en 9_Pagos
  todo queda con AAMM (un medidor con ventana y mes queda en una fila).
  Para que los negativos no confundan: el CSV tiene que traer solo cuartos
  <= 0 y la clave del mes anterior; el parquet del mes, ninguno <= 0; un pago
  <= 0 sin prorrata detiene la corrida (antes el INNER lo perdía sin aviso);
  en septiembre los <= 0 no pasan por la homologación del cambio de hora ni
  por la validación de fechas del mes.

**Verificación:** `test_ofertas_ventana_0.py` (el SAE lleva el 31-10 -59..0
y el CSV aparte trae esos cuartos, ninguno del mes, con clave 2610).
Prorrateo sintético 2611: sin bloques <= 0, igual que la v10; con ellos y el
CSV, +60.000 exactos en PAGO_EMPRESAS_BESS y 9_Pagos_Retiros, todo 2611; sin
el CSV, se detiene. Septiembre 2027 (día corto 5) con el 31-08: los <= 0
intactos y los de septiembre homologados. Suite completa OK.

## 2026-12-10 (6) — Mes anterior: de -1 para atrás, sin cero (espejo de los del mes)

- Pedido del usuario: "que quede como espejo de los sae, si los sae hoy van
  de 1 en adelante, debe ir de -1 para atrás [...] si toma el cero es
  difícil saber si ese bloque cero es de nov o oct".
- `ventana_anterior.corrido(valor, desfase) = valor - (desfase + 1)` (y
  `sin_correr`, lo contrario) es el único lugar del corrimiento: Cuarto de
  Hora / Bloque horario, Hora Mes, CMg, Subastas, FD, prorrata del 11_
  anterior y la del parquet. El 31-10 desde las 10:00 queda en los cuartos
  -60..-1 y las horas -10..-1 (antes -59..0 y -9..0). Los filtros del último
  día pasan a `>=` para no perder la primera hora del día de 25 horas.
- Prorrateo v11: la prorrata del mes anterior tiene que venir con cuartos
  negativos (sin 0) y un pago con Bloque_15min = 0 detiene la corrida (no se
  sabe de qué mes es).

**Verificación:** `test_ofertas_ventana_0.py` (E Costos y RE545 con el 31-10
en -60..-1, sin 0, con su CMg, Adj SSCC y FD de octubre; el SAE y la
prorrata aparte con los mismos cuartos). Prorrateo sintético: -60..-1 con
+60.000 exactos; un bloque 0 se rechaza; septiembre con el 31-08 en -60..-1.
Suite completa OK.

## 2026-12-10 (7) — Hojas con la numeración de antes: el aviso dice qué recalcular

- Al usuario le salió "retiros_y_prorrata_por_medidor_2610.parquet no trae
  retiros para 1 cuarto(s) de la ventana 0 (Bloque_15min [0])": su E Costos
  / RE545 de noviembre eran de antes de (6) (el 31-10 en -59..0). El bloque
  0 ya no existe y el aviso culpaba al parquet.
- `ventana_anterior.revisar_sin_cero`: si las hojas traen un bloque 0 (del
  mes anterior), el CSV SAE y PRORRATA_RETIROS se detienen con "Recalcula E
  Costos, RE545 y PRORRATA_RETIROS".

**Verificación:** `test_ofertas_ventana_0.py` (+1). Suite completa OK.

## 2026-12-10 (8) — Hojas con la numeración de antes: se renumeran solas

Al generar el CSV SAE con un 11_ calculado antes del cambio (6), el programa
se detenía pidiendo recalcular E Costos, RE545 y PRORRATA_RETIROS. No hace
falta: cada cuarto se calculó igual, solo cambia su etiqueta (-59..0 antes,
-60..-1 ahora). `ventana_anterior.renumerar_de_antes` detecta el bloque 0 y
corre en 1 los Bloque horario <= 0 (sobre copias; la planilla no se toca),
con un aviso en el log. Se aplica al leer las hojas en `generar_csv_sae` y
en `generar_pagos_bess` (antes del reparto y de la prorrata del mes
anterior). Se quitó `revisar_sin_cero`. Test: el CSV SAE y el de la prorrata
del mes anterior salen idénticos desde hojas de antes y de ahora.

## 2026-12-10 (9) — CSV SAE ordenado de -60 en adelante

`construir_csv_sae` ordenaba por `f"{bloque:06d}|..."` (texto, como la
macro): con negativos "-00001" queda antes que "-00060", y el mes anterior
salía de -1 a -60. Ahora ordena por bloque como número y, dentro del bloque,
por configuración como antes: -60, -59, …, -1, 1, 2, … Los bloques positivos
quedan en el mismo orden que antes. El CSV de la prorrata del mes anterior ya
iba ordenado por número.

## 2026-12-10 (10) — Buscar_Puntos_PRMTE: datos del punto en un mes

Pedido del usuario: que la herramienta de buscar puntos PRMTE permita,
como opción aparte, poner una clave AAMM y ver si el punto tiene datos y
cuáles (flujo, energía, etc.). La búsqueda queda igual. Abajo hay un cuadro
"Datos del punto elegido en un mes" con la clave AAMM (por defecto, el mes
anterior) y el botón "Consultar datos". Usa el punto seleccionado en la
lista o, si no hay ninguno, el id escrito.

`consultar_datos` pide a `medidas-v2/measurement` los canales 1 y 3, igual
que la descarga: una llamada por canal y de cada una solo ese canal. La
energía suma solo las filas principales, igual que el balance. La ventana
de resultado muestra:
- la cabecera de la API (coordinado, subestación, medidores, última lectura);
- por canal, con su slug y su descripción de la API: filas, cuartos con
  valor contra los del mes, primer y último intervalo, energía, máximo y
  mínimo;
- el flujo: qué canal predomina y el neto canal 1 − canal 3, desde el punto
  de vista del medidor (el signo en el balance lo da la homologación);
- la energía por día según la fecha de `dateRange`;
- los botones "Copiar resumen" y "Guardar cuartos (CSV)" (`;` y coma
  decimal).

La herramienta sigue sin depender del resto del programa. Tests con
respuestas simuladas. No se pudo abrir la ventana aquí porque el contenedor
no tiene tkinter.

## 2026-12-14 — Herramientas: revisión con la ventana del mes anterior, Comparar_meses_BESS y Comparador_Versiones_15min

Pedido del usuario: verificar que las herramientas no se rompan con los
cambios de la ventana del mes anterior, cambiar el nombre de Comparar_Meses a
Comparar_meses_BESS y agregar Comparador_Versiones_15min.py (lo trajo el
usuario).

- **Comparar_meses_BESS** (antes `Comparar_Meses.py`; se cambiaron también
  las referencias). Se probó un noviembre con la ventana 0 (cuartos -60..-1)
  contra octubre, y contra el mismo noviembre sin la ventana: corre y arma
  sus cuatro hojas. La diferencia de esos cuartos se repartía entre
  "Ofertas completas", "CMg", etc., sin decir que venía de otro mes. Ahora
  `resumen_por_central` guarda en `attrs["ventana_anterior"]` cuántos
  cuartos (Bloque horario <= 0) trae la planilla y su Monto a compensar, y
  `comparar_planillas` lo dice arriba: "incluye 60 cuarto(s) del mes
  anterior (ventana 0, Bloque horario -60 a -1) por $X". Una planilla con
  la numeración de antes (-59..0) se informa con sus números reales. El
  archivo de rutas recordadas sigue siendo `comparar_meses.json`, para no
  perderlas. Actualizar_desde_GitHub no borra archivos: el
  `Comparar_Meses.py` viejo queda en la carpeta del usuario y hay que
  borrarlo a mano.
- **Comparador_Versiones_15min.py**: agregado sin cambios. Lee los CSV que
  le dan (SC, C.Frec, RCO) y no usa el programa, así que los cambios de la
  ventana no lo tocan. Tests con datos sintéticos: estados nuevo, eliminado
  y modificado; causa CMg en SC, FD/descuento en C.Frec y CVd en RCO;
  encabezado con líneas antes y separador `;`; búsqueda del archivo en la
  carpeta; Excel con Resumen y una hoja por comparación.
- **Otras herramientas**: Buscar_Puntos_PRMTE, Buscar_Barras_CMg y
  Buscar_Rutas_PI no leen nada de la ventana. Reorganizar_Carpetas es para
  carpetas de antes de BESS/CRA, que no tienen `Mes anterior/`.
  Actualizar_desde_GitHub no cambia. Todas compilan. Las ventanas no se
  pudieron abrir aquí porque el contenedor no tiene tkinter.

## 2026-12-14 (2) — Prorrateo v11: claves duplicadas en la 9 (check del triplete)

Error real del usuario en noviembre: `[CHECK DF_AGRUPADO] El triplete
(clave,Suministrador,Tipo_pago) NO es único`, con muchas claves BESS
repetidas dos veces. La 9 agrupa por clave, Suministrador, Tipo_pago y
también por los datos descriptivos del retiro (nombre_barra, tension,
nombre_barra_cmg, Retiro, Tipo). Un medidor que está en la ventana del mes
anterior y en el mes salía en dos filas si esos datos no eran idénticos en
los dos parquet. Se reprodujo el mismo error con tres causas posibles:
- un Tipo distinto entre los dos meses (L vs L_D);
- espacios: el v11 recortaba los textos del CSV y el parquet no;
- la columna escrita `tipo` en un parquet y `Tipo` en el otro: el v11 la
  buscaba distinguiendo mayúsculas y la dejaba vacía.

Con los datos del usuario no se sabe cuál de las tres fue. Cambios en la
sección 2.1 del v11:
- las columnas del CSV se buscan sin distinguir mayúsculas, y `clave` sirve
  para `medidor` (y al revés);
- los textos van tal cual, sin recortar;
- un medidor del mes anterior que también está en el mes (misma clave y
  Suministrador) toma los datos descriptivos del mes. La prorrata y el pago
  no cambian. El log dice cuántos medidores hay, cuántos están en los dos
  meses y cuáles tenían datos distintos (columna: mes anterior -> mes).

E2E con cinco variantes (normal, tipo en minúscula, espacios, Tipo distinto,
`medidor` en vez de `clave`): las cinco corren, mismo total (729.362), cero
tripletes duplicados, todo con clave 2611, y la clave que está en los dos
meses suma los dos pagos en una sola fila.

## 2026-12-14 (3) — Prorrateo v11: sin el aviso de "múltiples meses" por la ventana del mes anterior

Con el SAE de noviembre aparecía "Se detectaron múltiples meses en
FECHA_HORA: ['2026-11', '2026-10']", porque los pagos de la ventana 0 traen
su fecha real (31-10). Era inofensivo: ese mes solo se usa para el nombre
del archivo del paso 03 y gana el más frecuente. Pedido del usuario:
omitirlo en ese caso. `infer_aamm_from_fecha_hora` ya no cuenta las filas
con Bloque_15min < 0, así que el aviso solo sale si de verdad se mezclan
meses en los bloques del mes. E2E: sin el aviso, AAMM inferido 2611 y los
mismos archivos de salida.

## 2026-12-14 (4) — Diagnóstico de la ventana del mes anterior sin correr el prorrateo

El usuario necesita confirmar la causa del error del triplete sin correr todo
el prorrateo (hay mucha plata en juego).
`desarrollo/prorrateo_externo/Diagnostico_ventana_mes_anterior.py` se deja
en la carpeta del v11, usa los mismos nombres de archivo y solo lee. Escribe
un único Excel, `Diagnostico_ventana_mes_anterior_AAMM.xlsx`.

1. Para cada medidor (clave + Suministrador) del CSV del mes anterior que
   está en el parquet del mes, compara barra, tensión, Retiro y Tipo como
   los leía el v11 anterior (mayúscula exacta, textos recortados). Lista los
   que se duplicaban y por qué columna, para compararlos con el mensaje de
   error. Revisa que el propio parquet del mes tenga una sola combinación
   por medidor, que es lo único que podría duplicar con el v11 corregido.
   Avisa si la llave quedaba vacía (`medidor`/`clave`), que es otro error.
2. La plata: que los bloques < 0 del SAE con pago tengan prorrata, que la
   Prorrata de cada cuarto del CSV sume 1 (la del parquet del mes como
   referencia), y el pago del SAE contra lo repartido.

Probado con las variantes del E2E: detecta la columna en cada caso (Tipo,
Retiro, tipo) y 0 en el normal. Con un cuarto quitado y otro al 90 %
informa 1 sin prorrata, 1 que no suma 1, y una diferencia de -1.100 sobre
60.000.

## 2026-12-15 — Plabacom: medidores del mes anterior que no están en el balance del mes

Al publicar la 9 de noviembre, Plabacom no encuentra en el balance de energía
del mes los medidores que solo existían en octubre: según el diagnóstico, 763
de los 38.126 de la ventana. Con la ventana del mes anterior van en la 9 con
2611 y la homologación falla. Pedido urgente del usuario: capturarlos sin
volver a correr el prorrateo.

`desarrollo/prorrateo_externo/Separar_medidores_mes_anterior.py` se deja
en la carpeta del v11. Lee la 9 ya generada y solo la columna de la clave
del parquet del mes. Escribe dos archivos en 02 Salida, sin tocar la 9:
- `_solo_mes`: las filas con medidor en el balance del mes;
- `_medidores_mes_anterior`: el resto, con su plata, para decidir dónde se
  publica.

Las líneas se copian tal cual, mismo encabezado. Se detiene sin escribir si
las dos partes no suman la original por Tipo_pago, o si algún medidor
separado trae un Tipo_pago distinto de BESS. E2E: 17 filas, 15 + 2 (OCT C,
45.000), mismas líneas y totales por Tipo_pago.

Pendiente, decisión del usuario: dónde se publica la plata de esos
medidores. Si se cambia en el v11, que a esos medidores no los cruce con el
mes, va en una próxima versión.

## 2026-12-15 (2) — La 9: la plata de los medidores del mes anterior que no están en el mes va a los del mes

Cambio de planes del usuario:
- La 11 y lo que paga cada suministrador (PAGO_EMPRESAS de la 4) quedan tal
  cual.
- La 9, el reporte para que los suministradores cobren a sus clientes y que
  Plabacom homologa contra el balance del mes, se reparte en los medidores
  del mes, lo más fiel posible a la prorrata original.

Decisiones del usuario: "mismo medidor" = misma clave y Suministrador; la
plata de un medidor que no está se reparte en el mismo Suministrador; la
proporción son los kWh del mes.

v11, sección 7.1, después del group_query y antes del check del triplete:
- un medidor del mes anterior que está en el mes conserva su plata;
- uno que no está sale de la 9 y su plata (solo BESS; si trae otro
  Tipo_pago, se detiene) va a los medidores del mes de su mismo
  Suministrador, según Medida_kWh del mes en el parquet;
- si el Suministrador no tiene medidores en el mes, va a todos los del mes
  y queda un aviso en el log. En ese caso la 9 de ese Suministrador ya no
  coincide con lo que paga en la 4.

Controles que detienen la corrida: el total por Tipo_pago se conserva y, si
no hubo ese caso, el total por Suministrador también. Detalle de lo
repartido en `02 Salida/9_Pagos_Retiros_AAMM_reparto_mes_anterior.csv`.

E2E con un medidor de octubre de SUM A que no está en noviembre y un
Suministrador (OCT C) sin medidores en noviembre: cuadra a mano (A1 =
12.576 + 15.000 + 7.500 + 10.000 = 45.076), total 729.362, sin
duplicados. Contra el v11 anterior, todas las hojas de la 4 son idénticas
salvo PAGO_RETIRO. `Separar_medidores_mes_anterior.py` ya no hace falta con
este v11.

## 2026-12-15 (3) — v12: informe Excel del reparto del mes anterior

- Cada corrida con prorrata del mes anterior deja en `logs_pipeline/reparto_mes_anterior_AAMM_fecha.xlsx`:
  - **Resumen**: plata del mes (bloques ≥ 1) y del mes anterior (bloques < 0) por Tipo_pago; medidores de la ventana, cuántos están en el mes y cuántos no; plata que conservan y plata de los que no están, separada en "mismo Suministrador" y "todos los medidores del mes"; control del total de la 9 antes/después.
  - **Por Suministrador**: plata del mes anterior según la prorrata original, lo que conservan, lo de medidores que no están, cuántos, dónde se reparte, y la 9 antes/después.
  - **Medidores que no están**, **Lo que recibe cada medidor** y **Reparto por medidor** (kWh, peso, monto; se omite si pasa del límite de filas de Excel).
- Si el Excel falla, la 9 sigue (es un informe) y queda el aviso en el log.
- E2E: huerfano_mismo y nada dan los mismos montos revisados a mano.

## 2026-12-15 (4) — v12

- El reparto del mes anterior en la 9 (7.1) y el informe Excel pasan a `Prorratea_Sobrecostos_CO_modificado_v12.py`.
- `..._v11.py` queda como está en main (ventana 0 con prorrata del mes anterior, sin reparto en la 9).

## 2026-12-21 — v12: caso 3 del reparto del mes anterior en la 9

- Reglas para un medidor (clave + Suministrador) de la ventana del mes anterior que no está en el mes, siempre según kWh del mes:
  - a) su Suministrador sigue en el mes: entre los medidores de ese Suministrador (también si la clave pasó a otro Suministrador: decidido así por el usuario, por ahora);
  - b) **nuevo**: el Suministrador ya no está pero la clave sigue con otro(s) Suministrador(es): a esa clave, dividida entre sus Suministradores actuales según sus kWh en esa clave;
  - c) no están ni el Suministrador ni la clave: entre todos los medidores del mes.
- Excel: el Resumen separa a/b/c; Reparto por medidor trae "clave de origen".
- E2E nuevo `clave_sigue` (C1 de OCT C sigue en nov con SUM A 5.760 kWh y SUM B 1.920 kWh): 30.000 → 22.500 / 7.500; C2 15.000 a todos por kWh; total 729.362. Los casos anteriores dan lo mismo (A1 45.076, A2 30.076, B1 22.576).

## 2026-12-21 (1) — Cuadro de Impacto FD en E Costos y RE545 (obs. O2026-0053465)

- Observación de Engie: el 11_ no muestra los descuentos por factor de
  desempeño. Pedido del usuario: "se puede agregar un último cuadro de cada
  lado, con el impacto FD. Cuadro N°5: Impacto FD (FD=1 - FD real)".
- Con el método nuevo el FD entra antes de valorizar (E Costos: energía de
  carga y descarga, AM:AQ → AS/AT; RE545: la reserva, FD de cada fila de
  Subastas → AU), y después vienen la curva, el máximo y el piso en 0: el
  descuento no sale fila a fila. `nucleo/impacto_fd.py` repite el cálculo
  desde donde entra el FD con FD = 1 (E Costos: AS:BC; RE545: AC:AU, resumen
  por central + ventana y BI:CE; el FMA no cambia) y compara por central +
  ventana: Monto con FD = 1, Monto con FD real, Impacto FD (la resta). El
  escenario corre en silencio (sin repetir avisos ni alertas).
- En la hoja: Cuadro N° 5 en las dos. En RE545 va antes del resumen por
  central y ventana, que pasa a ser el N° 6 (pedido del usuario: "antes del
  resumen mejor"). Total en la fila 1 de las tres
  columnas (Impacto FD en verde). `calcular_hoja_re545` devuelve ahora 4
  cosas (la cuarta, el cuadro).
- La última ventana del mes sigue en 0 en los dos escenarios (pendiente).

**Verificación:** `test_impacto_fd.py` (6: E Costos y RE545 con FD < 1 dan
impacto = FD=1 − real, con FD = 1 el impacto es 0, la hoja real no se toca,
la última ventana sigue en 0). Corrida de punta a punta del caso de
`test_antecedentes_sae`: el cuadro sale en las dos hojas. Suite completa OK.

## 2026-12-21 (2) — RE545: energía de la última hora en T+1 según la norma; reemplazos sin CTF

- Obs. O2026-0053532 (AES), acogida por el usuario ("hay que corregirlo"):
  "Energia Asignada Ultima hora" (BZ) eran 8 kWh fijos por cuarto con
  inyección >= 0 y flag = 1 (la macro). La RE545 (Componente 2, numeral 3 b)
  dice contar en T+1 las inyecciones reales en orden cronológico hasta
  completar la energía de la última hora de T o hasta el primer retiro.
  Ahora: BX "Energia Ultima hora" = Margen ultima hora de la ventana
  ANTERIOR (antes, el de la misma ventana, y no se usaba); BY = lo ya
  asignado en el grupo; BZ = con flag 1 y sin retiro previo en la ventana,
  máx(0, mín(inyección, BX − BY)). La fórmula de prueba de la hoja usa un
  rango nuevo `{clave:p}` (filas anteriores a la de ejemplo).
  Sin tocar: CC = CA × BM (la energía de BZ se valoriza con la curva de su
  fila, como antes) y el flag (BG) sigue con "> capacidad".
- Reemplazos (`reasignaciones.construir_reemplazos`): se descartan los de
  CTF, que no es un servicio de los BESS (pedido del usuario: "ese control no
  entra en los bess hay que quitarlo aunque salga"). No cambiaba montos.

**Verificación:** `test_re545_ultima_hora_t1.py` (3: cuenta hasta el
margen, se corta en el primer retiro, sin margen no asigna);
`test_reasignaciones` ajustado (CTF fuera del cuadro). Corrida de punta a
punta: fórmulas de BX y BZ en la hoja. Suite completa OK.

## 2026-12-22 — Todo cálculo sale de la planilla: hoja 'Mes anterior' y el Resumen sin abrir la prorrata

- Reporte del usuario: corrigió el nombre de un pagador (El Roble Solar) en
  `PRORRATA_RETIROS`, corrió el Resumen y salió el antiguo. El Resumen volvía
  a leer `Prorrata_Retiros_AAMM_*.xlsx`. Pedido: "todo tiene que ser
  autocontenido [...] lo único que se corre que viene de afuera es cuando yo
  importo cosas".
- **Resumen:** usa la prorrata del Cuadro N° 2 de `PRORRATA_RETIROS`
  (`leer_prorrata_hoja`); el Excel solo lo abre "Traer". Si la hoja quedó
  atrás (otro monto en el Cuadro N° 1, o totales del N° 3 distintos a los del
  N° 2), la rehace con su misma prorrata: manda el Cuadro N° 2. "Traer" sin el
  Excel reparte con la prorrata de la hoja; con el Excel, la reemplaza.
- **Hoja nueva 'Mes anterior'** (`hoja_mes_anterior.py`, sección y tarea
  `mes_anterior`): lo que `leer_ventana_anterior` saca del 11_ anterior más la
  prorrata de esos cuartos. E Costos, RE545, PRORRATA_RETIROS y el
  corrimiento de cuartos del SAE leen la hoja. Una planilla sin ella (o con
  la de otro mes) la importa sola del 11_ la primera vez, como 'Centrales'.
  No aparece en los meses sin ventana 0 completa (hasta 2610).
- De paso, el recalculador de los coordinados ahora trae la ventana 0: antes
  corría sin `Mes anterior/` y la perdía.
- "Ejecutar todo": las hojas de cálculo ya no exigen `Centrales.xlsx` ni el
  Excel de prorrata si ya están importados. Las entradas iniciales siguen
  bloqueando la corrida completa, porque esa sí importa.
- Queda afuera: el parquet de retiros por medidor (`Mes anterior/`), que solo
  arma `SAE_AAMM_prorrata_mes_anterior.csv` para el prorrateo. Y Ofertas SSCC
  sigue leyendo el 11_ anterior al importarse.

**Verificación:** `test_autocontenido.py` (9: borra las carpetas de origen y
las cinco hojas dan idénticas; nombre corregido; recalculador). Caso
sintético de noviembre con ventana 0, código anterior contra este: las cinco
hojas idénticas. Suite completa OK (640). Falta en Windows con 2611 real.

## 2026-12-23 — Actualizar desde GitHub: una revisión que falla no deja marcada la anterior

- Si se revisaba una rama y después la descarga de otra fallaba, el botón
  quedaba habilitado con los archivos de la primera, sin mostrarlos en la
  lista, y podía escribirlos. Ahora `revisar()` olvida lo anterior al partir.
  Lo encontró la revisión automática del PR 17 de Abby, que copió esta
  herramienta; allá está el mismo arreglo.

**Verificación:** prueba nueva en `test_actualizar_github.py`.

## 2026-12-26 — La última ventana pendiente rige desde octubre 2026 (reliquidar junio)

- Al preparar la reliquidación de junio (2606): `VENTANA_FINAL_PENDIENTE` no
  miraba el mes, así que cualquier mes anterior a octubre corrido con `main`
  dejaba su última ventana (la 30 en junio) en 0, sin que julio la pague
  (julio paga solo su parte de la ventana 0).
- `parametros.PRIMER_MES_VENTANA_FINAL_PENDIENTE = (2026, 10)` y
  `ventana_final_pendiente(anio, mes)`. `generar_pagos_bess` la calcula del
  AAMM del caso y la pasa a E Costos, RE545, el Impacto FD y
  `completar_ofertas_en_medidores`; el resumen de Ofertas SSCC usa su año y
  mes. Octubre en adelante no cambia. Sin AAMM, la regla vigente.
- En un mes así hay que regenerar la hoja Ofertas SSCC antes del cálculo: si
  viene de antes, sin la última ventana, sale el aviso de "no encontraron su
  grupo central+ventana".
- Falta: correr junio real en Windows.

**Verificación:** 5 pruebas nuevas en `test_re545_ultima_ventana.py`.
