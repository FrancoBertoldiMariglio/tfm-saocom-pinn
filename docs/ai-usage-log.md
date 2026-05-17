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
