# Plan de implementación — Solución 2 (ajuste por lotes + propagador numérico)

> Dimensionamiento de la **opción C completo**, decidida el 2026-09-15 (ver §18.7 del CLAUDE.md).
> Incorpora además la pista de **ALOS-4** para validación externa (§18.8).
>
> **Los tiempos son estimaciones, no mediciones.** Están calculados sobre el supuesto de ~15 h
> semanales de §8 y sobre mi lectura del alcance técnico, no sobre código escrito.

---

## 1. Qué es exactamente el método

Levit y Marshall (2011) no proponen un modelo nuevo: proponen **usar los TLEs como
observaciones** en vez de como estado inicial. El algoritmo, paso a paso:

1. **Pseudo-observaciones.** Para cada TLE del período de ajuste, evaluar SGP4 **en su propia
   época** (t = 0 respecto de ese TLE). Da un estado (posición, velocidad) en marco **TEME**.
   Cada TLE aporta una pseudo-observación.
2. **Conversión de marco.** TEME → GCRS, porque el propagador numérico trabaja en marco inercial
   estándar. **No saltear este paso.** Medido el 2026-09-15 sobre el primer TLE real de
   SAOCOM-1A: omitir la conversión da **41,7 km de error de posición**, no "cientos de metros"
   como estimé al dimensionar. La norma del vector se conserva (7003,633294 km en ambos marcos),
   así que el error es puramente de orientación y **no se detecta mirando la altitud** — es
   exactamente el tipo de bug silencioso que sobrevive a un test ingenuo.
3. **Parámetros a estimar.** El estado en la época de referencia t₀ (6 parámetros) y, opcionalmente,
   un **factor de escala del arrastre** (1 parámetro más). Ese séptimo parámetro es importante
   acá: es el que absorbe la variabilidad de densidad, o sea la variable que el TFM estudia.
4. **Corrección diferencial por mínimos cuadrados.** Iterar:
   - propagar numéricamente el estado candidato a cada época observada,
   - calcular residuos contra las pseudo-observaciones,
   - armar el jacobiano (matriz de transición de estado) por ecuaciones variacionales o por
     diferencias finitas,
   - resolver las ecuaciones normales y actualizar el estado,
   - hasta convergencia.
5. **Predicción.** Propagar numéricamente el estado convergido hacia adelante a 1, 3 y 7 días.

**De dónde sale la ganancia de ~10×:** el ajuste **promedia el ruido de muchos TLEs** en vez de
confiar en uno solo, y la propagación usa un modelo de fuerzas mejor que el de SGP4.

---

## 2. La decisión de diseño que hay que tomar primero

Hay dos versiones posibles de C, y **responden preguntas distintas**. Conviene no confundirlas.

### C-fair — mismo modelo de fuerzas que la PINN

El propagador numérico usa **exactamente J2 + drag exponencial**, la misma física que el residuo
de la PINN.

- **Qué aísla:** la comparación mide **el método** (integrar y ajustar vs. aprender), no la
  riqueza del modelo de fuerzas. Es la comparación científicamente limpia.
- **Costo:** bajo. `scipy.integrate.solve_ivp` con una función de aceleración de ~30 líneas.
- **Límite:** no va a reproducir el 10× de Levit y Marshall, porque ese número viene precisamente
  de usar fuerzas de alta fidelidad. Hay que decirlo.

### C-hifi — fuerzas de alta fidelidad

Geopotencial truncado (20×20 o similar), modelo de densidad empírico (NRLMSISE-00 o JB2008),
tercer cuerpo Sol-Luna, presión de radiación solar.

- **Qué aísla:** reproduce el baseline de la literatura y da el **límite superior real** contra el
  que hay que medirse.
- **Costo:** alto. Requiere coeficientes del geopotencial, un modelo de densidad, efemérides
  planetarias (kernels SPICE) y mucho más tiempo de cómputo por propagación.

### Recomendación

**Hacer C-fair como baseline primario y C-hifi como objetivo secundario.** Razones:

1. C-fair es la comparación honesta: si la PINN solo tiene J2 + drag exponencial en su residuo,
   compararla contra un propagador con 20×20 + NRLMSISE es compararla contra más física, no
   contra otro método. El resultado sería trivial y poco informativo.
2. C-fair cabe en el cronograma. C-hifi es el que puede descarrilar §8.
3. El número publicado de Levit y Marshall entra igual en el capítulo 2 como contexto (C-lite),
   sin necesidad de reproducirlo.

**Si solo entra una, que sea C-fair.**

> ✅ **Decidido el 2026-09-15: C-fair.** C-hifi queda como trabajo futuro, no como objetivo secundario del TFM.

---

## 3. Problema de stack detectado — `poliastro` está muerto

§6 del CLAUDE.md lista **poliastro** para astrodinámica. **El proyecto fue archivado el 14 de
octubre de 2023** y el repositorio es de solo lectura. El sucesor mantenido es **`hapsira`**
(fork de pleiszenburg sobre el último commit de poliastro), con la API de ploteo incompatible.

Hay que decidir y actualizar §6. Tres caminos:

| Opción | Qué aporta | Qué cuesta |
|---|---|---|
| **A. scipy + astropy, a mano** | Control total. Sin dependencias pesadas. `astropy` maneja la conversión TEME→GCRS *(verificar que el marco TEME esté disponible en la versión instalada)*. Para J2 + drag exponencial, el integrador es código propio corto y auditable. | Hay que escribir el ajuste por mínimos cuadrados. `scipy.optimize.least_squares` cubre buena parte. |
| **B. Orekit** (vía `orekit-jpype`) | Trae **todo**: propagadores numéricos, modelos de fuerzas, conversión de marcos, manejo de TLEs, y un `BatchLSEstimator` ya implementado. Es el estándar de la industria y es citable. | Dependencia de JVM. Curva de aprendizaje de una API Java desde Python. Contradice el espíritu de §6. |
| **C. hapsira** | Continuidad con lo planeado en §6. | **No tiene estimador de mínimos cuadrados por lotes.** Habría que escribirlo igual. Aporta poco sobre la opción A. |

**Recomendación: A para C-fair, B si se decide ir por C-hifi.** Para J2 + drag exponencial,
Orekit es una topadora para matar una mosca; para fuerzas de alta fidelidad, escribir el
geopotencial y el modelo de densidad a mano es donde los TFMs se hunden.

> ✅ **Decidido el 2026-09-15: opción A — scipy + astropy.** `astropy 8.0.1` instalado y
> verificado en el entorno (`/opt/miniconda3/bin/python3`). Ver §3.1.

### 3.1 Verificación del entorno (2026-09-15)

| Paquete | Estado |
|---|---|
| `numpy` 2.2.6 · `scipy` 1.14.1 · `pandas` 2.2.3 · `sgp4` 2.25 · `torch` 2.6.0.dev | ya instalados |
| **`astropy` 8.0.1** | **instalado en esta sesión** |
| `poliastro` · `spiceypy` | no instalados — y `poliastro` ya no se instala (archivado) |

**Las dos conversiones que necesita C-fair están probadas con datos reales del proyecto:**

```
ITRS -> GCRS   (para AUX_POEORB, que viene EARTH_FIXED)
   primer estado real del .EOF de Sentinel-1A
   |r| ECEF = 7075.481102 km  ->  |r| GCRS = 7075.481102 km   (norma conservada)
   altitud implícita 697.3 km, consistente con Sentinel-1A

TEME -> GCRS   (para las pseudo-observaciones de SGP4)
   primer TLE real de SAOCOM-1A, sgp4 error=0
   |r| = 7003.633294 km en ambos marcos (norma conservada)
   |Δr| TEME vs GCRS = 41.706 km
   altitud 625.5 km, consistente con SAOCOM-1A
```

`astropy` descarga automáticamente los parámetros de orientación terrestre del IERS, que es lo
que hace correcta la conversión ITRS→GCRS. **Verificar que esa descarga funcione sin red
intermitente** antes de correr lotes largos.

---

## 4. Desglose de trabajo — C-fair

| # | Tarea | Entregable | Estimación |
|---|---|---|---|
| 1 | Pseudo-observaciones: evaluar SGP4 en época propia de cada TLE, convertir TEME→GCRF | `src/tfm/data/pseudo_obs.py` + test contra un caso conocido | ~8 h |
| 2 | Propagador numérico J2 + drag exponencial en `solve_ivp`, con tolerancias validadas | `src/tfm/physics/propagador.py` + test de conservación de energía en caso kepleriano | ~10 h |
| 3 | Jacobiano por diferencias finitas (más simple que ecuaciones variacionales; validar el tamaño del paso) | dentro de `src/tfm/models/batch_lsq.py` | ~8 h |
| 4 | Corrección diferencial por mínimos cuadrados con criterio de convergencia y diagnóstico de residuos | `src/tfm/models/batch_lsq.py` + test | ~14 h |
| 5 | Integración con el protocolo de ventanas y métricas RIC | wrapper compatible con los otros tres métodos | ~8 h |
| 6 | Validación y calibración (ventana de ajuste, pesos, outliers por maniobra) | notebook de diagnóstico | ~12 h |
| | **Total estimado C-fair** | | **~60 h ≈ 4 semanas a 15 h/sem** |

**Costo de cómputo estimado por ajuste:** con 7 parámetros y diferencias finitas, cada iteración
cuesta 8 propagaciones sobre la ventana de ajuste. Con ~5 iteraciones, son ~40 propagaciones. Con
J2 + drag exponencial y `solve_ivp`, una propagación de 7 días en LEO es del orden de segundos,
así que **un ajuste ronda el minuto**. Para 30 ventanas × 3 horizontes es perfectamente viable.

Con fuerzas de alta fidelidad ese número sube uno o dos órdenes de magnitud — de ahí que C-hifi
sea un riesgo de cronograma real y no una precaución retórica.

---

## 5. Verdad de referencia externa — **ALOS-4 descartado, Sentinel-1A adoptado**

### 5.1 Qué se midió (2026-09-15)

Se consultó el **EUROLAS Data Center** (DGFI-TUM), que expone públicamente el inventario de
normal points del ILRS. Resultado para ALOS-4 (`edc.dgfi.tum.de/en/satellites/alos4/`):

| | ALOS-4 | Sentinel-3A/3B | TerraSAR-X / TanDEM-X / PAZ | SARAL / CryoSat-2 |
|---|---|---|---|---|
| Estaciones distintas | **2** (Tsukuba, Golosiiv) | 9 | 9-11 | 8-9 |
| Pase más reciente | 2026-08-24 | 2026-09-15 | 2026-09-15 | 2026-09-15 |
| Densidad | **~20 pases en 21 meses** | continua | continua | continua |
| Estado de los registros | todos con `Warning` | — | — | — |

**Conclusión: ALOS-4 es inservible como verdad de referencia.** Es el mejor análogo orbital de
SAOCOM-1A, pero está prácticamente sin rastrear: un pase cada varios días, desde esencialmente
una sola estación japonesa, de uno a tres minutos cada uno. Con esa geometría no se puede
descomponer el error en RIC ni validar una predicción a 7 días.

> **Corrección explícita.** En la conversación del 2026-09-15 propuse ALOS-4 como pista de
> validación y se aceptó como definitiva. **La evidencia no la sostiene.** Queda documentado acá
> para que la decisión se revise sobre datos y no sobre mi sugerencia inicial.

### 5.2 La alternativa que sí funciona — y que elimina el SLR de la ecuación

El planteo estaba mal encuadrado: se buscaba un satélite rastreado por láser para *derivar* una
verdad. Pero hay misiones que **publican directamente su órbita precisa**.

**Sentinel-1A** (ESA / Copernicus):

| Parámetro | Sentinel-1A | SAOCOM-1A (medido, §16.1) |
|---|---|---|
| Altitud | 693 km | 622,5 km |
| Inclinación | 98,18° | 97,888° |
| Régimen | SSO amanecer-atardecer | SSO |
| Sensor | C-SAR, banda C | SAR banda L |
| **Órbita precisa pública** | **sí — `AUX_POEORB`** | no |

**Producto `AUX_POEORB`:**

- Requisito de exactitud **5 cm en RMS 3D; típicamente por debajo de 1 cm**. Frente a errores de
  predicción del orden del kilómetro, es **verdad efectivamente exacta** — unos cinco órdenes de
  magnitud mejor que lo que se quiere medir.
- **Efeméride continua**, no pases sueltos. Permite descomponer el error en RIC en cualquier época.
- Latencia de ~20 días desde la toma. Distribución diaria, misión completa disponible.
- **Acceso libre y sin credenciales**, verificado el 2026-09-15 contra el bucket de AWS Open Data
  `s1-orbits` (`https://s1-orbits.s3.us-west-2.amazonaws.com/?list-type=2&prefix=AUX_POEORB/`).
  Archivos `.EOF` (XML) de ~4,4 MB, ventanas de 2 días. Existe además el paquete `sentineleof`.

### 5.3 Por qué Sentinel-1A es la elección correcta aunque no sea el análogo más cercano

ALOS-4 está a 628 km y Sentinel-1A a 693 km, así que en altitud ALOS-4 gana. **Pero el satélite
de validación no necesita ser un gemelo orbital: necesita tener verdad.** Lo que se valida es el
**pipeline de pseudo-verdad** —¿cuánto se equivoca una verdad construida ajustando TLEs?— y esa
pregunta se responde donde exista una referencia independiente, no donde la órbita se parezca más.

Ventajas adicionales: es un satélite SAR en SSO como SAOCOM-1A, con TLEs públicos, y su servicio
POD **publica rutinariamente residuos SLR y comparaciones contra centros independientes**, lo que
da una cota externa de la calidad de la propia verdad.

### 5.4 Trabajo estimado

| # | Tarea | Estimación |
|---|---|---|
| 1 | Descargar TLEs de Sentinel-1A con el script existente | ~1 h |
| 2 | Descargar `AUX_POEORB` del bucket AWS para el período de interés | ~3 h |
| 3 | Parsear el formato `.EOF` (XML con estados a cadencia fija) y convertir al marco de trabajo | ~8 h |
| 4 | Correr el pipeline de pseudo-verdad sobre Sentinel-1A y cuantificar su error contra POE | ~10 h |
| 5 | Reportar la calidad de la pseudo-verdad y trasladar la conclusión a SAOCOM-1A con los caveats de altitud | ~6 h |
| | **Total estimado** | **~28 h** |

Sin dependencia de credenciales, sin formato de normal points, sin coordenadas de estación ni
correcciones troposféricas. **Es más barato y mucho más fuerte que la pista ALOS-4.**

### 5.5 Qué rol le queda a ALOS-4

Ninguno operativo. Puede mencionarse en la memoria como el análogo orbital más cercano de
SAOCOM-1A entre los satélites rastreados por ILRS, y como constancia de que se evaluó y se
descartó por falta de cobertura. Eso es material honesto para la sección de metodología: muestra
que la elección del satélite de validación fue razonada y no de conveniencia.

### 5.6 Verificación de `AUX_POEORB` — hecha el 2026-09-15

Consultado el bucket público de AWS Open Data y descargado un archivo de muestra dentro de la
ventana del TFM.

| Qué se verificó | Resultado |
|---|---|
| Cobertura temporal | **Continua** de 2024 a 2026-05. Un archivo por día, creado ~21 días después de la validez. Confirmado con muestras en 2024-11, 2024-12, 2025-05, 2026-01 y 2026-05. |
| Ventana de cada archivo | 26 h (p. ej. `V20250410T225942_20250412T005942`), o sea **archivos consecutivos con 2 h de solape** |
| **Cadencia de los estados** | **10 segundos.** 9.361 estados por archivo. |
| **Marco de referencia** | **`EARTH_FIXED`** — ⚠️ **no es inercial.** Requiere conversión ITRS→GCRS, ya probada en §3.1. |
| Campos por estado | `UTC`, `X`, `Y`, `Z`, `VX`, `VY`, `VZ`, `Quality` (`NOMINAL` en la muestra) |
| Tamaño | ~4,65 MB por archivo |
| Acceso | **Anónimo, sin credenciales.** `GET` directo al bucket. |

**Consecuencia de volumen a tener en cuenta:** 4,65 MB × ~540 días ≈ **2,5 GB** si se bajara la
ventana completa, lo que **excede el presupuesto de < 2 GB de §4 del CLAUDE.md**. No hace falta
bajarla entera: la verdad solo se necesita en las épocas de evaluación. Con 30 ventanas y sus
horizontes alcanza con unos 200-300 días de archivos (~1-1,4 GB), y la cadencia de 10 s admite
diezmado agresivo al guardar en `processed/`.

**Consecuencia técnica:** la cadencia de 10 s es holgadísima para lo que se necesita (errores del
orden del kilómetro), así que la interpolación entre estados no va a ser una fuente de error
relevante.

## 6. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| C-fair se come el tiempo de la PINN | Alto | Degradar a C-lite (solo citar a Levit y Marshall). Checkpoint al cierre de la segunda entrega. |
| Conversión de marcos mal hecha | Alto y **silencioso** — sesga todos los resultados | Test contra un caso de referencia publicado antes de seguir. No confiar en que "parece andar". |
| Maniobras contaminan la ventana de ajuste | Alto | Ya está en §16.4 ítem 4. El ajuste por lotes es **más sensible** a maniobras que SGP4, porque promedia sobre la ventana. Detectarlas es ahora bloqueante, no opcional. |
| ~~No hay normal points de ALOS-4~~ **confirmado: no los hay** | Resuelto | Sustituido por Sentinel-1A `AUX_POEORB` (§5.2). |
| Circularidad verdad/método | **Crítico** | Separación suavizado vs. predicción de §18.8. Documentarla en metodología. |

---

## 7. Orden de ataque propuesto

1. ~~Averiguar los productos SLR de ALOS-4~~ **hecho el 2026-09-15: descartado.** Reemplazado por descargar `AUX_POEORB` de Sentinel-1A (§5.2), que no requiere credenciales.
2. **Decidir el stack** (opción A vs B) y actualizar §6 del CLAUDE.md sacando poliastro.
3. **Pseudo-observaciones + conversión de marcos**, con test de referencia. Es el cimiento: si
   esto está mal, todo lo demás está mal y no se nota.
4. **Propagador numérico J2 + drag exponencial.**
5. **Ajuste por lotes.**
6. **Integración con el protocolo de ventanas.**

Los pasos 3 y 4 son también insumo de la verdad de referencia, así que no son trabajo perdido
aunque C se degrade a C-lite más adelante.
