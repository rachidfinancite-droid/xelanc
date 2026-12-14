"""Construit le PDF de signature de la convention à partir du Markdown.
Usage : python3 build_pdf.py <source.md> <sortie.html> [logo_partenaire]"""
import re, subprocess, sys, base64, os
src, out = sys.argv[1:3]
plogo = sys.argv[3] if len(sys.argv) > 3 else None
s = open(src).read()
s = re.sub(r'^---\ntitle:.*?\n---\n', '', s, flags=re.S)
s = s.replace('\\newpage', '<div class="pb"></div>')
body = subprocess.run(['pandoc', '-f', 'markdown', '-t', 'html', '--wrap=none'], input=s,
                      capture_output=True, text=True, check=True).stdout
body = re.sub(r'<h2([^>]*)>(.*?)</h2>', lambda m: '<h2>' + ' '.join(m.group(2).split()) + '</h2>', body, flags=re.S)
body = body.replace('[●]', '<span class="fill"></span>')
# bloc de signature (« Fait à … » + tableau) jamais coupé
body = re.sub(r'(<p>(?:(?!<p>).)*?</p>\s*(?:<hr />\s*)?<p>Fait à.*?</table>)', r'<div class="sigblk">\1</div>', body, flags=re.S)
TQ = '''<div class="tq"><svg width="40" height="46" viewBox="0 0 57 66"><path d="M52 62 C 40.2 5.5, 16.7 5.5, 5 5.5" fill="none" stroke="#E2763A" stroke-width="2.6" stroke-linecap="round"/><circle cx="52" cy="62" r="3.8" fill="#E2763A"/><circle cx="5" cy="5.5" r="3.8" fill="#0E2139"/></svg><div class="lw"><span class="l1">TAREEQ</span><span class="l2">ADVISORY</span><span class="lar" lang="ar" dir="rtl">طـــــــــــــريـــــــــــــق</span></div></div>'''
if plogo:
    mime = 'image/svg+xml' if plogo.endswith('.svg') else 'image/png' if plogo.endswith('.png') else 'image/jpeg'
    MK = f'<img class="mk" src="data:{mime};base64,{base64.b64encode(open(plogo,"rb").read()).decode()}">'
else:
    MK = '<div class="mkt"><span>MINKA</span><small>ADVISORY</small></div>'
html = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{os.environ.get('DOC_TITLE','Convention-cadre Tareeq Advisory – Minka Advisory')}</title>
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Mulish:wght@400;600;700&family=Noto+Kufi+Arabic:wght@500&display=swap" rel="stylesheet">
<style>
@page{{size:A4;margin:22mm 20mm 20mm 20mm}}
body{{font-family:Mulish,sans-serif;font-size:10pt;line-height:1.5;color:#1B2533;text-align:justify;hyphens:auto}}
.cover{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #C9612A;padding-bottom:14px;margin-bottom:26px}}
.tq{{display:flex;gap:10px;align-items:flex-start}} .lw{{display:flex;flex-direction:column;gap:2px}}
.l1{{font-family:Marcellus,serif;font-size:21pt;letter-spacing:.16em;line-height:1;color:#0E2139}}
.l2{{font-size:7.5pt;letter-spacing:7.3px;font-weight:700;color:#6B7480}}
.lar{{font-family:'Noto Kufi Arabic',sans-serif;font-size:12.5pt;line-height:1;color:#C9612A;width:96px;text-align:justify;text-align-last:justify}}
.mk{{max-height:58px;max-width:200px}}
.mkt{{text-align:right;font-family:Marcellus,serif;color:#0E2139}} .mkt span{{display:block;font-size:20pt;letter-spacing:.14em}} .mkt small{{font-family:Mulish;font-weight:700;font-size:7.5pt;letter-spacing:6px;color:#6B7480}}
.amp{{font-family:Marcellus,serif;color:#C9612A;font-size:16pt}}
h1{{font-family:Marcellus,serif;font-weight:400;font-size:19pt;text-align:center;color:#0E2139;letter-spacing:.03em;margin:8px 0 4px}}
.sub{{text-align:center;color:#6B7480;font-size:10pt;margin-bottom:22px}}
h2{{font-family:Marcellus,serif;font-weight:400;font-size:12.5pt;color:#0E2139;border-bottom:1px solid #E2CDBD;padding-bottom:3px;margin:20px 0 8px;break-after:avoid}}
h3{{font-size:10.5pt;color:#0E2139;margin:12px 0 4px;break-after:avoid}}
table{{width:100%;border-collapse:collapse;margin:8px 0 12px;font-size:8.8pt;text-align:left;break-inside:auto}}
th,td{{border:1px solid #D8CBBC;padding:5px 6px;vertical-align:top}} th{{background:#F4EFE6;color:#0E2139}} tr{{break-inside:avoid}}
hr{{border:0;border-top:1px solid #E2CDBD;margin:14px 0}}
.fill{{display:inline-block;min-width:34mm;border-bottom:1px dotted #555;height:1em;vertical-align:baseline}}
.pb{{break-after:page}} .sigblk{{break-inside:avoid}} .sigblk tbody tr:last-child td{{height:30mm}}
.top{{border-top:2px solid #C9612A;margin:4px 0 22px}}
p,li{{orphans:3;widows:3}} p{{margin:0 0 11px}} li{{margin-bottom:9px}} li p{{margin:0}}
</style></head><body>
<div class="top"></div>
<h1>{os.environ.get('DOC_H1',"CONVENTION-CADRE DE COLLABORATION<br>ET DE PARTAGE D'HONORAIRES")}</h1>
{(lambda v: f'<div class="sub">{v}</div>' if v else '')(os.environ.get('DOC_SUB','XELANC FZCO (Tareeq Advisory) — Minka Advisory · Réseau Tareeq Africa Bridge'))}
{body}</body></html>'''
open(out, 'w').write(html)
