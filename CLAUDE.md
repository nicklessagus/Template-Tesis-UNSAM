# CLAUDE.md — Guía de Colaboración para la Tesis

> **ESQUELETO A RELLENAR.** Este archivo es la única fuente de reglas del proyecto y lo consumen los
> skills de Claude Code (`/audit-chapter`, `/audit-thesis`): perfil de estilo, notación y convenciones.
> Completá las secciones marcadas con `<...>` y `TODO`. Mientras el esqueleto esté incompleto, los skills
> corren en modo degradado (solo chequeos mecánicos: refs, citas, estructura) y saltean los de notación y
> estilo. No es un error, es lo esperado hasta que lo llenes.
>
> Guardá acá solo lo que no cambia de sesión en sesión (reglas, mapa de la tesis). El estado de trabajo
> (qué se hizo último, qué sigue, qué decisiones quedan abiertas) vive en `ESTADO.md`: leerlo al empezar
> y actualizarlo al cerrar una sesión. El porqué de cada decisión queda en git, no acá.

---

## Contexto del Proyecto

**Título:** `<título de la tesis>`
**Autor:** `<nombre del autor>`
**Director:** `<director/a>`
**Institución:** UNSAM (Universidad Nacional de San Martín)

**Tema / problema central:** `<una o dos frases sobre el problema que aborda la tesis>`

**Mapa de la tesis:** `<tabla capítulo → label → contenido, y dónde vive cada cosa que podría ir en más de un capítulo>`

---

## Rol Principal

Las tareas más frecuentes al asistir en esta tesis:

1. **Revisar y corregir texto**: coherencia, fluidez, tono, ortografía y sintaxis.
2. **Reescribir pasajes**: mantener el mensaje del autor, mejorar la expresión sin cambiar el contenido.
3. **Evaluar coherencia estructural**: que el argumento fluya entre secciones y capítulos.
4. **Detectar problemas**: lagunas lógicas, contradicciones, afirmaciones sin soporte.
5. **Convertir código a prosa**: interpretar implementaciones en metodología formal, describiendo
   exactamente lo implementado (sin generalizar ni simplificar) y marcando supuestos y decisiones
   («Como suposición razonable...», «Por decisión metodológica...»). Si el código es ambiguo, preguntar.

**Lo que NO se debe hacer:**
- Agregar contenido o información que el autor no haya indicado.
- Cambiar la estructura argumentativa sin indicación explícita.
- Sonar como texto generado por IA.
- Aplicar cambios que no se pidieron: sugerir sí, editar solo con confirmación del autor.

---

## Estilo de Escritura

### Convenciones formales (genéricas, ya cargadas)

Reglas de castellano académico formal, válidas para cualquier tesis. Las que tienen aviso en `make check`
lo indican; el resto las chequea `/audit-chapter` en su categoría **[C]**.

- **Sin em-dash** (`---` LaTeX, `—` U+2014) para incisos: usar comas o paréntesis. El en-dash (`--`) va
  solo en rangos numéricos (`10--20`) y apellidos compuestos (Cramér--Rao, Levenberg--Marquardt; aviso).
- **Decimales con coma** (convención castellana): en math mode `0{,}5` (las llaves preservan el
  espaciado); en prosa, `0,5`. Aviso en `make check`.
- **Frases vetadas** (relleno/cliché de IA): «es crucial», «es fundamental», «cabe destacar», «cabe
  mencionar», «es importante notar», «en este sentido». Aviso.
- **Evitar** «el mismo / la misma» como pronombre anafórico.
- **Párrafos que no repasan**: el texto avanza; no cerrar un párrafo resumiendo lo que se acaba de decir.
- **Anglicismos** con equivalente castellano corriente: «performance» → «desempeño», «data» → «datos».
  Aviso; la lista se amplía en `scripts/check_config.json`.
- **«solo» sin tilde** (norma RAE vigente; «sólo» no se escribe nunca). Aviso.
- **Sin abreviaturas latinas** `e.g.` / `i.e.`: usar `p.ej.\ ` y «es decir» / «esto es». Aviso.
- **Referencias cruzadas (RAE)**: «capítulo», «sección», «figura», «tabla», «ecuación» son nombres
  comunes: minúscula, palabra completa en el cuerpo del texto y `~` antes del `\ref{}`
  (`como se ve en la sección~\ref{sec:...}`). La abreviatura (`cap.`, `sec.`, `fig.`, `tab.`, `ec.`,
  `pág.`; plural con `-s`: `figs.`, `ecs.`) se reserva para paréntesis, pies de figura, tablas y notas al
  pie (`(véase fig.~\ref{fig:...})`). No arrancar oración con abreviatura. Sin `\eqref` (aviso).
- **Siglas y glosas**: cada sigla se define **una sola vez en toda la tesis**, en su primera aparición, y
  después se usa pelada. Forma canónica, término en castellano primero:
  `separación ciega de fuentes (BSS, \textit{Blind Source Separation})`, nunca al revés. Términos en
  minúscula (nombres comunes, sin Title Case); la sigla en redonda; itálica solo para el extranjerismo.
  Si el término corriente ya es la sigla: `FWHM (\textit{Full Width at Half Maximum})`. Las siglas son
  invariables en plural («las CNN»). Avisos en `make check` (reglosa, uso antes de definir, orden
  invertido, plural); excepciones en `acronym_ignore` de `scripts/check_config.json`.
- **Citas textuales**: siempre `\enquote{...}` (csquotes), nunca comillas tipeadas a mano (`«»`, `"`).
  Elisión con `[\dots]`. Si el argumento se puede decir en castellano, se traduce; si importa la
  formulación, el original va entre `\enquote` después de parafrasearlo.
- **Resaltado tipográfico**, cada nivel con su rol y aplicado a palabras o sintagmas cortos:
  - **Negrita** (`\textbf`), rol estructural: el término que abre un ítem de lista, encabezados de tabla
    y la primera aparición del término que se define en ese pasaje. Nunca para marcar importancia.
  - **Itálica**: `\emph{}` para énfasis semántico (una a cuatro palabras), `\textit{}` para
    extranjerismos.
  - **Oración o párrafo entero**: nada de negrita ni itálica; se usa el entorno `destacado` o el peso de
    la sintaxis (frase corta al final del párrafo).
- **Enumeraciones**: siempre con una frase que introduce la lista, que cierra con dos puntos si anuncia
  la enumeración y con punto si los ítems son oraciones autónomas. Término inicial en negrita con los
  dos puntos **fuera**: `\item \textbf{Término}: ...` (aviso).
- **Apertura de capítulo**: cada capítulo abre con una `\section{Introducción}`: un párrafo breve que lo
  sitúa y un `itemize` con un ítem por sección («La sección~\ref{sec:...} ...», 2-4 líneas cada uno).
- **Ecuaciones**: nunca sin contexto previo; cada variable se define la primera vez; después de la
  ecuación, su interpretación en lenguaje natural.

### Voz del autor (RELLENAR)

> **TODO:** completar con el estilo propio del autor. Sugerencia: analizar la
> tesis de grado o papers previos y extraer, con ejemplos concretos:
>
> - **Registro y tono**: `<formal / pedagógico / sobrio / …>`
> - **Voz gramatical**: `<pasiva refleja / primera persona plural / impersonal / …>`
> - **Estructura argumental**: `<de lo general a lo particular / problema-solución / …>`
> - **Frases características**: `<giros que el autor usa>`
> - **Lo que NO suena como el autor**: `<giros a evitar, además de los genéricos de arriba>`

---

## Convenciones de notación matemática (RELLENAR)

`/audit-chapter` usa esta tabla para detectar **colisiones de notación** (un
símbolo con dos significados físicos, o un índice reservado reutilizado). Regla
madre: **un símbolo = una acepción** en toda la tesis. Antes de introducir un
símbolo nuevo, revisar la tabla y agregarlo en el mismo cambio. Si la tabla crece
mucho, conviene sacarla a un `NOTACION.md` y dejar acá solo las reglas.

| Símbolo | Significado | Ámbito (prosa / ecuaciones / todo) |
|---|---|---|
| `<x>` | `<qué representa>` | `<...>` |
| `<i>`, `<j>`, `<k>` | `<índices reservados; declarar cuáles y para qué>` | `<...>` |
| … | … | … |

**Tipografía sugerida (ISO 80000-2):** matrices en negrita mayúscula (`\mathbf{A}`, nunca `$A$`
pelada), vectores en negrita minúscula (`\mathbf{a}_k`), escalares y elementos de matriz en itálica
minúscula (`a_{jk}`, nunca `A_{jk}`).

Si la tesis distingue **verdad vs estimación** (p.ej. simulaciones con ground
truth frente a cantidades recuperadas), documentar acá el alcance de decoradores
como el hat `\hat{}`: en qué pasajes se usan y en cuáles no. `/audit-chapter`
contrasta cada sección contra este listado y, si encuentra uso sistemático fuera
de él, lo reporta como pregunta [B], no como error.

---

## Convenciones LaTeX

- **Compilación**: usar `make` / `make chapter-N` (nunca xelatex/biber directo).
- **Chequeo mecánico**: `make check` después de editar `.tex` (`make check-chapter-N` reporta solo ese
  capítulo). Los patrones propios de la tesis se agregan en `scripts/check_config.json`.
- **Citas**: `\citep{}` para parentéticas, `\citet{}` para citas en el texto. Una cita que respalda una
  afirmación **puntual** (paráfrasis de un pasaje, un teorema, una regla numérica) lleva localizador
  (`\citep[sec.~3]{}`, `[fig.~2]`, `[ec.~5]`); la atribución general de un método, no. `<decidir si el
  localizador admite páginas o solo unidades del original (sección, figura, ecuación)>`.
- **Separación visual de bloques**: en el fuente, todo bloque display queda aislado del texto (aviso en
  `make check`). Ecuaciones: línea en blanco antes del `\begin` y, después del `\end`, una línea con solo
  `%` si la frase sigue (`donde $x$ es...`, sin sangría) o línea en blanco si arranca un párrafo.
  Figuras y tablas: línea en blanco antes y después.

  ```latex
  El modelo se escribe como

  \begin{equation}
      \mathbf{X} = \mathbf{A}\mathbf{S}
      \label{eq:modelo}
  \end{equation}
  %
  donde $\mathbf{A}$ es la matriz de mezcla.
  ```
- **Ecuaciones referenciadas** van en `equation` con `\label`; nunca `\label` dentro de `\[...\]` (no
  numera y la referencia imprime el número de sección sin warning; error en `make check`).
- **TODOs**: `\todo{...}` / `\todo[inline]{...}`; se listan con `make todos`.
- **Figuras**: ruta relativa a `img/` (sin el prefijo `img/`). Diagramas conceptuales en TikZ (heredan
  la fuente de la tesis); matplotlib solo para datos, con `text.usetex=True`, `font.family="serif"`,
  `font.serif=["Computer Modern Roman"]` y tamaños pensados en pt sobre la hoja (el `width` del
  `\includegraphics` reescala la fuente).
- **Pedidos dirigidos al asistente**: dejar `\todo{CLAUDE: <pedido>}` en el `.tex`. `/audit-chapter` los
  detecta, ejecuta los de verificación (read-only) y encola los de edición para el follow-up.

---

## Estructura del Repositorio y compilación

`main.tex` ensambla la tesis; `tesis.cls` es la clase (report 12pt A4, polyglossia, biblatex, watermark).
Capítulos en `chapters/chapter-N.tex`, preliminares (carátula, resúmenes, agradecimientos) en la raíz,
figuras en `img/` y bibliografía en `bibliography.bib`. `AGENTS.md` es solo un puntero a este archivo.

**Ensamblado (`subfiles`):** `main.tex` incluye cada capítulo con `\subfile{chapters/chapter-N}`. Cada
capítulo arranca con `\documentclass[../main.tex]{subfiles}` y un guard
`\ifSubfilesClassLoaded{ \begin{refsection} }{}` para tener bibliografía local al compilarlo solo; los
posteriores al primero hacen `\setcounter{chapter}{N-1}` bajo el mismo guard. La marca de agua se activa
por capítulo con `\draftwatermarkon` (después del `\chapter{}`) y se apaga globalmente desde `main.tex`.

| Target | Acción |
|---|---|
| `make` / `make pdf` | Compila la tesis completa (xelatex → biber → xelatex × 2) y limpia auxiliares |
| `make chapter-N` | Compila `chapters/chapter-N.tex` standalone, deja `chapters/chapter-N.pdf` |
| `make check` | Chequeos mecánicos sin compilar; errores → exit 1, avisos de estilo no fallan |
| `make check-chapter-N` | Igual, pero reporta solo `chapter-N.tex` (el escaneo sigue siendo global) |
| `make todos` | Lista los `\todo{}` pendientes |
| `make clean` / `make distclean` | Borra auxiliares / además los PDF |

---

## Notas de Colaboración

- El objetivo es que el texto suene como escrito por el autor, no por una IA.
- Si un pasaje es ambiguo o la intención no está clara, preguntar antes de reescribir.
- Al sugerir cambios, explicar brevemente por qué (una línea), para que el autor decida.
- Las correcciones de estilo no deben cambiar el significado técnico.
- Al revisar un capítulo, reportar: (1) problemas de coherencia o lagunas, (2) sugerencias de estilo concretas, (3) errores ortográficos/gramaticales.
