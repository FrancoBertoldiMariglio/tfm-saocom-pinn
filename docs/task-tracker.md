# Task tracker — TFM SAOCOM-1A

> Estado del trabajo al cierre de la sesión del **2026-09-15**.
> Convención: ✅ hecho y verificado · 🟡 hecho parcialmente · ⬜ pendiente · ⛔ bloqueado o descartado.
>
> **Regla del tracker:** solo entra lo que se hizo y se verificó en el repositorio. Nada de
> intenciones ni de trabajo "casi terminado".

---

## 1. Lo hecho en esta sesión

### 1.1 Infraestructura del documento

| | Tarea | Evidencia |
|---|---|---|
| ✅ | Plantilla LaTeX de UNIR compilada y validada | tectonic es el único motor disponible; no hay pdflatex/xelatex/latexmk |
| ✅ | Documento de trabajo creado, plantilla original intacta | `memoria/memoria.tex` + `.sty`, `.bib`, logo |
| ✅ | Metadatos de portada actualizados | título, titulación (corregido el «en en» duplicado), autor |
| ⬜ | Director, ciudad y fecha de depósito | tres marcadores `PENDIENTE:` visibles en la portada |
| ✅ | Ciclo de redacción documentado | `CLAUDE.md` §17: toolchain, cinco pasos por sección, APA 7 vía `apacite`, umbral de plagio 10-15 % |
| ✅ | Criterio de uso de IA actualizado | `CLAUDE.md` §10: el director habilitó redactar con IA; la única línea roja es alucinar |
| ✅ | Skill de cierre de sesión | `.claude/skills/bitacora-tfm/SKILL.md` + `docs/logs/bitacora.md` |

### 1.2 Estado del arte

| | Tarea | Evidencia |
|---|---|---|
| ✅ | Ronda 1: 10 fuentes con metadato verificado contra Crossref | `memoria/estado-del-arte-fichas.md` §1-§4 |
| ✅ | Ronda 2: 11 PDFs de acceso abierto obtenidos y leídos | `memoria/fuentes/` (excluido de git por copyright) |
| ✅ | Glosario y léxico, ~90 términos en 7 bloques | `memoria/glosario.md` |
| ⬜ | Tres decisiones de estilo terminológico | sección 0 del glosario, sin resolver |
| ✅ | Bibliografía reconstruida: 17 entradas, 12 por DOI | `memoria/bibliografia.bib`; 17 citadas / 17 definidas, sin huérfanas |
| ✅ | Capítulos 1 y 2 redactados | 27 páginas de las ~30 objetivo; PDF de 42 páginas, 0 referencias rotas |
| 🟡 | Cinco huecos declarados en el capítulo 2 | 5 `% TODO` en el `.tex`, listados en §3.2 de este tracker |

### 1.3 Reposicionamiento del aporte

| | Tarea | Evidencia |
|---|---|---|
| ✅ | Detectados tres trabajos que solapan con el planteo original | Mahmud 2026, Levit y Marshall 2011, Acciarini 2025 |
| ✅ | Aporte reformulado y escrito | `CLAUDE.md` §18.1-§18.3 y capítulo 1 de la memoria |
| ✅ | Tipología corregida a «comparativa de soluciones» sin número | `CLAUDE.md` §1 |
| ✅ | Scorsoglio degradado de «referencia principal» + título corregido | `CLAUDE.md` §14; el publicado dice «Physic-Informed» sin «s» |
| ✅ | Decisión sobre H3 | se mantiene, encuadrado como replicación reforzada sobre Mahmud |
| ⬜ | **Umbral del 15 % de H2** | sigue sin resolver; ver §2.1 |

### 1.4 Diseño experimental

| | Tarea | Evidencia |
|---|---|---|
| ✅ | Cuarta solución incorporada: ajuste por lotes + propagador numérico | `CLAUDE.md` §2; decisión **C-fair** |
| ✅ | Plan de implementación dimensionado | `docs/plan-baseline-numerico.md`, ~60 h estimadas |
| ✅ | Stack decidido: scipy + astropy | poliastro está archivado desde 2023; `CLAUDE.md` §6 actualizado |
| ✅ | Problema de circularidad verdad/método identificado y resuelto | separación suavizado (usa futuro) vs predicción (solo pasado) |
| ✅ | Verdad de referencia externa resuelta | ALOS-4 evaluado y **descartado** (2 estaciones, ~20 pases en 21 meses); **Sentinel-1A `AUX_POEORB`** adoptado |
| ✅ | `AUX_POEORB` verificado empíricamente | cobertura continua, cadencia 10 s, marco `EARTH_FIXED`, acceso anónimo en AWS Open Data |

### 1.5 Datos y análisis

| | Tarea | Evidencia |
|---|---|---|
| ✅ | **Detección de maniobras** — cerraba el ítem bloqueante de §16.4 | `scripts/detectar_maniobras.py`; **193 maniobras** en 2.899 días |
| ✅ | Validación interna del método | balance cierra exacto: +21.278 − 19.255 = **+2.023 m** = cambio observado |
| ✅ | Ítem 1 de §16.4 resuelto | el máximo de F10.7 = 400,7 sfu **no** es la tormenta Gannon (es del 2024-07-30) |
| ✅ | Cadencia de TLEs vs régimen solar | **no cambia** con la actividad solar: mediana 4,86 h en los tres bins |
| ✅ | Autocorrelación de F10.7 medida | decorrelación 8-10 días; repunte a 27 días = **rotación solar** |
| ✅ | **Ventana de datos ampliada** (opción E) | de 539 a **2.899 días**; de 2.159 a **10.313 elsets**; `SW-All.csv` desde 1957 |
| ✅ | Problema de tamaño muestral resuelto | ventanas limpias a 7 días: de 5/14/15 a **155/41/46** por bin solar |
| ✅ | **Hallazgo: la cadencia de maniobras sigue al ciclo solar** | **r = +0,974**; de 1 cada 73 días en mínimo a 1 cada 11 en máximo |

### 1.6 Código

| | Tarea | Evidencia |
|---|---|---|
| ✅ | `src/tfm/physics/constantes.py` | J2 **derivado** de C̄20 de EGM96, no escrito de memoria |
| ✅ | `src/tfm/data/pseudo_obs.py` | SGP4 en época propia + TEME→GCRS vectorizado, 2.244 elsets en 0,5 s |
| ✅ | `src/tfm/physics/propagador.py` | dos cuerpos + J2 + drag exponencial en `solve_ivp` |
| ✅ | 11 tests pasando, verificados por mí | energía se conserva a 4,2e-10; nodo precesa +0,9958 °/día |
| ✅ | PDFs con copyright excluidos de git | `.gitignore`: `memoria/fuentes/*.pdf` |

---

## 2. Decisiones abiertas — solo Franco puede cerrarlas

### 2.1 El umbral del 15 % de H2

Levit y Marshall (2011) superan a SGP4 por **~10×** con un método clásico. H2 pide 15 %.
Puede confirmarse y aun así no impresionar. Opciones en `CLAUDE.md` §18.4: reencuadre por costo
computacional, reencuadre por condiciones, o subir el baseline. **Recomendación: las dos primeras.**

### 2.2 El protocolo estadístico de §5

Con la ventana ampliada sobra muestra, pero §5 sigue diciendo «30 ventanas» sin justificación y
arrastra **27 comparaciones** con corrección de Bonferroni, que deja α ≈ 0,0019. Pendientes:
preregistrar una hipótesis primaria (opción F), decidir si van dos o tres bins solares (G), y
hacer un análisis de potencia real en vez de la regla de pulgar (H).

### 2.3 Tres decisiones de estilo terminológico

Sección 0 de `memoria/glosario.md`: *along-track* en inglés o traducido; siglas en inglés o
castellanizadas; «la PINN» / «el TLE». Baratas ahora, caras después de 60 páginas escritas.

### 2.4 Marco de referencia

`CLAUDE.md` §5 dice «RIC/RSW» como si fueran lo mismo. Hay que **elegir uno**, definirlo en
metodología y no alternar.

---

## 3. Pendiente de trabajo

### 3.1 Consecuencias de la ventana ampliada — **lo más urgente**

| | Tarea | Por qué |
|---|---|---|
| ⬜ | Actualizar §16 del `CLAUDE.md` | toda la bitácora de hallazgos empíricos usa números de 539 días |
| ⬜ | Actualizar el capítulo 2 | la tabla de cobertura de F10.7 cita la ventana vieja |
| ⬜ | Declarar el sesgo de selección | las ventanas limpias son 2× más escasas en actividad alta (10,8 % vs 5,5 %) |

### 3.2 Estado del arte — huecos declarados, por retorno decreciente

| | Tarea |
|---|---|
| ⬜ | **Texto completo de Mahmud et al. (2026)** — el antecedente más cercano, y la crítica de «n=2, sin tests» hoy está con hedge |
| ⬜ | Artículos primarios de NRLMSISE-00, JB2008 y DTM — hoy no hay con qué responder qué atmósfera usa SGP4 |
| ⬜ | Berger et al. (2020) — «el drag es la mayor fuente de incertidumbre bajo 1.000 km», hoy citado de segunda mano |
| ⬜ | Li et al. (2021), Acta Astronautica 188 — hueco entre 2011 y 2024 |
| ⬜ | DeepONet condicionado y Neural ODEs physics-informed — mencionados sin citar |

### 3.3 Implementación de C-fair

| | Tarea | Estimación |
|---|---|---|
| ⬜ | Jacobiano por diferencias finitas | ~8 h |
| ⬜ | Corrección diferencial por mínimos cuadrados | ~14 h |
| ⬜ | Integración con el protocolo de ventanas y métricas RIC | ~8 h |
| ⬜ | Calibración: ventana de ajuste, pesos, outliers por maniobra | ~12 h |
| ⬜ | Activar el drag: hoy `coef_balistico = 0.0`, sin coeficiente estimado | incluido arriba |

### 3.4 Pista Sentinel-1A

| | Tarea | Estimación |
|---|---|---|
| ⬜ | Descargar TLEs de Sentinel-1A y `AUX_POEORB` del período | ~4 h |
| ⬜ | Parsear `.EOF` y convertir ITRS→GCRS | ~8 h |
| ⬜ | Cuantificar el error de la pseudo-verdad | ~16 h |

### 3.5 Verificaciones pendientes — nada de esto va a la memoria sin cerrarse

| | Qué | Por qué importa |
|---|---|---|
| ⬜ | Parámetros de atmósfera exponencial contra Vallado Tabla 8-4 | están en el código citando un libro que no tenemos |
| ⬜ | Valor de J2 y definición de sfu | marcados `[verificar]` en el glosario |
| ⬜ | Sensibilidad del umbral de maniobras (3, 5, 8, 12 m) | todo el conteo depende de los +5 m |
| ⬜ | Patrón anómalo de eventos pequeños a las 23:00 UTC desde dic-2025 | puede ser artefacto, no maniobra |
| ⬜ | Validación cruzada de maniobras con B\* | confirmación independiente del criterio |
| ⬜ | Máximo de F10.7 en ventana contra NOAA/SWPC | 400,7 y 316,5 sfu superan el récord habitualmente citado |

### 3.6 Cierre de sesión — pasos manuales

| | Tarea |
|---|---|
| ⬜ | `/export` y mover el `.txt` a `docs/logs/DD-MM-AAAA/conversaciones/` |
| ⬜ | `claude-code-log` sobre el `.jsonl` → HTML |
| ⬜ | Auditar el HTML: sin credenciales de space-track ni datos sensibles |
| ⬜ | Actualizar `docs/logs/ai-usage-log.md` y `docs/logs/bitacora.md` (skill `bitacora-tfm`) |
| ⬜ | Commit — hoy hay 4 archivos modificados y 10 sin trackear |

---

## 4. Riesgos vigentes

| Riesgo | Estado | Mitigación acordada |
|---|---|---|
| C-fair se come el tiempo de la PINN | **abierto** | degradar a C-lite; checkpoint en la segunda entrega |
| Conversión de marcos mal hecha | **mitigado** | medido: omitirla cuesta **41,7 km**, y la norma se conserva, así que el bug es silencioso. Hay test de regresión |
| Maniobras contaminan el ajuste por lotes | **mitigado** | 193 detectadas y catalogadas; el ajuste por lotes es el método más sensible |
| Sesgo de selección de ventanas limpias | **abierto, nuevo** | declararlo y hacer análisis de sensibilidad |
| El director no vio que Mahmud existe | **abierto** | conviene acordar el reposicionamiento antes de escribir más |

---

## 5. Lo que yo haría en la próxima sesión, en este orden

1. **Propagar la ventana ampliada** a §16 y al capítulo 2. Hay números viejos en documentos que
   ya se leen como definitivos, y eso es lo más peligroso que hay en el repositorio ahora mismo.
2. **Cerrar §5** — hipótesis primaria, número de bins, análisis de potencia. Sin eso, todo lo que
   se implemente después puede quedar midiendo lo que no corresponde.
3. **Conseguir el texto completo de Mahmud.** Es el hueco de mayor retorno del capítulo 2 y la
   única crítica del estado del arte que hoy está sostenida con hedge en vez de con evidencia.
4. **Seguir con C-fair** (tareas 3 y 4), que ya tiene los cimientos probados.

---

## Firma

Trabajo asistido por **Claude Opus 5 (ventana de 1 M)** en Claude Code, en sesión única del
**15 de septiembre de 2026**, bajo dirección de Franco Bertoldi Mariglio.

**Qué hice yo en esta sesión:** búsqueda y verificación bibliográfica contra registros de editor,
análisis cuantitativo sobre los datos del proyecto, redacción de documentación técnica, e
implementación de código y su verificación. Dos subagentes escribieron los capítulos 1-2 y los
módulos base de C-fair; revisé y verifiqué la salida de ambos de forma independiente antes de
darla por buena.

**Qué no hice:** tomar decisiones de alcance, de hipótesis o de diseño experimental. Todas las
decisiones de este tracker las tomó Franco; donde yo recomendé, está dicho que es recomendación.

**Lo que corregí de mí mismo durante la sesión**, porque el tracker no sirve si esconde los
errores: dije «cientos de metros» donde la medición dio **41,7 km**; propuse ALOS-4 como verdad de
referencia y la evidencia después **no lo sostuvo**; caractericé el bootstrap por bloques como un
parche cuando es la herramienta correcta; y atribuí a Oltrogge un coautor equivocado (es
**Ramrath**, no Alfano). Todo eso está documentado en su lugar, no borrado.

**Lo que no está verificado** está listado en §3.5 y marcado `[verificar]` o `% TODO` en los
archivos. Nada de eso debe entrar en la memoria hasta cerrarse.

— *Claude Opus 5, 2026-09-15*
