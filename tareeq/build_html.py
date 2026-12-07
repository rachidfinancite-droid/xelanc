"""Construit la page HTML de relecture à partir du Markdown de la convention.
Usage : python3 build_html.py <source.md> <gabarit.html> <sortie.html>
Le gabarit fournit l'en-tête (styles, papier à en-tête) jusqu'à la barre de navigation."""
import re, subprocess, sys
src, tpl, out = sys.argv[1:4]
s = open(src).read()
s = re.sub(r'^---\ntitle:.*?\n---\n', '', s, flags=re.S).replace('\\newpage', '')
body = subprocess.run(['pandoc', '-f', 'markdown', '-t', 'html', '--wrap=none'],
                      input=s, capture_output=True, text=True, check=True).stdout
nav = []
def h2(m):
    txt = ' '.join(m.group(2).split())
    mm = re.match(r'(ARTICLE|ANNEXE) (\d+)', txt)
    if not mm:
        return f'<h2>{txt}</h2>'
    sid = mm.group(1)[:3].lower() + mm.group(2)
    nav.append((sid, ('Art. ' if mm.group(1) == 'ARTICLE' else 'Annexe ') + mm.group(2), txt))
    return f'<h2 id="{sid}">{txt}</h2>'
body = re.sub(r'<h2([^>]*)>(.*?)</h2>', h2, body, flags=re.S)
body = body.replace('<table>', '<table class="stack">')
# surligner les champs à compléter, uniquement dans le texte
parts = re.split(r'(<[^>]+>)', body)
body = ''.join(p if p.startswith('<') else re.sub(r'\[[^\[\]]{1,200}\]', lambda m: f'<span class="blank">{m.group(0)}</span>', p) for p in parts)
body = body.replace('<span class="blank">[Cabinet du Partenaire]</span>', '[Cabinet du Partenaire]') \
           .replace('<span class="blank">[nature]</span>', '[nature]').replace('<span class="blank">[Client]</span>', '[Client]')
navhtml = ''.join(f'<a href="#{i}" title="{t}">{l}</a>' for i, l, t in nav)
t = open(tpl).read()
head = t[:t.index('<nav class="scroll"')]
html = head + f'<nav class="scroll" aria-label="Sections">{navhtml}</nav>\n{body}\n' \
    '<footer class="foot"><b>TAREEQ ADVISORY</b> — marque de XELANC FZCO<br>Dubai Silicon Oasis, DSO IFZA, IFZA Properties, Dubaï, Émirats arabes unis</footer>\n</div>\n</body></html>'
open(out, 'w').write(html)
print(len(nav), 'sections')
