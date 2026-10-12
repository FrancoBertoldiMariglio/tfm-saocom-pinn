# Log de uso de IA — tfm-saocom-pinn

> Registro obligatorio según CLAUDE.md §10. Cada sesión con asistencia de IA
> deja una entrada con: fecha, propósito, archivos afectados, aporte concreto.
> Esta bitácora sirve para:
> 1. Cumplir el requisito de transparencia de UNIR (§10 CLAUDE.md).
> 2. Permitir al director del TFM auditar el rol exacto de la IA.
> 3. Construir la sección "Uso de IA" de la memoria final.

---

## 2026-05-17 — Sesión 1: Arranque del proyecto, descarga inicial de datos públicos

**Asistente:** Claude Opus 4.7 (Claude Code CLI), modo "explanatory output".

**Propósito de la sesión:**
- Inicializar la estructura mínima del repositorio.
- Descargar los datasets públicos requeridos para la Primera Entrega UNIR (clima espacial CelesTrak + TLEs históricos Space-Track).
- Validar empíricamente las suposiciones de la propuesta (volumetría, parámetros orbitales) y dejar bitácora de hallazgos.

**Archivos creados/modificados:**
- `.gitignore`, `.env.example`, `requirements-minimal.txt` (estructura mínima).
- `scripts/download_spaceweather.py` (descarga F10.7/Ap de CelesTrak, anónimo).
- `scripts/download_tles_spacetrack.py` (descarga TLEs SAOCOM-1A vía API Space-Track autenticada).
- `CLAUDE.md` (agregada §16 "Hallazgos empíricos", footer actualizado a 2026-05-17).
- `data/raw/spaceweather/SW-Last5Years.csv` (240 KB, gitignored).
- `data/raw/tles/saocom1a_2024-11-23_2026-05-16.{3le,json}` (3,4 MB total, gitignored).

**Aporte concreto de la IA:**
- **Diseño de los scripts de descarga**: estructura del módulo, manejo de credenciales vía `python-dotenv`, idempotencia por nombre de archivo con rango fechado, sanity check post-descarga.
- **Sugirió descargar TLEs en doble formato (.3le + .json)**: el `.3le` para `sgp4.Satrec.twoline2rv`, el `.json` para análisis en pandas sin parsear strings.
- **Detectó dos anomalías de calidad de datos**: (1) CSV de CelesTrak incluye predicciones forward-looking hasta 2041, hay que filtrar por `F10.7_DATA_TYPE == 'OBS'`; (2) F10.7 máx = 400,7 sfu (récord histórico ≈ 380 sfu) — a investigar si es Gannon Storm o outlier.
- **Validación cruzada con CLAUDE.md §3**: comparó parámetros orbitales descargados (inclinación 97,888°, altitud 622,53 km) con valores de propuesta (97,89°, 634,56 km). Hallazgo: 12 km de decaimiento acumulado desde 2018, documentado en §16.1.
- **Escribió §16 de CLAUDE.md**: estructura de bitácora con 5 subsecciones (parámetros, volumetría, cobertura F10.7, preguntas abiertas, estado de §9).

**Aporte del autor (Franco):**
- Decisión de scope: optar por "mínimo viable para descargar" en lugar de estructura completa con git init prematura.
- Credenciales Space-Track (registro propio).
- Validación de los hallazgos antes de aceptar la edición de CLAUDE.md.
- Decisión sobre estilo de actualización (§16 nueva en lugar de edición destructiva).

**Pendiente para sesiones siguientes:**
- Construir `notebooks/01-eda-tles-saocom.ipynb` con las visualizaciones del §9.
- Investigar la anomalía F10.7 = 400,7 sfu (ítem 1 de §16.4).
- Decidir librerías de visualización (Plotly para 3D interactivo? Cartopy para ground track? — pendiente discusión).

---

## 2026-05-17 — Sesión 2 (continuación): notebook 01-EDA + visualizaciones 3D

**Asistente:** Claude Opus 4.7 (Claude Code CLI), modo "explanatory output".

**Propósito de la sesión:**
- Inicializar `git` con la estructura ya estable (primer commit `376b3ec`).
- Construir el notebook `01-eda-tles-saocom.ipynb` con las visualizaciones obligatorias de CLAUDE.md §9.
- Evaluar opciones de visualización 3D Tierra+órbita y elegir stack.
- Ejecutar el notebook end-to-end y validar artefactos.

**Archivos creados/modificados:**
- `notebooks/01-eda-tles-saocom.ipynb` (22 celdas: 10 markdown, 12 código).
- `notebooks/figures/01-eda/` (5 artefactos, gitignored): 3 PNG + 2 HTML interactivos.
- `requirements-minimal.txt` (agregadas: `numpy`, `matplotlib`, `seaborn`, `plotly`, `ipykernel`, `jupyterlab`).

**Aporte concreto de la IA:**
- **Comparativa de 6 librerías** para visualización Tierra+órbita (Plotly / Cartopy / Poliastro / PyVista / matplotlib 3D / Cesium) con trade-offs explícitos. Recomendación: Plotly + matplotlib/seaborn por balance interactividad ↔ deps de sistema (descartar Cartopy por PROJ/GEOS en macOS, diferir Poliastro hasta §6 modelado).
- **Diseño del notebook** en 6 secciones lógicas: setup / evolución temporal+maniobras / contexto solar / 3D Tierra+órbita / ground track 2D / decisiones de filtrado documentadas.
- **Detector de maniobras** robusto basado en MAD del Δ(SMA) entre TLEs consecutivos (5σ-equivalente). Resultado: 10 eventos candidatos con magnitud ~100m, consistentes con station-keeping habitual.
- **Implementación de SGP4→ECEF→lat/lon** inline (sin Astropy): usó fórmula GMST de Vallado eq. 3-45 para conversión TEME→ECEF y proyección a coordenadas geográficas para el ground track.
- **3D Earth + órbita en Plotly**: esfera con gradiente azul (océano simulado), anillos ecuador/meridiano para orientación, traza orbital de 2 órbitas, marcador de posición epoch. Exportado a HTML autocontenido para incluir en GitHub Pages / anexos.
- **Ground track 2D** con `plotly.scattergeo`, proyección Natural Earth, 12h propagadas (~7-8 órbitas) para mostrar el desplazamiento progresivo por rotación terrestre. Marcó Buenos Aires (CONAE HQ) como referencia.
- **Builder programático** del notebook usando `nbformat.v4` (en `/tmp`, borrado tras la generación) — evita errores de escape JSON al editar ipynb a mano.
- **Sugirió inicializar git con `git init -b main`** (convención moderna) y stagear archivos explícitos en lugar de `git add -A` (regla de seguridad CLAUDE.md global).

**Aporte del autor (Franco):**
- Decisión de stack: optó por Plotly + matplotlib/seaborn (opción recomendada).
- Autorización para inicializar git y crear el notebook.
- Revisión de las 3 figuras enviadas para validación visual.

**Hallazgos cuantitativos del notebook:**
- 10 maniobras candidatas detectadas con umbral robusto de 100m en Δ(SMA).
- MAD de Δa = 1m → indica precisión interna SGP4+TLE del orden de metros.
- Cobertura solar real en ventana: 91 / 180 / 266 días bajo/medio/alto (≈ §16.3).
- 400/400 puntos propagados sin error en SGP4 → último TLE en régimen sano.

**Pendiente para sesiones siguientes:**
- Investigar las 10 maniobras candidatas contra fuentes externas (CONAE, NORAD CDM) para confirmar verdaderos positivos.
- Investigar anomalía F10.7=400,7 sfu (ítem 1 de §16.4) — ¿Gannon Storm de mayo 2024?
- Configurar `nbstripout` para limpiar outputs de notebooks antes de commit (regla CLAUDE.md §12).
- Arrancar `notebooks/02-baseline-sgp4.ipynb`.

---

## 2026-09-15 — Sesión 3: Estado del arte, reposicionamiento del aporte y baseline numérico C-fair

**Asistente:** Claude Opus 5, ventana de 1 M (Claude Code CLI). Dos subagentes delegados: uno para los capítulos 1-2 de la memoria, otro para los módulos base de C-fair.

**Propósito de la sesión:**
- Levantar la infraestructura de redacción de la memoria (plantilla LaTeX de UNIR) y documentar el ciclo de trabajo.
- Construir el estado del arte con fuentes verificadas y redactar los capítulos 1 y 2.
- Resolver el ítem bloqueante de detección de maniobras y decidir la verdad de referencia externa.
- Implementar los cimientos del baseline numérico C-fair.

**Archivos creados/modificados:**
- `CLAUDE.md` (+373 líneas: §10 uso de IA, §17 ciclo de redacción, §18 reposicionamiento, y actualización de §1, §2, §6, §14).
- `memoria/memoria.tex`, `memoria/bibliografia.bib` (17 entradas), `memoria/glosario.md` (~90 términos), `memoria/estado-del-arte-fichas.md`.
- `src/tfm/physics/constantes.py`, `src/tfm/physics/propagador.py`, `src/tfm/data/pseudo_obs.py`.
- `tests/test_propagador.py`, `tests/test_pseudo_obs.py`, `tests/conftest.py` (11 tests).
- `scripts/detectar_maniobras.py` (nuevo); `scripts/download_tles_spacetrack.py` y `scripts/download_spaceweather.py` (ventana configurable por CLI).
- `docs/task-tracker.md`, `docs/plan-baseline-numerico.md`, `docs/hallazgo-maniobras.md`, `docs/logs/bitacora.md`.
- `.claude/skills/bitacora-tfm/SKILL.md` (skill de cierre de sesión).

**Aporte concreto de la IA:**
- **Búsqueda y verificación bibliográfica**: 10 fuentes con metadato contrastado contra Crossref en la ronda 1 y 11 PDFs de acceso abierto obtenidos y leídos en la ronda 2. 12 de las 17 entradas `.bib` se obtuvieron por negociación de contenido con el DOI, no tipeadas a mano.
- **Detectó tres trabajos que solapaban con el planteo original** del TFM (Mahmud 2026, Levit y Marshall 2011, Acciarini 2025) y redactó el reposicionamiento del aporte sobre esa base. También detectó que el título publicado de Scorsoglio dice «Physic-Informed» sin «s».
- **Redacción de los capítulos 1 y 2** (subagente, revisado después): 27 páginas, PDF de 42 compilando con 0 referencias rotas y 5 huecos declarados explícitamente con `% TODO` en lugar de rellenados.
- **Análisis cuantitativo sobre los datos del proyecto**: detección de 193 maniobras con validación de balance que cierra exacto (+2.023 m); correlación r = +0,974 entre cadencia de maniobras y ciclo solar; autocorrelación de F10.7 (decorrelación 8-10 días, repunte a 27 por rotación solar); medición de que la cadencia de TLEs no depende del régimen solar.
- **Evaluación empírica de dos candidatos a verdad de referencia**: descartó ALOS-4 midiendo su cobertura SLR real (2 estaciones, ~20 pases en 21 meses) y verificó `AUX_POEORB` de Sentinel-1A contra el servicio real antes de recomendarlo.
- **Implementación y verificación de código**: J2 derivado del C̄20 de EGM96 en vez de escrito de memoria; propagador validado contra leyes de conservación (energía a 4,2e-10) y contra teoría J2 (precesión nodal +0,9958 °/día).
- **Cuantificó el costo de un bug silencioso**: omitir la conversión TEME→GCRS produce 41,7 km de error posicional conservando la norma del vector. Dejó test de regresión.
- **Autocorrección documentada**: dijo «cientos de metros» donde la medición dio 41,7 km; propuso ALOS-4 y la evidencia después no lo sostuvo; caracterizó mal el bootstrap por bloques; y atribuyó a Oltrogge un coautor equivocado (Ramrath, no Alfano). Los cuatro errores quedaron asentados en `docs/task-tracker.md`, no borrados.

**Aporte del autor (Franco):**
- **Todas las decisiones de alcance, hipótesis y diseño experimental**: adoptar C-fair, el stack scipy + astropy, ampliar la ventana de datos (opción E), mantener H3 reencuadrada, y aceptar el reposicionamiento del aporte.
- Habilitación del criterio de uso de IA para redacción (§10), con la alucinación como única línea roja.
- Revisión y validación de la salida de los dos subagentes antes de darla por buena.
- Decisión de dejar abiertas —y no cerrar de apuro— el umbral del 15 % de H2, el protocolo estadístico de §5, las tres decisiones terminológicas del glosario y la elección RIC/RSW.
- Criterio de organización documental: mover bitácora y log de IA bajo `docs/logs/`, con los artefactos de sesión en subdirectorio fechado.

**Pendiente para sesiones siguientes:**
- Propagar la ventana ampliada (2.899 días) a `CLAUDE.md` §16 y al capítulo 2: hay números de la ventana de 539 días en documentos que ya se leen como definitivos.
- Cerrar el protocolo estadístico de §5 antes de implementar más: hipótesis primaria preregistrada, número de bins solares y análisis de potencia.
- Conseguir el texto completo de Mahmud et al. (2026).
- Declarar el sesgo de selección de ventanas limpias (10,8 % vs 5,5 % según actividad solar) y hacer el análisis de sensibilidad.
- Continuar C-fair: jacobiano por diferencias finitas y corrección diferencial por mínimos cuadrados.
- Cerrar las verificaciones de §3.5 del tracker (parámetros de atmósfera contra Vallado, sensibilidad del umbral de maniobras, máximo de F10.7 contra NOAA/SWPC) antes de que entren en la memoria.

---

## 2026-10-12 — Sesión 4: Correcciones del tutor sobre tono y registro (capítulos 1-2)

**Asistente:** Claude Opus 5.5 (Claude Code CLI). Un workflow de verificación adversarial con 10 subagentes (5 hallazgos × 2 lentes).

**Propósito de la sesión:**
- Aplicar las correcciones del tutor sobre la introducción y el estado del arte: tono académico y unificación de los regionalismos a español académico formal.

**Archivos creados/modificados:**
- `memoria/memoria.tex`, `memoria/memoria.pdf` (commit `3ae33ff`).
- `docs/logs/bitacora.md`, `docs/logs/ai-usage-log.md` (esta entrada).

**Aporte concreto de la IA:**
- **Relevamiento exhaustivo**: leyó los capítulos 1 y 2 completos y buscó con grep las expresiones coloquiales, regionales y anglicismos. Propuso cada reemplazo con su línea y su texto actual, sin aplicar nada antes de la aprobación.
- **Detección de errores que el tutor no había marcado**: encontró 4 cifras o afirmaciones heredadas de la ventana de 539 días y una exageración respecto de la fuente (bloque C).
- **Verificación adversarial**: lanzó un workflow en el que 2 revisores intentaron refutar cada hallazgo, uno contra los datos y el PDF fuente y otro contra el contexto del texto. Ninguno fue refutado. Entre otras cosas, los revisores confirmaron contra el JSON crudo que hay 12 elsets durante Gannon y contra el PDF de Acciarini la cifra de 40 de 49 satélites.
- **Aplicación y verificación**: aplicó las ediciones, compiló con `tectonic` sin errores y confirmó con grep que no quedaron residuos.

**Aporte del autor (Franco):**
- Aprobación de los bloques A y B.
- Diseño del criterio para el bloque C: que solo se aplicara lo que sobreviviera a una verificación adversarial.
- Pedido de commit y de cierre de sesión.

**Pendiente para sesiones siguientes:**
- Verificar la maniobra del 9-10/5/2024 superpuesta con Gannon antes de usarla en la memoria.
- Corregir la fila 1 de §16.4 de `CLAUDE.md` (pico de 400,7 sfu, hoy dentro de la ventana).

---
