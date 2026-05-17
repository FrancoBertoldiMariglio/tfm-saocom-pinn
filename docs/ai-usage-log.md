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
