# Template Tesis Doctoral UNSAM

[![CI](https://github.com/nicklessagus/Template-Tesis-UNSAM/actions/workflows/ci.yml/badge.svg)](https://github.com/nicklessagus/Template-Tesis-UNSAM/actions/workflows/ci.yml)
[![Version](https://img.shields.io/github/v/tag/nicklessagus/Template-Tesis-UNSAM?label=version)](https://github.com/nicklessagus/Template-Tesis-UNSAM/tags)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Use this template](https://img.shields.io/badge/Use%20this-template-2ea44f?logo=github)](https://github.com/nicklessagus/Template-Tesis-UNSAM/generate)

Este template está diseñado para tesis de Doctorado en Ciencias Aplicadas y de la Ingeniería de la Universidad Nacional de San Martín (UNSAM), o cualquier otro programa similar que comparta la identidad y formato institucional.

## Usar este template

Hacé clic en **Use this template → Create a new repository** (el botón verde arriba a la derecha, o el badge de acá) para generar un repositorio nuevo con esta estructura y un historial limpio, sin forkear. Después, en tu copia:

1. **Completá `CLAUDE.md`**: contexto de la tesis (título, autor, director), tabla de notación y voz del autor. Es la fuente de verdad de los skills de Claude Code (ver más abajo).
2. **Editá la carátula**: variables `\titulo`, `\autor`, `\director`, `\institucion` al comienzo de `main.tex`.
3. **Escribí los capítulos** en `chapters/chapter-N.tex` y compilá con `make` (ver más abajo).
4. **Adaptá `scripts/check_config.json`** a la jerga y terminología de tu campo, y usá `ESTADO.md` para anotar qué se hizo último y qué sigue.

## Características principales
- Compilación modular por capítulos (cada capítulo es un archivo independiente en `chapters/`).
- Compilación global (`main.tex`) y por capítulo para agilizar el flujo de trabajo.
- Marca de agua de "BORRADOR" configurable y centralizada.
- Sistema de TODOs y lista de tareas pendientes al inicio del PDF.
- Makefile moderno, configurable, automático y silenciado (`nonstopmode`).
- Bibliografía centralizada (`bibliography.bib`) mediante `biblatex` (con soporte para comandos natbib).
- Clase personalizada (`tesis.cls`) estandarizando el formato UNSAM.
- Soporte completo para español y fuentes modernas a través del motor `XeLaTeX`.
- Chequeos mecánicos instantáneos sin compilar (`make check`): referencias rotas, labels duplicados, citas sin entrada en el `.bib` y estilo, extensibles por proyecto vía `scripts/check_config.json`.
- Skill `/biblio-check` para Claude Code (`.claude/skills/`): validación de los metadatos de `bibliography.bib` contra fuentes externas (ADS/CrossRef).
- Skill `/audit-chapter` para Claude Code (`.claude/skills/`): auditoría mecánica y estructural de un capítulo (refs, citas, notación, estilo) clasificada por severidad, read-only.
- Skill `/audit-thesis` para Claude Code: auditoría de la tesis completa (incongruencias entre capítulos, notación, hechos repetidos, documentación de soporte), read-only.
- Reglas para asistentes de IA en un único archivo, `CLAUDE.md`; `AGENTS.md` apunta a él para otras herramientas (Copilot, Codex, Cursor).

## Estructura sugerida
- `main.tex`: Documento principal (incluye preámbulo, resúmenes, caratula y agrupa los capítulos).
- `tesis.cls`: Clase personalizada con los márgenes, espaciados y paquetes estándar.
- `chapters/`: Directorio preparado para los capítulos individuales (ej. `chapter-1.tex`).
- `img/`: Directorio donde almacenar las imágenes y gráficos.
- `bibliography.bib`: Base de datos de referencias.
- `CLAUDE.md`: reglas del proyecto (estilo, notación, convenciones LaTeX) para asistentes de IA; `AGENTS.md` es un puntero a él.
- `ESTADO.md`: estado de trabajo (último hecho, próximo, abierto).

## Compilación con Makefile
Por comodidad, el proyecto incluye un `Makefile` listo para ejecutarse tanto de forma manual como a través de agentes IA.

- `make` o `make pdf`: Compila el proyecto entero (`main.tex`), resuelve bibliografía iterando las veces necesarias, traslada el output a `tesis.pdf` y limpia el directorio de remanentes (`.log`, `.aux`, etc.).
- `make chapter-1` (o 2, 3, etc.): Compila localmente dentro de `chapters/` el capítulo en particular, manteniendo los estilos y resolviendo su propia bibliografía. Ideal para tiempos de iteración rápidos en LaTeX.
- `make todos`: Genera un PDF rápido unicamente priorizando el renderizado de la lista de tareas `\listoftodos` (si están habilitadas y comentadas con la macro de `todonotes`).
- `make clean`: Limpia todos los archivos intermedios ensuciando la raíz y capítúlos.
- `make distclean`: Realiza idéntico a clean, pero además borra los PDFs finales (`tesis.pdf` y los de la carpeta de capítulos).
- `make check`: Chequeos mecánicos instantáneos sin compilar (requiere Python 3). Ver sección siguiente.
- `make check-chapter-1` (o 2, 3, etc.): Idéntico, pero acota el reporte a ese capítulo.

## Chequeos mecánicos (`make check`)

`scripts/check_tesis.py` valida en un segundo lo que un grep determinístico puede validar, sin gastar una compilación:

- **Errores** (exit 1): `\ref` a labels inexistentes, labels duplicados, citas sin entrada en `bibliography.bib`, `\label` dentro de un display sin numerar `\[...\]` (bug silencioso: la referencia imprime el número de sección), `\setcounter{chapter}` inconsistente con el número de archivo, `\includegraphics` sin archivo en `img/`.
- **Avisos** (no fallan): em-dashes, decimales con punto en math mode, `\citep` usado como sujeto de la oración, prefijo `img/` redundante, siglas glosadas dos veces o usadas antes de definirse (regla de glosa única), y los patrones de `scripts/check_config.json`, que de fábrica traen convenciones genéricas del castellano académico (siglas invariables en plural, «solo» sin tilde, `e.g.`/`i.e.`, anglicismos, dos puntos fuera de la negrita, bloques display separados del texto).

**Para trabajar sobre un capítulo** existe `make check-chapter-3` (calca el `chapter-3` de la compilación), que reporta únicamente los hallazgos de `chapters/chapter-3.tex` y devuelve exit 1 sólo si ese capítulo tiene errores. El escaneo sigue siendo global aunque el reporte se filtre: labels, referencias y citas cruzan capítulos, de modo que leer un archivo suelto daría por rota toda referencia a otro capítulo. El bloque `INFO` conserva los totales de la tesis completa.

Los comentarios `%` se ignoran siempre y el contenido de `\todo{}` se excluye de los avisos de estilo. **Para extender los chequeos al vocabulario de cada tesis** (terminología, grafías, frases vetadas) alcanza con agregar pares regex/mensaje en `scripts/check_config.json`, sin tocar el script; el mismo archivo permite whitelistear referencias rotas conscientes (placeholders) y desactivar la convención de coma decimal.

## Skill `/biblio-check` (Claude Code)

En `.claude/skills/biblio-check/` se incluye un skill para quienes usen Claude Code: valida el **contenido** de cada entrada citada de `bibliography.bib` contra fuentes externas (ADS, CrossRef, arXiv), es decir, que título, autores, año, journal y DOI correspondan realmente al mismo paper. Detecta entradas con metadatos mezclados, duplicados y campos malformados, y propone el bloque BibTeX corregido sin modificar nada por sí mismo (`make check` solo verifica que las keys citadas *existan*; este skill verifica que digan la verdad).

## Skill `/audit-chapter` (Claude Code)

En `.claude/skills/audit-chapter/` se incluye un skill que audita un capítulo (`chapters/chapter-N.tex`) contra el perfil de estilo y las convenciones de notación del proyecto, la bibliografía y las referencias cruzadas. Clasifica los hallazgos por severidad (A técnicos, B sustantivos, C estilo, E estructura; con `--deep` agrega D citación y E-semántico) para discutirlos ítem por ítem **antes** de editar: es read-only, no aplica fixes por sí mismo. Con `--save` persiste el reporte completo en `AUDITORIA-cap-N.md`.

El skill lee la tabla de notación y el perfil de estilo desde **`CLAUDE.md`, que el template incluye como esqueleto a rellenar** (ver sección siguiente): la tabla de símbolos reservados viene vacía y el perfil de estilo trae las convenciones formales genéricas (sin em-dash, decimales con coma, frases vetadas, referencias cruzadas RAE) más una sección "voz del autor" para completar. Sin un `CLAUDE.md` completo, `audit-chapter` corre igual los chequeos mecánicos (refs, citas, estructura) y saltea los de notación y estilo.

## Skill `/audit-thesis` (Claude Code)

En `.claude/skills/audit-thesis/` se incluye un skill que audita la tesis completa: lo que `/audit-chapter` no ve por ser per-capítulo (colisiones de notación entre capítulos, hechos numéricos repetidos que no coinciden, promesas «se desarrolla en el capítulo X» incumplidas, `CLAUDE.md` y `ESTADO.md` desactualizados respecto de los `.tex`). Escribe el reporte en `AUDITORIA-general.md` con IDs estables; con `--mark` deja marcadores `\todo{AUDIT <id>: ...}` en los hallazgos [A] y [B]. No aplica fixes.

## `CLAUDE.md` (esqueleto a rellenar)

El archivo `CLAUDE.md` es la fuente de verdad que consumen los skills de Claude Code (notación, perfil de estilo, convenciones del proyecto). **Se entrega como esqueleto**: hay que completarlo con los datos y las convenciones de cada tesis antes de que rinda al máximo. Qué rellenar:

- **Contexto del proyecto**: título, autor, director, institución, tema (placeholders al inicio).
- **Tabla de notación matemática**: qué letra/símbolo se reserva para qué cantidad (una sola acepción por símbolo). La tabla viene vacía; `audit-chapter` la usa para detectar colisiones de notación.
- **Voz del autor**: las frases características, giros y "lo que NO suena como el autor", que dependen de cada persona. Las convenciones formales genéricas (RAE, coma decimal, em-dash, clichés) ya vienen cargadas.

El estado de trabajo no va en `CLAUDE.md` sino en `ESTADO.md` (último hecho, próximo, abierto), que se lee al empezar una sesión y se actualiza al cerrarla.

Mientras el esqueleto esté sin rellenar, los skills funcionan en modo degradado (solo lo mecánico); no es un error, es lo esperado hasta que lo completes.

## Requisitos
- Motores y Paquetes de TeX Live o MiKTeX:
  - `XeLaTeX`
  - `biber`
- Paquetes esenciales incluidos en el `.cls`: `subfiles`, `todonotes`, `draftwatermark`, `hyperref`, `polyglossia` (español), `fontspec`, entre otros habituales.
- Patrones de silabación en español: en instalaciones parciales de TeX Live hay que instalarlos aparte (`texlive-lang-spanish` en Debian/Ubuntu). Sin ellos el documento compila igual, pero XeLaTeX no corta palabras a fin de línea.

## TODOs y notas (`todonotes`)

El paquete `todonotes` está cargado por defecto en `tesis.cls`. Variantes habituales:

- `\todo{texto}` — nota al margen (útil para recordatorios cortos sobre una palabra o una frase puntual).
- `\todo[inline]{texto}` — bloque destacado dentro del cuerpo del texto, ideal para placeholders de párrafos o secciones enteras todavía no escritas.
- `\missingfigure{descripción}` — caja gris con un ícono de imagen pendiente; útil mientras no se tenga la figura final.
- `\listoftodos` — listado de todos los TODOs del documento (lo usa `make todos` para generar un PDF rápido con la lista de pendientes).

## Resaltar un párrafo (`destacado`)

`tesis.cls` define el entorno `destacado` (basado en `mdframed`) para resaltar un
párrafo con una barra vertical fina en el color institucional al margen izquierdo,
sin fondo ni recuadro y seguro ante saltos de página. Es una alternativa más sobria
que poner el párrafo entero en negrita. Uso:

```latex
\begin{destacado}
Idea o resultado que conviene señalar.
\end{destacado}
```

El grosor de la barra (`linewidth`), el color (`linecolor`) y la separación con el
texto (`innerleftmargin`) se ajustan en la definición del entorno dentro de `tesis.cls`.

## Personalización Rápida
- **Carátula e Información**: Editar el comando de variables propias de la tesis (`\titulo`, `\autor`, `\director`, `\institucion`) al comienzo de `main.tex`.
- **Marca de agua**: En `main.tex`, descomentar la línea de `\draftwatermarkon` para activar en toda la tesis el texto cruzado "DRAFT". Si se compila un capítulo modular y se desea marca de agua, conviene pasar temporalmente este comando al interior de ese capítulo.
- **Formato avanzado**: Editar `tesis.cls` si se necesita alterar jerarquías de TOC, modificar la inter-línea o reajustar los escudos de la universidad.
- **Flujo con LLMs**: Completar `CLAUDE.md` (contexto, voz del autor, notación) para adecuar el asistente IA a la tesis; `AGENTS.md` no necesita cambios.

## Integración continua (CI)

El workflow `.github/workflows/ci.yml` (badge de CI arriba) corre en cada push y pull request a `main`, en dos jobs:

- **Chequeos mecánicos**: ejecuta `make check` (Python, sin TeX). Segundos.
- **Compilar PDF**: compila la tesis con XeLaTeX + biber dentro del contenedor oficial `texlive/texlive`, igual que `make` en local, y sube `tesis.pdf` como artefacto descargable de la corrida. Garantiza que el template siempre compila.

## Licencia

Publicado bajo licencia [MIT](LICENSE): usá, modificá y redistribuí libremente, conservando el aviso de copyright.
