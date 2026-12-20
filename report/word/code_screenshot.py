"""Render real snippets of this repo as code-editor screenshots (VS Code Dark+ look) for the report.

Usage: python report/word/code_screenshot.py   ->  results/figures/code_*.png
The code is read from the repository files at build time, so the screenshots always show the
current code with its real line numbers.
"""
import os
import re

from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, String, Token

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIG = os.path.join(ROOT, "results", "figures")

S = 2                                            # render scale (crisp when printed)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_I = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Oblique.ttf"
UI = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = 13 * S
LH = int(19 * S)

BG, GUTTER, FG = "#1E1E1E", "#858585", "#D4D4D4"
COLORS = [
    (Comment, "#6A9955"), (String.Doc, "#CE9178"), (String, "#CE9178"), (Number, "#B5CEA8"),
    (Keyword.Namespace, "#C586C0"), (Keyword.Constant, "#569CD6"),
    (Keyword, "#C586C0"), (Name.Function, "#DCDCAA"), (Name.Class, "#4EC9B0"),
    (Name.Builtin.Pseudo, "#569CD6"), (Name.Builtin, "#DCDCAA"), (Name.Decorator, "#DCDCAA"),
    (Operator.Word, "#569CD6"), (Name, "#9CDCFE"),
]
DEF_KW = {"def", "class", "lambda", "None", "True", "False", "and", "or", "not", "in", "is"}

SNIPPETS = [
    # (output name, file, first-line regex, number of lines or end regex, highlight caption in tab)
    ("code_costmap", "deliveryagent/instance.py", r"^def cost_map_vectorised", r"^def time_cost_maps"),
    ("code_successors", "deliveryagent/world.py", r"    def successors\(self, s\)", r"    def step\("),
    ("code_wind", "deliveryagent/twists/wind.py", r"    def apply\(self, move", r"    def describe"),
    ("code_astar", "deliveryagent/search.py", r"    frontier = \[\(priority", r"^def ucs"),
    ("code_trm", "deliveryagent/heuristics.py", r"    def trm\(self, s\)", r"    def trm_no_mst"),
]


def color_of(ttype, value):
    if ttype in Keyword and value in DEF_KW:
        return "#569CD6"
    for t, c in COLORS:
        if ttype in t:
            return c
    return FG


def extract(path, start_re, end_re):
    lines = open(os.path.join(ROOT, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if re.match(start_re, l))
    b = next(i for i in range(a + 1, len(lines)) if re.match(end_re, lines[i]))
    while b > a and not lines[b - 1].strip():
        b -= 1
    return lines[a:b], a + 1


def render(name, path, start_re, end_re):
    code, first = extract(path, start_re, end_re)
    font, ifont = ImageFont.truetype(MONO, FS), ImageFont.truetype(MONO_I, FS)
    ui, ui_s = ImageFont.truetype(UI, 12 * S), ImageFont.truetype(UI, 11 * S)
    cw = font.getlength("M")
    gut = int(cw * (len(str(first + len(code))) + 3))
    width = int(max(gut + cw * (max(len(l) for l in code) + 3), 840 * S))   # same width for all, so the text size matches
    title_h, tab_h, crumb_h, status_h = 30 * S, 34 * S, 22 * S, 22 * S
    top = title_h + tab_h + crumb_h
    height = top + LH * len(code) + 12 * S + status_h
    im = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(im)
    fname = os.path.basename(path)
    # title bar with window buttons
    d.rectangle([0, 0, width, title_h], fill="#323233")
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        cx = 18 * S + k * 20 * S
        d.ellipse([cx - 6 * S, title_h / 2 - 6 * S, cx + 6 * S, title_h / 2 + 6 * S], fill=col)
    t = f"{fname} — OEL_AI — Visual Studio Code"
    d.text(((width - d.textlength(t, font=ui)) / 2, title_h / 2), t, fill="#CCCCCC", font=ui, anchor="lm")
    # tab bar
    d.rectangle([0, title_h, width, title_h + tab_h], fill="#252526")
    tab_w = d.textlength(fname, font=ui) + 60 * S
    d.rectangle([0, title_h, tab_w, title_h + tab_h], fill=BG)
    d.line([0, title_h, tab_w, title_h], fill="#007ACC", width=2 * S)
    d.text((14 * S, title_h + tab_h / 2), "py", fill="#3B8EEA", font=ui_s, anchor="lm")
    d.text((34 * S, title_h + tab_h / 2), fname, fill="#FFFFFF", font=ui, anchor="lm")
    d.text((tab_w - 18 * S, title_h + tab_h / 2), "×", fill="#CCCCCC", font=ui, anchor="mm")
    # breadcrumb
    crumb = " › ".join(path.split("/"))
    d.text((gut // 2, title_h + tab_h + crumb_h / 2), crumb, fill="#A9A9A9", font=ui_s, anchor="lm")
    # code
    for k, line in enumerate(code):
        y = top + 6 * S + k * LH
        d.text((gut - cw * 1.5, y + LH / 2), str(first + k), fill=GUTTER, font=font, anchor="rm")
        # indentation guides
        ind = len(line) - len(line.lstrip(" "))
        for g in range(4, ind + 1, 4):
            gx = gut + cw * (g - 4) + 1
            d.line([gx, y, gx, y + LH], fill="#404040", width=1 * S)
        x = gut
        for ttype, val in lex(line, PythonLexer()):
            val = val.rstrip("\n")
            if not val:
                continue
            f = ifont if ttype in Comment else font
            d.text((x, y + LH / 2), val, fill=color_of(ttype, val), font=f, anchor="lm")
            x += f.getlength(val)
    # status bar
    sy = height - status_h
    d.rectangle([0, sy, width, height], fill="#007ACC")
    d.text((10 * S, sy + status_h / 2), "⎇ main", fill="white", font=ui_s, anchor="lm")
    right = f"Ln {first + len(code) - 1}, Col 1    Spaces: 4    UTF-8    LF    Python 3.12"
    d.text((width - 10 * S - d.textlength(right, font=ui_s), sy + status_h / 2), right, fill="white", font=ui_s, anchor="lm")
    # member stamp under the window (every report figure carries it)
    stamp = "Amna Siddiqui (503743) | Faiza Ilyas (506156) | M. Abdullah (505231)"
    sf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 11 * S)
    out = Image.new("RGB", (width, height + 26 * S), "white")
    out.paste(im, (0, 0))
    od = ImageDraw.Draw(out)
    od.text((width / 2, height + 13 * S), stamp, fill="#1F4E9C", font=sf, anchor="mm")
    im = out
    os.makedirs(FIG, exist_ok=True)
    im.save(os.path.join(FIG, f"{name}.png"), dpi=(220, 220))
    return name, first, first + len(code) - 1


if __name__ == "__main__":
    for snip in SNIPPETS:
        print(render(*snip))
