# Detección de maniobras de SAOCOM-1A — resultados y consecuencias

> Cierra el ítem 4 de §16.4 del CLAUDE.md, que estaba marcado como **bloqueante**.
> Reproducible con `python3 scripts/detectar_maniobras.py`.
> Salidas: `data/processed/maniobras_saocom1a.csv` y `data/processed/ventanas_limpias.csv`.

---

## 1. Método

El drag produce una deriva **negativa y suave** del semieje mayor; una maniobra de mantenimiento
produce un **salto positivo abrupto**. El ruido robusto TLE-a-TLE del semieje mayor es
σ ≈ 1,5 m (estimado por MAD sobre las diferencias consecutivas) y la deriva ronda −1 m por elset,
así que un umbral de **+5 m** separa una maniobra tanto del ruido como de la deriva. Las
detecciones separadas por menos de 2 días se agrupan como un solo evento, porque el re-ajuste del
catálogo reparte el salto entre elsets contiguos.

Se deduplican 85 elsets con época repetida (2.244 → 2.159).

---

## 2. Resultados

| Magnitud | Valor |
|---|---|
| Ventana | 2024-11-23 → 2026-05-16 (539 días) |
| Rango total del semieje mayor | **261 m** |
| Deriva natural (drag) | **−6,66 m/día ≈ −2,4 km/año** |
| **Maniobras detectadas** | **52** |
| Cadencia | **1 cada 10,4 días** (mediana 10 d; rango 2-34 d) |

### Validación interna del método

| Aporte | Δa acumulado |
|---|---|
| Maniobras (saltos positivos) | **+3.366 m** |
| Deriva natural (drag) | **−3.357 m** |
| **Neto** | **+9 m** |
| Cambio observado en el período | **+9 m** |

El balance **cierra exactamente**. Es la mejor evidencia de que la partición entre "maniobra" y
"deriva" está bien hecha: si el umbral estuviera mal puesto, el neto no reconstruiría el cambio
real del semieje mayor.

### Lectura física

SAOCOM-1A es un satélite **activamente controlado con tolerancia muy estrecha**: en 539 días el
semieje mayor se mueve dentro de una banda de 261 m, compensando una deriva acumulada de 3,36 km.
Es lo esperable de un SAR en órbita heliosíncrona, donde la repetitividad del tubo orbital es un
requisito de misión.

> **Nota sobre §16.1.** Ese apartado estimó −1,8 km/año promediando la pérdida de altitud desde
> 2018. Acá se mide **−2,4 km/año en 2024-2026**, mayor porque el período coincide con el pico del
> ciclo solar 25. Los dos números son consistentes: uno promedia sobre un ciclo, el otro mide el
> máximo. *(La deriva medida excluye los pasos con salto positivo, así que es una estimación, no
> una medición directa del drag.)*

---

## 3. La consecuencia que rompe el protocolo experimental

§5 del CLAUDE.md exige **30 ventanas temporales por escenario**. Con una maniobra cada 10,4 días,
buena parte de las ventanas está contaminada.

### Ventanas sin maniobra

**Deslizantes (paso de 1 día, se solapan entre sí):**

| Horizonte | Posibles | Limpias | % | bajo | medio | alto |
|---|---|---|---|---|---|---|
| 1 día | 539 | 487 | 90% | 79 | 162 | 243 |
| 3 días | 537 | 382 | 71% | 56 | 124 | 199 |
| 7 días | 533 | 222 | 42% | 29 | 82 | 110 |

**Independientes (sin solape, paso = horizonte):**

| Horizonte | Posibles | Limpias | bajo | medio | alto |
|---|---|---|---|---|---|
| 1 día | 539 | 487 | 79 | 162 | 243 |
| 3 días | 179 | 128 | 20 | 40 | 67 |
| **7 días** | 77 | **34** | **5** | **14** | **15** |

### El problema, dicho sin vueltas

**A 7 días de horizonte y con ventanas independientes, ningún bin solar llega a 30.**

- **H1** (actividad baja, horizontes de 1 a 7 días): quedan **5** ventanas limpias a 7 días.
- **H2** (actividad alta, la apuesta del trabajo): quedan **15**.

El protocolo estadístico de §5 —Wilcoxon pareado sobre n ≥ 30— **no se sostiene al horizonte de
7 días tal como está planteado**. A 3 días sí (128 limpias independientes, con 67 en actividad
alta). A 1 día sobra.

Y esto **no es un problema del método del TFM**: afecta por igual a SGP4, al ajuste por lotes, al
MLP y a la PINN. Ninguno puede predecir una maniobra que no conoce. El ajuste por lotes es el
**más** castigado, porque promedia sobre toda la ventana de ajuste.

---

## 4. Salidas posibles — requieren decisión

| Opción | Qué implica | Costo | Riesgo |
|---|---|---|---|
| **A. Ventanas deslizantes con bootstrap por bloques** | Usar las 222 ventanas limpias de 7 días aunque se solapen, y sustituir el Wilcoxon pareado por un bootstrap por bloques que respete la autocorrelación. | Medio: cambia §5. | **Legítimo, pero no aumenta la evidencia. Ver §5: el n efectivo apenas se mueve.** |
| **B. Bajar el horizonte máximo a 3 días** | Reformular H1 y H2 sobre 1 y 3 días. A 3 días hay 128 ventanas limpias independientes. | Bajo. | Se pierde el horizonte de 7 días, que es el que cita la literatura (Caldas y Soares hablan de errores de kilómetros a 7 días). |
| **C. Reportar 7 días con n reducido** | Mantener los tres horizontes, declarar n=15 en actividad alta y **ensanchar los intervalos de confianza** en consecuencia. | Nulo. | Menor potencia estadística. Honesto si se dice explícitamente. |
| **D. Convertirlo en hallazgo** | Argumentar que **para un satélite activamente controlado el horizonte útil de predicción pura está acotado por la cadencia de maniobras**, y que 7 días excede ese límite operativo. | Nulo. | Ninguno. Es un resultado, no una excusa. |

> ⚠️ **Estas cuatro opciones quedaron superadas por el análisis de §5 y §6.** Se conservan para
> dejar registro del razonamiento. La conclusión de §5 es que el cuello de botella no eran las
> maniobras, y §6 propone el conjunto de opciones vigente.

### Por qué D es sólido y no una racionalización

Levit y Marshall (2011) validan contra objetos del ILRS, que en su mayoría son **esferas
geodésicas pasivas que nunca maniobran**. Comparar un horizonte de 7 días sobre un satélite
operativo con tolerancia de 261 m contra resultados obtenidos sobre objetos no controlados es
comparar situaciones distintas. Decirlo explícitamente **fortalece** el trabajo: muestra que se
entendió el límite del dominio y no solo el del método.

---

---

## 5. Segundo análisis: A es legítimo pero no compra evidencia

La opción A parecía regalar un factor 6,5× (222 ventanas deslizantes limpias contra 34
independientes). Se midió y no es así.

### El bootstrap por bloques no es un parche

Conviene decirlo, porque en la primera versión de este documento quedó mal caracterizado: el
bootstrap por bloques **es la herramienta diseñada** para inferencia con datos autocorrelacionados.
Remuestrear bloques de observaciones consecutivas preserva la dependencia interna. Usarlo es hacer
las cosas bien, no buscarle la vuelta al problema.

Tiene además una ventaja propia que no depende del tamaño muestral: **las 34 ventanas
independientes dependen de dónde se empieza a contar**. Corriendo el origen un día, salen otras 34.
Esa fase es arbitraria, y las ventanas deslizantes promedian sobre ella, reduciendo la varianza del
estimador.

### Pero el tiempo de decorrelación es más largo que la propia ventana

Autocorrelación del F10.7 —el impulsor físico del régimen de drag— medida sobre la ventana del TFM:

| Rezago | ACF | | Rezago | ACF |
|---|---|---|---|---|
| 1 día | +0,936 | | 10 días | +0,183 |
| 3 días | +0,791 | | 14 días | +0,173 |
| 5 días | +0,582 | | 20 días | +0,433 |
| **7 días** | **+0,380** | | **27 días** | **+0,568** |

**El tiempo de decorrelación es de 8 a 10 días**, más largo que la ventana de 7 días. Dos ventanas
consecutivas no solo comparten seis días de datos: comparten el mismo estado físico del Sol.

El repunte en el rezago de 27 días es la **rotación solar**: las mismas regiones activas vuelven a
enfrentar a la Tierra. No es ruido. Tiene dos consecuencias prácticas: la longitud de bloque del
bootstrap debe contemplarlo, y los cortes de entrenamiento y evaluación no deben alinearse con ese
período, porque generaría fuga de información entre conjuntos aparentemente separados.

### Tamaño muestral efectivo

| Conjunto | N nominal | n efectivo |
|---|---|---|
| Ventanas deslizantes de 7 d, limpias | 222 | **≈ 22** |
| Idem, solo bin alto (H2) | 110 | **≈ 11** |

> **Caveat.** Se usa la ACF del F10.7 como **proxy** de la correlación de las diferencias pareadas
> entre métodos, que es lo que realmente importa y que no se puede medir hasta que existan los
> modelos. El proxy es pesimista, porque al restar dos métodos se cancelan factores comunes; el n
> efectivo real será algo mayor. **Cuando los modelos existan, medir la ACF de las diferencias
> reales y fijar la longitud de bloque desde ahí**, no desde este proxy.

### Conclusión operativa sobre A

**A bien hecho devuelve a C.** No son alternativas. A mejora la *calidad del estimador*; no
aumenta la *cantidad de evidencia*.

- **Usar A para estimar**: ventanas deslizantes + bootstrap por bloques. Estimaciones más estables,
  sin la arbitrariedad de la fase.
- **Reportar el n efectivo, no el nominal.** Escribir «n = 110» sobre ventanas solapadas sería el
  error más fácil de refutar en una defensa.
- **Nunca** correr un Wilcoxon pareado sobre ventanas solapadas como si fueran independientes: infla
  el error de tipo I y regala significancia.

---

## 6. El cuello de botella real no eran las maniobras

Al medir la decorrelación aparece una restricción más profunda, **independiente del horizonte y de
las maniobras**: la evidencia disponible está acotada por cuántos **episodios solares
independientes** entran en la ventana de datos.

Con τ ≈ 10 días de decorrelación:

| Ventana de datos | Días | Episodios independientes (bajo / medio / alto) |
|---|---|---|
| **Actual del TFM** (2024-11 → 2026-05) | 537 | **9 / 18 / 26** |
| Rango del CSV ya descargado (2021-01 → 2026-05) | 1.956 | **62 / 49 / 83** |

**Ningún bin de la ventana actual llega a 30 episodios independientes, en ningún horizonte.** Ni
siquiera a 1 día, donde sobran ventanas limpias: sobran *ventanas*, no *situaciones solares
distintas*. Las maniobras agravaban el problema a 7 días, pero no eran la causa.

### Opciones vigentes

| | Qué implica | Costo | Efecto |
|---|---|---|---|
| **E. Ampliar la ventana de datos** | Bajar TLEs de toda la vida útil de SAOCOM-1A (desde 2018-10-08) en vez de 18 meses. El límite de 18 meses es una decisión de alcance de §4, **no una restricción de la fuente**: `gp_history` de space-track cubre desde el lanzamiento, y el tope está hardcodeado en `WINDOW_MONTHS = 18`. | **Muy bajo.** Los TLEs pesan nada: 2.244 elsets = 3 MB. Siete años ≈ 15 MB. | **Resuelve el problema.** Lleva los tres bins muy por encima de 30. Y 2019-2021 son de **mínimo solar** (F10.7 mediana 2021 = 77,5 sfu), que es justo lo que falta: hoy el bin bajo tiene 9 episodios. |
| **F. Reducir el número de comparaciones** | Hoy son 3 modelos × 3 horizontes × 3 bins = **27 comparaciones**, con una corrección de Bonferroni brutal. Preregistrar **una hipótesis primaria** (PINN vs SGP4, along-track, un horizonte, bin alto) y tratar el resto como secundario/exploratorio. | Nulo. Solo redacción. | Recupera potencia sin tocar los datos. Es práctica estándar. |
| **G. Dos bins solares en vez de tres** | Fusionar o descartar el bin medio, que no corresponde a ninguna hipótesis (§5 lo llama «contexto»). | Nulo. | Concentra la evidencia y reduce comparaciones. |
| **H. Análisis de potencia real** | El n ≥ 30 de §5 es una regla de pulgar, **no un cálculo**. Con estimaciones preliminares de varianza se calcula el n necesario para detectar el efecto del 15% de H2. | Bajo, pero requiere resultados preliminares. | Reemplaza un número heurístico por uno derivado. Lo correcto. |
| **I. Agregar SAOCOM-1B** | NORAD 46265, lanzado 2020-08-30, **mismo plano orbital**, 620 km, 97,89°, carga L-SAR idéntica. | Bajo. | **Ojo: comparte plano, o sea que ve el mismo Sol al mismo tiempo.** No aporta episodios solares independientes, que es lo que falta. Sí aporta ruido de TLE y calendario de maniobras independientes, y evidencia de generalización. Útil, pero **no resuelve el cuello de botella**. |

### Recomendación

**E + F, y H cuando haya resultados preliminares.**

E es la única que ataca la causa, y es casi gratis. F recupera potencia sin tocar nada. H convierte
el n = 30 heurístico en un número justificado. G es opcional. I es valioso por generalización, pero
que no se lo confunda con una solución al problema de muestra.

D (encuadrar el límite del horizonte como hallazgo del dominio) **sigue valiendo** con E aplicada:
aunque haya más datos, para un satélite que maniobra cada 10 días el horizonte de predicción pura
sigue acotado por la operación, y eso es un resultado en sí mismo.

---

## 7. Pendientes

- **Patrón anómalo sin explicar.** A partir de diciembre de 2025 aparecen eventos pequeños
  (+10 a +12 m) muy regulares, varios de ellos entre las 23:00 y las 23:25 UTC. Los eventos
  previos son mayores (~100 m) y sin esa regularidad horaria. Puede ser un cambio de estrategia
  operativa o un artefacto de generación de TLEs. **No afirmar que son maniobras reales sin
  investigarlo.** Conviene un análisis de sensibilidad al umbral.
- **Sensibilidad al umbral.** Todo el conteo depende de los +5 m. Repetir con 3, 5, 8 y 12 m y
  reportar cómo cambia el número de maniobras y de ventanas limpias.
- **Validación cruzada con B\*.** Una maniobra debería dejar rastro también en el término de
  arrastre del TLE. Sirve como confirmación independiente del criterio del semieje mayor.
- **Comparar con ALOS-4 y Sentinel-1A.** Ambos son SAR en SSO y también maniobran. Si la cadencia
  es parecida, refuerza que el hallazgo es del dominio y no de este satélite.

---

## 8. Ventana ampliada (opción E aplicada, 2026-09-15)

Se ejecutó la opción E de §6: descarga de TLEs de **toda la vida útil** de SAOCOM-1A y del
histórico completo de clima espacial.

| | Antes (18 meses) | **Ahora (vida completa)** |
|---|---|---|
| Ventana | 2024-11-23 → 2026-05-16 | **2018-10-08 → 2026-09-15** |
| Días | 539 | **2.899** |
| Elsets (únicos por época) | 2.159 | **10.313** |
| Peso en disco | 3,0 MB | 15,3 MB |
| Clima espacial | `SW-Last5Years.csv` (desde 2021) | **`SW-All.csv` (desde 1957)** |

Cambios en los scripts: `WINDOW_MONTHS` pasa a `None` (desde el lanzamiento) con opción
`--meses N` para acotar, y el endpoint de clima espacial pasa a `SW-All.csv`.

### El problema de muestra queda resuelto

**Ventanas independientes sin maniobra** (paso = horizonte):

| Horizonte | Antes (bajo/medio/alto) | **Ahora (bajo/medio/alto)** |
|---|---|---|
| 1 día | 79 / 162 / 243 | **1.426 / 492 / 780** |
| 3 días | 20 / 40 / 67 | **431 / 129 / 214** |
| **7 días** | **5 / 14 / 15** | **155 / 41 / 46** |

**Los tres bins superan 30 en los tres horizontes.** El bin bajo, que era el más comprometido
(5 ventanas a 7 días), pasa a 155 gracias a que la ventana ahora incluye el mínimo solar de
2019-2021.

Episodios solares independientes (τ ≈ 10 días), que era el límite de fondo de §6:
**143 / 49 / 83** contra los 9 / 18 / 26 anteriores.

### Recuento de maniobras sobre la ventana completa

| Magnitud | Valor |
|---|---|
| Maniobras detectadas | **193** |
| Cadencia media | 1 cada **15,0 días** |
| Δa por maniobras | +21.278 m |
| Δa por deriva | −19.255 m |
| Neto | **+2.023 m** = cambio observado **+2.023 m** ✓ |
| Rango del semieje mayor | 4.607 m |

El balance de control vuelve a cerrar exacto sobre ocho años, lo que refuerza el criterio de
detección: no era un artefacto de la ventana corta.

---

## 9. Hallazgo nuevo: la cadencia de maniobras sigue al ciclo solar

Con ocho años de datos aparece una relación que la ventana de 18 meses no podía mostrar.

| Año | Maniobras | 1 cada | F10.7 mediana |
|---|---|---|---|
| 2019 | 7 | 52 d | 69,4 sfu |
| 2020 | 5 | 73 d | 70,8 sfu |
| 2021 | 11 | 33 d | 77,5 sfu |
| 2022 | 26 | 14 d | 122,4 sfu |
| 2023 | 31 | 12 d | 156,7 sfu |
| 2024 | 34 | 11 d | 182,5 sfu |
| 2025 | 27 | 14 d | 152,3 sfu |

**Correlación entre maniobras por año y F10.7 mediana anual: r = +0,974** (n = 7 años completos).

En el mínimo solar SAOCOM-1A maniobraba **una vez cada dos meses**; en el máximo, **una vez cada
once días**. Un factor de casi siete.

### Por qué esto importa más de lo que parece

1. **Es confirmación física independiente de la premisa del trabajo.** El operador de la misión
   responde a la actividad solar aumentando la frecuencia de mantenimiento. No hace falta creer
   en el argumento teórico de que el drag crece con F10.7: se lo ve en el comportamiento
   operativo de la misión, medido sobre datos públicos. Es un argumento fuerte para el capítulo
   de motivación y valida la elección de F10.7 como variable de segmentación.

2. **Pero introduce un sesgo de selección que hay que declarar.** Si las maniobras son más
   frecuentes cuando hay más actividad solar, entonces **las ventanas limpias en actividad alta
   son más escasas y sistemáticamente distintas**: son los tramos tranquilos dentro de un período
   agitado. Medido: en actividad baja, el 10,8 % de los días inicia una ventana limpia de 7 días;
   en actividad alta, solo el 5,5 %. **La disponibilidad de ventanas limpias está confundida con
   la variable de estudio.**

   No invalida H2, pero obliga a decir explícitamente que los resultados en actividad alta se
   miden sobre los tramos no maniobrados de períodos activos, no sobre períodos activos
   representativos. Conviene además un análisis de sensibilidad: comparar la distribución de
   F10.7 dentro de las ventanas limpias contra la del período completo, para cuantificar cuánto
   sesga.
