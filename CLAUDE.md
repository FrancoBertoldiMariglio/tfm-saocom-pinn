# CLAUDE.md — Contexto del proyecto TFM

> **Lectura obligatoria al inicio de cada sesión.** Este archivo captura todas las decisiones de diseño, restricciones y el estado actual del proyecto. Si una instrucción de usuario contradice algo establecido acá, pedir aclaración antes de proceder.
>
> **Antes de escribir una sola cifra en la memoria, leer §19 (reglas anti-error) y §16.6
> (valores vigentes).** Son las dos secciones que evitan repetir errores que este proyecto ya
> cometió: números de una ventana de datos vieja presentados como actuales, inferencias
> causales sacadas de comparar dos cifras, y citas de segunda mano sin declarar.

---

## 1. Identidad del proyecto

**Nombre:** `tfm-saocom-pinn`
**Autor:** Franco Bertoldi Mariglio
**Programa:** Máster Universitario en Inteligencia Artificial — Universidad Internacional de La Rioja (UNIR)
**Tipo de trabajo:** **Comparativa de soluciones.** La tipología es lo que vale; el número difiere según el documento (la Guía §3.2 la numera como Tipo 3, la programación semanal como Tipo 4). Al citar la tipología en la memoria, escribir «comparativa de soluciones» sin número.
**Líneas de trabajo (Guía UNIR §3.3):** Línea 3 (Aprendizaje automático) y Línea 4 (Aprendizaje profundo)
**Modalidad:** Individual

**Título provisional (13 palabras, dentro del límite UNIR de 12-15):**
> *PINNs frente a SGP4 para predicción orbital de SAOCOM-1A bajo actividad solar variable*

---

## 2. Pregunta de investigación y caso de estudio

El proyecto compara empíricamente **cuatro** soluciones para predecir la órbita futura del satélite argentino **SAOCOM-1A** (NORAD ID 43641, CONAE/INVAP) a partir de datos públicos de catálogo:

1. **SGP4** — propagador analítico estándar de la industria (baseline). Se evalúa además su variante diferenciable **dSGP4** para comparar costo sobre el mismo hardware; en precisión debe ser equivalente al SGP4 de referencia *(verificar)*.
2. **Ajuste por lotes + propagador numérico** — método clásico al estilo Levit y Marshall (2011): mínimos cuadrados sobre TLEs como pseudo-observaciones y propagación numérica hacia adelante. **Baseline fuerte, incorporado el 2026-09-15** (ver §18.7). Es el estado del arte no-ML y el que realmente hay que superar.
3. **MLP puro** — red neuronal multicapa sin componente físico (control experimental).
4. **PINN** — red con pérdida que combina datos y residuo de las ecuaciones de movimiento perturbadas por J2 + drag exponencial (técnica focal).

La predicción se evalúa en horizontes de 1, 3 y 7 días, con segmentación explícita por nivel de actividad solar usando el índice F10.7.

### Las tres hipótesis falsables (textuales, no modificar sin razón fuerte)

> **Reformuladas el 2026-10-04.** Pasan de medir un margen de mejora a medir una
> **interacción**. Motivo: superar a SGP4 ya está publicado y con márgenes mucho mayores
> (Levit y Marshall, 2011, ~10×), así que un umbral de mejora frente a SGP4 produce una
> hipótesis que puede confirmarse sin aportar nada. Lo no respondido es si la ventaja
> **depende del régimen solar**. Ver §18.10 para el detalle de la decisión.

- **H1 (línea de base):** En actividad solar baja (F10.7 < 120 sfu), la PINN **no presenta ventaja** sobre SGP4 en error along-track medio para horizontes de 1 a 7 días. *Se admite que SGP4, ajustado durante décadas contra el catálogo real, es difícil de superar en su zona de comodidad.*

- **H2 (apuesta del trabajo):** **La ventaja de la PINN sobre SGP4 en error along-track depende del régimen de actividad solar:** la diferencia media de error entre ambos métodos es mayor en ventanas de actividad alta (> 150 sfu) que en ventanas de actividad baja (< 120 sfu), con significancia estadística. **Lo que se contrasta es una diferencia entre diferencias, no un margen.**

- **H3 (control):** El MLP sin término físico **no reproduce esa dependencia**: su desempeño relativo a SGP4 no mejora al aumentar la actividad solar. Si la reprodujera, la ventaja de la PINN no podría atribuirse al residuo físico sino a la capacidad expresiva de la red.

> **Actualización 2026-10-04.** El umbral del 15% de H2 **se eliminó**: carecía de
> justificación estadística y medía una magnitud que no es la que interesa. El tamaño de
> efecto mínimo se fijará por análisis de potencia sobre resultados preliminares. Ver §18.10.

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

> **Actualizado 2026-09-15 (opción E).** La ventana ya **no** es de 18 meses: se descarga la
> **vida completa** de SAOCOM-1A (2018-10-08 en adelante), **10.313 elsets únicos en 2.899 días**,
> 15,3 MB. El recorte a 18 meses era una decisión de alcance que dejaba el bin de actividad solar
> baja con 5 ventanas limpias a 7 días de horizonte; con la vida completa son 155. Clima espacial:
> `SW-All.csv` (desde 1957) en vez de `SW-Last5Years.csv`. Ver `docs/hallazgo-maniobras.md` §8.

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

> **Consecuencia de reformular H2 como interacción (2026-10-04).** El estadístico primario ya
> no es la diferencia pareada PINN−SGP4 dentro de un bin, sino **el contraste de esa diferencia
> entre el bin alto y el bin bajo**. En la práctica: calcular `d_i = error_SGP4(i) −
> error_PINN(i)` por ventana, y contrastar si la distribución de `d` en actividad alta está
> desplazada respecto de la de actividad baja. Al ser dos grupos independientes de ventanas, no
> corresponde Wilcoxon pareado para ese contraste sino su versión de muestras independientes, o
> un bootstrap por bloques que respete la autocorrelación medida (ver §18.9 y
> `docs/hallazgo-maniobras.md` §5). **Definir esto antes de correr experimentos.**
>
> Las 30 ventanas por escenario siguen siendo una regla de pulgar sin cálculo detrás. Sustituir
> por análisis de potencia cuando haya estimaciones preliminares de varianza.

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
| Astrodinámica | **astropy** (marcos de referencia y tiempo: TEME↔GCRS, ITRS↔GCRS) + **scipy** (integración y mínimos cuadrados). *Decidido 2026-09-15.* ⚠️ **Poliastro fue archivado el 14-oct-2023 y queda fuera del stack**; su sucesor `hapsira` no aporta estimador por lotes. SpiceyPy solo si se necesitan efemérides planetarias (no hace falta para C-fair). |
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
├── Plantilla LATEX TFE TFM UNIR/   # Plantilla oficial UNIR — NO MODIFICAR (referencia)
├── memoria/                        # Documento de trabajo del TFM (ver §17)
│   ├── memoria.tex                 # Fuente LaTeX de la memoria
│   ├── bibliografia.bib            # Referencias BibTeX (APA 7 vía apacite)
│   ├── estilo_unir-1.sty           # Copia del estilo oficial
│   └── logo_unir.pdf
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

- **Toda generación de código** producida con asistencia de Claude Code debe quedar registrada en un archivo `docs/logs/ai-usage-log.md` con: fecha, propósito, archivo afectado, descripción del aporte.
- **La redacción de la memoria SÍ puede asistirse con Claude** (criterio validado por el director en reunión de seguimiento, 2026-09-15). El director habilitó expresamente el uso de IA para acelerar tipeo, ortografía, estilo y redacción. Esto sustituye la regla anterior de este archivo, que reservaba toda la prosa al autor.
- **La única línea roja es la alucinación.** Claude no inventa datos, cifras, resultados, autores, años, DOIs, páginas ni afirmaciones sobre lo que dice una fuente. Todo lo que se afirme debe ser verificable contra una fuente abierta y leída, o contra una medición propia del TFM. Ante la duda: no escribirlo, y marcarlo como hueco pendiente. Ver §17.6 y §17.7.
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
- Scorsoglio, Ghilardi, Furfaro (2023). *A Physic-Informed Neural Network Approach to Orbit Determination.* J. Astronaut. Sci. 70(4), art. 25. DOI 10.1007/s40295-023-00392-w. *(Título verificado: dice «Physic-Informed», sin «s», así en el original.)* **Ya no es la referencia metodológica principal** — usa Extreme Learning Machines, resuelve determinación y no predicción, y apunta a cislunar, no a LEO con drag. Ver ficha 4.3 en `memoria/estado-del-arte-fichas.md`.
- Mahmud, Jiang, Liu, Zhou, Xu (2026). *Physics-informed neural network for predicting orbital parameters of LEO satellites using two line element dataset.* Adv. Space Res. 77(11), 11110-11128. **Antecedente más cercano al planteo del TFM: PINN + solo TLEs + LEO casi circular.** Lectura obligatoria.
- Acciarini, Baydin, Izzo (2025). *Closing the gap between SGP4 and high-precision propagation via differentiable programming.* Acta Astronautica 226, 694-701. **ML-dSGP4: el competidor metodológico más fuerte sobre el baseline.**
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
- **Documentar en `docs/logs/ai-usage-log.md`** los aportes significativos por sesión.

### Al cerrar cada sesión

- **Resumir lo hecho** y proponer el siguiente paso natural.
- **Verificar que el repo queda en estado funcional** (tests pasan, notebooks ejecutan).
- **Sugerir commit** con mensaje descriptivo si hay cambios sin commitear.

---

## 16. Hallazgos empíricos — primera descarga de datos (2026-05-17)

> ## ⛔ NÚMEROS SUPERADOS — leer §16.6 antes de usar cualquier cifra de esta sección
>
> Todo §16.1–§16.5 se midió sobre una ventana de **539 días (2.244 elsets)** que **ya no es
> la del proyecto**. La ventana vigente es la **vida completa del satélite: 2.899 días y
> 10.313 elsets**. Las cifras de abajo se conservan como registro histórico de lo que se
> creyó en mayo de 2026, **no como dato citable**.
>
> **Los valores vigentes están en §16.6. Cualquier cosa que se escriba en la memoria sale
> de ahí.**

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

**Implicancia:** la regla "no hardcodear estos valores" de §3 queda **empíricamente
justificada**. Cualquier modelo del TFM debe leer parámetros de los TLEs descargados, nunca
de la propuesta.

> **⚠️ CORRECCIÓN (2026-10-04).** Esta sección concluía que «la altitud diseñada se degradó
> ~12 km en 6,5 años, ≈ 1,8 km/año». **Eso era una inferencia, no una medición, y es falsa.**
> Al descargar la vida completa se ve que el **primer** elset de octubre de 2018 ya sitúa al
> satélite en 620,54 km, y el último de septiembre de 2026 en 622,56 km: la altitud **no
> bajó, subió 2 km**. La diferencia con los 634,56 km de diseño existe desde el primer
> elemento y responde a otra definición de «altitud media», no a decaimiento acumulado.
>
> La inferencia se escribió acá, se dio por buena y **llegó hasta un párrafo de la memoria**,
> donde afirmaba una relación causal que los datos no sostienen. Es el caso que motiva la
> regla R3 de §19.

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
| 1 | F10.7_OBS máx = 400,7 sfu (récord histórico ≈ 380 sfu, ciclo 19) | **RESUELTO 2026-09-15: no es el Gannon Storm.** Medido sobre el CSV: el 400,7 es del 2024-07-30, fuera de la ventana de TLEs; durante Gannon (10-12 may 2024) F10.7 fue 213-233 sfu; el máximo dentro de la ventana es 316,5 sfu el 2025-08-30. Queda abierto si son outliers del catálogo → contrastar con NOAA/SWPC. Ver ficha 2.1 en `memoria/estado-del-arte-fichas.md` | No, baja prioridad |
| 2 | Altitud −12 km vs propuesta | Documentar en memoria F2 como validación cualitativa del drag | No, redacción F2 |
| 3 | Densidad 4,16 TLEs/día (>> típico) | Considerar submuestreo para algunos ablations (no usar 100% siempre) | No, decisión de diseño experimental |
| 4 | 18 gaps > 24h, máx 60h | **RESUELTO 2026-09-15.** `scripts/detectar_maniobras.py`: **52 maniobras** en 539 días (1 cada 10,4 d). Balance de control cierra exacto (+3.366 m por maniobras, −3.357 m por deriva, neto +9 m = cambio observado). **Consecuencia grave: a 7 días de horizonte solo quedan 34 ventanas independientes limpias (bajo=5, medio=14, alto=15), muy por debajo de las 30 por escenario que exige §5.** Ver `docs/hallazgo-maniobras.md` | ~~Sí~~ resuelto, pero **abre una decisión sobre §5** |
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

### 16.6 ✅ VALORES VIGENTES — ventana completa (2026-10-04)

> **Esta es la única tabla de la que se copian cifras a la memoria.** Reproducible con
> `scripts/download_tles_spacetrack.py` (sin `--meses`, baja desde el lanzamiento) y
> `scripts/detectar_maniobras.py`. Si se vuelve a cambiar la ventana, se agrega §16.7 y
> **esta sección pasa a estar superada**, igual que §16.1–§16.5.

**Ventana:** 2018-10-08 → 2026-09-15 · **2.899 días** · **10.313 elsets únicos** (15,3 MB).

| Parámetro | Valor medido | Nota |
|---|---|---|
| Inclinación | 97,888° | SSO confirmado |
| Excentricidad | 0,000153 | cuasi-circular |
| Semieje mayor (promedio) | 7.000,68 km | |
| Altitud (promedio) | 622,54 km | respecto del radio ecuatorial |
| **Altitud al inicio / al final** | **620,54 → 622,56 km** | **sube 2 km: no hay decaimiento neto** |
| Rango del semieje mayor | 4.607 m | banda de control |
| Movimiento medio | 14,8215 rev/día | |
| B\* (mediana) | 3,98 × 10⁻⁵ | la media (6,11 × 10⁻⁵) está sesgada por outliers |
| Densidad de muestreo | 3,56 elsets/día · Δt mediana 6,48 h | la cadencia se densifica con los años |
| Huecos > 24 h | 94 · máximo 91 h | |

**Maniobras:** 193 en la ventana, una cada 15,0 días. Balance de control: +21.278 m por
maniobras, −19.255 m por deriva, neto **+2.023 m = cambio observado**. Cadencia correlacionada
con el ciclo solar: **r = +0,974** (una cada 73 días en mínimo, una cada 11 en máximo).

**Actividad solar** (días con F10.7 observado, de `SW-All.csv`):

| Régimen | Umbral | Días | % |
|---|---|---|---|
| Bajo | < 120 sfu | 1.493 | 51,6 % |
| Medio | 120–150 sfu | 550 | 19,0 % |
| Alto | > 150 sfu | 848 | 29,3 % |

**Ventanas de evaluación independientes y sin maniobra** (bajo/medio/alto):
1 día → 1.426/492/780 · 3 días → 431/129/214 · 7 días → 155/41/46. Los tres bins superan las
30 que exige §5 en los tres horizontes.

---

## 17. Ciclo de trabajo sobre la memoria LaTeX

> Sección operativa. Define cómo se construye el documento entregable. Todo lo que se escriba
> en `memoria/memoria.tex` pasa por este ciclo, sin excepciones.

### 17.1 Ubicación de los archivos y regla de la plantilla

| Ruta | Rol |
|---|---|
| `Plantilla LATEX TFE TFM UNIR/` | Plantilla oficial de UNIR. **Solo lectura.** Nunca se edita ni se compila desde acá. |
| `memoria/memoria.tex` | Documento de trabajo real del TFM. Todo el texto va acá. |
| `memoria/bibliografia.bib` | Única fuente de verdad de las referencias. |

Si UNIR publica una plantilla actualizada, se reemplaza la carpeta de plantilla y se migran a mano
los cambios de estilo a `memoria/`, nunca al revés.

### 17.2 Toolchain

La máquina tiene **solo `tectonic`** (`/opt/homebrew/bin/tectonic`). No hay pdflatex, xelatex,
latexmk ni bibtex sueltos. Tectonic resuelve paquetes y corre BibTeX internamente, así que una sola
invocación alcanza:

```bash
cd memoria && tectonic -X compile memoria.tex
```

Para diagnosticar errores de BibTeX o de TeX, agregar `--keep-logs --print`.

**Compilar siempre antes de dar un capítulo por terminado.** Un `.tex` que no compila no es trabajo
entregable, por bien redactado que esté.

### 17.3 Estructura de capítulos vigente

Se mantiene **la que trae la plantilla**, aunque no coincida exactamente con la que describe
`programacion.pdf` (que además está pensada para varias tipologías a la vez):

1. Introducción
2. Contexto y Estado del Arte
3. Identificación de Requisitos
4. Objetivos
5. Desarrollo del trabajo
6. Conclusiones y Trabajo Futuro

Decisión tomada el 2026-09-15: no reorganizar capítulos ahora. El trabajo en curso se concentra en
los capítulos 1 y 2. Si el director pide otra estructura, se replantea entonces.

### 17.4 Proporciones del documento

Según indicación del **director en reunión de seguimiento**, las proporciones aproximadas son:

| Bloque | Proporción del largo total |
|---|---|
| **Contexto y estado del arte (cap. 2)** | **40–50%** |
| Resto (introducción, requisitos, objetivos, desarrollo, conclusiones) | 50–60% |

Esto convierte al estado del arte en el capítulo más pesado del TFM y justifica tratarlo como una
revisión sistemática, no como un repaso bibliográfico breve.

### 17.5 Ciclo por sección — cinco pasos, en orden

Ninguna sección se da por cerrada sin haber pasado por los cinco:

1. **Buscar.** Búsqueda dirigida en fuentes académicas verificables (Google Scholar, arXiv, IEEE
   Xplore, journals). Se registra qué se buscó y con qué términos.
2. **Verificar.** Toda fuente se abre y se lee lo suficiente para confirmar que **dice lo que se le
   atribuye**. Rige la regla del `CLAUDE.md` global: fuente no verificable, fuente que no se cita.
   Nunca inventar DOIs, páginas ni años.
3. **Fichar.** La referencia se carga en `memoria/bibliografia.bib` con todos los campos que APA 7
   exige (autores, año, título, publicación, volumen, número, páginas, DOI/URL). Clave BibTeX con el
   patrón `apellido_año_palabraclave` (ej. `raissi_2019_pinn`).
4. **Redactar.** Redacción asistida por Claude sobre las fuentes ya fichadas en el paso 3. **Solo se
   escribe lo que tiene respaldo en una fuente verificada o en una medición propia del TFM.** Si una
   frase necesita un dato que nadie verificó, no se escribe: se deja un `\todo`-comentario marcando
   el hueco. Franco revisa y valida cada sección antes de darla por cerrada.
5. **Compilar y revisar.** `tectonic -X compile`, revisar que no queden `??` de referencias rotas ni
   citas huérfanas en la bibliografía.

### 17.6 Citación — APA 7, sin excepciones

- **Estilo:** APA 7 vía `\usepackage{apacite}` + `\bibliographystyle{apacite}`. Ya está en el
  preámbulo; no cambiar de estilo a mitad de camino.
- **Regla dura:** *ninguna afirmación sustantiva sin cita.* Todo dato, cifra, definición, resultado
  ajeno o estado de la técnica lleva su `\cite{}` o `\citeA{}`. Lo único que va sin cita es el aporte
  propio —la interpretación, la comparación, la crítica y los resultados medidos en este TFM—
  y en ese caso debe quedar explícito que es elaboración propia.
- **Comandos de `apacite` a usar:** `\cite{clave}` para cita entre paréntesis, `\citeA{clave}` para
  cita narrativa, `\citeyear{clave}` cuando el autor ya está en la frase.
- **Datos y figuras propias:** llevan nota «Elaboración propia» en el `\caption`, y las derivadas de
  terceros llevan «Adaptado de [cita]».

### 17.7 Originalidad y umbral de plagio

Cada entrega pasa por detector de plagio. **El objetivo es mantenerse por debajo del 10–15% de
coincidencia**, es decir: entre el 85% y el 90% del documento debe ser texto original de Franco,
con las fuentes externas integradas mediante paráfrasis citada y no mediante copia.

Consecuencias prácticas:

- **Nada de copiar y pegar** de papers, ni siquiera "para después reescribirlo". Se toma nota de la
  idea y se redacta de cero.
- **Cita textual solo cuando la formulación exacta importa**, entrecomillada, breve y con página.
  Un TFM con muchas citas textuales sube el porcentaje de coincidencia aunque estén bien citadas.
- **Paráfrasis real**, no sinonimia: reorganizar la idea en la estructura argumental propia.
- **Reparto de trabajo (ver §10):** Claude busca fuentes, las verifica, las ficha en BibTeX,
  propone esqueletos, **redacta prosa**, revisa coherencia y compila. Franco valida el contenido,
  corrige lo que no refleja su criterio y responde por el resultado. La prosa asistida no exime de
  entenderla: lo que no se pueda explicar sin el texto delante no sobrevive a la defensa oral.
- **La prosa generada no es lo que mide el detector de plagio.** El detector mide coincidencia con
  fuentes existentes, y texto redactado de cero no coincide con nada. El riesgo del umbral viene de
  copiar o parafrasear de más, no de asistir la redacción. Muchas herramientas sí reportan además un
  score separado de detección de IA: eso se cubre con la declaración de uso, no ocultándolo.
- **Declaración del uso de IA:** todo aporte de Claude Code sobre la memoria se asienta en
  `docs/logs/ai-usage-log.md` (fecha, propósito, archivo, descripción), y el uso se declara en la memoria
  según el manual de IA de UNIR. Ver §10.

### 17.8 Metadatos pendientes de la portada

`memoria/memoria.tex` tiene tres marcadores `PENDIENTE:` que hay que completar antes de cualquier
entrega formal:

| Campo | Estado |
|---|---|
| `\director{}` | pendiente — nombre y apellidos del director asignado |
| `\nombreciudad{}` | pendiente |
| `\date{}` | pendiente — fecha de depósito |

Buscar `PENDIENTE:` en el `.tex` para localizarlos.

---


---

## 18. Reposicionamiento del aporte tras el estado del arte (2026-09-15)

> Esta sección **no reemplaza** a §2: la pregunta de investigación y el caso de estudio siguen
> igual. Lo que cambia es **cómo se enuncia la contribución**, porque la revisión bibliográfica
> encontró trabajos publicados que ocupan parte del terreno que la propuesta daba por propio.
> Detalle y evidencia en `memoria/estado-del-arte-fichas.md`.

### 18.1 Los tres trabajos que obligan a reformular

| Trabajo | Qué ocupa | Qué deja libre |
|---|---|---|
| **Mahmud, Jiang, Liu, Zhou y Xu (2026)**, Adv. Space Res. 77(11):11110-11128 | PINN sobre **solo TLEs** en **LEO casi circular**. Exactamente el régimen de SAOCOM-1A. Baseline: LSTM. | No segmenta por actividad solar, no compara contra SGP4, no aplica tests estadísticos, no usa métricas RIC, n = 2 satélites. |
| **Levit y Marshall (2011)**, Adv. Space Res. 47(7):1107-1115 | Mejora de **~10× sobre SGP4** en órbitas **heliosíncronas**, validada contra ILRS, con método **clásico** (mínimos cuadrados + propagador numérico). | No segmenta por actividad solar. No discute costo computacional comparado. |
| **Acciarini, Baydin e Izzo (2025)**, Acta Astronautica 226:694-701 | **ML-dSGP4**: SGP4 diferenciable con redes acopladas, supera a SGP4 y a híbridos. | Es corrección de un propagador analítico, no imposición del residuo de las ecuaciones de movimiento. |

### 18.2 Lo que ya NO se puede presentar como aporte

Escribirlo así en la memoria sería incorrecto y el tribunal lo puede refutar con una cita:

- ❌ «Aplicar PINNs a predicción orbital de satélites LEO a partir de TLEs» → hecho por Mahmud et al. (2026).
- ❌ «Superar a SGP4 en predicción orbital» → hecho por Levit y Marshall (2011) con un margen mucho mayor, y por Acciarini et al. (2025).
- ❌ «Acoplar aprendizaje automático con física orbital» → hecho por todos los anteriores.

### 18.3 Lo que SÍ es aporte propio — nueva formulación de la contribución

El aporte del TFM es **metodológico y condicional**, no de invención de técnica:

> **Determinar bajo qué condiciones de actividad solar una PINN conserva ventaja sobre el
> propagador estándar de la industria, con validación estadística y en un caso de estudio no
> cubierto por la literatura.**

Sus cuatro componentes, cada uno trazable a un hueco documentado:

1. **Estratificación por actividad solar (F10.7).** Ningún trabajo del estado del arte segmenta
   resultados por nivel de actividad solar. Es el eje diferencial y el más defendible.
2. **Protocolo estadístico.** Wilcoxon pareado + bootstrap + Bonferroni. Mahmud et al. reportan
   mejoras porcentuales sin intervalos de confianza ni tests, con n = 2 satélites.
3. **Métricas RIC/RSW** en vez de error de posición agregado, que es lo que la industria de SDA
   usa y lo que permite interpretar físicamente el resultado.
4. **Caso de estudio SAOCOM-1A.** Satélite SAR argentino no estudiado en esta literatura. Aporte
   modesto pero real, y con sentido para el contexto local.

### 18.4 ~~El problema abierto de H2~~ — **RESUELTO el 2026-10-04, ver §18.10**

H2 pide **15% de reducción** de error along-track frente a SGP4. Levit y Marshall (2011) ya
consiguen **~10×** sobre SGP4 en órbitas SSO con un método clásico. **El umbral queda chico
frente a lo publicado** y, tal como está enunciado, H2 puede confirmarse y aun así no ser
impresionante.

Tres salidas, ninguna aplicada todavía porque la decisión es de Franco:

| Opción | Qué implica | Costo |
|---|---|---|
| **A. Reencuadre por costo** | Comparar **precisión a igual presupuesto computacional**. La PINN evalúa en tiempo casi constante; Levit y Marshall necesitan integración numérica y ajuste por lotes por objeto. H2 se mantiene pero se agrega la dimensión de costo. | Bajo. Instrumentar tiempos. |
| **B. Reencuadre por condiciones** | Mantener H2 y declarar explícitamente que la pregunta no es *si* se supera a SGP4 sino *dónde* la ventaja se sostiene. | Nulo. Solo redacción. |
| **C. Subir el baseline** | Agregar el método de Levit y Marshall como segundo baseline. Es el más riguroso y el más caro. | **Alto.** Propagador numérico + ajuste por lotes. |

**Recomendación:** A + B combinadas. C se menciona como trabajo futuro salvo que el director
lo pida.

### 18.5 ~~Pregunta abierta~~ Rol de Mahmud et al. (2026) — **resuelto, ver §18.7 ítem 1**

Queda sin resolver si ese trabajo se usa como:

- **(i) Punto de referencia conceptual** — se cita, se lo contrasta y se diferencia el aporte.
  Costo nulo. *Es lo que esta §18 asume.*
- **(ii) Cuarto modelo a reproducir e incluir en la comparativa** (PINN-LSTM como baseline extra).
  Costo alto: reimplementar su arquitectura. Cambiaría §2 y §5.

**Resuelto el 2026-09-15:** se adopta **(i)**, punto de referencia conceptual. Mahmud et al. no se reimplementa; se lo cita, se lo contrasta y se declara en qué el TFM lo mejora (evidencia estadística y foco en un caso concreto). Ver §18.7.

### 18.6 Dato primario que refuerza H2

Oltrogge y Ramrath (2014) miden, a 400 km de altitud, **1,121 km de error por incapacidad de
predecir el clima espacial** contra **850 m de error por usar TLEs en lugar de una órbita SP**.
Es decir: **el error por clima espacial supera al error del propio propagador.** Es el sostén
cuantitativo de la premisa de H2. **No transferir la cifra a SAOCOM-1A** (622 km, no 400 km).

### 18.7 Decisiones tomadas por Franco (2026-09-15)

| # | Tema | Decisión |
|---|---|---|
| 1 | **H3 y el solapamiento con Mahmud** | **Se mantiene.** El TFM se apoya en ese resultado y lo **mejora**: mayor evidencia estadística y foco en un satélite concreto. H3 se presenta como replicación reforzada, no como hallazgo nuevo. Redactarlo así explícitamente: reconocer el antecedente y declarar en qué se lo supera. |
| 2 | **Cadencia de reentrenamiento** | **Se adopta como cuarto eje del aporte.** Se responde empíricamente cruzando frecuencia de llegada de TLEs con los índices de radiación solar. Primeras mediciones en §18.9. |
| 3 | **Eje de costo computacional** | **Se acepta la limitación.** Se acota a SAOCOM-1A y se declara como tal: no se extrapola a escala de catálogo. Cualquier mención a cribado de conjunciones va como trabajo futuro, no como resultado. |
| 4 | **Opción C (segundo baseline)** | **C completo**, con los datos ya descargados. Se implementa el método de Levit y Marshall sobre los 2.244 elsets disponibles. Pasa a ser la solución 2 de §2. |

> **Riesgo de cronograma a vigilar.** La decisión 4 agrega un propagador numérico y un ajuste por
> mínimos cuadrados por lotes al alcance de §8, que ya era ambicioso con ~15 h semanales. Si en la
> segunda entrega hay retraso, **este es el primer componente a recortar** (degradándolo a C-lite:
> citar el resultado publicado de Levit y Marshall sin reimplementarlo).

### 18.8 El problema de la verdad de referencia — **crítico, resolver antes de implementar C**

Incorporar C completo crea un problema de **circularidad** que no existía antes:

> Si la verdad de referencia es *un propagador numérico ajustado a TLEs*, y la solución 2 es
> *un propagador numérico ajustado a TLEs*, entonces el método y la verdad son la misma máquina.
> La solución 2 ganaría por construcción y el resultado no significaría nada.

**Agravante:** §4 planteaba validar contra efemérides de precisión, pero **SAOCOM-1A no es un
objetivo del ILRS** (verificado el 2026-09-15 contra el listado de misiones vigentes del ILRS).
No hay telemetría láser disponible para este satélite.

#### Resolución propuesta — separar suavizado de predicción

| Rol | Qué TLEs usa | Naturaleza |
|---|---|---|
| **Verdad de referencia** | TLEs **anteriores y posteriores** a la ventana evaluada | suavizado *(smoothing)* — usa información del futuro |
| **Todos los métodos comparados** | **solo TLEs anteriores** a la época de predicción | predicción *(filtering)* — causal |

Así la solución 2 y la verdad comparten la maquinaria pero **no la información**, que es la
distinción que hace justa la comparación. Documentar esto explícitamente en metodología: es el
punto que un tribunal técnico va a atacar primero.

#### Verdad de referencia externa — **ALOS-4 evaluado y descartado; Sentinel-1A adoptado**

> **Historial de la decisión, a propósito.** El 2026-09-15 propuse ALOS-4 (NORAD 60182) como
> pista de validación por ser un análogo orbital casi exacto de SAOCOM-1A (628 km · 97,9° · SAR
> banda L), y se aceptó. **Al verificar la disponibilidad real de datos, la pista no se sostuvo.**
> Queda documentado para que la decisión se lea sobre evidencia.

**Por qué se descartó ALOS-4.** Consultado el inventario público de normal points del EUROLAS
Data Center (DGFI-TUM): solo **2 estaciones** (Tsukuba y Golosiiv), **~20 pases en 21 meses**,
todos los registros con estado `Warning`, y último pase 3 semanas atrás mientras el resto de las
misiones LEO rastreadas llegan al día. Con esa geometría no se descompone el error en RIC ni se
valida una predicción a 7 días. Además, los CPF que publica CDDIS son **predicciones**, no verdad.

**La alternativa adoptada: Sentinel-1A.** El planteo estaba mal encuadrado — no hace falta un
satélite rastreado por láser para *derivar* una verdad, cuando hay misiones que **publican su
órbita precisa**.

| | Sentinel-1A | SAOCOM-1A (medido, §16.1) |
|---|---|---|
| Altitud | 693 km | 622,5 km |
| Inclinación | 98,18° | 97,888° |
| Régimen · sensor | SSO amanecer-atardecer · SAR banda C | SSO · SAR banda L |
| Órbita precisa pública | **sí, `AUX_POEORB`** | no |

Producto `AUX_POEORB`: exactitud requerida **5 cm RMS 3D, típicamente < 1 cm** — frente a errores
de predicción del orden del kilómetro es **verdad efectivamente exacta**. Efeméride **continua**
(no pases sueltos), lo que habilita descomposición RIC en cualquier época. **Acceso libre sin
credenciales**, verificado contra el bucket de AWS Open Data `s1-orbits`.

**Criterio que justifica la elección pese a la diferencia de altitud:** el satélite de validación
no necesita ser un gemelo orbital, necesita **tener verdad**. Lo que se valida es el *pipeline de
pseudo-verdad*, y esa pregunta se responde donde exista referencia independiente.

ALOS-4 conserva un rol menor: mencionarlo en metodología como el análogo más cercano entre los
satélites rastreados por ILRS, evaluado y descartado por cobertura. Muestra que la elección fue
razonada.

Detalle completo y desglose de trabajo (~28 h) en `docs/plan-baseline-numerico.md` §5.

### 18.9 Cadencia de TLEs vs. régimen solar — primeras mediciones

Medido sobre `data/raw/tles/saocom1a_2024-11-23_2026-05-17.json` (2.244 elsets) cruzado con
`SW-Last5Years.csv` filtrado a `F10.7_DATA_TYPE == 'OBS'`. Cada Δt se atribuye al bin solar del
día del TLE anterior.

| Bin solar | n Δt | Δt mediana | Δt media | Δt p90 | TLE/día (mediana) |
|---|---|---|---|---|---|
| Bajo (< 120 sfu) | 371 | **4,86 h** | 5,97 h | 9,72 h | 4,94 |
| Medio (120-150) | 727 | **4,86 h** | 5,92 h | 9,72 h | 4,94 |
| Alto (> 150 sfu) | 1.131 | **4,86 h** | 5,63 h | 9,72 h | 4,94 |

**Resultado nulo, y es informativo:** la cadencia de re-ajuste del catálogo **no cambia con la
actividad solar**. Mediana y p90 son idénticas en los tres regímenes. Solo la media baja un poco
en actividad alta (5,63 vs 5,97 h), lo que sugiere menos huecos largos, no mayor frecuencia base.

**Implicancia para el eje de reentrenamiento:** el suministro de datos es constante, así que
cualquier necesidad de reentrenar **proviene de que la física cambia, no de que falten datos**.
Eso limpia el experimento: la variable es el régimen solar, no la disponibilidad.

#### Persistencia de los regímenes solares — la escala temporal del reentrenamiento

| Bin solar | n rachas | Racha mediana | Racha máxima |
|---|---|---|---|
| Bajo (< 120) | 19 | 4 días | 18 días |
| Medio (120-150) | 42 | 4 días | 17 días |
| Alto (> 150) | 24 | **5 días** | **101 días** |

**Lectura:** los regímenes solares persisten típicamente **4-5 días**. Ese es el orden de magnitud
en el que hay que sondear la cadencia de reentrenamiento — no horas, no meses. Y la racha de
**101 días** en actividad alta da un tramo largo y estable, ideal para entrenar y evaluar sin
cambios de régimen de por medio.

**Cobertura dentro de la ventana de TLEs:** 266 días altos / 180 medios / 91 bajos (537 totales).
Consistente con §16.3, con diferencias menores por acotar al rango de épocas de los TLEs.

---


### 18.10 Decisión sobre H2: reformulada como interacción (2026-10-04)

**Decisión de Franco:** se adopta una variante de la opción B de §18.4, más fuerte que la que
estaba planteada. No se trata solo de «declarar que la pregunta es dónde se sostiene la
ventaja»: **las hipótesis se reescriben para medir eso**.

#### El problema que se resuelve

H2 pedía ≥ 15 % de reducción frente a SGP4. Tres defectos:

1. **El umbral no salía de ningún cálculo.** Era un número redondo.
2. **Estaba mal calibrado contra la literatura.** Levit y Marshall (2011) reducen el error de
   ~1,5 km/día a ~0,1 km/día, cerca de un 93 %. Un resultado de «18 %, p = 0,02» confirmaría H2
   y seguiría siendo peor que un método clásico de 2011.
3. **Contradecía al propio capítulo 1**, que declara que «¿se puede superar a SGP4?» ya tiene
   respuesta publicada. El documento planteaba como apuesta algo que en la página anterior daba
   por resuelto.

#### El cambio

De medir **un margen** a medir **una interacción**: si la ventaja de la PINN sobre SGP4
*depende* del régimen solar. Lo que se contrasta es una diferencia entre diferencias.

Tres virtudes: no compite con Levit en precisión absoluta, no necesita umbral inventado, y
mide exactamente el aporte que §18.3 ya declaraba.

H3 gana además como control: si el MLP sin física reprodujera la misma dependencia, la ventaja
de la PINN no sería atribuible al residuo físico. Es un control más fino que «el MLP rinde
peor».

#### Qué queda abierto

El **tamaño de efecto mínimo relevante**, que se fijará por análisis de potencia sobre
resultados preliminares. Declarado como tal en el texto de la memoria, no solo acá.

#### Cierra los ítems 4, 5 y 6 de la auditoría de coherencia

Eran tres síntomas de lo mismo: las hipótesis medían un diseño anterior al reposicionamiento
de §18. Con H1/H2/H3 reformuladas, las hipótesis y el aporte declarado vuelven a medir lo
mismo.


---

## 19. Reglas para no repetir los errores ya cometidos

> Cada regla nació de un error real de este proyecto, y se nombra el caso. No son buenas
> prácticas genéricas: son cicatrices.

### R1 — Una sola fuente de verdad para cada número medido

Las cifras medidas viven en **§16.6 y solo ahí**. La memoria, las fichas y los documentos de
`docs/` las copian; no las recalculan por su cuenta ni las conservan de una versión anterior.

**Caso:** los números de la ventana de 539 días quedaron en §16, en las tablas 2.1 y 2.2 de la
memoria y en las fichas. Al ampliar la ventana hubo que perseguirlos en tres lugares, y en la
memoria sobrevivieron presentados como actuales.

**Al cambiar la ventana de datos, revisar en este orden:** §16.6 → tablas 2.1 y 2.2 de la
memoria → prosa que cite conteos → `docs/hallazgo-maniobras.md` → fichas del estado del arte.

### R2 — Toda cifra lleva pegada la ventana de la que salió

Nunca escribir «2.244 elsets» o «91 días de actividad baja» sin el período. Un número sin su
ventana es indistinguible de un número obsoleto.

### R3 — No inferir una historia causal de una diferencia entre dos cifras

Comparar un valor de diseño con uno medido da una **diferencia**, no una **causa**. Antes de
escribir «decayó», «mejoró» o «aumentó», mirar la **serie temporal**.

**Caso:** de «diseño 634,56 km vs medido 622,53 km» se concluyó «−12 km de drag acumulado,
1,8 km/año». Al mirar la serie completa, la altitud **sube** 2 km en ocho años. La diferencia
estaba desde el primer elset y era de definición, no de decaimiento. Ver el aviso en §16.1.

### R4 — Las citas de segunda mano se declaran

Si la fuente que se cita atribuye a su vez la afirmación a otro trabajo, **eso se dice en el
texto**, con el formato APA de cita secundaria («Autor original, año, como se citó en Fuente,
año»). Nunca presentar como hallazgo de A algo que A atribuye a B.

**Casos:** se afirmó como resultado de Acciarini y cols. (2024) lo que ellos atribuyen a Berger
y cols. (2020); y se tomó de Caldas y Soares un recuento de objetos que ellos a su vez citan.

### R5 — Un hueco marcado solo en un comentario LaTeX no está marcado

`% TODO` es invisible en el PDF. Si una afirmación tiene un problema de verificación y el
documento se va a entregar o a mostrar, el problema **tiene que verse en el texto compilado**:
declarándolo en prosa, o directamente no escribiendo la afirmación. El `% TODO` sirve para el
trabajo en curso, no para tapar un hueco en algo que alguien va a leer.

**Caso:** la cita a Berger tenía su `% TODO` desde el primer borrador y aun así el PDF afirmaba
la atribución incorrecta sin ninguna advertencia.

### R6 — La verificación de una cifra incluye el valor, la fuente y la clave

Tres cosas distintas que fallaron juntas en una sola oración: el valor (se escribió «treinta
mil» donde la fuente dice 35.000), la clave BibTeX (se citó `caldas_2024_survey` cuando el
texto está en `caldas_2024_exogenas`) y el hecho de que fuera cita secundaria. Verificar una
cifra es abrir **ese** PDF y confirmar las tres.

### R7 — Las decisiones de §18 se propagan a §2 el mismo día

§18 reposicionó el aporte, incorporó un cuarto método y puso el umbral de H2 en revisión. §2
siguió diciendo otra cosa, y la memoria heredó la contradicción: las hipótesis hablan solo de
SGP4 mientras el aporte declarado habla de caracterizar condiciones.

**Al cerrar una decisión en §18, actualizar §2 y §5 en el mismo commit**, o dejar escrito en §2
qué quedó pendiente y por qué.

### R8 — Lo que aporta una sesión paralela se verifica antes de usarlo

Un peer puede traer una cifra, una cita o un hallazgo. Se verifica igual que si viniera de una
búsqueda propia: abrir la fuente, confirmar el dato.

**Caso:** una sesión paralela aportó las cifras de Levit y Marshall. Se confirmaron contra el
PDF local antes de escribirlas, y estaban bien. En el mismo intercambio propuso Kahr et al.
(2013) como «casi el mismo régimen» que SAOCOM-1A: al verificar, el satélite medido es un
cubesat de 3,5 kg contra los ~3.000 kg de SAOCOM. Misma altitud, otro problema.

---

*Última actualización: 2026-10-04 (ventana de datos ampliada a la vida completa: valores vigentes en §16.6; auditoría de coherencia aplicada a la memoria; reglas anti-error en §19). Mantener este archivo sincronizado con las decisiones tomadas durante el desarrollo.*