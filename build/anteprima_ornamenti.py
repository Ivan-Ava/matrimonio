"""Anteprima visiva degli ornamenti (solo per controllo, non e' un file da consegnare)."""
import sys, os
from playwright.sync_api import sync_playwright
A = sys.argv[1]; OUT = sys.argv[2]
r = lambda n: open(os.path.join(A, n), encoding='utf-8').read()
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{r('fonts.css')}
body{{margin:0;background:#fff;font-family:'Cormorant Garamond',serif}}
.w{{width:600px;margin:30px auto;text-align:center}} .arco-salici{{width:560px;display:block;margin:0 auto}}
.s{{display:flex;gap:30px;justify-content:center;align-items:center;margin:20px}} .sigillo-svg{{width:120px}}
.rametto{{width:240px}} h1{{font-family:'Pinyon Script';font-size:84px;color:#a47c34;margin:-210px 0 0;font-weight:400}}
.bg{{background:#5a1022;padding:30px}}</style></head><body><div class="w">{r('arco_salici.svg')}<h1>Ivan</h1><p style="height:120px"></p>
<div class="s">{r('sigillo.svg')}{r('rametto.svg')}{r('foglia_elenco.svg').replace('class="foglia-elenco"','class="foglia-elenco" width="44"')}</div>
<div class="s bg">{r('sigillo.svg').replace('id="s','id="t').replace('#s','#t')}</div></div></body></html>"""
p = os.path.join(OUT, 'anteprima_ornamenti.html'); open(p, 'w', encoding='utf-8').write(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 700, 'height': 900}, device_scale_factor=2)
    pg.goto('file://' + p); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(OUT, 'anteprima_ornamenti.png'), full_page=True); b.close()
print('ok')
