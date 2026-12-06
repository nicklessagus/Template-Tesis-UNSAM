---
name: audit-thesis
description: Audit the WHOLE thesis (all chapters/*.tex + main.tex + support docs) for cross-chapter incongruencies, broken references, notation collisions, factual inconsistencies, style, structure, compile health, and drift in CLAUDE.md / ESTADO.md. Trigger on /audit-thesis, "auditoría general", "audit thesis", "revisar la tesis completa", "auditar todo el informe". Complements /audit-chapter (single-chapter detail). Writes the full report to AUDITORIA-general.md and a summary in chat. Read-only by default; NEVER apply fixes. With --mark, inserts \todo{AUDIT <id>: ...} markers at A/B findings (the only write allowed besides the report).
---

# audit-thesis

Auditoría integral de la tesis: todo lo que `/audit-chapter` no cubre por ser
per-capítulo, más una pasada global de los checks mecánicos. Produce un reporte
clasificado con IDs estables para discutir item por item; **no aplica fixes**
(la única excepción son los marcadores `--mark` y el archivo de reporte).

## When to use

Trigger on:
- `/audit-thesis` (canonical form), con flags opcionales.
- Pedidos globales: "auditá la tesis completa", "revisá todo el informe",
  "buscá incongruencias entre capítulos", "auditoría general".

Do **NOT** trigger on:
- Auditoría de un solo capítulo → `/audit-chapter <N>`.
- Correcciones puntuales de línea o reescritura de un pasaje.
- Preguntas puras de bibliografía → `/biblio-check`.

## Flags

- `--deep` — además de los checks mecánicos, spawnea un sub-agente `Explore`
  por capítulo con contenido real (brief: gaps de citación, saltos lógicos,
  definiciones duplicadas, autoría borrosa; mismo prompt que el paso 6 de
  `audit-chapter`). Lento (~3-5 min por capítulo, corren en paralelo).
- `--mark` — inserta marcadores en los `.tex` para los hallazgos [A] y [B]
  (y los [E] puntuales de reubicación): `\todo{AUDIT <id>: <resumen corto>}`
  en prosa, `\todo[inline]{...}` si el texto es largo, y comentario
  `% AUDIT <id>: ...` cuando el lugar no admite `\todo` (preámbulo de
  `main.tex`, headers comentados de capítulo, dentro de captions). El `<id>`
  debe coincidir con el del reporte. Después de marcar, **recompilar con
  `make`** para verificar que ningún marcador rompe la compilación.
  Sin este flag la auditoría es estrictamente read-only.
- `--no-save` — omite el archivo de reporte (solo resumen en chat). Por
  defecto el reporte completo SÍ se escribe (a diferencia de `audit-chapter`):
  una auditoría global produce demasiados hallazgos para inlinear.

## Inputs to load before starting

1. `CLAUDE.md` — **fresco en cada corrida**: tabla de notación (o
   `NOTACION.md`, si el proyecto la separó), alcance de decoradores como el
   hat, perfil de estilo, mapa de la tesis y decisiones vigentes. Si es todavía
   el esqueleto sin rellenar, saltear los pasos de notación y estilo propio y
   decirlo en el reporte.
2. `ESTADO.md` — estado de trabajo declarado; se contrasta en el paso 8.
3. Todos los `chapters/chapter-*.tex`, `main.tex`, `tesis.cls` (macros
   propias), `bibliography.bib`.
4. Los headers comentados de cada capítulo, si los hay (p.ej.
   `% QUÉ VA ACÁ / NO VA`): son el mapa declarado del capítulo y se contrastan
   contra el contenido real.
5. Los `\todo` del autor se **cuentan y listan como máximo**; su contenido no
   se analiza ni se critica.

## Severity rubric

- **[A]** — Errores técnicos y colisiones duras. Refs rotas, labels duplicados,
  citas sin entrada en bib, `\label` dentro de display sin numerar que se
  referencia como ecuación, colisiones de símbolos reservados, hechos
  numéricos contradictorios entre capítulos, errores visibles en portada.
- **[B]** — Coherencia sustantiva. Promesas entre capítulos incumplidas o
  desalineadas ("se define en el cap. X" y no está), headers de capítulo
  desactualizados respecto de decisiones vigentes, referencias a historia
  interna del desarrollo que el lector no conoce, valores presentados como
  decididos que `ESTADO.md` marca pendientes, párrafos rotos/scaffold en
  secciones que se declaran terminadas, decoradores inconsistentes donde
  `CLAUDE.md` fija regla.
- **[C]** — Estilo y micro-fixes (globales y de variante cruzada): em-dash,
  frases vetadas, `\citep` como sujeto, apellidos compuestos con guion simple,
  separadores de miles/decimales, variantes de grafía entre capítulos.
- **[E]** — Estructura: autorreferencias al propio capítulo, transiciones
  rotas, párrafos puente en la subsección equivocada, desbalance de secciones.
- **[S]** — Documentación de soporte: `CLAUDE.md` / `ESTADO.md` vs estado real
  de los `.tex`, skills desactualizados.

## Process

Usar Bash/grep para lo mecánico y Read para inspección. Compilar **solo** vía
`make` (nunca xelatex/biber directo). Los pasos 2-8 son independientes entre
sí; los greps pueden correr en paralelo.

### Step 1 — Inventario global

Por capítulo: líneas, `\section`/`\subsection`, `\todo` (solo conteo), citas
únicas, labels, ecuaciones, figuras. Contrastar con el mapa de la tesis de
`CLAUDE.md` en el paso 8.

### Step 2 — Integridad mecánica [A]

- **`make check`** primero: cubre refs↔labels, labels duplicados, citas↔bib,
  `\label` en display sin numerar, `\setcounter{chapter}` y assets de
  `\includegraphics`. Reportar sus errores como [A] y sus avisos en [C].
- Lo que `make check` no ve: una ref rota dentro de un `\todo` del autor se
  reporta igual (genera warning real), aclarando que es un placeholder
  consciente; labels generados por macros propias de `tesis.cls`.
- **Compilación completa**: `make` en background. El Makefile borra el log al
  terminar: capturar warnings desde la salida del comando, no desde `main.log`.
  Reportar: undefined references, multiply defined, errores.

### Step 3 — Colisiones de notación [A]

Releer la tabla de notación y construir un **mapa símbolo → significado por
capítulo** para todos los símbolos e índices que la tabla declara reservados.
Reportar como [A] todo símbolo con dos significados (dentro de un capítulo o
entre capítulos), citando ambas ubicaciones. Además:

- Índices reservados usados para otra cosa (buscar también en captions).
- Un mismo conteo con dos letras en capítulos distintos (debe ser UNA
  convención en toda la tesis).
- Alcance de decoradores (hat, `^\mathrm{true}`): contrastar cada sección
  contra el listado de `CLAUDE.md`. Uso sistemático fuera del listado → [B]
  pregunta, no [A] (misma regla que audit-chapter).
- Notación de código en math (`[:,k]`, `snake_case` en `\mathrm`) → [B]/[C].
- Si `CLAUDE.md` adopta la tipografía ISO 80000-2: matriz pelada (`$A$`) donde
  el contexto la trata como matriz → [B].

### Step 4 — Consistencia factual cross-capítulo [A]/[B]

Extraer y tabular los **hechos numéricos que se repiten** en más de un
capítulo (tamaños de muestra, umbrales, parámetros de datos, versiones de
software o de datos, rangos) y diff-earlos. Cada discrepancia se reporta con
TODAS las ubicaciones y, si uno de los relatos está verificado por el autor,
proponerlo como canónico.

### Step 5 — Promesas y scaffolding desalineado [B]

- **Promesas**: grep de `se (desarrolla|justifica|discute|calibra|detalla).*(capítulo|sección)~\\ref`
  y verificar que el destino tenga prosa real (no solo `\todo`). Las promesas
  a secciones-scaffold se listan como checklist, no como error.
- **Headers comentados** de cada capítulo vs el contenido real y vs las
  decisiones vigentes de `CLAUDE.md`.
- **Historia interna**: menciones a mecanismos reemplazados o nomenclatura
  interna del código (nombres de variables, códigos de experimento) que el
  lector no conoce.
- **Placeholders**: texto de ejemplo con números de capítulo corridos,
  captions "[pendiente]", figuras vacías, `\lipsum` olvidado.

### Step 6 — Estilo global [C]

La tabla del Step 4 de `audit-chapter` aplicada a TODOS los capítulos, más los
checks que solo tienen sentido en cruce:

| Check | Detalle |
|---|---|
| `\citep` como sujeto | `(En|en|de|por|documentada en) \\citep\{` → sugerir `\citet` |
| Apellidos compuestos | `Lomb-Scargle`, `Kullback-Leibler`, `Moore-Penrose` con guion simple → `--` |
| Grafías variantes | el mismo nombre propio, objeto o sigla escrito de dos formas entre capítulos |
| Símbolos con dos grafías | `p_\mathrm{rot}` vs `P_\mathrm{rot}`; `s_{\min}` vs `s_\mathrm{min}` |
| Restos legacy | `\rm` viejo, `\eqref` vs `ecuación~\ref`, subíndices descriptivos en itálica (`v_{rad}`) vs `\mathrm` |
| Números | coma de miles en math (`115,000`), punto de miles en prosa (`3.740`): ambos ilegibles en castellano |
| Rutas de figura | prefijo `img/` en `\includegraphics` (convención: sin prefijo) |
| Terminología doble | un mismo concepto con dos nombres entre capítulos; títulos en inglés sueltos |

### Step 7 — Estructura [E]

- `capítulo~\ref{chap:X}` **dentro del propio capítulo X** → "este capítulo".
- Secciones que terminan en dos puntos contra un título (transición rota).
- Párrafos puente que introducen la subsección siguiente pero viven en la
  anterior.
- Capítulos con una sola `\section` conteniendo todo (desbalance).
- Subsecciones que son pilas de figuras sin prosa (si ya están en [B] como
  scaffold, no doblar).

### Step 8 — Documentación de soporte [S]

- **`CLAUDE.md` vs `.tex`**: mapa de la tesis y decisiones vigentes contra el
  contenido real. `AGENTS.md` es solo un puntero a `CLAUDE.md`: verificar que
  siga siéndolo y no vuelva a acumular reglas.
- **`ESTADO.md` vs `.tex`**: estados declarados ("falta prosa", "falta fijar X")
  que el `.tex` ya resolvió, o al revés (el `.tex` presenta como decidido algo
  que `ESTADO.md` marca pendiente → confirmar con el autor, no asumir).
- **Skills**: referencias internas rotas (firma de macros, secciones citadas).

### Step 9 — `--deep` (opcional)

Un sub-agente `Explore` por capítulo con contenido real (>30% redactado),
con el brief del paso 6 de `audit-chapter` (gaps de citación [D], saltos
lógicos, definiciones duplicadas, autoría borrosa). Correrlos en paralelo.
Advertir el costo/tiempo antes de lanzar.

### Step 10 — Reporte

**Siempre** resumen en chat, agrupado por severidad, con IDs estables
(A1, A2, …, B1, …, S1, …) y máx. 3-5 items inline por categoría
("+N más en el archivo"). **Salvo `--no-save`**, escribir el reporte completo
a `AUDITORIA-general.md` (raíz del repo) con fecha, cada hallazgo con:
ubicación exacta (`archivo:línea`), snippet, problema, sugerencia. Los IDs
del archivo son los que usa `--mark`, y deben mantenerse estables si la
auditoría se re-corre (append de fecha, no renumerar los ya discutidos).

Cerrar el chat con la pregunta de por dónde arrancar (discutir item por item,
aplicar de a uno, commits atómicos).

### Step 11 — `--mark` (opcional, único write sobre los `.tex`)

Solo con el flag explícito. Reglas:

1. Marcar solo hallazgos [A] y [B] (y los [E] de reubicación puntual). Los
   [C] masivos NO se marcan uno a uno: quedan en el reporte.
2. Formato: `\todo{AUDIT <id>: <resumen en una frase>}` pegado al pasaje;
   `\todo[inline]{...}` si necesita más de ~25 palabras.
3. Donde `\todo` no compila o no corresponde (preámbulo, headers comentados,
   dentro de una caption): comentario `% AUDIT <id>: ...` en la línea.
4. Escapar `_` (`\_`) y evitar `%`, `&`, `#` en el texto del marcador; math
   inline (`$...$`) está permitido.
5. **Nunca** editar ni anidar dentro de un `\todo` del autor.
6. Al terminar: `make` completo para verificar que nada rompe, y reportar el
   conteo (`make check` lo informa en la línea `INFO`). Los marcadores se
   listan con `make todos`.
7. Los marcadores son del flujo de auditoría: se borran al aplicar el fix
   correspondiente (no dejar AUDIT huérfanos post-fix).

## Important notes

- **Read-only por defecto.** Sin `--mark`, ningún Edit sobre `.tex`; el único
  Write es `AUDITORIA-general.md`.
- **Releer `CLAUDE.md` en cada corrida**: los checks de este skill son
  ilustrativos; la fuente de verdad es `CLAUDE.md` y evoluciona.
- **`\todo` del autor**: listar/contar como máximo; no analizar ni criticar su
  contenido.
- **Conservador con [C]**: formular dudosos como pregunta. Los en-dash `--`,
  `–` y guiones de rango/apellido NO se flagean (solo em-dash).
- **No duplicar con `/audit-chapter`**: si el usuario quiere profundidad
  en un solo capítulo, derivar ahí; este skill prioriza el cruce.
- **Compilar solo con `make`**, en background si es la tesis completa. No
  inferir salud de compilación desde `main.log` (el Makefile lo limpia):
  capturar la salida del propio comando.
- **Honestidad de reporte**: si un valor del `.tex` contradice a `CLAUDE.md` o
  `ESTADO.md`, reportarlo como pregunta al autor; nunca asumir que el texto
  más nuevo es la decisión.
