#!/usr/bin/env python3
"""Render guide/README.md to docs/guide/index.html (no dependencies).
Run from the repo root after editing the guide: python3 tools/site/build_guide.py"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "guide" / "README.md"
OUT = ROOT / "docs" / "guide" / "index.html"


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
               lambda m: f'<a href="{m.group(2)}" rel="noopener">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\w)", r"<i>\1</i>", s)
    return s


def render(md):
    out, para, lst = [], [], None

    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            out.append(f"</{lst}>")
            lst = None

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush(); continue
        if line.strip() == "---":
            flush(); out.append("<hr>"); continue
        m = re.match(r"^(#{1,3}) (.*)", line)
        if m:
            flush(); n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        m = re.match(r"^(\s*)(- |\d+\. )(.*)", line)
        if m:
            kind = "ol" if m.group(2)[0].isdigit() else "ul"
            if para:
                out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
            if lst != kind:
                if lst: out.append(f"</{lst}>")
                out.append(f"<{kind}>"); lst = kind
            out.append(f"<li>{inline(m.group(3))}</li>"); continue
        if lst and raw.startswith("  "):
            out[-1] = out[-1][:-5] + " " + inline(line.strip()) + "</li>"; continue
        if lst:
            out.append(f"</{lst}>"); lst = None
        para.append(line.strip())
    flush()
    return "\n".join(out)


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free sourced peptide research guide · pepinfo</title>
<meta name="description" content="Published peptide research, each finding labelled cells, animals or people, with the PubMed link. Education only. Research use only, 21+.">
<style>
:root{--bg:#0a0c0f;--panel:#12161b;--line:#1f2730;--text:#f2f5f7;--muted:#9aa7b2;--cyan:#33e1ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:640px;margin:0 auto;padding:20px 16px 56px}
a{color:var(--cyan)}
h1{font-size:28px;line-height:1.15;margin:8px 0 10px}
h2{font-size:21px;margin:30px 0 10px}
h3{font-size:18px;margin:22px 0 6px;color:var(--cyan)}
ul,ol{padding-left:20px}
li{margin-bottom:6px}
hr{border:0;border-top:1px solid var(--line);margin:26px 0}
.top{font-size:14px;margin-bottom:6px}
.cta{display:block;text-align:center;text-decoration:none;background:var(--cyan);color:#001318;font-weight:800;font-size:18px;border-radius:12px;padding:16px;margin:28px 0 8px}
footer{margin-top:24px;font-size:12px;color:var(--muted)}
</style>
</head>
<body>
<main>
<p class="top"><a href="../">&larr; All pepinfo links</a></p>
__BODY__
<a class="cta" href="https://voidresearch.shop/?ref=INFO15" rel="sponsored noopener">Shop Void · code INFO30</a>
<footer>#ad · Affiliate link: I earn a commission if you use code INFO30. Research use only. Not for human consumption. 21+. Education only, not medical advice. @pepinfo07</footer>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(PAGE.replace("__BODY__", render(SRC.read_text())))
    print("wrote", OUT)
