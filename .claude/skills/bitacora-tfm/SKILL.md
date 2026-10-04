---
name: bitacora-tfm
description: >
  Cierra una sesión de trabajo del TFM tfm-saocom-pinn dejando la evidencia que exige
  UNIR: agrega o amplía la entrada del día en docs/logs/bitacora.md, registra el aporte de la
  IA en docs/logs/ai-usage-log.md, y recuerda los pasos manuales de exportación del transcript
  (/export, claude-code-log, GitHub Pages). Usar cuando el usuario diga "cerrá la sesión",
  "actualizá la bitácora", "registrá lo que hicimos hoy", "log de IA" o pida documentar el
  trabajo antes de commitear.
---

# Cierre de sesión del TFM

Automatiza el cierre de una jornada de trabajo sobre `tfm-saocom-pinn`. Produce dos
artefactos versionados —`docs/logs/bitacora.md` y `docs/logs/ai-usage-log.md`— y deja indicados los
pasos manuales que la skill no puede ejecutar sola.

Contexto normativo: §10 y §17 de `CLAUDE.md` del repo (registro obligatorio de uso de IA),
y §6 del `CLAUDE.md` de `/Users/francobertoldi/Documents/Unir` (flujo `/export` → `.txt`
crudo → `claude-code-log` → HTML en `docs/` → GitHub Pages). Esta skill **complementa** ese
flujo: no lo reemplaza ni lo duplica.

---

## Regla dura: cero invención

**La bitácora se deriva de lo que realmente pasó en la sesión.** Nada más.

- Si un dato no está en la transcripción, en el diff del repo o en el output de un comando,
  **no se escribe**. Se deja el ítem con `(pendiente de confirmar)` o directamente se omite.
- No inferir resultados de experimentos que no se corrieron, ni métricas que no se midieron,
  ni decisiones que el usuario no tomó explícitamente.
- Si una decisión quedó a medias, se registra como *abierta*, no como cerrada.
- Ante duda sobre qué se hizo: preguntarle a Franco antes de escribir.

Esto no es cosmético. El director habilitó el uso de IA para redactar (§10 del CLAUDE.md del
repo), y **la única línea roja es la alucinación**. Una bitácora inventada invalida la
evidencia frente al tribunal.

---

## Paso 1 — Localizar el JSONL de la sesión

El directorio de proyecto de Claude Code se deriva del directorio **desde el que se lanzó
`claude`**, no del cwd actual. Verificado el 2026-09-15: una sesión trabajando en
`tfm-saocom-pinn` escribió su JSONL en `-Users-francobertoldi-Documents-Unir`.

Por eso hay que mirar los dos candidatos:

```bash
ls -lt ~/.claude/projects/-Users-francobertoldi-Documents-Unir/*.jsonl \
       ~/.claude/projects/-Users-francobertoldi-Documents-Unir-tfm-saocom-pinn/*.jsonl \
       2>/dev/null | head
```

El archivo correcto es **el más reciente por fecha de modificación**. Confirmarlo antes de
usarlo:

```bash
# 1) ¿Qué directorios de trabajo aparecen en el transcript?
grep -o '"cwd":"[^"]*"' <ruta-al-jsonl> | sort | uniq -c

# 2) ¿Los primeros mensajes coinciden con la sesión esperada?
head -n 5 <ruta-al-jsonl>
```

Si `cwd` no incluye `tfm-saocom-pinn`, es otra sesión: probar el siguiente de la lista.

El JSONL sirve para **repasar qué pasó** antes de redactar, y es el insumo del HTML
publicable del paso 4. No se edita.

---

## Paso 2 — Bitácora diaria (`docs/logs/bitacora.md`)

Archivo: `/Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/bitacora.md`.

Reglas:

- **Orden cronológico inverso**: la entrada más reciente va arriba, justo debajo del
  encabezado y del separador `---`.
- **Una entrada por día.** Antes de escribir, buscar si ya existe `## AAAA-MM-DD`:
  ```bash
  grep -n '^## ' /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/bitacora.md
  ```
  - **Existe** → se **amplía** la entrada del día: se agregan ítems nuevos a las subsecciones
    que correspondan y se actualiza «Pendiente para la próxima sesión». No se crea un
    segundo `##` con la misma fecha ni se reescribe lo ya asentado.
  - **No existe** → se inserta una entrada nueva arriba de todo.
- Fecha en formato `AAAA-MM-DD`, la del día real de trabajo.
- Los archivos listados se verifican contra el repo (`git status --short`, `git diff --stat`),
  no de memoria.

### Plantilla de entrada

```markdown
## AAAA-MM-DD — <título corto de la jornada>

**Qué se trabajó**
- <actividad concreta, con el archivo o sección sobre la que se trabajó>

**Decisiones tomadas**
- <decisión> — <por qué>. (Si quedó abierta: «abierta, falta decidir X».)

**Archivos creados o modificados**
- `ruta/al/archivo` — <qué cambió>

**Hallazgos**
- <hallazgo medido o verificado, con el número o la fuente que lo respalda>

**Pendiente para la próxima sesión**
- <lo que queda por hacer>
```

Subsecciones sin contenido real: omitirlas. No rellenar con «sin novedades».

---

## Paso 3 — Log de uso de IA (`docs/logs/ai-usage-log.md`)

Archivo: `/Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/ai-usage-log.md`.
Ya existe y tiene formato propio: **respetarlo**, agregando la entrada nueva **al final**
(ese archivo va en orden cronológico directo, al revés que la bitácora).

Estructura vigente de cada entrada —leer las últimas dos del archivo antes de escribir
para igualar el tono:

```markdown
## AAAA-MM-DD — Sesión N: <título>

**Asistente:** <modelo> (Claude Code CLI).

**Propósito de la sesión:**
- <objetivo>

**Archivos creados/modificados:**
- `ruta` (<detalle>).

**Aporte concreto de la IA:**
- **<tipo de aporte>**: <qué hizo exactamente>.

**Aporte del autor (Franco):**
- <decisiones, validaciones y criterio propio>.

**Pendiente para sesiones siguientes:**
- <lo que queda>.
```

El numerador de sesión sale de la última entrada del archivo, no se inventa.

Separar honestamente el aporte de la IA del del autor: es exactamente lo que el director
audita.

---

## Paso 4 — Recordar los pasos manuales

La skill **no puede** ejecutar `/export` ni mover archivos que todavía no existen. Al
terminar los pasos 1-3, mostrarle a Franco esta lista con las rutas ya resueltas (sustituir
`<session-id>` y `<NN>` por los valores reales del paso 1):

```
1) Dentro de esta sesión de Claude Code, ejecutar:
      /export
   Anotar la ruta absoluta del .txt que devuelve.

2) Mover el .txt crudo (sin editarlo — editarlo lo invalida como evidencia):
      mkdir -p /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/DD-MM-AAAA/conversaciones
      mv <ruta-del-export>.txt \
         /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/DD-MM-AAAA/conversacion_claude_tfm_AAAA-MM-DD.txt

3) Generar el HTML publicable desde el JSONL (no desde el .txt):
      mkdir -p /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/DD-MM-AAAA/conversaciones
      claude-code-log ~/.claude/projects/-Users-francobertoldi-Documents-Unir/<session-id>.jsonl \
        --output /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/DD-MM-AAAA/conversaciones/conversacion_claude_tfm_AAAA-MM-DD.html

4) Auditar el HTML antes de publicarlo (§6.5 del CLAUDE.md de Unir):
      open /Users/francobertoldi/Documents/Unir/tfm-saocom-pinn/docs/logs/DD-MM-AAAA/conversaciones/conversacion_claude_tfm_AAAA-MM-DD.html
   Revisar que no haya credenciales de space-track, claves de W&B ni contenido de .env.

5) Commitear:
      git add docs/logs/bitacora.md docs/logs/ai-usage-log.md docs/logs/DD-MM-AAAA/conversaciones/
      git commit -m "docs: bitácora y log de IA de la sesión AAAA-MM-DD"
```

Notas:

- El repo del TFM **todavía no tiene GitHub Pages configurado** (no existe estructura
  `docs/actividades/`). El paso 6.3 del CLAUDE.md de Unir aplica cuando se habilite; hasta
  entonces el HTML queda versionado en el repo como evidencia. No afirmar que hay una URL
  pública si nadie la configuró.
- `claude-code-log` ya está instalado en esta máquina (verificado el 2026-09-15 con
  `claude-code-log --help`; la CLI no expone `--version`). Si faltara:
  `uv tool install claude-code-log`.

---

## Verificación antes de dar el cierre por hecho

- [ ] El JSONL identificado tiene `cwd` con `tfm-saocom-pinn`.
- [ ] `grep -n '^## ' docs/logs/bitacora.md` muestra **una sola** entrada por fecha.
- [ ] Los archivos listados en la bitácora aparecen en `git status --short` o en el
      historial de commits del día.
- [ ] Cada afirmación de la entrada es rastreable a la transcripción, al repo o a un
      comando ejecutado.
- [ ] `docs/logs/ai-usage-log.md` tiene la entrada nueva al final, con el número de sesión
      correcto.
