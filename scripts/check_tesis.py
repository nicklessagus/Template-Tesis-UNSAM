#!/usr/bin/env python3
r"""Chequeos mecánicos de la tesis (make check).

Valida lo que un grep determinístico puede validar, sin compilar:

ERRORES (exit 1):
  - \ref/\eqref/\autoref a labels inexistentes (menos whitelist)
  - labels duplicados
  - citas sin entrada en bibliography.bib
  - \label{eq:...} dentro de display sin numerar \[...\] (imprime nro de
    sección al referenciarse, sin warning de LaTeX)
  - \setcounter{chapter}{N} inconsistente con el número de capítulo
  - \includegraphics sin archivo en img/

AVISOS (no fallan):
  - em-dash (--- o U+2014) fuera de comentarios y \todo
  - decimales con punto en math mode (convención castellana: coma, 0{,}5)
  - \citep como sujeto de la oración (-> \citet)
  - prefijo img/ en \includegraphics (redundante con \graphicspath)
  - siglas reglosadas o usadas antes de definirse (regla de glosa única)
  - patrones del proyecto definidos en scripts/check_config.json

Uso: check_tesis.py [N]  (make check / make check-chapter-N). Con N, el escaneo
sigue siendo global (labels, bib y siglas cruzan capítulos) y solo se filtra el
reporte al capítulo N; el exit code refleja los errores de ese capítulo.

El contenido de comentarios (%) se ignora siempre; el de \todo{} se ignora
para los AVISOS de estilo (los todos son notas del autor) pero se incluye en
los chequeos mecánicos (un \ref roto dentro de un \todo genera warning real).

Para EXTENDER los chequeos al vocabulario de cada tesis, editar
scripts/check_config.json (no hace falta tocar este script):
  {
    "whitelist_refs":  ["fig:pendiente", ...],   // refs rotas aceptadas
    "check_decimal_comma": true,                  // false si se usa punto decimal
    "acronym_ignore":  ["PCA", ...],              // siglas exceptuadas de la glosa única
    "warn_patterns": [                            // regex propios del proyecto
      {"pattern": "...", "message": "..."},
      ...
    ]
  }
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "scripts" / "check_config.json"
BIB_PATH = ROOT / "bibliography.bib"

TEX_FILES = sorted(ROOT.glob("chapters/chapter-*.tex")) + [ROOT / "main.tex"]
TEX_FILES = [p for p in TEX_FILES if p.exists()]

errors = []    # (file, line, msg)
warnings = []  # (file, line, msg)


def load_config():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def strip_comments(text):
    """Borra comentarios % (no escapados) preservando longitud de líneas."""
    out_lines = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)%", line)
        out_lines.append(line[: m.start()] if m else line)
    return "\n".join(out_lines)


def blank_todos(text):
    """Reemplaza el contenido de \\todo[...]{...} por espacios (mismo layout)."""
    result = list(text)
    for m in re.finditer(r"\\todo(\[[^\]]*\])?\{", text):
        depth = 1
        i = m.end()
        while i < len(text) and depth > 0:
            if text[i] == "{" and text[i - 1] != "\\":
                depth += 1
            elif text[i] == "}" and text[i - 1] != "\\":
                depth -= 1
            i += 1
        for j in range(m.start(), i):
            if result[j] != "\n":
                result[j] = " "
    return "".join(result)


def blank_braced(text, macro_pattern, nargs=1):
    """Reemplaza por espacios los argumentos {...} de las macros que matcheen."""
    result = list(text)
    for m in re.finditer(macro_pattern, text):
        i = m.end()
        for _ in range(nargs):
            while i < len(text) and text[i] in " \t":
                i += 1
            if i >= len(text) or text[i] != "{":
                break
            depth, i = 1, i + 1
            start = i
            while i < len(text) and depth > 0:
                if text[i] == "{" and text[i - 1] != "\\":
                    depth += 1
                elif text[i] == "}" and text[i - 1] != "\\":
                    depth -= 1
                i += 1
            for j in range(start, i - 1):
                if result[j] != "\n":
                    result[j] = " "
    return "".join(result)


def blank_math(text):
    """Reemplaza por espacios el contenido matemático (preserva el layout)."""
    result = list(text)
    spans = [m.span() for m in re.finditer(r"(?<!\\)\$[^$\n]*\$", text)]
    spans += [m.span() for m in re.finditer(r"(?<!\\)\\\[.*?(?<!\\)\\\]", text, re.S)]
    spans += [m.span() for m in re.finditer(
        r"\\begin\{(equation|align|gather|multline)\*?\}.*?\\end\{\1\*?\}", text, re.S)]
    for a, b in spans:
        for j in range(a, b):
            if result[j] != "\n":
                result[j] = " "
    return "".join(result)


# Glosa de sigla, dos formas admitidas:
#   (a) término en castellano (SIGLA) / (SIGLA, \textit{English Term})  -- la canónica
#   (b) SIGLA (\textit{English Term})  -- cuando el término corriente es la sigla (FWHM, BIS)
GLOSS_RES = (
    re.compile(r"\(([A-Z][A-Z0-9]{1,9})(?:,\s*\\(?:textit|emph)\{[^}]*\})?\)"),
    re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Z0-9]{1,9})\}?\s*\(\\(?:textit|emph)\{[^}]*\}\)"),
)


def find_glosses(text):
    """[(sigla, inicio, fin)] de las glosas presentes en el texto."""
    out = []
    for rx in GLOSS_RES:
        out += [(m.group(1), m.start(), m.end()) for m in rx.finditer(text)]
    return sorted(out, key=lambda g: g[1])


def blank_intro(text):
    r"""Vacía la apertura del capítulo: el chapeau y la \section{Introducción}.

    Por la convención del proyecto, el itemize de apertura nombra los conceptos
    que las secciones siguientes definen, así que no cuenta como primer uso de
    una sigla (sí como glosa, si es que la define ahí).
    """
    out = list(text)
    for m in re.finditer(r"\\chapter\*?\{", text):
        pos, end = m.end(), len(text)
        while True:
            s = re.search(r"\\section\*?\{([^}]*)\}", text[pos:])
            if not s:
                break
            if re.match(r"\s*Introducci[óo]n", s.group(1)):
                pos += s.end()
                continue
            end = pos + s.start()
            break
        for j in range(m.start(), end):
            if out[j] != "\n":
                out[j] = " "
    return "".join(out)

# Macros cuyo argumento no es prosa (identificadores de código, claves, rutas).
OPAQUE_MACROS = (r"\\(?:label|ref|eqref|autoref|vref|includegraphics|texttt|url|href"
                 r"|cite[a-zA-Z]*\*?|[Cc]ite[a-zA-Z]*\*?)")


def check_acronyms(files_text, config, bucket):
    r"""Regla de glosa: cada sigla se define UNA vez, en su primera aparición.

    Forma canónica: término en castellano (SIGLA, \textit{English Term}); de ahí
    en adelante solo la sigla. Se avisa cuando una sigla se vuelve a glosar o
    cuando se usa antes de definirse. Los títulos de sección pueden repetir la
    glosa (no cuentan como redefinición) pero sí sirven como definición.
    """
    ignore = set(config.get("acronym_ignore", []))
    processed = {}
    for p, text in files_text.items():
        t = blank_math(text)
        t = blank_braced(t, OPAQUE_MACROS)
        processed[p] = (t, blank_braced(t, r"\\(?:sub)*section\*?"))

    all_gloss, body_gloss = {}, {}
    for order, (p, (t, body)) in enumerate(processed.items()):
        for sig, start, _ in find_glosses(t):
            all_gloss.setdefault(sig, []).append((order, p.name, line_of(t, start)))
        for sig, start, _ in find_glosses(body):
            body_gloss.setdefault(sig, []).append((order, p.name, line_of(t, start)))

    first_use = {}
    for order, (p, (t, _)) in enumerate(processed.items()):
        # ni la apertura del capítulo ni los títulos cuentan como primer uso
        # (blank_intro va primero: necesita leer los títulos para ubicar la apertura)
        scan = blank_braced(blank_intro(t), r"\\(?:sub)*section\*?")
        spans = [(a, b) for _, a, b in find_glosses(scan)]
        for sig in all_gloss:
            if sig in first_use:
                continue
            token = re.compile(r"(?<![A-Za-z0-9])" + re.escape(sig) + r"(?![A-Za-z0-9])")
            for m in token.finditer(scan):
                if any(a <= m.start() < b for a, b in spans):
                    continue
                first_use[sig] = (order, p.name, line_of(scan, m.start()))
                break

    for sig, locs in sorted(all_gloss.items()):
        if sig in ignore:
            continue
        bodies = body_gloss.get(sig, [])
        if len(bodies) > 1:
            _, ffile, fline = bodies[0]
            for _, fname, lineno in bodies[1:]:
                bucket.append((fname, lineno,
                               f"sigla '{sig}' glosada de nuevo; ya se define en {ffile}:{fline}"))
        use = first_use.get(sig)
        gloss = min(locs)
        if use and (use[0], use[2]) < (gloss[0], gloss[2]):
            bucket.append((use[1], use[2],
                           f"sigla '{sig}' usada antes de su glosa ({gloss[1]}:{gloss[2]})"))


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def parse_focus(argv):
    r"""Capítulo a reportar (make check-chapter-3), o None si se reporta todo.

    El escaneo es siempre global: labels, entradas del bib y siglas cruzan
    capítulos, así que leer un solo archivo daría refs rotas y siglas "usadas
    antes de definirse" que en la tesis completa no existen. El foco filtra
    únicamente lo que se imprime.
    """
    if len(argv) < 2 or not argv[1].strip():
        return None
    arg = argv[1].strip()
    m = re.fullmatch(r"(?:chapters/)?(?:chapter-)?(\d+)(?:\.tex)?", arg)
    if not m:
        sys.exit(f"uso: check_tesis.py [N]  (N = número de capítulo; recibí '{arg}')")
    name = f"chapter-{m.group(1)}.tex"
    if not any(p.name == name for p in TEX_FILES):
        sys.exit(f"no existe chapters/{name}")
    return name


def scan_pattern(files_text, pattern, message, bucket, flags=0):
    for path, text in files_text.items():
        for m in re.finditer(pattern, text, flags):
            bucket.append((path.name, line_of(text, m.start()), message))


def main():
    config = load_config()
    whitelist = set(config.get("whitelist_refs", []))
    focus = parse_focus(sys.argv)

    raw = {p: p.read_text(encoding="utf-8") for p in TEX_FILES}
    nocomment = {p: strip_comments(t) for p, t in raw.items()}          # mecánica
    clean = {p: blank_todos(t) for p, t in nocomment.items()}           # estilo

    # ---------- ERRORES ----------
    # refs vs labels
    labels, refs = {}, []
    for p, t in nocomment.items():
        for m in re.finditer(r"\\label\{([^}]+)\}", t):
            labels.setdefault(m.group(1), []).append((p.name, line_of(t, m.start())))
        for m in re.finditer(r"\\(?:ref|eqref|autoref|vref)\{([^}]+)\}", t):
            refs.append((m.group(1), p.name, line_of(t, m.start())))
    for name, locs in labels.items():
        if len(locs) > 1:
            where = ", ".join(f"{f}:{l}" for f, l in locs)
            errors.append((locs[0][0], locs[0][1], f"label duplicado '{name}' ({where})"))
    for name, fname, lineno in refs:
        if name not in labels and name not in whitelist:
            errors.append((fname, lineno, f"ref rota: '{name}' no tiene \\label"))

    # citas vs bib
    bib_keys = set()
    if BIB_PATH.exists():
        for m in re.finditer(r"^\s*@\w+\{([^,\s]+)\s*,", BIB_PATH.read_text(encoding="utf-8"), re.M):
            bib_keys.add(m.group(1))
    for p, t in nocomment.items():
        for m in re.finditer(r"\\[Cc]ite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", t):
            for key in (k.strip() for k in m.group(1).split(",")):
                if key and key not in bib_keys:
                    errors.append((p.name, line_of(t, m.start()), f"cita sin entrada en bib: '{key}'"))

    # \label{eq:...} dentro de \[...\]  (el lookbehind excluye saltos \\[4pt])
    for p, t in nocomment.items():
        for m in re.finditer(r"(?<!\\)\\\[(.*?)(?<!\\)\\\]", t, re.S):
            lm = re.search(r"\\label\{([^}]+)\}", m.group(1))
            if lm:
                errors.append((p.name, line_of(t, m.start() + lm.start() + 2),
                               f"\\label{{{lm.group(1)}}} en display sin numerar \\[...\\]: "
                               "no genera número; usar equation"))

    # setcounter consistente con el nombre del archivo
    for p, t in nocomment.items():
        cm = re.match(r"chapter-(\d+)\.tex$", p.name)
        if not cm:
            continue
        n = int(cm.group(1))
        sm = re.search(r"\\setcounter\{chapter\}\{(\d+)\}", t)
        if n > 1 and (not sm or int(sm.group(1)) != n - 1):
            got = sm.group(1) if sm else "ausente"
            errors.append((p.name, line_of(t, sm.start()) if sm else 1,
                           f"\\setcounter{{chapter}} = {got}, se esperaba {n - 1}"))

    # assets
    for p, t in clean.items():
        for m in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", t):
            rel = m.group(1)
            base = rel[4:] if rel.startswith("img/") else rel
            cands = [ROOT / "img" / base] + [ROOT / "img" / f"{base}{e}" for e in (".pdf", ".png", ".jpg", ".jpeg")]
            if not any(c.exists() for c in cands):
                errors.append((p.name, line_of(t, m.start()), f"\\includegraphics: no existe img/{base}"))

    # ---------- AVISOS ----------
    scan_pattern(clean, r"---|—", "em-dash: usar comas o paréntesis", warnings)
    scan_pattern(clean, r"(?:\b[Ee]n|\bpor|documentad[oa]s? en|se detalla en|según) \\citep\{",
                 r"\citep como sujeto: usar \citet", warnings)
    scan_pattern(clean, r"\\includegraphics(?:\[[^\]]*\])?\{img/",
                 r"prefijo img/ redundante (\graphicspath)", warnings)

    if config.get("check_decimal_comma", True):
        for p, t in clean.items():
            spans = [m for m in re.finditer(r"\$[^$\n]+\$", t)]
            for env in re.finditer(r"\\begin\{(equation|align|gather)\*?\}(.*?)\\end\{\1\*?\}", t, re.S):
                spans.append(env)
            spans += list(re.finditer(r"(?<!\\)\\\[(.*?)(?<!\\)\\\]", t, re.S))
            for m in spans:
                for d in re.finditer(r"\d\.\d", m.group(0)):
                    warnings.append((p.name, line_of(t, m.start() + d.start()),
                                     "decimal con punto en math: usar 0{,}5"))

    check_acronyms(clean, config, warnings)

    for item in config.get("warn_patterns", []):
        scan_pattern(clean, item["pattern"], item["message"], warnings)

    # ---------- REPORTE ----------
    def show(bucket, tag):
        for fname, lineno, msg in sorted(bucket):
            print(f"  {tag} {fname}:{lineno}  {msg}")

    hits = errors if focus is None else [e for e in errors if e[0] == focus]
    avisos = warnings if focus is None else [w for w in warnings if w[0] == focus]
    scope = "" if focus is None else f" [solo {focus}]"

    audit_count = sum(len(re.findall(r"AUDIT [A-Z]\d+", t)) for t in raw.values())
    todo_count = sum(len(re.findall(r"\\todo(?:\[[^\]]*\])?\{", t)) for t in nocomment.values())

    if hits:
        print(f"ERRORES ({len(hits)}){scope}:")
        show(hits, "[E]")
    if avisos:
        print(f"AVISOS ({len(avisos)}){scope}:")
        show(avisos, "[W]")
    print(f"INFO: {todo_count} \\todo ({audit_count} marcas AUDIT), "
          f"{len(labels)} labels, {len(bib_keys)} entradas bib (tesis completa).")
    if not hits:
        print(f"OK: sin errores mecánicos{scope}.")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
