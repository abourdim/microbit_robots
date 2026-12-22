"""Turn Markdown docs into standalone HTML pages next to them (same name, .html).

Usage:  python3 md2html.py FILE.md [FILE.md ...]
        python3 md2html.py            (no argument: every README.md / *.md in the repo, outside archive/)

Links to other .md files are rewritten to their .html twin, so the pages link to each other.
Needs the 'markdown' package (pip install markdown).
"""
import os, re, sys, html
import markdown

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SKIP = ('archive', '.git', '.claude', 'node_modules')

CSS = """body{font-family:system-ui,sans-serif;max-width:960px;margin:2em auto;padding:0 1em;line-height:1.55;color:#222;background:#fafaf7}
h1,h2,h3{line-height:1.25}h2{border-bottom:1px solid #ddd;padding-bottom:.2em;margin-top:1.6em}
table{border-collapse:collapse;margin:.6em 0}td,th{border:1px solid #ccc;padding:.3em .6em;vertical-align:top}th{background:#f1efe8;text-align:left}
code{background:#f1efe8;padding:0 .25em;border-radius:3px}pre{background:#f1efe8;padding:.7em;overflow:auto;border-radius:6px}pre code{background:none;padding:0}
a{color:#185fa5}img{max-width:100%}footer{margin-top:3em;font-size:.8em;color:#888}"""


def convert(path):
    src = open(path, encoding='utf-8').read()
    body = markdown.markdown(src, extensions=['tables', 'fenced_code', 'sane_lists', 'toc'])
    body = re.sub(r'href="([^"#:]+)\.md(#[^"]*)?"', lambda m: 'href="%s.html%s"' % (m.group(1), m.group(2) or ''), body)
    m = re.search(r'^#\s+(.+)$', src, re.M)
    title = html.escape(re.sub(r'[`*]', '', m.group(1)).strip()) if m else os.path.basename(path)
    out = os.path.splitext(path)[0] + '.html'
    # Arabic pages (*_ar.md) read right to left.
    rtl = path.endswith('_ar.md')
    head = '<html lang="ar" dir="rtl">' if rtl else '<html>'
    css = CSS + ('th{text-align:right}' if rtl else '')
    page = ('<!doctype html>%s<head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s'
            '<footer>Generated from %s by kicad/scripts/md2html.py. Edit the .md file, then run the script again.</footer></body></html>\n'
            % (head, title, css, body, html.escape(os.path.basename(path))))
    open(out, 'w', encoding='utf-8').write(page)
    print(os.path.relpath(out, ROOT))


def all_md():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.endswith('-backups')]
        for f in files:
            if f.endswith('.md'):
                yield os.path.join(d, f)


if __name__ == '__main__':
    for p in (sys.argv[1:] or sorted(all_md())):
        convert(p)
