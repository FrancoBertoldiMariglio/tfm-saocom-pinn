# Glosario y léxico del TFM

> **Para qué sirve.** Dos cosas distintas, y conviene no confundirlas:
>
> 1. **Uso interno (ahora):** fijar la terminología antes de escribir. Un TFM que llama al mismo
>    error "along-track", "a lo largo de la trayectoria" y "en la dirección del movimiento" en tres
>    capítulos distintos se lee como escrito por tres personas. Esto lo evita.
> 2. **Uso entregable (después):** candidato natural a apéndice de la memoria
>    (`\appendix \chapter{Glosario}` en `memoria.tex`).
>
> **Regla de verificación.** Las definiciones conceptuales son de dominio estándar y no llevan
> cita individual acá; cuando pasen a la memoria, las que sostengan una afirmación sustantiva
> deberán citarse (ver §17.6 del CLAUDE.md). **Los valores numéricos están marcados
> `[verificar]` salvo que provengan de mediciones propias del proyecto**, en cuyo caso se indica
> la fuente interna.

---

## 0. Decisiones de estilo terminológico — pendientes de tu visto bueno

Tres decisiones que hay que tomar una sola vez y sostener en todo el documento. Marco mi
recomendación, pero es tu llamada.

| # | Decisión | Opciones | Recomendación |
|---|---|---|---|
| 1 | Direcciones del error | (a) mantener *along-track / cross-track / radial* en inglés y cursiva · (b) traducir a *a lo largo de la trayectoria / transversal / radial* | **(a)**, con la traducción entre paréntesis en la primera aparición de cada una. Es lo que hace la literatura hispanohablante del área, y traducir vuelve las tablas de resultados ilegibles. |
| 2 | Siglas | (a) siempre en inglés (TLE, SGP4, PINN, LEO) · (b) castellanizar donde exista equivalente | **(a)**. Ninguna de estas siglas tiene forma castellana asentada, y "RNIF" por PINN no lo entendería nadie. |
| 3 | Género de las siglas | *la* PINN / *el* PINN · *el* TLE / *la* TLE | **"la PINN"** (red neuronal → femenino) y **"el TLE"** (conjunto/elemento → masculino). Sostenerlo sin excepción. |

**Convención de primera aparición:** término en español, sigla o término inglés entre paréntesis
en cursiva, y de ahí en más solo la sigla. Ejemplo: *«el error a lo largo de la trayectoria
(*along-track*) es la métrica principal…»*, y después siempre *along-track*.

---

## 1. Mecánica orbital — elementos y geometría

| Término | Inglés | Definición | Nota de uso en el TFM |
|---|---|---|---|
| **Elementos orbitales keplerianos** | Keplerian elements | Conjunto de seis parámetros que determinan unívocamente una órbita y la posición del objeto en ella. | Los seis son los de las filas siguientes. |
| **Semieje mayor** (*a*) | semi-major axis | Mitad del eje mayor de la elipse orbital. Fija el tamaño de la órbita y, por la tercera ley de Kepler, el período. | Su **decaimiento monótono** es la firma del drag; sus **saltos discontinuos** son la firma de maniobras. Base del criterio de detección de maniobras (§16.4 ítem 4 del CLAUDE.md). |
| **Excentricidad** (*e*) | eccentricity | Mide cuánto se aparta la órbita de la circunferencia. *e* = 0 es círculo. | SAOCOM-1A: *e* ≈ 0,000141 (medido, §16.1). Órbita **cuasi-circular**: habilita simplificaciones y coloca al satélite en el régimen que valida Mahmud et al. (2026). |
| **Inclinación** (*i*) | inclination | Ángulo entre el plano orbital y el plano ecuatorial. | *i* > 90° ⇒ órbita **retrógrada**. SAOCOM-1A: 97,888° (medido, §16.1). |
| **Ascensión recta del nodo ascendente** (Ω) | right ascension of the ascending node · **RAAN** | Orienta el plano orbital respecto del punto vernal. | Su **precesión secular** causada por J2 es lo que hace posible la órbita heliosíncrona. |
| **Argumento del perigeo** (ω) | argument of perigee | Orienta la elipse dentro del plano orbital. | En órbitas cuasi-circulares está **mal condicionado** (el perigeo no está bien definido si *e* ≈ 0). Precaución al usarlo como variable de entrada de un modelo. |
| **Anomalía media** (*M*) | mean anomaly | Posición angular del objeto sobre una órbita circular ficticia de igual período. Avanza linealmente en el tiempo. | Es la variable donde se manifiesta el error along-track. |
| **Movimiento medio** (*n*) | mean motion | Revoluciones por unidad de tiempo. Inversamente relacionado con *a*. | SAOCOM-1A: 14,8216 rev/día (medido, §16.1). El TLE lo reporta en rev/día. |
| **Época** | epoch | Instante al que están referidos los elementos de un conjunto orbital. | La **edad del TLE** (tiempo transcurrido desde la época) es el predictor dominante del error de propagación. |
| **Perigeo / apogeo** | perigee / apogee | Puntos de mínima y máxima distancia al centro de la Tierra. | |
| **Órbita terrestre baja** | low Earth orbit · **LEO** | Régimen orbital de altitudes bajas donde el drag atmosférico es una perturbación significativa. | El régimen del TFM. |
| **Órbita heliosíncrona** | sun-synchronous orbit · **SSO** | Órbita cuyo plano precesa a la misma tasa a la que la Tierra orbita el Sol, de modo que el satélite cruza cada latitud a la misma hora solar local. Se consigue eligiendo la inclinación —retrógrada— que hace que la precesión de Ω por J2 iguale ≈ 0,9856°/día. | Régimen de SAOCOM-1A. Explica por qué *i* ≈ 97,9° y no un valor arbitrario. |
| **Perturbación** | perturbation | Toda aceleración que aparta el movimiento del problema de dos cuerpos ideal. | Las dos que modela la PINN del TFM: **J2** y **drag**. |
| **J2** | second zonal harmonic | Primer y dominante término no esférico del campo gravitatorio terrestre; cuantifica el achatamiento polar. Valor ≈ 1,08263 × 10⁻³ `[verificar contra EGM96 antes de citar]`. | Perturbación **conservativa** y bien conocida. Produce precesión secular de Ω y ω. Es el término "fácil" del residuo físico. |
| **Arrastre atmosférico** | atmospheric drag | Fuerza disipativa por interacción con la atmósfera residual. Depende de la densidad, que a su vez depende de la actividad solar. | Perturbación **no conservativa** y mal conocida. **Es la fuente de incertidumbre dominante en LEO y el corazón de la apuesta del TFM (H2).** |
| **Maniobra** | maneuver · station-keeping | Encendido de propulsión que altera la órbita deliberadamente. | Rompe la continuidad dinámica: un tramo con maniobra **viola las ecuaciones de movimiento** que la PINN impone como residuo. Detectarlas y excluirlas o segmentarlas no es opcional. |

---

## 2. Propagación orbital, TLE y SGP4

| Término | Inglés | Definición | Nota de uso |
|---|---|---|---|
| **Propagación orbital** | orbit propagation | Calcular el estado (posición y velocidad) en un instante futuro a partir de un estado inicial y un modelo dinámico. | Lo que hace el TFM. **No confundir con determinación.** |
| **Determinación orbital** | orbit determination · **OD** | Estimar el estado orbital a partir de observaciones. | Distinción importante: Scorsoglio et al. (2023) hace **OD**, no propagación (ficha 4.3). No presentarlo como antecedente directo. |
| **Propagador analítico** | analytical propagator | Propagador con solución en forma cerrada, derivada de teorías de perturbaciones. Rápido, de precisión acotada. | SGP4 es el caso paradigmático. |
| **Propagador numérico** | numerical propagator | Integra las ecuaciones de movimiento paso a paso. Alta fidelidad, alto costo. | El RK45 planteado como verdad de referencia en §4 del CLAUDE.md. |
| **Conjunto de elementos de dos líneas** | two-line element set · **TLE** | Formato de texto de ancho fijo que codifica elementos orbitales medios más el término de arrastre B*. | **Advertencia central:** los elementos del TLE son **medios**, no osculadores, y solo tienen sentido dentro de la teoría SGP4 que los generó. Mezclarlos con otro propagador introduce error sistemático. |
| **Elementos medios vs. osculadores** | mean vs. osculating elements | Los **osculadores** describen la elipse instantánea tangente a la trayectoria real. Los **medios** son un promedio que remueve las variaciones periódicas de corto plazo. | El TLE da medios. Cualquier comparación con efemérides de precisión exige convertir, y la conversión es una fuente de error propia. |
| **SGP4** | Simplified General Perturbations #4 | Propagador analítico estándar para objetos del catálogo, diseñado para consumir TLEs. Incorpora J2 y un modelo de drag simplificado. | **Baseline del TFM.** Cita canónica: Vallado et al. (2006). |
| **B\*** (B-star) | BSTAR drag term | Coeficiente de tipo balístico del TLE que absorbe el efecto del drag dentro de la teoría SGP4. No es un coeficiente balístico físico. | SAOCOM-1A, primer elset: 1,71 × 10⁻⁴ (medido, §16.1). **Absorbe error de modelado**, así que su variación temporal es un proxy imperfecto de la actividad atmosférica. |
| **Spacetrack Report #3** | — | Documento de 1980 (Hoots y Roehrich) con la especificación original del SGP4. | Cita histórica. Para la implementación real, citar Vallado et al. (2006), que documenta la divergencia entre el código público y el del DoD. |
| **Efemérides** | ephemeris | Tabla de estados del objeto en función del tiempo. | |
| **SGP4 diferenciable** | differentiable SGP4 · **dSGP4** | Reimplementación de SGP4 que admite diferenciación automática, habilitando gradientes y acoplamiento con redes. | Acciarini et al. (2025). Competidor metodológico directo (ficha 1.3). |
| **Catálogo** | catalog | Base de objetos rastreados y sus elementos. | Fuentes del TFM: CelesTrak y space-track.org. |
| **Conocimiento del dominio espacial** | space domain awareness · **SDA** · antes **SSA** | Disciplina de conocer y predecir la población de objetos en órbita. | Encuadre aplicado del TFM. |

---

## 3. Marco de referencia y métricas de error

| Término | Inglés | Definición | Nota de uso |
|---|---|---|---|
| **Marco RIC / RSW / LVLH** | RIC, RSW, local-vertical local-horizontal | Marco solidario al satélite que descompone el error en tres direcciones ortogonales: radial, a lo largo de la trayectoria y transversal. | **Alerta de nomenclatura:** la literatura usa RIC (*Radial, In-track, Cross-track*), RSW y LVLH para marcos equivalentes o casi. **Elegir uno, definirlo explícitamente en el capítulo de metodología y no alternar.** El CLAUDE.md §5 dice "RIC/RSW" — hay que decidirse. |
| **Error along-track** | along-track / in-track error | Componente del error en la dirección del movimiento: el satélite va adelantado o atrasado respecto de lo predicho. | **Métrica principal del TFM.** Es la componente **dominante** y la que crece con la edad del TLE, porque un error en el semieje mayor se traduce en error de período y este se integra en el tiempo. |
| **Error cross-track** | cross-track error | Componente lateral, perpendicular al plano de movimiento. | Se mantiene **acotada** y oscilatoria. Refleja errores en la orientación del plano orbital. |
| **Error radial** | radial error | Componente en la dirección del centro de la Tierra. | También **acotada**. |
| **Verdad de referencia** | ground truth | Trayectoria considerada correcta contra la cual se mide el error. | Decisión abierta: RK45 propio (§4 del CLAUDE.md) vs. efemérides de precisión del ILRS (ficha 1.5). **No es lo mismo:** ILRS es medición, RK45 es otro modelo. |
| **Horizonte de predicción** | prediction horizon | Tiempo hacia adelante desde la época para el que se evalúa la predicción. | 1, 3 y 7 días en el TFM. |
| **Error cuadrático medio** | root mean square error · **RMSE** | | Reportar **siempre** con intervalo de confianza (§10 del CLAUDE.md). |

---

## 4. Clima espacial y atmósfera

| Término | Inglés | Definición | Nota de uso |
|---|---|---|---|
| **Clima espacial** | space weather | Condiciones variables del entorno solar-terrestre que afectan sistemas en órbita. | |
| **F10.7** | F10.7 solar radio flux | Flujo radioeléctrico solar a 10,7 cm de longitud de onda (2800 MHz), medido en unidades de flujo solar (**sfu**); 1 sfu = 10⁻²² W·m⁻²·Hz⁻¹ `[verificar]`. | **Variable de segmentación del TFM.** Proxy operativo de la actividad solar y entrada estándar de los modelos de densidad. Umbrales del TFM: < 120 (baja), 120-150 (media), > 150 sfu (alta). |
| **F10.7 observado vs. ajustado** | observed vs. adjusted | El **observado** es el flujo medido en Tierra; el **ajustado** se normaliza a 1 UA de distancia Tierra-Sol. | El CSV de CelesTrak trae ambos y además **predicciones a futuro**. Filtrar por `F10.7_DATA_TYPE == 'OBS'` es obligatorio: sin ese filtro se entrena contra pronósticos, no contra observaciones (§16.3). |
| **Índices Kp / ap / Ap** | — | **Kp**: índice geomagnético cuasi-logarítmico de 0 a 9 por intervalo de 3 horas. **ap**: su equivalente lineal en nT. **Ap**: promedio diario de ap. | Complementan a F10.7: F10.7 captura el forzamiento solar de fondo, Kp/ap el geomagnético episódico. Parker y Linares (2024) usan ap para la tormenta Gannon. |
| **Ciclo solar** | solar cycle | Ciclo de actividad solar de ~11 años. El actual es el **Ciclo 25**, con máximo en torno a 2024-2026. | La ventana de datos del TFM cae en el pico. Cobertura privilegiada para H2 (§16.3). |
| **Tormenta geomagnética** | geomagnetic storm | Perturbación intensa de la magnetosfera por eyecciones de masa coronal. Aumenta bruscamente la densidad termosférica. | **Tormenta Gannon** (10-12 mayo 2024): la mayor en más de 20 años. **Queda fuera de la ventana de datos del TFM** — citarla como contexto físico, no como evento de la muestra (ficha 2.1). |
| **Termosfera** | thermosphere | Capa atmosférica donde orbitan los satélites LEO. Su densidad varía órdenes de magnitud con la actividad solar. | |
| **Densidad termosférica** | thermospheric density | Magnitud física que determina la intensidad del drag. | **La incertidumbre dominante en predicción orbital LEO.** Es el eslabón que conecta F10.7 con el error along-track. |
| **Modelos operativos de densidad** | — | **NRLMSIS 2.0** (*Naval Research Laboratory Mass Spectrometer and Incoherent Scatter radar*), **JB2008** (*Jacchia-Bowman 2008*), **DTM** (*Drag Temperature Model*), **TIE-GCM**. | `[pendiente]` Falta fichar los papers primarios de cada uno (ficha 2.3). No citarlos hasta entonces. |
| **Coeficiente balístico** | ballistic coefficient | Relación entre masa, área transversal y coeficiente de arrastre del objeto. | **No confundir con B\***, que es un parámetro de ajuste interno de SGP4. |

---

## 5. Aprendizaje automático y PINNs

| Término | Inglés | Definición | Nota de uso |
|---|---|---|---|
| **Perceptrón multicapa** | multilayer perceptron · **MLP** | Red neuronal densa de varias capas con activaciones no lineales. | **Control experimental del TFM (H3).** Su rol es aislar la contribución del término físico: si la PINN gana solo por capacidad expresiva, el MLP debería igualarla. |
| **Red neuronal informada por la física** | physics-informed neural network · **PINN** | Red cuya función de pérdida combina un término de ajuste a datos con un **residuo** que penaliza la violación de las ecuaciones diferenciales que gobiernan el problema. | **Técnica focal.** Referencia fundacional: Raissi et al. (2019). |
| **Residuo físico** | physics residual | Valor que toma la ecuación diferencial al evaluarla sobre la salida de la red. Es cero si la solución satisface exactamente la física. | En el TFM: residuo de las ecuaciones de movimiento perturbadas por J2 + drag exponencial. |
| **Puntos de colocación** | collocation points | Puntos del dominio donde se evalúa el residuo físico. No requieren dato observado. | Permiten imponer física donde **no hay TLEs**, que es justamente el argumento de por qué una PINN podría ayudar con muestreo irregular. |
| **Peso del término físico** (λ) | physics loss weight | Escalar que balancea el término de datos contra el término de residuo en la pérdida total. | **Hiperparámetro crítico.** Ablation obligatorio en {0,01 · 0,1 · 1 · 10 · 100} (§5 del CLAUDE.md). Su criticidad está documentada, no es una precaución inventada: ver Wang et al. (2022). |
| **Núcleo tangente neuronal** | neural tangent kernel · **NTK** | Herramienta teórica que describe la dinámica de entrenamiento de redes anchas. | Wang et al. (2022) la usan para explicar **por qué** las PINNs fallan y derivar ponderación adaptativa. |
| **Patologías de entrenamiento de PINNs** | PINN training pathologies / failure modes | Familia de fallos documentados: desbalance de gradientes entre términos de la pérdida, sesgo espectral, dificultad con dinámicas rígidas o multiescala. | **Escribir el estado del arte reconociéndolas.** Un capítulo 2 que presente las PINNs como técnica sin defectos es más débil, no más fuerte. |
| **DeepXDE** | — | Biblioteca de PINNs que implementa ponderación por NTK, restricciones duras y muestreo adaptativo de colocación. | Herramienta elegida (§6 del CLAUDE.md). Cita: Lu et al. (2021). |
| **Diferenciación automática** | automatic differentiation · **AD** | Cálculo exacto de derivadas recorriendo el grafo de cómputo. | Es lo que hace **posible** evaluar el residuo físico: permite derivar la salida de la red respecto del tiempo sin discretizar. |
| **Restricción dura vs. blanda** | hard vs. soft constraint | **Blanda**: la física entra como término penalizado en la pérdida (puede violarse). **Dura**: se impone por construcción de la arquitectura (no puede violarse). | Decisión de diseño pendiente para la PINN del TFM. |
| **Operador neuronal / DeepONet** | neural operator | Arquitectura que aprende un operador entre espacios de funciones, no una función puntual. | Alternativa arquitectónica detectada, sin verificar (ficha 4.4). |
| **Modelo híbrido** | hybrid model | Esquema que corrige la salida de un modelo físico con un modelo aprendido. | **Distinto de una PINN.** ML-dSGP4 es híbrido: corrige SGP4. La PINN impone el residuo de las ecuaciones. Esta distinción es la que justifica el TFM frente a Acciarini et al. (2025). |
| **Semilla** | seed | Valor que inicializa los generadores pseudoaleatorios. | Sembrar numpy, torch y random, y registrarlas (§10 del CLAUDE.md). |
| **Ablación** | ablation study | Experimento que desactiva o varía un componente para medir su contribución. | Tres obligatorios en el TFM: λ, volumen de datos y horizonte. |

---

## 6. Estadística y diseño experimental

| Término | Inglés | Definición | Nota de uso |
|---|---|---|---|
| **Hipótesis falsable** | falsifiable hypothesis | Enunciado que puede ser refutado por evidencia empírica. | Las tres del TFM (H1, H2, H3) están formuladas así **a propósito**: cualquier resultado es publicable. |
| **Prueba de Wilcoxon de rangos con signo** | Wilcoxon signed-rank test | Prueba no paramétrica para comparar dos muestras **pareadas** sin suponer normalidad. | Elegida porque los errores orbitales no son normales y porque cada ventana se evalúa con ambos modelos, lo que hace las muestras pareadas. |
| **Corrección de Bonferroni** | Bonferroni correction | Ajuste del nivel de significancia al realizar múltiples comparaciones, para controlar el error de tipo I acumulado. | Necesaria: el TFM compara tres modelos × tres horizontes × tres bins solares. |
| **Bootstrap** | bootstrap | Remuestreo con reposición para estimar la distribución de un estadístico e inferir intervalos de confianza. | IC al 95% en el TFM. |
| **Intervalo de confianza** | confidence interval · **IC** | Rango que contiene el parámetro con una probabilidad dada bajo muestreo repetido. | **Regla dura de §10: ninguna métrica se reporta sin IC.** |
| **Valor p** | p-value | Probabilidad de observar un efecto al menos tan extremo bajo la hipótesis nula. | Umbral del TFM: 0,05, ajustado por Bonferroni. **No confundir significancia estadística con relevancia operativa**: 200 m de mejora pueden ser significativos y aun así irrelevantes para evitar una colisión. |
| **Tamaño del efecto** | effect size | Magnitud de la diferencia, con independencia del tamaño muestral. | H2 exige **15% de reducción**, que es un tamaño de efecto, no solo significancia. Buen diseño: obliga a que la mejora sea sustantiva. |
| **Ventana temporal** | time window | Tramo de datos usado como unidad experimental independiente. | 30 por escenario (§5). La densidad real de TLEs (4,16/día) da margen para más (§16.2). |
| **Estratificación** | stratification | Dividir la muestra en subgrupos homogéneos antes de analizar. | Acá: por nivel de F10.7. **Es el eje metodológico que diferencia el TFM de Mahmud et al. (2026).** |
| **Resultado negativo** | negative result | Hallazgo que refuta la hipótesis de partida. | En este TFM es un resultado **válido y esperable** (H1 lo anticipa explícitamente). |

---

## 7. Caso de estudio y actores

| Término | Definición | Fuente |
|---|---|---|
| **SAOCOM** | *Satélite Argentino de Observación COn Microondas.* Constelación argentina de observación terrestre con radar de apertura sintética en banda L. | |
| **SAOCOM-1A** | Primer satélite de la constelación. Lanzado el 8 de octubre de 2018 en un Falcon 9 desde Vandenberg. Operacional. | §3 del CLAUDE.md |
| **NORAD ID / número de catálogo** | Identificador numérico del objeto en el catálogo. SAOCOM-1A: **43641**. | §3 |
| **Designador internacional / COSPAR ID** | Identificador por año y orden de lanzamiento. SAOCOM-1A: **2018-076A**. | §3 |
| **CONAE** | Comisión Nacional de Actividades Espaciales. Agencia espacial argentina, operadora de SAOCOM. | §3 |
| **INVAP** | Empresa argentina de tecnología, constructora del satélite. | §3 |
| **Radar de apertura sintética** | *synthetic aperture radar* · **SAR**. Sensor activo de microondas que sintetiza una antena grande a partir del movimiento de la plataforma. | Contexto de misión. **La exigencia de repetitividad de la órbita SSO es lo que hace que la precisión orbital importe operativamente** — buen argumento de motivación para el capítulo 1. |
| **CelesTrak** | Servicio público de datos orbitales y de clima espacial (T.S. Kelso). | §4 |
| **space-track.org** | Portal oficial del catálogo del US Space Force. Registro gratuito. | §4 |
| **ILRS** | *International Laser Ranging Service.* Provee efemérides de precisión por telemetría láser. | Ficha 1.5 |

---

## Pendientes de este glosario

- `[verificar]` el valor de J2 contra EGM96 y la definición exacta de sfu antes de que pasen a la memoria.
- Completar la sección 4 con los modelos de densidad una vez fichados sus papers primarios (ficha 2.3).
- Agregar términos de la ronda 2 del estado del arte (patologías de PINNs, ficha 3.4).
- **Tu decisión** sobre los tres puntos de la sección 0.
