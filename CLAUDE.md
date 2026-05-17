# CLAUDE.md — Contexto del proyecto TFM

> **Lectura obligatoria al inicio de cada sesión.** Este archivo captura todas las decisiones de diseño, restricciones y el estado actual del proyecto. Si una instrucción de usuario contradice algo establecido acá, pedir aclaración antes de proceder.

---

## 1. Identidad del proyecto

**Nombre:** `tfm-saocom-pinn`
**Autor:** Franco Bertoldi Mariglio
**Programa:** Máster Universitario en Inteligencia Artificial — Universidad Internacional de La Rioja (UNIR)
**Tipo de trabajo (Guía UNIR §3.2):** Tipo 3 — Comparativa de soluciones
**Líneas de trabajo (Guía UNIR §3.3):** Línea 3 (Aprendizaje automático) y Línea 4 (Aprendizaje profundo)
**Modalidad:** Individual

**Título provisional (13 palabras, dentro del límite UNIR de 12-15):**
> *PINNs frente a SGP4 para predicción orbital de SAOCOM-1A bajo actividad solar variable*

---

## 2. Pregunta de investigación y caso de estudio

El proyecto compara empíricamente tres soluciones para predecir la órbita futura del satélite argentino **SAOCOM-1A** (NORAD ID 43641, CONAE/INVAP) a partir de datos públicos de catálogo:

1. **SGP4** — propagador analítico estándar de la industria (baseline).
2. **MLP puro** — red neuronal multicapa sin componente físico (control experimental).
3. **PINN** — red con pérdida que combina datos y residuo de las ecuaciones de movimiento perturbadas por J2 + drag exponencial (técnica focal).

La predicción se evalúa en horizontes de 1, 3 y 7 días, con segmentación explícita por nivel de actividad solar usando el índice F10.7.

### Las tres hipótesis falsables (textuales, no modificar sin razón fuerte)

- **H1 (modesta):** En condiciones de actividad solar nominal (F10.7 < 120 sfu), la PINN no supera a SGP4 en error along-track medio para horizontes de 1 a 7 días. *Se admite explícitamente que SGP4, optimizado durante décadas, es difícil de superar en su zona de comodidad.*

- **H2 (apuesta del trabajo):** En ventanas de alta actividad solar (F10.7 > 150 sfu), la PINN reduce el error along-track medio en al menos un 15% respecto a SGP4 con significancia p < 0,05 (Wilcoxon pareado).

- **H3 (control):** El MLP sin término físico tiene desempeño inferior tanto a SGP4 como a la PINN en todas las condiciones, validando que cualquier ventaja de la PINN proviene del componente físico, no de la capacidad expresiva de la red.

### Por qué estas hipótesis están bien planteadas

Son falsables, medibles, modestas y cualquier resultado (confirmación, refutación o resultado parcial) es publicable como TFM Tipo 3. **No asumir resultados antes de medirlos. La honestidad metodológica es prioridad sobre cualquier expectativa.**

---

## 3. Parámetros confirmados de SAOCOM-1A

Verificados al momento de iniciar el proyecto vía CelesTrak y fuentes públicas:

| Parámetro | Valor |
|-----------|-------|
| NORAD ID | 43641 |
| Designación internacional | 2018-076A |
| Operador | CONAE (Argentina) |
| Constructor | INVAP S.E. |
| Lanzamiento | 8 de octubre de 2018, Falcon 9 desde Vandenberg |
| Régimen orbital | LEO heliosíncrono circular retrógrado |
| Altitud media | 634,56 km |
| Inclinación | 97,89° |
| Estado | operacional |

**No hardcodear estos valores en el código.** Siempre que sea posible, leerlos de los TLEs descargados o de un archivo de configuración versionado.

---

## 4. Fuentes de datos (todas públicas, gratuitas, sin convenios)

| Fuente | Contenido | URL | Acceso |
|--------|-----------|-----|--------|
| CelesTrak — current GP element sets | TLEs actuales SAOCOM-1A | celestrak.org/NORAD/elements/ | Anónimo |
| space-track.org — GP_History API | Histórico completo de TLEs (~18 meses para este TFM) | space-track.org/documentation | Registro gratuito |
| CelesTrak SpaceWeather | F10.7 y Ap | celestrak.org/SpaceData/ | Anónimo |
| EGM96 / EGM2008 (NASA GSFC) | Coeficientes del campo gravitatorio terrestre | cddis.nasa.gov/926/egm96/ | Público |
| Librería `sgp4` (Python) | Implementación oficial de Vallado | `pip install sgp4` | PyPI |

**Decisión consciente:** no se solicitarán datos a CONAE/INVAP para evitar dependencias administrativas con plazos inciertos. La propuesta y el trabajo son íntegramente reproducibles con datos públicos.

### Volumetría esperada

- TLEs históricos de 18 meses: 300-500 elsets, < 1 MB.
- Propagaciones de verdad de referencia (RK45 de alta fidelidad): pocos cientos de MB.
- Total en disco: < 2 GB. No requiere cloud.

---

## 5. Metodología experimental

### Métricas (idénticas para los tres modelos)

- **Error along-track** (km) — adelante/atrás en la dirección de movimiento. *Métrica principal.*
- **Error cross-track** (km) — lateral a la dirección de movimiento.
- **Error radial** (km) — vertical respecto al centro terrestre.

Estas son las direcciones estándar del marco RIC/RSW en la industria de space situational awareness.

### Protocolo estadístico

- **30 ventanas temporales** por escenario.
- **Bootstrap** para intervalos de confianza al 95%.
- **Wilcoxon pareado** con corrección de Bonferroni para múltiples comparaciones.
- **Segmentación por actividad solar**: F10.7 < 120 sfu (baja), 120-150 (media), > 150 (alta).

### Ablations obligatorios

- Sensibilidad al peso λ del término físico de la PINN ({0,01, 0,1, 1, 10, 100}).
- Sensibilidad al volumen de datos (25%, 50%, 100% de TLEs disponibles).
- Robustez a horizonte de predicción (1, 3, 7 días).

---

## 6. Stack técnico

| Componente | Herramienta |
|------------|-------------|
| Lenguaje | Python 3.11+ |
| Deep learning | PyTorch 2.x |
| PINNs | DeepXDE (preferido sobre implementación cruda en PyTorch) |
| Astrodinámica | SpiceyPy, Poliastro (validación independiente) |
| Propagador clásico | `sgp4` (Vallado, vía pip) |
| Estadística | SciPy (Wilcoxon, bootstrap) |
| Visualización | matplotlib, seaborn |
| Datos | pandas, polars para datasets más grandes |
| Reproducibilidad | Git + DVC, Weights & Biases, Hydra |
| Hardware previsto | RTX 4060 Ti 8 GB (suficiente para los tamaños implicados) |

**Sobre DeepXDE:** la inestabilidad de entrenamiento de PINNs está documentada (Wang, Yu, Perdikaris 2022). Usar DeepXDE reduce significativamente el costo de implementación frente a una versión cruda en PyTorch porque ya incluye técnicas como NTK weighting, hard constraints y curriculum learning sobre puntos de colocación.

---

## 7. Estructura del repositorio

```
tfm-saocom-pinn/
├── README.md                       # Visión general pública
├── CLAUDE.md                       # Este archivo (contexto persistente)
├── docs/
│   ├── propuesta-TFM-v4-SAOCOM.docx   # Propuesta presentada a UNIR
│   ├── guia-UNIR-TFE.pdf              # Guía oficial del TFE
│   └── entregas/                      # F1, F2, F3, predepósito
├── data/
│   ├── raw/                        # TLEs crudos, F10.7, etc (NO commitear a git)
│   ├── processed/                  # Datasets procesados (gestionar con DVC)
│   └── external/                   # EGM96, kernels SPICE
├── notebooks/
│   ├── 01-eda-tles-saocom.ipynb            # EDA inicial (próximo paso)
│   ├── 02-baseline-sgp4.ipynb              # Baseline industrial
│   ├── 03-baseline-mlp.ipynb               # Control data-driven
│   ├── 04-pinn-implementation.ipynb        # PINN
│   ├── 05-experiments-comparison.ipynb     # Resultados
│   └── 06-statistical-analysis.ipynb       # Wilcoxon, bootstrap
├── src/
│   └── tfm/                        # Código Python reutilizable
│       ├── data/                   # Descarga, parseo, splits
│       ├── models/                 # SGP4 wrapper, MLP, PINN
│       ├── physics/                # J2, drag, ecuaciones dinámicas
│       ├── eval/                   # Métricas RIC/RSW, tests estadísticos
│       └── viz/                    # Plots reutilizables
├── tests/                          # pytest
├── pyproject.toml                  # Dependencias y metadata
├── .gitignore                      # Ver sección 11
└── .env.example                    # Plantilla de credenciales space-track
```

---

## 8. Plan de trabajo alineado a la Guía UNIR §4.4

UNIR exige tres entregas parciales + predepósito durante la Fase 2. El plan asume ~15 h semanales con la carga laboral actual del autor (Sandinas, 30+ h/semana). Es ambicioso; reducir alcance si en F1 hay retraso.

| Entrega UNIR | Mes(es) | Hitos técnicos | Notebook(s) asociado(s) |
|--------------|---------|----------------|-------------------------|
| **Primera entrega** | 1-2 | Revisión bibliográfica, descarga TLEs y F10.7, EDA, setup del entorno | `01-eda-tles-saocom.ipynb` |
| **Segunda entrega** | 3-5 | Baselines reproducidos (SGP4, MLP), primera PINN entrenando, métricas preliminares | `02-baseline-sgp4`, `03-baseline-mlp`, `04-pinn-implementation` |
| **Tercera entrega** | 6-7 | Experimentos completos (30 semillas × ablations), tests estadísticos, conclusiones | `05-experiments-comparison`, `06-statistical-analysis` |
| **Predepósito** | 8-9 | Ajustes formales, citación, formato UNIR, defensa | Memoria final |

---

## 9. Próximo paso inmediato

**Primer notebook a construir: `notebooks/01-eda-tles-saocom.ipynb`**

Objetivos del notebook:

1. **Descargar TLEs históricos** de SAOCOM-1A desde space-track.org (rango: últimos 18 meses).
2. **Parsear** con la librería `sgp4` y convertir a un DataFrame con columnas: epoch, semi-eje mayor, excentricidad, inclinación, RAAN, argumento del perigeo, anomalía media, mean motion, B*, etc.
3. **Descargar el histórico de F10.7 y Ap** de CelesTrak SpaceWeather para el mismo período.
4. **Visualizaciones obligatorias en el EDA:**
   - Evolución temporal del semi-eje mayor (debería ver decaimiento por drag + saltos por maniobras).
   - Histograma de Δt entre TLEs consecutivos (validar densidad de muestreo).
   - F10.7 superpuesto al período cubierto, marcando umbrales 120 y 150 sfu.
   - Identificación visual de maniobras (saltos discontinuos en semi-eje mayor).
5. **Decisiones de filtrado** a documentar al final del notebook: cuántos TLEs hay por nivel de actividad solar (ese conteo determina si H2 es viable empíricamente o si el período cubierto tiene pocos eventos solares útiles).

**Salida esperada del notebook:** un archivo CSV procesado en `data/processed/tles_saocom_18m.csv` y `data/processed/spaceweather_18m.csv`, más figuras en `notebooks/figures/01-eda/`.

---

## 10. Restricciones y reglas operativas

### Sobre uso de IA (importante por Guía UNIR §4.4 página 22)

UNIR **desaconseja completamente** el uso de herramientas de IA para la elaboración del trabajo. Si se usa (caso de Claude Code), el director debe validar el uso y debe quedar **explícitamente documentado** en la memoria con citación según las normas del manual de IA de UNIR. Un uso no declarado puede provocar la **no autorización del depósito** y pérdida de la convocatoria.

**Implicancia operativa para Claude Code:**

- **Toda generación de código** producida con asistencia de Claude Code debe quedar registrada en un archivo `docs/ai-usage-log.md` con: fecha, propósito, archivo afectado, descripción del aporte.
- **La memoria final del TFM debe redactarla el autor**, no Claude. Claude puede ayudar a revisar, sugerir reordenamientos, o discutir ideas, pero la redacción del documento de TFE es responsabilidad del autor.
- **El código sí puede ser asistido**, pero el autor debe entender cada línea que se commitea. Si Claude propone algo que el autor no entiende, pedir explicación antes de commitear.

### Sobre originalidad

Cada entrega a UNIR se pasa por herramienta de detección de plagio. El código del repositorio no entra en esa revisión, pero la memoria sí. La memoria debe ser íntegramente original; cualquier fuente parafraseada o citada debe estar correctamente referenciada.

### Sobre rigor científico

- **No reportar métricas sin intervalos de confianza.** Una métrica sin IC es sospechosa.
- **No declarar que un método "gana" sin test estadístico.** Diferencias visuales en gráficos no son evidencia.
- **Reportar resultados negativos con la misma rigurosidad que los positivos.** Si la PINN no gana, es un hallazgo válido.
- **Sembrar todas las semillas** (numpy, torch, random) al inicio de cada experimento y registrarlas en los logs de W&B.

---

## 11. Configuración inicial del repo

### .gitignore mínimo

```gitignore
# Datos crudos y procesados (gestionar con DVC)
data/raw/
data/processed/
data/external/

# Modelos entrenados
models/
*.pt
*.pth
*.ckpt

# Notebooks - outputs no commiteables
notebooks/figures/

# Credenciales
.env
credentials.json

# Caches Python
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Entornos virtuales
.venv/
venv/

# Sistema operativo
.DS_Store

# IDEs
.vscode/
.idea/

# Weights & Biases
wandb/
```

### .env.example

```bash
SPACETRACK_USERNAME=tu_email@example.com
SPACETRACK_PASSWORD=tu_password
WANDB_API_KEY=tu_api_key
```

### pyproject.toml — dependencias iniciales

```toml
[project]
name = "tfm-saocom-pinn"
version = "0.1.0"
description = "TFM: PINNs vs SGP4 para predicción orbital de SAOCOM-1A"
requires-python = ">=3.11"
dependencies = [
    "numpy>=1.26",
    "pandas>=2.1",
    "scipy>=1.11",
    "matplotlib>=3.8",
    "seaborn>=0.13",
    "torch>=2.2",
    "deepxde>=1.11",
    "sgp4>=2.23",
    "spiceypy>=6.0",
    "poliastro>=0.17",
    "requests>=2.31",
    "python-dotenv>=1.0",
    "tqdm>=4.66",
    "jupyterlab>=4.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4",
    "ruff>=0.1",
    "mypy>=1.7",
    "wandb>=0.16",
    "dvc>=3.30",
    "hydra-core>=1.3",
]
```

---

## 12. Estilo de código y convenciones

- **Python**: PEP 8 + ruff como linter. `ruff check . --fix` antes de commit.
- **Type hints obligatorios** en funciones públicas de `src/tfm/`.
- **Docstrings estilo NumPy** en funciones públicas.
- **Tests pytest** para todo módulo en `src/tfm/`. Cobertura objetivo: >70%.
- **Commits**: mensajes claros, en español, prefijados con `feat:`, `fix:`, `docs:`, `exp:`, `chore:` según convencional commits.
- **Notebooks**: limpiar outputs antes de commit (configurar `nbstripout`).

---

## 13. Sobre tutorías y feedback externo

- **Director UNIR**: asignado al cerrar Fase 1. Es el canal oficial. Sus correcciones aplican siempre en la entrega siguiente.
- **Contacto técnico en INVAP**: ya identificado. Se le solicitó lectura crítica informal de la propuesta. **No es tutor, no compromete a INVAP institucionalmente, no se le piden datos confidenciales.** Solo feedback técnico sobre suposiciones físicas. Si aporta observaciones, agradecer y mencionarlo al director sin sobredimensionar el aporte.

---

## 14. Referencias bibliográficas críticas (lectura prioritaria en F1)

### Sobre PINNs (fundacionales)
- Raissi, Perdikaris, Karniadakis (2019). *Physics-informed neural networks.* J. Comp. Physics 378, 686-707.
- Wang, Yu, Perdikaris (2022). *When and why PINNs fail to train.* J. Comp. Physics 449. **Lectura obligatoria antes de implementar la PINN.**
- Lu et al. (2021). *DeepXDE.* SIAM Review 63(1).

### Sobre PINNs en orbit determination
- Scorsoglio, Ghilardi, Furfaro (2023). *A Physics-Informed Neural Network Approach to Orbit Determination.* J. Astronaut. Sci. 70(4). **Referencia metodológica principal.**
- Varey et al. (2024). *PINNs for Satellite State Estimation.* arXiv:2403.19736.

### Sobre SGP4 y mecánica orbital
- Vallado (2013). *Fundamentals of Astrodynamics and Applications,* 4ª ed. Microcosm Press. **Referencia canónica.**
- Hoots, Roehrich (1980). *Spacetrack Report #3.* Especificación original de SGP4.

---

## 15. Cómo trabajar con Claude Code en este repo

### Al iniciar cada sesión

1. **Leer este archivo completo.**
2. **Verificar el estado del repo** con `git status` y revisar últimos commits.
3. **Confirmar con el usuario** qué notebook/módulo se va a trabajar antes de hacer cambios mayores.

### Durante el trabajo

- **Preferir cambios pequeños y verificables** sobre refactors grandes.
- **Ejecutar tests** después de modificar `src/tfm/`.
- **No introducir dependencias nuevas** sin discutirlo (ya hay un stack definido).
- **Documentar en `docs/ai-usage-log.md`** los aportes significativos por sesión.

### Al cerrar cada sesión

- **Resumir lo hecho** y proponer el siguiente paso natural.
- **Verificar que el repo queda en estado funcional** (tests pasan, notebooks ejecutan).
- **Sugerir commit** con mensaje descriptivo si hay cambios sin commitear.

---

## 16. Hallazgos empíricos — primera descarga de datos (2026-05-17)

> Sección de **bitácora**: contrasta lo planeado en §1–§15 (cierre de Fase 1, propuesta presentada a UNIR) con lo medido empíricamente al ejecutar la primera descarga de datos públicos. Sirve como auditoría: cualquier tutor o lector reproduce los scripts en `scripts/` y obtiene los mismos números. Futuras descargas o validaciones se agregan como §16.6, §16.7, etc., sin tocar §1–§15.

### 16.1 Parámetros orbitales: diseño/lanzamiento vs catálogo actual

Calculados como promedio sobre los **2.244 elsets** descargados (ventana 2024-11-23 → 2026-05-16).

| Parámetro | §3 (diseño/lanzamiento 2018) | Empírico (2024-2026) | Δ | Interpretación |
|---|---|---|---|---|
| Inclinación | 97,89° | 97,888° | ≈ 0 | SSO confirmado |
| Excentricidad | (no especificado) | 0,000141 | — | órbita cuasi-circular (e < 10⁻⁴) |
| Semi-eje mayor | (≈ 7.012,7 km implícito) | 7.000,67 km | −12,03 km | decaimiento por drag desde 2018 |
| **Altitud media** | **634,56 km** | **622,53 km** | **−12,03 km** | **6,5 años de drag acumulado** |
| Mean motion | (≈ 14,79 rev/día implícito) | 14,8216 rev/día | +0,03 | consistente con altitud menor |
| B* (primer elset) | — | 1,71 × 10⁻⁴ | — | drag medible, magnitud típica LEO ~620 km |

**Implicancia:** la regla "no hardcodear estos valores" de §3 queda **empíricamente justificada**. La altitud diseñada se degradó ~12 km en 6,5 años, ≈ 1,8 km/año promedio. Cualquier modelo del TFM debe leer parámetros de los TLEs descargados, nunca de la propuesta.

### 16.2 Volumetría: estimada vs real

| Recurso | §4 (estimado) | Empírico | Δ |
|---|---|---|---|
| TLEs históricos 18 meses | 300-500 elsets | **2.244 elsets** | **×4-7 sobre el límite alto** |
| Tamaño `.3le` | < 1 MB | 342 KB | dentro |
| Tamaño `.json` | (no estimado) | 3,0 MB | dentro |
| Densidad (TLEs/día) | (típica LEO: 1-2) | **4,16** | **×2-4 sobre típico** |
| Δt mediana entre TLEs | (no estimado) | 4,86 h | denso (re-fit cada ~5 h) |
| Gaps > 24h | (no estimado) | 18 en 539 días | máx 60 h (2,5 días) |
| F10.7/Ap (CelesTrak) | (parte del < 2 GB total) | 240 KB | dentro |

**Implicancia metodológica positiva:** mayor densidad significa **más ventanas de entrenamiento/validación independientes** y mejor resolución temporal para detectar maniobras. La hipótesis H2 (Wilcoxon pareado, n ≥ 30 ventanas) tiene **margen de potencia estadística mucho mayor del previsto** — podemos exigir más ventanas o stratificar mejor por F10.7 sin riesgo de underpowering.

### 16.3 Cobertura de F10.7 en la ventana del TFM (información nueva no presente en §5)

§5 define los umbrales solar bajo/medio/alto. Solo después de descargar pudimos confirmar la **distribución real** en la ventana de 18 meses, filtrando `F10.7_DATA_TYPE == 'OBS'` (excluyendo predicciones forward-looking que el CSV de CelesTrak incluye hasta 2041):

| Bin solar | Umbral F10.7 | Días en ventana | % | Suficiente para hipótesis? |
|---|---|---|---|---|
| Bajo | < 120 sfu | 91 | 16,7% | sí, n=91 → suficiente para H1 |
| Medio | 120-150 sfu | 182 | 33,5% | (contexto, no es hipótesis directa) |
| Alto | > 150 sfu | **271** | **49,8%** | **sí, abundante para H2** |

**Implicancia:** la ventana coincide con el **pico del Ciclo Solar 25** (~2024-2026). H2 (la apuesta principal del trabajo) tiene cobertura privilegiada — el cronograma fue afortunado, no un riesgo a mitigar.

### 16.4 Preguntas abiertas detectadas en la descarga

| # | Hallazgo | Acción propuesta | Bloqueante? |
|---|---|---|---|
| 1 | F10.7_OBS máx = 400,7 sfu (récord histórico ≈ 380 sfu, ciclo 19) | Verificar si es el Gannon Storm (8-10 mayo 2024, G5) o outlier del catálogo | No, baja prioridad |
| 2 | Altitud −12 km vs propuesta | Documentar en memoria F2 como validación cualitativa del drag | No, redacción F2 |
| 3 | Densidad 4,16 TLEs/día (>> típico) | Considerar submuestreo para algunos ablations (no usar 100% siempre) | No, decisión de diseño experimental |
| 4 | 18 gaps > 24h, máx 60h | Marcar candidatos a maniobras + revisar saltos de semi-eje mayor en notebook 01 | **Sí**, parte de la decisión de filtrado de §9 ítem 5 |
| 5 | Ciclo solar 25 en pico | Citar SWPC/NOAA en memoria para justificar elección de ventana | No, redacción F1 |

### 16.5 Estado de §9 (próximo paso inmediato planteado en la propuesta)

§9 marcaba como próximo paso construir `notebooks/01-eda-tles-saocom.ipynb` con 5 objetivos. Estado real al 2026-05-17:

| Objetivo §9 | Estado | Artefacto |
|---|---|---|
| 1. Descargar TLEs históricos (18m) | ✓ hecho | `scripts/download_tles_spacetrack.py` → `data/raw/tles/saocom1a_2024-11-23_2026-05-16.{3le,json}` |
| 2. Parsear con `sgp4` y armar DataFrame | parcial — JSON ya pre-parseado por Space-Track; falta integración con `sgp4.Satrec` para propagación | pendiente en notebook |
| 3. Descargar F10.7/Ap | ✓ hecho | `scripts/download_spaceweather.py` → `data/raw/spaceweather/SW-Last5Years.csv` |
| 4. Visualizaciones obligatorias del EDA | pendiente | notebook 01 todavía no creado |
| 5. Decisiones de filtrado documentadas | pendiente | ligado al ítem 4 de §16.4 (detección de maniobras) |

**Próximo paso real para la siguiente sesión:** construir `notebooks/01-eda-tles-saocom.ipynb` con las 4 visualizaciones de §9.4 y resolver el ítem 4 de §16.4 (detección visual de maniobras vía saltos en semi-eje mayor).

---

*Última actualización: 2026-05-17 (post-descarga inicial de datos — ver §16). Mantener este archivo sincronizado con las decisiones tomadas durante el desarrollo.*