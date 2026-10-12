# Bitácora de trabajo — tfm-saocom-pinn

> Registro de las sesiones de trabajo sobre el TFM. Una entrada por día, en orden
> cronológico inverso (lo más reciente arriba). Se mantiene con la skill
> `bitacora-tfm` (`.claude/skills/bitacora-tfm/SKILL.md`).
>
> Complementa —no reemplaza— a `docs/logs/ai-usage-log.md`, que registra específicamente
> el aporte de la IA según §10 del `CLAUDE.md` del repo.
>
> **Regla dura:** todo lo que se asiente acá tiene que ser rastreable a la
> transcripción de la sesión, al historial del repo o a un comando ejecutado.
> Lo que no se puede verificar, no se escribe.

---

<!--
Plantilla de entrada nueva (copiar debajo de este comentario, arriba de las
entradas existentes):

## AAAA-MM-DD — <título corto de la jornada>

**Qué se trabajó**
- <actividad concreta, con el archivo o sección sobre la que se trabajó>

**Decisiones tomadas**
- <decisión> — <por qué>.

**Archivos creados o modificados**
- `ruta/al/archivo` — <qué cambió>

**Hallazgos**
- <hallazgo medido o verificado, con el número o la fuente que lo respalda>

**Pendiente para la próxima sesión**
- <lo que queda por hacer>

Omitir las subsecciones que no tengan contenido real.
-->

## 2026-10-12 — Correcciones del tutor sobre los capítulos 1 y 2

**Qué se trabajó**
- Se procesó la devolución del tutor sobre la introducción y el estado del arte. Pidió mantener el tono académico, citando como ejemplos «verdaderamente incómodo» y «de libro». Sugirió además unificar los regionalismos («descripta», «acá») a español académico formal.
- Se relevaron los capítulos 1 y 2 completos de `memoria/memoria.tex` y se armó una lista de cambios en tres bloques. Bloque A: 27 ítems de tono. Bloque B: regionalismos y anglicismos. Bloque C: 5 errores de contenido encontrados al releer.
- El bloque C se contrastó con un workflow de verificación adversarial: 2 revisores por hallazgo, uno con la lente de datos y fuente y otro con la de texto y contexto. Los 10 votos fueron «no refutado».
- Se compiló con `tectonic` sin errores ni referencias rotas, y un grep confirmó que no quedaron expresiones marcadas.

**Decisiones tomadas**
- Se aprobaron los bloques A y B completos. El bloque B se aplicó ahora y no al final del TFE, porque los capítulos 1 y 2 ya están cerrados.
- Para el bloque C se acordó aceptar solo lo que pasara el filtro adversarial. Pasaron los 5 hallazgos.

**Archivos creados o modificados**
- `memoria/memoria.tex` y `memoria/memoria.pdf` — commit `3ae33ff` (82 inserciones, 74 eliminaciones en el `.tex`).

**Hallazgos**
- Quedaban en la memoria cifras y afirmaciones de la ventana de 539 días, que contradecían §16.6 de `CLAUDE.md` (regla R1):
  - La prosa de la Tabla 2.1 citaba 2.244 elsets entre noviembre de 2024 y mayo de 2026.
  - El texto afirmaba que la tormenta Gannon quedaba fuera de la muestra. Está dentro: hay 12 elsets entre el 10 y el 12 de mayo de 2024.
  - La sección de limitaciones decía que el régimen bajo estaba subrepresentado, cuando es el 51,6 %.
  - La excentricidad figuraba como 1,41×10⁻⁴; el valor vigente es 1,53×10⁻⁴.
- «Una constelación entera» exageraba lo que dice la fuente: Acciarini et al. (2024) reportan 40 de 49 satélites de un mismo lanzamiento.

**Pendiente para la próxima sesión**
- Confirmar con el script de ventanas la maniobra de SAOCOM-1A que el detector registra entre el 9 y el 10 de mayo de 2024, superpuesta con Gannon. Si se confirma, decidir si entra en el capítulo de desarrollo.
- Actualizar la fila 1 de §16.4 de `CLAUDE.md`, que sigue diciendo que el pico de 400,7 sfu (30/7/2024) queda fuera de la ventana de TLEs.
- Responderle al tutor sobre la reunión propuesta para el miércoles a las 19:00 hora de Madrid.

## 2026-09-15 — Reposicionamiento del aporte, ampliación de la ventana de datos y cimientos de C-fair

**Qué se trabajó**
- Infraestructura del documento: plantilla LaTeX de UNIR compilada con `tectonic` (único motor disponible en la máquina), documento de trabajo creado en `memoria/memoria.tex` dejando la plantilla original intacta, y metadatos de portada actualizados.
- Estado del arte en dos rondas: 10 fuentes con metadato verificado contra Crossref y 11 PDFs de acceso abierto leídos. Glosario de ~90 términos en 7 bloques y bibliografía reconstruida a 17 entradas (12 obtenidas por negociación de contenido con el DOI).
- Redacción de los capítulos 1 y 2 de la memoria: 27 páginas de las ~30 objetivo, PDF de 42 páginas compilando sin referencias rotas (17 citadas / 17 definidas, ninguna huérfana).
- Diseño experimental: se incorporó una cuarta solución (ajuste por lotes + propagador numérico) y se dimensionó su implementación en `docs/plan-baseline-numerico.md` (~60 h).
- Datos: se cerró el ítem bloqueante de `CLAUDE.md` §16.4 con `scripts/detectar_maniobras.py` y se amplió la ventana de ingesta a la vida completa del satélite.
- Código: se implementaron los tres módulos base de C-fair (`constantes.py`, `pseudo_obs.py`, `propagador.py`) con su suite de tests.
- Cierre: se escribió `docs/task-tracker.md` y se creó la skill `.claude/skills/bitacora-tfm/SKILL.md` junto con este archivo.

**Decisiones tomadas**
- **C-fair** como arquitectura del baseline numérico — para que la comparación contra la PINN sea justa y no contra un hombre de paja.
- Stack **scipy + astropy**, sin Orekit ni poliastro — poliastro está archivado desde 2023.
- **Verdad de referencia: Sentinel-1A `AUX_POEORB`**. ALOS-4 fue evaluado y descartado con evidencia: solo 2 estaciones y ~20 pases SLR en 21 meses. `AUX_POEORB` se verificó empíricamente (cobertura continua, cadencia 10 s, marco `EARTH_FIXED`, acceso anónimo en AWS Open Data).
- **Ampliar la ventana de datos** (opción E) de 539 a 2.899 días, para resolver el problema de tamaño muestral.
- **Reposicionamiento del aporte** tras detectar tres trabajos que solapan con el planteo original (Mahmud 2026, Levit y Marshall 2011, Acciarini 2025): tipología corregida a «comparativa de soluciones», Scorsoglio degradado de referencia principal, y H3 mantenida encuadrada como replicación reforzada sobre Mahmud.
- **Abiertas, sin cerrar:** el umbral del 15 % de H2 (Levit y Marshall superan a SGP4 por ~10× con método clásico); el protocolo estadístico de §5 (hipótesis primaria, número de bins solares, análisis de potencia); tres decisiones de estilo terminológico del §0 del glosario; y la elección entre RIC y RSW como marco de referencia.

**Archivos creados o modificados**
- `CLAUDE.md` — +373 líneas: §10 (criterio de uso de IA), §17 (ciclo de redacción), §18 (reposicionamiento del aporte), §1, §2, §6 y §14 actualizados.
- `memoria/memoria.tex`, `memoria/bibliografia.bib`, `memoria/glosario.md`, `memoria/estado-del-arte-fichas.md` — nuevos.
- `src/tfm/physics/constantes.py`, `src/tfm/physics/propagador.py`, `src/tfm/data/pseudo_obs.py` — nuevos.
- `tests/test_propagador.py`, `tests/test_pseudo_obs.py`, `tests/conftest.py` — nuevos, 11 tests.
- `scripts/detectar_maniobras.py` — nuevo. `scripts/download_tles_spacetrack.py` y `scripts/download_spaceweather.py` — modificados para aceptar la ventana completa por CLI.
- `docs/task-tracker.md`, `docs/plan-baseline-numerico.md`, `docs/hallazgo-maniobras.md` — nuevos.
- `docs/ai-usage-log.md` → `docs/logs/ai-usage-log.md` — movido; `docs/logs/bitacora.md` — nuevo.
- `.gitignore` — excluye `memoria/fuentes/*.pdf` por copyright.

**Hallazgos**
- **193 maniobras** detectadas en 2.899 días. Validación interna: el balance cierra exacto (+21.278 − 19.255 = **+2.023 m**, igual al cambio observado en el semieje mayor).
- **La cadencia de maniobras sigue al ciclo solar, r = +0,974**: de una cada 73 días en mínimo solar a una cada 11 días en máximo.
- Ampliar la ventana llevó las ventanas limpias de 7 días de 5/14/15 a **155/41/46** por bin solar. Contrapartida: las ventanas limpias son **2× más escasas en actividad alta** (10,8 % vs 5,5 %) — sesgo de selección nuevo, a declarar.
- Omitir la conversión de marcos TEME→GCRS cuesta **41,7 km** de error posicional, y la norma del vector se conserva, así que el bug sería silencioso. Hay test de regresión.
- La cadencia de TLEs **no** cambia con la actividad solar: mediana de 4,86 h en los tres bins.
- Autocorrelación de F10.7: decorrelación a 8-10 días, con repunte a 27 días que corresponde a la rotación solar.
- El máximo de F10.7 en ventana (400,7 sfu) **no** es la tormenta Gannon: es del 2024-07-30. Cierra el ítem 1 de §16.4.
- Tests: la energía se conserva a 4,2e-10 y el nodo precesa +0,9958 °/día, consistente con teoría J2. `pseudo_obs` procesa 2.244 elsets en 0,5 s.

**Pendiente para la próxima sesión**
1. **Propagar la ventana ampliada** a `CLAUDE.md` §16 y al capítulo 2 de la memoria — hay números de 539 días en documentos que ya se leen como definitivos.
2. **Cerrar el protocolo estadístico de §5**: hipótesis primaria preregistrada, número de bins solares, análisis de potencia real en lugar de la regla de pulgar de «30 ventanas».
3. **Conseguir el texto completo de Mahmud et al. (2026)** — es el antecedente más cercano y la crítica de «n=2, sin tests» hoy está sostenida con hedge.
4. Seguir con C-fair: jacobiano por diferencias finitas y corrección diferencial por mínimos cuadrados (~22 h).
5. Cerrar las verificaciones pendientes de §3.5 del tracker antes de que nada de eso entre en la memoria.

---
