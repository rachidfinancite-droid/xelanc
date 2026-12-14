"""Rend le PDF puis renvoie en page suivante tout titre trop proche du bas de page.
Usage: python3 paginate.py print.html out.pdf pdfjs"""
import re, subprocess, sys, html as H, xml.etree.ElementTree as ET, unicodedata
src, out, pdfjs = sys.argv[1:4]
base = open(src).read()
PAT = r'<(h[23]|p)(?:\s[^>]*)?>((?:(?!</?p[ >]).)*?)</\1>'
base = base  # titres h2/h3 + paragraphes « Phase »
heads = [(('h3' if m.group(1)=='p' else m.group(1)), ' '.join(re.sub('<[^>]+>', '', H.unescape(m.group(2))).split()))
         for m in re.finditer(PAT, base, re.S) if m.group(1)!='p' or m.group(2).startswith('<strong>Phase ')]
MIN = {'h2': 230, 'h3': 120}          # espace minimal (pt) sous le titre
BOTTOM = 842 - 57                      # bas de la zone de texte (A4, marge 20 mm)
norm = lambda t: unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().upper().replace(' ', '')
forced = set()
def render():
    i = [-1]
    def sub2(m):
        if m.group(1)=='p' and not m.group(2).startswith('<strong>Phase '): return m.group(0)
        return sub(m)
    def sub(m):
        i[0] += 1
        return m.group(0).replace('<'+m.group(1), '<'+m.group(1)+' style="break-before:page;margin-top:0"', 1) if i[0] in forced else m.group(0)
    open(src, 'w').write(re.sub(PAT, sub2, base, flags=re.S))
    subprocess.run(['node', pdfjs, src, out], check=True)
    x = subprocess.run(['pdftotext', '-bbox-layout', out, '-'], capture_output=True, text=True, check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    lines = []
    for pi, pg in enumerate(ET.fromstring(x).iter('page')):
        for ln in pg.iter('line'):
            lines.append((pi, float(ln.get('yMin')), norm(''.join(w.text or '' for w in ln.iter('word')))))
    return lines
for _ in range(40):
    lines, k, bad = render(), 0, None
    for hi, (tag, txt) in enumerate(heads):
        key = norm(txt)[:18]
        while k < len(lines) and not lines[k][2].startswith(key[:len(lines[k][2])] if len(lines[k][2]) < len(key) else key):
            k += 1
        if k >= len(lines): print('introuvable:', txt); break
        pi, y, _ = lines[k]
        if hi not in forced and BOTTOM - y < MIN[tag] and y > 150:
            bad = hi; break
        k += 1
    if bad is None: break
    forced.add(bad); print('saut de page avant :', heads[bad][1])
print('OK', len(forced), 'saut(s)')
