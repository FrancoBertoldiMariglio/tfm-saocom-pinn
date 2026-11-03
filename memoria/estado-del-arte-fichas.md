# Estado del arte — fichas de fuentes (ronda 1)

> Documento de **tamizado**, no entregable. Acá se acumulan las fuentes con su metadato
> canónico y el análisis de qué aporta cada una. Recién después de este filtro se decide qué
> pasa a `memoria/bibliografia.bib` y al capítulo 2 del `.tex`.
>
> Fecha de la ronda: 2026-09-15. Método: búsqueda dirigida + verificación del metadato vía
> content negotiation de DOI contra Crossref (`curl -H "Accept: application/x-bibtex"`), que
> devuelve el registro del editor y no una reconstrucción.

**Leyenda de estado:**

- `VERIFICADO` — metadato confirmado contra Crossref/arXiv y abstract leído.
- `PARCIAL` — metadato confirmado, contenido conocido solo por abstract (paywall).
- `PENDIENTE` — detectado pero todavía no verificado. No citar hasta cerrarlo.

---

## Eje 1 — Propagación orbital clásica: SGP4 y sus límites

### 1.1 Vallado, Crawford, Hujsak y Kelso (2006) — *Revisiting Spacetrack Report #3* · `VERIFICADO` → **actualizada en ronda 2, ver §R2.1**

AIAA/AAS Astrodynamics Specialist Conference, Keystone CO, 21-24 agosto 2006. AIAA 2006-6753.
DOI `10.2514/6.2006-6753`. PDF abierto en CelesTrak.

**Qué es.** La referencia canónica del SGP4 moderno: libera código fuente, casos de prueba y
análisis de una versión compatible con la del DoD. Su aporte central es haber documentado que
**el código público había divergido del que el DoD usa para generar los TLEs**.

**Para qué sirve en el TFM.** Es la cita obligada al describir el baseline. Además da el
argumento honesto de por qué SGP4 es difícil de superar: no es un modelo ingenuo, es un modelo
afinado durante décadas contra el catálogo real. Sostiene la formulación modesta de H1.

**Pendiente:** bajar el PDF de CelesTrak (Rev 2) y verificar si trae números de error
along-track propios o si solo valida consistencia de implementación.

---

### 1.2 Consenso sobre magnitud del error de SGP4 · ~~`PENDIENTE`~~ → **RESUELTO en ronda 2, ver §R2.2 y §R2.3**

La heurística que circula —~1 km de error en la época, creciendo 1-3 km por día— aparece
repetida en múltiples fuentes secundarias, pero **todavía no la trazé a una fuente primaria que
la mida**. Los candidatos son Vallado et al. (2006) y Oltrogge y Alfano (AMOS 2014,
*Parametric Characterization of SGP4 Theory and TLE Positional Accuracy*).

**Regla que aplica:** esta cifra **no se escribe en la memoria** hasta abrir el paper que la
mide y confirmar en qué régimen orbital y con qué verdad de referencia. Es exactamente el tipo
de dato que "todo el mundo sabe" y que después no resiste que el tribunal pregunte de dónde sale.

**Dato adyacente sí establecido:** el error de propagación TLE es **dominantemente along-track**
y crece de forma aproximadamente lineal con la edad del TLE, mientras radial y cross-track
quedan acotados. Esto valida la elección del error along-track como métrica principal (§5 del
CLAUDE.md). Falta cerrar la cita primaria — probablemente Vallado et al. (2006) vía las
ecuaciones de Hill / Clohessy-Wiltshire.

---

### 1.3 Acciarini, Baydin e Izzo (2025) — *Closing the gap between SGP4 and high-precision propagation via differentiable programming* · `VERIFICADO`

*Acta Astronautica*, 226, 694-701. DOI `10.1016/j.actaastro.2024.10.063`.
Preprint arXiv:2402.04830 (v1 feb-2024, v5 nov-2024). Código abierto: `esa/dSGP4`.

**Qué hace.** Reimplementa SGP4 en PyTorch de forma **diferenciable** (dSGP4), lo que habilita
gradientes respecto de entradas y parámetros, propagación por lotes en GPU, y —lo importante
acá— **ML-dSGP4**: meter redes neuronales dentro del propagador y refinar entradas, salidas y
parámetros por descenso de gradiente. Reportan que ML-dSGP4 supera tanto al SGP4 base como a
esquemas híbridos.

**Por qué importa mucho para este TFM.** Es el competidor metodológico más fuerte y plantea una
pregunta incómoda que conviene responder en la memoria antes de que la haga el tribunal: *si ya
existe un SGP4 diferenciable acoplable a redes, ¿por qué una PINN desde cero?* Hay respuesta
defendible —ML-dSGP4 corrige un propagador analítico, la PINN impone el residuo de las
ecuaciones de movimiento— pero hay que darla explícitamente.

**Uso posible como herramienta, no solo como cita.** `dSGP4` es instalable (`pip install dsgp4`).
Podría servir para obtener gradientes del baseline. **Decisión de Franco**, porque el stack de §6
del CLAUDE.md no lo contempla y la regla dice no sumar dependencias sin discutirlo.

---

### 1.4 Caldas y Soares (2024) — *Machine learning in orbit estimation: A survey* · `VERIFICADO`

*Acta Astronautica*, 220, 97-107. DOI `10.1016/j.actaastro.2024.03.072`.
Preprint arXiv:2207.08993 (v1 jul-2022, v4 abr-2024).

**Qué es.** Revisión sistemática que cubre tres dominios: determinación orbital, predicción
orbital y modelado de densidad atmosférica. Encuadre operativo: los métodos físicos aproximados
tienen **errores del orden de kilómetros a 7 días de horizonte**, insuficiente para gestión de
tráfico espacial y catalogación de debris.

**Para qué sirve.** Es el andamio estructural del capítulo 2: da una taxonomía ya publicada
sobre la que apoyarse en vez de inventar una. Y el dato de "kilómetros a 7 días" justifica
directamente la elección del horizonte de 1-3-7 días del TFM.

**Cautela:** el abstract no desarrolla métodos physics-informed. Hay que abrir el texto completo
antes de afirmar qué dice o no dice sobre PINNs. **No atribuirle una postura sobre PINNs sin leerlo.**

---

### 1.5 Caldas y Soares (2024) — *Precise and Efficient Orbit Prediction in LEO with Machine Learning using Exogenous Variables* · `VERIFICADO` → **corregida en ronda 2, ver §R2.6**

2024 IEEE Congress on Evolutionary Computation (CEC), pp. 1-8.
DOI `10.1109/CEC60901.2024.10611996`. Preprint arXiv:2407.11026.

**Qué hace.** Predicción orbital en LEO con ML usando **variables exógenas** (densidad
atmosférica de fuentes externas) además del histórico de posiciones. Verdad de referencia:
efemérides de precisión del **International Laser Ranging Service (ILRS)**, ~1 año.

**Relevancia doble.** (a) Es el antecedente directo de la idea de condicionar la predicción por
el estado atmosférico, que es exactamente lo que hace la segmentación por F10.7 del TFM.
(b) Usar ILRS como verdad de referencia es una **alternativa metodológica al RK45 de alta
fidelidad** planteado en §4 del CLAUDE.md — vale evaluarla, porque ILRS es medición real y no
propagación.

**Pendiente:** el abstract no da cifras ni confirma si usan F10.7 explícitamente. Abrir el
preprint de arXiv (abierto) antes de citar resultados.

---

## Eje 2 — Densidad atmosférica y actividad solar

### 2.1 Parker y Linares (2024) — *Satellite Drag Analysis During the May 2024 Gannon Geomagnetic Storm* · `VERIFICADO`

*Journal of Spacecraft and Rockets*, 61(5), 1412-1416. DOI `10.2514/1.A36164`.
Preprint arXiv:2406.08617.

**Qué documenta.** La tormenta geomagnética del 10-12 de mayo de 2024, la mayor en más de 20
años, generada por eyecciones de masa coronal de la región activa AR3664. Analizan TLEs de
**todo el catálogo LEO de NORAD** para reconstruir el aumento de densidad total del termosfera
y el decaimiento orbital resultante. Hallazgo operativo central: **la magnitud y duración de la
tormenta fueron mal predichas incluso con un día de anticipación**; el índice ap fue subestimado
en 100-300 unidades en todos los horizontes de 0 a 3 días.

**Por qué importa.** Sostiene la premisa física de H2 con evidencia publicada y revisada por
pares: cuando la actividad geomagnética sube, los modelos de densidad —y por lo tanto SGP4—
fallan de forma medible **y no anticipada**. El dato de que el ap fue subestimado en 100-300
unidades incluso a un día de anticipación es especialmente útil: muestra que el problema no se
resuelve con mejores pronósticos solares, que es la objeción obvia a H2.

> **Precisión sobre la ventana de datos (medido, no supuesto).** La tormenta Gannon es del
> 10-12 de mayo de 2024 y la ventana de TLEs descargada va de 2024-11-23 a 2026-05-16: **el
> evento queda fuera de los datos del TFM por unos seis meses**. Se cita como justificación
> física y contexto del ciclo solar 25, nunca como evento contenido en la muestra.

> **Ítem 1 de §16.4 del CLAUDE.md — resuelto.** Esa sección dejaba abierto si el máximo de
> F10.7_OBS = 400,7 sfu correspondía al Gannon Storm. Verificado sobre
> `data/raw/spaceweather/SW-Last5Years.csv`: **no lo es.**
>
> | Medición | Valor |
> |---|---|
> | Máximo F10.7_OBS en todo el CSV (2021-01-01 → 2026-05-16) | **400,7 sfu el 2024-07-30** |
> | F10.7_OBS durante la tormenta Gannon (10-12 may 2024) | 223,4 / 213,7 / 221,8 sfu |
> | Máximo F10.7_OBS **dentro de la ventana de TLEs** | **316,5 sfu el 2025-08-30** |
>
> Dos conclusiones: (a) el 400,7 es del 30 de julio de 2024 y además queda fuera de la ventana
> de TLEs, así que el valor citado en §16.4 se calculó sobre el CSV completo y no sobre la
> ventana del TFM; (b) el pico real dentro de la ventana es 316,5 sfu. Ambos siguen por encima
> del récord histórico habitualmente citado (~380 sfu para el 400,7), así que la duda sobre si
> son outliers del catálogo **sigue abierta** y merece contrastarse contra la serie de NOAA/SWPC
> antes de usarlos en la memoria.

---

### 2.2 Acciarini, Brown, Berger, Guhathakurta, Parr, Bridges y Baydin (2024) — *Improving Thermospheric Density Predictions in Low-Earth Orbit With Machine Learning* · `VERIFICADO` → **ampliada en ronda 2, ver §R2.5**

*Space Weather*, 22(2). DOI `10.1029/2023SW003652`.

**Qué hace.** Aplica ML a la predicción de densidad termosférica en LEO. Mismo grupo (Acciarini,
Baydin) que dSGP4, lo cual sugiere una línea de investigación coherente que vale mapear entera.

**Para qué sirve.** Cierra el eslabón físico del argumento del TFM: la incertidumbre dominante
en LEO es la densidad, la densidad depende de la actividad solar, y por eso segmentar por F10.7
no es un capricho metodológico sino la variable correcta.

**Pendiente:** Wiley bloquea el acceso automatizado. Conseguir el texto (buscar versión de
repositorio o preprint) antes de citar cifras.

---

### 2.3 Modelos operativos de densidad — NRLMSIS 2.0, JB2008, DTM, TIE-GCM · `PENDIENTE`

Identificados como los modelos "operations-ready" de referencia, pero **sin citar todavía a sus
papers primarios**. Hay además un survey reciente de modelos operativos de densidad que
conviene ubicar.

**Acción:** fichar los papers originales de cada modelo. Son citas obligadas para explicar qué
modelo de atmósfera usa SGP4 y por qué es una simplificación.

---

## Eje 3 — PINNs como método

### 3.1 Raissi, Perdikaris y Karniadakis (2019) — *Physics-informed neural networks* · `VERIFICADO`

*Journal of Computational Physics*, 378, 686-707. DOI `10.1016/j.jcp.2018.10.045`.
Título completo: *…: A deep learning framework for solving forward and inverse problems
involving nonlinear partial differential equations*.

Paper fundacional. Cita ineludible al definir qué es una PINN. Sin discusión.

---

### 3.2 Wang, Yu y Perdikaris (2022) — *When and why PINNs fail to train: A neural tangent kernel perspective* · `VERIFICADO`

*Journal of Computational Physics*, 449, 110768. DOI `10.1016/j.jcp.2021.110768`.

**Qué aporta.** Analiza el núcleo tangente neuronal (NTK) de las PINNs: en el límite de ancho
infinito converge a un kernel determinista en la inicialización y se mantiene constante durante
el entrenamiento. De ahí derivan **por qué** fallan y proponen ponderación adaptativa.

**Rol en el TFM.** Es la fuente que permite escribir un estado del arte honesto en vez de
promocional: las PINNs tienen patologías de entrenamiento documentadas. Sostiene la elección de
DeepXDE (§6 del CLAUDE.md) y anticipa el ablation de λ (§5), que deja de ser un capricho para
ser una respuesta a un problema conocido.

---

### 3.3 Lu, Meng, Mao y Karniadakis (2021) — *DeepXDE: A Deep Learning Library for Solving Differential Equations* · `VERIFICADO`

*SIAM Review*, 63(1), 208-228. DOI `10.1137/19M1274067`.

Cita de la herramienta. Obligatoria por reproducibilidad.

---

### 3.4 Otras patologías de entrenamiento · ~~`PENDIENTE`~~ → **CUBIERTO en ronda 2, ver §R2.7**

Falta cubrir el resto del frente crítico sobre PINNs. Candidatos a buscar en la ronda 2:
Krishnapriyan et al. (2021) sobre modos de falla, Wang et al. sobre patologías de gradiente,
McClenny y Braga-Neto sobre self-adaptive PINNs. **Todavía no buscados, no citar.**

---

## Eje 4 — PINNs y ML aplicados a astrodinámica

### 4.1 Mahmud, Jiang, Liu, Zhou y Xu (2026) — *Physics-informed neural network for predicting orbital parameters of Low Earth Orbit satellites using two line element dataset* · `VERIFICADO`

*Advances in Space Research*, 77(11), 11110-11128. DOI `10.1016/j.asr.2026.01.017`.

**Esta es la fuente que más afecta el planteo del TFM. Leer completa antes de seguir.**

**Qué hace.** PINN con arquitectura LSTM como modelo base, para predicción de parámetros
orbitales de satélites LEO, **usando exclusivamente TLEs públicos**. Validado sobre órbitas
casi circulares de excentricidad casi nula. Casos: IRIDIUM 7 y ORBCOMM FM26. Resultados
reportados: mejora de 87% en posición y 70% en velocidad para IRIDIUM 7; 50% y 72% para
ORBCOMM FM26. Sobre el LSTM base, mejoras de R² de ~59,5% en inclinación y ~59,1% en anomalía
media.

**Solapamiento con el TFM.** Alto y explícito: PINN + solo TLEs + LEO casi circular. La órbita
de SAOCOM-1A (e = 0,000141 según §16.1) cae exactamente en el régimen que ellos validan.

**Dónde el TFM sigue siendo original —y hay que decirlo con precisión:**

| Dimensión | Mahmud et al. (2026) | Este TFM |
|---|---|---|
| Baseline de comparación | LSTM puro | **SGP4**, el estándar industrial |
| Segmentación por actividad solar | no reportada | **eje central** (F10.7 bajo/medio/alto) |
| Validación estadística | métricas puntuales, R² | **Wilcoxon pareado + bootstrap + Bonferroni** |
| Control sin física | no reportado | **MLP puro como H3** |
| Métricas | posición y velocidad | **marco RIC/RSW** (along/cross/radial) |

O sea: la contribución del TFM no es "aplicar una PINN a TLEs de LEO" —eso ya está hecho y
publicado— sino **medir bajo qué condiciones de actividad solar la ventaja se sostiene, contra
el baseline que la industria realmente usa, con protocolo estadístico**. Esto **fortalece** el
trabajo, porque lo vuelve una comparativa rigurosa y no una demostración de viabilidad. Pero
obliga a reformular cómo se presenta la novedad en la introducción y en los objetivos.

**Riesgo a vigilar:** reportan mejoras de 87% / 70% sin, aparentemente, intervalos de confianza
ni test estadístico, y con n = 2 satélites. Es criticable desde la §10 del CLAUDE.md
("no declarar que un método gana sin test estadístico"), y esa crítica metodológica es
**material de estado del arte de buena calidad** — pero solo se puede escribir después de leer
el paper completo y confirmar que efectivamente no los reportan.

---

### 4.2 Varey, Ruprecht, Tierney y Sullenberger (2024) — *Physics-Informed Neural Networks for Satellite State Estimation* · `VERIFICADO` → **ampliada en ronda 2, ver §R2.8**

2024 IEEE Aerospace Conference. arXiv:2403.19736. IEEE Xplore doc. 10521414.
Afiliación: MIT Lincoln Laboratory.

**Qué hace.** PINNs para estimación de estado orbital en el contexto de Space Domain Awareness,
enfocado en **aceleraciones anómalas que los modelos físicos no capturan** —típicamente
satélites con propulsión eléctrica de bajo empuje—. Combinan modelo físico con red profunda
para aprender un perfil continuo de aceleración anómala de baja amplitud.

**Encaje con el TFM.** Es el mismo patrón conceptual pero con otra fuente de error: ellos
modelan lo que el modelo físico no explica por **propulsión**, el TFM por **drag bajo actividad
solar variable**. Cita útil para argumentar que la estrategia "PINN como corrector de lo que la
física simplificada no captura" ya está validada en astrodinámica operativa.

**Pendiente:** verificar DOI de la versión IEEE y leer el preprint completo (arXiv es abierto).

---

### 4.3 Scorsoglio, Ghilardi y Furfaro (2023) — *A Physic-Informed Neural Network Approach to Orbit Determination* · `VERIFICADO` (con corrección)

*The Journal of the Astronautical Sciences*, 70(4), art. 25. DOI `10.1007/s40295-023-00392-w`.

> **Corrección de metadato.** El §14 del CLAUDE.md lo lista como *"A **Physics**-Informed Neural
> Network Approach…"*. El título publicado dice **"A Physic-Informed…"** (sin la "s", así en el
> original). Copiarlo tal cual publicado; un título mal transcripto en la bibliografía es un
> error verificable que resta.

**Qué hace realmente —y acá hay que ajustar la expectativa.** El §14 del CLAUDE.md lo designa
"referencia metodológica principal". Al leer el abstract, el encaje es **más débil de lo que ese
rótulo sugiere**:

- Usa **Extreme Learning Machines** (red feed-forward de una capa con pesos de entrada
  aleatorios), no una PINN profunda entrenada por descenso de gradiente.
- Resuelve **determinación** orbital (estimar el estado a partir de observaciones), no
  **predicción** a horizonte futuro, que es lo que hace el TFM.
- Trabaja con datos sintéticos y dinámica kepleriana / no-kepleriana; la línea del grupo apunta
  a entorno **cislunar**, no a LEO con drag.
- Su baseline es la solución de mínimos cuadrados por lotes.

**Sigue siendo cita válida** —es antecedente de aplicar el principio physics-informed a
astrodinámica— pero **no es el antecedente metodológico más cercano**. Ese lugar lo ocupa ahora
Mahmud et al. (2026) para el planteo, y Acciarini et al. (2025) para el baseline. Propongo
degradarlo en §14 del CLAUDE.md.

---

### 4.4 Frentes detectados sin verificar · `PENDIENTE`

No citar ninguno hasta cerrarlos:

| Trabajo | Por qué interesa |
|---|---|
| *Conditional physics-informed deep operator networks for LEO satellite trajectory prediction* | DeepONet con J2 + drag como restricciones blandas. Arquitectura alternativa a la PINN clásica. |
| *How long can you trust a Starlink TLE?* (arXiv:2605.19850) | Compara SGP4 vs alta fidelidad contra verdad del operador en megaconstelación. Metodología de validación muy cercana a la del TFM. |
| *Orbit Propagation from Historical Data using Physics-informed Neural ODEs* | Neural ODEs physics-informed sobre datos históricos. |
| *Orbit Determination Using Physics-Informed Neural Networks* (AIAA SciTech 2025, DOI 10.2514/6.2025-1931) | Continuación reciente de la línea de OD con PINNs. |
| Oltrogge y Alfano (AMOS 2014) | Candidato a fuente primaria de la magnitud del error de SGP4 (ver 1.2). |

---

## Balance de la ronda 1

**Verificado y listo para fichar en BibTeX:** 1.3, 1.4, 2.1, 3.1, 3.2, 3.3, 4.1, 4.3 (ocho).

**Dos hallazgos que cambian el planteo, no solo la bibliografía:**

1. **Mahmud et al. (2026)** ocupa buena parte del terreno que el TFM presentaba como propio. La
   diferenciación existe y es sólida —SGP4 como baseline, segmentación solar, estadística— pero
   hay que reformularla explícitamente en introducción y objetivos.
2. **La tormenta Gannon (mayo 2024) queda fuera de la ventana de datos descargada.** Invalida la
   hipótesis del ítem 1 de §16.4 del CLAUDE.md sobre el origen del pico de F10.7 = 400,7 sfu.

**Un caso de control que salió bien:** al pedir el BibTeX de un DOI inventado por mí para el
survey de Caldas, Crossref devolvió un paper de arqueología espacial en la ISS, sin relación
alguna. Descartado. Es la razón de verificar cada DOI contra el registro del editor en vez de
reconstruirlo de memoria.

**Huecos declarados de esta ronda:** eje 2 casi sin papers primarios (modelos de densidad), eje 3
sin la literatura de patologías más allá de Wang et al. (2022), y la magnitud del error de SGP4
sin fuente primaria.

---
---

# RONDA 2 — PDFs conseguidos y contenido leído

> Fecha: 2026-09-15. A diferencia de la ronda 1 (metadato + abstract), acá hay **texto completo
> descargado y leído**. Los PDFs están en `memoria/fuentes/`, con la identidad de cada archivo
> verificada contra su primera página — no alcanza con que la descarga devuelva un PDF.
>
> **11 PDFs de acceso abierto obtenidos.** Uno falló (`pi_neural_odes`: OpenReview devolvió HTML).

| Archivo en `memoria/fuentes/` | Páginas |
|---|---|
| `vallado2006_revisiting_str3.pdf` | 94 |
| `oltrogge2014_sgp4_tle_accuracy.pdf` | 18 |
| `levit_marshall_2011_improved_orbit_pred_tle.pdf` | 13 |
| `caldas2024_exogenous_leo.pdf` | 8 |
| `acciarini2024_thermospheric_density_ml.pdf` | 13 |
| `parker2024_gannon_drag.pdf` | 9 |
| `varey2024_pinn_satellite_state.pdf` | 8 |
| `krishnapriyan2021_failure_modes.pdf` | 20 |
| `wang2021_gradient_pathologies.pdf` | 28 |
| `mcclenny2020_self_adaptive.pdf` | 24 |
| `starlink_tle_trust_2026.pdf` | 37 |

---

## §R2.1 Vallado, Crawford, Hujsak y Kelso (2006) — PDF obtenido, 94 páginas · `VERIFICADO`

Título exacto de portada: ***Revisiting Spacetrack Report #3: Rev 2***. Afiliaciones: Vallado
(Center for Space Standards and Innovation), Crawford (Crawford Communications), Hujsak
(Analytical Graphics). PDF abierto en CelesTrak.

**Resultado del rastreo:** busqué en las primeras 40 páginas las cifras de error
(`km/day`, `1 to 3 km`, `along-track`, `accuracy of SGP4`) y **no hay coincidencias**.

**Conclusión, que corrige la ficha 1.1:** este paper **no es la fuente de la magnitud del error
de SGP4**. Es un documento de **implementación**: código, casos de prueba y compatibilidad con
la versión del DoD. Se cita para *qué es* SGP4 y para el hecho de la divergencia entre código
público y operativo — **no** para *cuánto* se equivoca.

---

## §R2.2 Oltrogge y Ramrath (2014) — la descomposición del error · `VERIFICADO` — **lectura prioritaria**

*Parametric Characterization of SGP4 Theory and TLE Positional Accuracy.* AMOS Conference 2014,
paper 3317135. Autores: **Daniel L. Oltrogge y Jens Ramrath** (Analytical Graphics Inc.).

> **Corrección:** en la ronda 1 supuse "Oltrogge y Alfano". El coautor es **Ramrath**. Alfano
> aparece en otro paper del mismo autor, citado como referencia 6. Corregido.

**Metodología.** Generan órbitas de verdad con HPOP, ajustan TLEs por el proceso EGP y comparan
a −4, −2, 0, +2, +4 y +6 días de "Day 0". Barren altitudes de 350 km a GEO y varias
inclinaciones y RAAN.

**Lo que efectivamente dicen (citas del texto):**

1. *«el proceso de ajuste EGP (y por extensión la teoría SGP4 subyacente) típicamente funciona
   mejor que 1 km en todo el rango de altitudes de 350 km a órbita geosincrónica»*.
2. **A 400 km de altitud**, el error *«debido únicamente a nuestra incapacidad de predecir el
   clima espacial»* es de **1,121 km**, mientras que el error *«introducido por usar TLEs EGP en
   lugar de una órbita SP»* es **menor a 1 km (850 metros)**.
3. Las discrepancias reales observadas entre TLEs publicados y efemérides de satélites bien
   conocidos *«han excedido el rendimiento caracterizado paramétricamente de los TLEs EGP diez o
   incluso veinte veces»*, por maniobras no informadas, submuestreo de observaciones,
   mis-asociación de tracks y cross-tagging.

**Por qué el punto 2 es el hallazgo más valioso de las dos rondas.** Es **evidencia primaria y
cuantitativa de que el error por clima espacial supera al error del propio propagador**
(1,121 km vs 850 m a 400 km). Ese es exactamente el argumento que sostiene H2, y ahora tiene
fuente medible en vez de ser una intuición razonable.

> **⚠️ No transferir la cifra a SAOCOM-1A.** El 1,121 km es **a 400 km de altitud**. SAOCOM-1A
> está a ~622 km (medido, §16.1), y la densidad atmosférica cae fuertemente con la altitud. La
> cifra se cita **como es**, indicando la altitud, y se usa para el argumento cualitativo
> —el clima espacial domina— no para predecir el error de este caso.

**Además, el punto 3 matiza a todo el capítulo:** el rendimiento *paramétrico* de SGP4 es mucho
mejor que el rendimiento *operativo* con TLEs reales. Al comparar contra SGP4 hay que decir
cuál de los dos se está midiendo. El TFM mide el operativo.

---

## §R2.3 Levit y Marshall (2011) — *Improved orbit predictions using two-line elements* · `VERIFICADO` — **el hallazgo que más incomoda**

*Advances in Space Research*, **47(7), 1107-1115** (abril 2011). DOI `10.1016/j.asr.2010.10.017`.
Metadato confirmado contra Crossref.
Autores: **Creon Levit y William Marshall** (NASA Ames Research Center). Preprint abierto:
arXiv:1002.2277. Citado por Oltrogge y Ramrath como referencia 7.

**Qué hacen.** Toman el catálogo público de TLEs, derivan vectores de estado de TLEs sucesivos,
y les ajustan una órbita por **mínimos cuadrados por lotes usando un propagador numérico de alta
precisión**. Después propagan esa órbita ajustada hacia adelante. Validan contra **efemérides de
precisión del ILRS**, incluyendo *«objetos en la congestionada región orbital heliosíncrona»*.

**Resultado (cita del abstract):** *«El método conduce a un error de rango predicho que crece a
una tasa típica de 100 metros por día, aproximadamente una mejora de 10 veces sobre los TLEs
propagados con su propagador analítico asociado (SGP4)»*.

### Doble consecuencia para el TFM

**(a) Resuelve la ficha 1.2.** De acá sale, por fin con fuente primaria, la magnitud del error de
SGP4: si el método mejorado crece a ~100 m/día y eso es ~10× mejor que SGP4, entonces **SGP4
crece a ~1 km/día en error de rango**. Es una fuente citable. Matiz: es **error de rango**, no
along-track puro, y es "típico", no un límite.

> **RESUELTO el 2026-10-04.** La heurística difundida de *"~1 km en la época y +1 a 3 km por
> día"* tiene fuente primaria: está en el cuerpo del propio paper de Levit y Marshall, no solo
> inferible de su factor de mejora. Cita textual verificada sobre el PDF local
> (`memoria/fuentes/levit_marshall_2011_improved_orbit_pred_tle.pdf`):
>
> > *"the TLEs for these objects have an instantaneous range bias from truth of **0.8 ± 0.3 km**
> > the error growth of approximately **1.5 km/day**"*
>
> Alcance de la cifra, a declarar siempre que se use: es error de **rango**, no *along-track*
> puro; corresponde a los objetos rastreados por el ILRS que los autores emplearon; y es un valor
> típico con dispersión declarada, no una cota. Ya incorporado a §2.3.5 de la memoria, en
> reemplazo de la inferencia que había («si el método es 10× mejor, SGP4 crece ~1 km/día»).
>
> Hallazgo aportado por una sesión paralela y verificado acá contra el PDF antes de usarlo.

**(b) Debilita la formulación actual de H2, y hay que asumirlo de frente.** H2 pide que la PINN
reduzca el error **al menos un 15%** respecto de SGP4. Pero un método **clásico de 2011, sin nada
de aprendizaje automático**, ya consigue **~900%** de mejora sobre SGP4 sobre órbitas SSO
validadas contra ILRS.

Eso no invalida el TFM, pero sí obliga a reformular cómo se presenta el logro. Superar a SGP4
**no es la vara alta**: la vara alta es superarlo *sin* necesitar un propagador numérico de alta
precisión ni un ajuste por lotes, o superar a los métodos que ya lo superan. Tres salidas
honestas, para discutir:

| Salida | Qué implica |
|---|---|
| **Reencuadrar el aporte por costo computacional** | La PINN, una vez entrenada, evalúa en tiempo casi constante; Levit y Marshall requieren integración numérica + ajuste por lotes por objeto. Comparar **precisión a igual costo**. |
| **Reencuadrar por condiciones** | Levit y Marshall no segmentan por actividad solar. El aporte es dónde se sostiene la ventaja, no si existe. Es la línea ya elegida frente a Mahmud. |
| **Subir la vara del baseline** | Agregar el método de Levit y Marshall como segundo baseline. **Aumenta mucho el alcance** — requiere el propagador numérico y el ajuste por lotes. Decisión de Franco. |

**(c) Bonus metodológico.** Levit y Marshall validan contra **ILRS**, igual que Caldas y Soares.
Dos trabajos independientes eligen la misma verdad de referencia. Refuerza la duda sobre usar
RK45 propio (§4 del CLAUDE.md): ILRS es medición, RK45 es otro modelo. **Pero SAOCOM-1A no es un
satélite con retrorreflectores láser**, así que ILRS probablemente **no esté disponible para este
caso** — verificar antes de replantear la verdad de referencia.

---

## §R2.4 Jankovic (2026) — *How long can you trust a Starlink TLE?* · `PARCIAL` — **cautela de citación**

arXiv:2605.19850, 37 páginas. Autor: **Dimitrije Jankovic**, declarado *«Independent researcher
— astro-tools»*.

**Qué es.** Comparación empírica de SGP4 contra propagación de alta fidelidad, usando como verdad
las efemérides actualizadas por el operador en una megaconstelación.

> **Advertencia de uso.** Es un **preprint de arXiv sin revisión por pares y de autor
> independiente**, sin afiliación institucional. Metodológicamente es cercanísimo al TFM, así que
> **vale leerlo para diseño experimental**, pero **citarlo como evidencia es riesgoso** en un
> trabajo que se evalúa por rigor. Si aporta un dato que importa, buscar la fuente revisada
> equivalente. Si igual se cita, marcarlo explícitamente como preprint no revisado.

---

## §R2.5 Acciarini et al. (2024) — densidad termosférica con ML · `VERIFICADO`, texto completo

PDF abierto vía NERC Open Research Archive. *Space Weather* 22(2), DOI `10.1029/2023SW003652`.

**El gancho de motivación para el capítulo 1.** El paper abre con un caso concreto y verificable:

> *«El 4 de febrero de 2022, SpaceX perdió 40 de sus 49 satélites Starlink lanzados, debido a
> errores de cálculo en los índices de clima espacial predichos y el consiguiente aumento
> inesperado del arrastre atmosférico.»*

Y el detalle que lo vuelve más fuerte: **la tormenta geomagnética fue solo menor**. Dos eyecciones
de masa coronal consecutivas el 3-4 de febrero causaron un aumento promedio de densidad
termosférica de **~20%, con picos locales de hasta 60%**, respecto del 2 de febrero.

**Por qué es mejor gancho que la tormenta Gannon:** muestra que no hace falta un evento extremo
para perder 40 satélites. Basta un error de predicción de densidad en un evento *menor*. Eso
motiva el TFM mucho mejor que un récord histórico.

**Contenido técnico.** Comparan modelos empíricos (**NRLMSISE-00** y **JB-08**) contra modelos de
ML de caja negra entrenados sobre densidad derivada de determinación orbital precisa de
**CHAMP, GOCE, GRACE y SWARM-A/B**. Con **las mismas entradas**, el ML mejora consistentemente a
los modelos empíricos del estado del arte. Publican el modelo **KML** y el paquete Python abierto
**Karman**.

**Afirmación citable de segunda mano** (ellos la atribuyen a Berger et al., 2020): *el arrastre
atmosférico es la principal fuerza perturbadora y la mayor fuente de incertidumbre para objetos
espaciales por debajo de los 1.000 km.* **Rastrear y citar a Berger et al. (2020) directamente**,
no a través de Acciarini.

**Parcialmente resuelve la ficha 2.3:** confirma NRLMSISE-00 y JB-08 como modelos empíricos de
referencia, pero sigue faltando fichar sus papers primarios.

---

## §R2.6 Caldas y Soares (2024), variables exógenas — **corrección de la ficha 1.5** · `VERIFICADO`

Leído el PDF completo, **mi suposición de la ronda 1 era incorrecta**:

| Lo que supuse en ronda 1 | Lo que dice el paper |
|---|---|
| "probablemente usan F10.7" | **No aparece F10.7 ni una sola vez.** Usan **8 descriptores de clima espacial de HIGH RESOLUTION OMNI (OMNIWeb)**: campo magnético interplanetario, etc. |
| "reportan error along-track" | **No aparece "along-track" en el texto.** |

Conjunto completo de variables exógenas: 8 de clima espacial, 3 velocidades, 6+6 elementos
keplerianos y equinocciales, 1 densidad de masa total, 3 funcionales del campo gravitatorio.

**Consecuencia — y es buena para el TFM.** Que el trabajo más cercano en "condicionar por estado
atmosférico" **use OMNI y no F10.7**, y **no reporte along-track**, deja libre justamente el
nicho del TFM: segmentación por F10.7 con métricas RIC. Pero obliga a justificar por qué F10.7 y
no los descriptores OMNI — y la respuesta honesta es que F10.7 es la entrada estándar de los
modelos de densidad operativos y es un proxy diario simple y disponible, no que sea mejor.

---

## §R2.7 Patologías de entrenamiento de PINNs — **cierra la ficha 3.4** · `VERIFICADO`

Tres PDFs obtenidos que completan el frente crítico junto a Wang et al. (2022):

**Krishnapriyan, Gholami, Zhe, Kirby y Mahoney (2021)** — *Characterizing possible failure modes
in physics-informed neural networks.* NeurIPS. arXiv:2109.01050.
Del abstract: *«demostramos que, si bien las metodologías PINN existentes pueden aprender buenos
modelos para problemas relativamente triviales, pueden fallar fácilmente en aprender fenómenos
físicos relevantes para problemas apenas un poco más complejos»*. Analizan operadores de
convección, reacción y difusión, y señalan que **la regularización blanda de las PINNs puede
introducir dificultades de optimización**.
→ **La cita más incómoda y más necesaria del capítulo 2.** Un estado del arte que la omita es
propaganda. Incluirla fortalece el trabajo: justifica los ablations y prepara el terreno para
que un resultado negativo sea interpretable en vez de vergonzante.

**Wang, Teng y Perdikaris (2021)** — *Understanding and mitigating gradient pathologies in
physics-informed neural networks.* Preprint fechado 15 enero 2020; publicado en *SIAM Journal on
Scientific Computing* `[verificar volumen/año/DOI antes de citar]`. arXiv:2001.04536.
Diagnostican **desbalance de gradientes** entre el término de datos y el de física, y proponen
ponderación adaptativa. Es el antecedente directo del paper NTK de 2022 ya fichado (3.2).
→ Sostiene directamente el ablation de λ.

**McClenny y Braga-Neto (2020)** — *Self-Adaptive Physics-Informed Neural Networks using a Soft
Attention Mechanism.* Texas A&M. arXiv:2009.04544. `[verificar si tiene versión publicada]`.
Ponderación auto-adaptativa de los puntos de colocación por atención blanda.
→ Alternativa concreta si λ fijo no entrena. Relevante para la sección de trabajo futuro.

**Hilo argumental que habilitan estas tres, para el capítulo 2:** las PINNs no son "redes con
física y por lo tanto mejores". Son un método con **fallos documentados, caracterizados y
parcialmente mitigados**, cuyo talón de Aquiles es precisamente **el balance entre el término de
datos y el de física** — que es el hiperparámetro λ que el TFM somete a ablation. El diseño
experimental deja de parecer una precaución genérica y pasa a ser una respuesta a literatura
específica.

---

## §R2.8 Varey, Ruprecht, Tierney y Sullenberger (2024) — texto completo · `VERIFICADO`

PDF abierto (arXiv:2403.19736). MIT Lincoln Laboratory. IEEE Aerospace Conference 2024.

Del abstract: los modelos físicos de alta calidad *«son excelentes estimando y propagando estados
orbitales para satélites que no maniobran; sin embargo, hay varias clases de aceleraciones
anómalas que no están bien modeladas»* — propulsión eléctrica de bajo empuje, o debris con
**relación área-masa muy alta (HAMR)** sensible a presión de radiación solar más allá de lo
modelado. La PINN aporta porque *«al combinar un modelo físico con una red profunda, el modelo de
aprendizaje no necesita aprender»* la parte ya explicada por la física.

**Encaje refinado con el TFM.** Es el mismo patrón conceptual —la red aprende **el residuo que la
física no explica**— aplicado a otra fuente de error. En Varey el residuo es **propulsión y
SRP**; en el TFM es **drag mal modelado bajo actividad solar variable**. Cita fuerte para
justificar la arquitectura, y buen precedente institucional (MIT LL, contexto SDA operativo).

---

## Balance de la ronda 2

**Fichas cerradas:** 1.1 (corregida: no es fuente de magnitud de error), 1.2 (**resuelta** vía
Levit y Marshall + Oltrogge y Ramrath), 1.5 (corregida: no usan F10.7), 2.2 (ampliada), 3.4
(cubierta con tres papers), 4.2 (ampliada).

**Los dos resultados que hay que discutir antes de escribir:**

1. **Oltrogge y Ramrath (2014)** dan evidencia primaria de que **el error por clima espacial
   supera al error del propagador** (1,121 km vs 850 m a 400 km). Es el sostén cuantitativo de H2.
2. **Levit y Marshall (2011)** muestran que un método **clásico** ya mejora **~10×** sobre SGP4
   en órbitas SSO. **El umbral del 15% de H2 queda chico frente a lo ya publicado**, y el aporte
   del TFM hay que reencuadrarlo: por costo computacional, por condiciones de operación, o
   subiendo el baseline.

**Sigue pendiente:**

- Papers primarios de NRLMSISE-00, JB-08 y DTM (ficha 2.3, parcialmente avanzada).
- **Berger et al. (2020)** — la afirmación sobre drag como mayor fuente de incertidumbre < 1.000 km.
- ~~Verificar Levit y Marshall~~ **hecho**: Adv. Space Res. 47(7), 1107-1115, DOI 10.1016/j.asr.2010.10.017.
- **Nuevo detectado, sin verificar:** Li, Zhang, Huang y Sang (2021), *Improved orbit predictions using
  two-line elements through error pattern mining and transferring*, Acta Astronautica 188, 405-415,
  DOI 10.1016/j.actaastro.2021.08.002. Apareció al cruzar el título de Levit y Marshall. Es minería de
  patrones de error sobre TLEs — antecedente directo del enfoque data-driven sobre el mismo insumo.
- Verificar la referencia publicada de Wang, Teng y Perdikaris (2021) en SIAM J. Sci. Comput.
- *Conditional physics-informed deep operator networks* y *Orbit Determination Using PINNs*
  (AIAA SciTech 2025) — sin obtener.
- `pi_neural_odes_orbit_propagation` — la descarga devolvió HTML, reintentar.

---

# RONDA 3 — Verdad externa: órbita precisa de Sentinel-1A (2026-11-02)

Metadatos verificados contra Crossref. Contenido verificado primero contra el resumen del editor
(vía OpenAlex) y después contra el **texto completo** (2026-11-02), que Franco descargó a mano
porque ScienceDirect bloquea la descarga automática. PDFs en `memoria/fuentes/` (excluidos de git).

## §R3.1 Peter et al. (2017) — *Sentinel-1A – First precise orbit determination results* · `VERIFICADO`, texto completo

Adv. Space Res. 60(5), 879-892, DOI 10.1016/j.asr.2017.05.034.

- Cita textual del resumen: «The orbit accuracy requirements are given as 5 cm in 3D».
- La órbita se determina con GPS de doble frecuencia a bordo. **No hay técnica independiente**
  (DORIS, SLR) para validarla: la validación es por comparación entre soluciones del Copernicus
  POD Quality Working Group. Tras corregir un error de geometría, el sesgo radial quedó por
  debajo de 5 mm y el requisito de 5 cm en 3D se cumple.
- Texto completo, §2: el requisito de 5 cm en 3D corresponde al producto NTC (no crítico en
  tiempo), es decir, el que se distribuye como `AUX_POEORB`; el NRT pide 10 cm en 2D.
- PDF: `memoria/fuentes/peter2017_sentinel1a_pod.pdf`.
- **Uso en la memoria:** cap. 3, RF3 — requisito de exactitud de la órbita precisa.

## §R3.2 Fernández et al. (2022) — *Copernicus Sentinel-1 POD reprocessing campaign* · `VERIFICADO`, texto completo

Adv. Space Res. 70(2), 249-267, DOI 10.1016/j.asr.2022.04.036. Licencia CC BY-NC-ND 4.0.

- Cita textual del resumen: «The mean orbit consistency between all orbit solutions is below
  1 cm in 3D RMS for the entire mission time interval for both satellites».
- **Ojo:** es consistencia entre cinco soluciones independientes, no exactitud contra una
  verdad externa. En la memoria se escribe «consistencia», no «exactitud».
- Relevancia: los `AUX_POEORB` de la misión completa que se descargan hoy provienen de esta
  campaña de reprocesamiento (ESA, «Full Mission Reprocessing 2021», página de Copernicus del
  13-04-2021).
- Texto completo, §1: «The orbit accuracy requirement is given as a maximum of 5 cm in 3D RMS»
  para el producto NTC; las conclusiones reiteran que todas las soluciones quedan por debajo de
  1 cm 3D RMS.
- PDF: `memoria/fuentes/fernandez2022_sentinel1_pod_reprocessing.pdf`.
- **Uso en la memoria:** cap. 3, RF3.

**Fuente oficial complementaria (no citada en la memoria):** ESA/Copernicus y el registro AWS
Open Data `s1-orbits` declaran para POEORB «accuracy requirement of 5 cm in 3D RMS, but typically
below 1 cm», con latencia de 20 días.
