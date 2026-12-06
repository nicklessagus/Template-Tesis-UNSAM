# AGENTS.md

Las reglas de este repositorio (estilo, notación, convenciones LaTeX y flujo de trabajo) viven en `CLAUDE.md`,
y el estado de trabajo en `ESTADO.md`. Este archivo existe solo para que otras herramientas (Copilot, Codex,
Cursor) lleguen a ellos.

Compilación: siempre con el `Makefile` (`make`, `make chapter-N`), nunca `xelatex` ni `biber` directamente.
Después de editar un `.tex`, correr `make check`.
