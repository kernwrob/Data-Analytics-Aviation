"""Turn an executed notebook into a readable, self-contained HTML page (used by src/build_report.py).

Compared with the plain nbconvert page: code is collapsed behind «Show code», a sidebar lists all headings,
figures come before tables inside a cell, long tables are collapsed behind «Show details» (nothing is removed),
numbers are rounded for display, units are added to column names and wide tables scroll sideways. Only the HTML
page changes; the executed .ipynb keeps every output as it is.
"""

import html
import re

from nbconvert.filters import ansi2html, markdown2html
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

try:
    from .plot_style import CATEGORY_LABELS
except ImportError:
    from plot_style import CATEGORY_LABELS

LONG_TABLE_ROWS = 12
UNIT_SUFFIXES = (("_m_s", "m/s"), ("_kmh", "km/h"), ("_ms", "m/s"), ("_km", "km"), ("_m", "m"))
PLAIN_UNITS = {"velocity": "m/s", "vertical_rate": "m/s"}
DECIMAL = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?")
CELL = re.compile(r"(<t[dh]\b[^>]*>)([^<]*)(</t[dh]>)")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{style}</style>
</head>
<body>
<nav><a class="home" href="index.html">&larr; Start page</a>{toc}</nav>
<main>{body}</main>
</body>
</html>
"""

STYLE = """
* { box-sizing: border-box; }
body { margin: 0; font: 15px/1.5 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; color: #1f2933; }
nav { position: fixed; top: 0; bottom: 0; left: 0; width: 270px; overflow-y: auto; padding: 16px;
      background: #f5f6f8; border-right: 1px solid #d9dde3; font-size: 13.5px; }
nav a { display: block; padding: 3px 0; color: #1f2933; text-decoration: none; }
nav a:hover { text-decoration: underline; }
nav a.level-2 { font-weight: 600; margin-top: 6px; }
nav a.level-3 { padding-left: 14px; }
nav a.home { color: #2f5aa8; margin-bottom: 10px; }
main { margin-left: 270px; padding: 24px 32px 80px; max-width: 1200px; }
h1 { font-size: 26px; } h2 { font-size: 21px; border-top: 1px solid #d9dde3; padding-top: 22px; margin-top: 34px; }
h3 { font-size: 17px; margin-top: 26px; }
img { max-width: 100%; height: auto; }
iframe { max-width: 100%; }
.anchor-link { display: none; }
.scroll { overflow-x: auto; margin: 10px 0; }
table { border-collapse: collapse; font-size: 13px; font-variant-numeric: tabular-nums; }
th, td { border: 1px solid #d9dde3; padding: 3px 9px; text-align: right; white-space: nowrap; }
thead th { background: #eef0f4; }
tbody tr:nth-child(even) { background: #fafbfc; }
main p table, .markdown td, .markdown th { white-space: normal; text-align: left; }
pre { overflow-x: auto; background: #f5f6f8; padding: 10px; border-radius: 6px; font-size: 12.5px; }
details { margin: 8px 0; }
summary { cursor: pointer; display: inline-block; padding: 3px 12px; border: 1px solid #c3c9d2; border-radius: 6px;
          background: #fff; font-size: 13px; list-style: none; }
summary::-webkit-details-marker { display: none; }
details.code > summary::after { content: "Show code"; }
details.code[open] > summary::after { content: "Hide code"; }
@media (max-width: 800px) { nav { position: static; width: auto; } main { margin-left: 0; padding: 16px; } }
"""


def slug(text, used):
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    name, number = base, 2
    while name in used:
        name, number = f"{base}-{number}", number + 1
    used.add(name)
    return name


def render_markdown(source, toc, used):
    """Markdown to HTML; every heading of level 1-3 gets an id and an entry in `toc`."""
    text = str(markdown2html(source))
    text = re.sub(r'<a class="anchor-link"[^>]*>.*?</a>', "", text, flags=re.S)

    def anchor(match):
        level, inner = int(match.group(1)), match.group(2)
        title = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        name = slug(title, used)
        toc.append((level, name, title))
        return f'<h{level} id="{name}">{inner}</h{level}>'

    return f'<div class="markdown">{re.sub(r"<h([1-3])[^>]*>(.*?)</h[1-3]>", anchor, text, flags=re.S)}</div>'


def format_number(text):
    """Round a decimal number for display; anything that is not a plain decimal stays as it is."""
    if not DECIMAL.fullmatch(text):
        return text
    value = float(text)
    exponent = "e" in text.lower()
    if value == 0 and exponent:  # a p-value below the float range, not a real zero
        return "&lt;1e-300"
    if abs(value) >= 100 and value.is_integer():  # counts that pandas stored as floats
        return str(int(value))
    if value != 0 and abs(value) < 0.001:
        return f"{value:.1e}"
    digits = 1 if abs(value) >= 100 else 2 if abs(value) >= 1 else 3
    if not exponent:  # never invent decimals for a value the notebook has already rounded
        digits = min(digits, len(text.split(".")[1]))
    return f"{value:,.{digits}f}"


def label(text):
    """Column or category name for display: units in brackets, English category names."""
    if text in CATEGORY_LABELS:
        return CATEGORY_LABELS[text]
    if text in PLAIN_UNITS:
        return f"{text} ({PLAIN_UNITS[text]})"
    for suffix, unit in UNIT_SUFFIXES:
        if text.endswith(suffix) and len(text) > len(suffix):
            return f"{text[:-len(suffix)]} ({unit})"
    return text


def format_table(table_html):
    def cell(match):
        opening, text, closing = match.groups()
        value = text.strip()
        if opening.startswith("<th"):
            shown = label(value)
        else:  # values keep their names; only categories get an English display name
            shown = CATEGORY_LABELS.get(value, format_number(value))
        return f"{opening}{shown}{closing}"

    table_html = re.sub(r"<style.*?</style>", "", table_html, flags=re.S)
    return CELL.sub(cell, table_html)


def render_table(table_html, collapse):
    body = table_html.split("<tbody>", 1)[-1]
    # pandas shortens long tables and states the real size below them.
    stated = re.search(r"<p>(\d+) rows × \d+ columns</p>", table_html)
    rows = int(stated.group(1)) if stated else body.count("<tr")
    wrapped = f'<div class="scroll">{format_table(table_html)}</div>'
    if collapse or rows > LONG_TABLE_ROWS:
        names = [name.strip() for name in re.findall(r"<th\b[^>]*>([^<]+)</th>", table_html.split("<tbody>", 1)[0])]
        about = f": {html.escape(', '.join(names[:4]))}" if names else ""
        return f"<details><summary>Show details ({rows} rows{about})</summary>{wrapped}</details>"
    return wrapped


def render_output(output, collapse):
    """(rank, html) of one output; figures and maps have rank 0 so that they are shown first."""
    if output.get("output_type") == "stream":
        return 1, f"<pre>{html.escape(output.get('text', ''))}</pre>"
    data = output.get("data", {})
    for mime in ("image/png", "image/jpeg"):
        if mime in data:
            return 0, f'<img alt="Figure" src="data:{mime};base64,{data[mime].strip()}">'
    if "text/html" in data:
        content = data["text/html"]
        if "<table" in content:
            return 1, render_table(content, collapse)
        return 0, content
    if "text/plain" in data:
        return 1, f"<pre>{ansi2html(data['text/plain'])}</pre>"
    return 1, ""


def render_code(cell):
    source = cell.source
    parts = []
    if source.strip():
        code = highlight(source, PythonLexer(), HtmlFormatter(cssclass="highlight"))
        parts.append(f'<details class="code"><summary></summary>{code}</details>')
    # A cell tagged «details» holds control or audit tables: all of them are collapsed.
    collapse = "details" in cell.get("metadata", {}).get("tags", [])
    outputs = [render_output(output, collapse) for output in cell.get("outputs", [])]
    parts.extend(part for _, part in sorted(outputs, key=lambda item: item[0]))
    return "\n".join(parts)


def render_notebook(notebook, title):
    """The whole page for one executed notebook."""
    toc, used, body = [], set(), []
    for cell in notebook.cells:
        if cell.cell_type == "markdown":
            body.append(render_markdown(cell.source, toc, used))
        elif cell.cell_type == "code":
            body.append(render_code(cell))
    links = "".join(f'<a class="level-{level}" href="#{name}">{html.escape(text)}</a>'
                    for level, name, text in toc if level > 1)
    style = STYLE + HtmlFormatter().get_style_defs(".highlight")
    return PAGE.format(title=html.escape(title), style=style, toc=links, body="\n".join(body))


def render_index(pages):
    """Start page: one link and one sentence per notebook. `pages` = [(file name, title, sentence)]."""
    items = "".join(f'<h3><a href="{name}">{html.escape(title)}</a></h3><p>{html.escape(sentence)}</p>'
                    for name, title, sentence in pages)
    body = ("<h1>Aircraft movements around Switzerland</h1><p>ZHAW Data Analytics, group 36. The four notebooks "
            "with all their results; code is hidden behind «Show code».</p>" + items)
    style = STYLE + "nav { display: none; } main { margin: 0 auto; max-width: 760px; }"
    return PAGE.format(title="Start page", style=style, toc="", body=body)
