#!/usr/bin/python3
"""Genera reporte-campanas-zriceros-semana-16.html desde los tres CSV de datos/ (cuadra totales antes de escribir)."""
import csv, math, re, sys
from pathlib import Path
R = Path('/home/hpp/amazon'); D = R/'datos'
def rd(s): return list(csv.DictReader(open(D/f'semana-16_2026-12-15_2026-12-22_{s}.csv', encoding='utf-8-sig')))
A, T, P = rd('producto-anunciado'), rd('segmentacion'), rd('ubicacion')
f = lambda r, k: float((r.get(k) or '0').replace('%', '') or 0)
def tot(rows): return {k: sum(f(r, c) for r in rows) for k, c in [('i','Impresiones'),('c','Clics'),('g','Coste total'),('p','Compras'),('v','Ventas')]}
a, t, p = tot(A), tot(T), tot(P)
for k in 'icgpv':
    assert abs(a[k]-t[k]) < .005 and abs(a[k]-p[k]) < .005, ('no cuadra', k, a[k], t[k], p[k])
U = sum(f(r,'Unidades vendidas') for r in A)
assert len({r['SKU del producto anunciado'] for r in A}) == 1
def wil(k, n, z=1.96):
    q = k/n; d = 1+z*z/n; c = (q+z*z/2/n)/d; h = z*math.sqrt(q*(1-q)/n+z*z/4/n/n)/d; return c-h, c+h
def n2(x, d=2): return f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def usd(x, d=2): return '$'+n2(x, d)
def pc(x, d=1): return n2(x*100, d)+'%'
def sg(x): return ('+' if x >= 0 else '&minus;')+usd(abs(x))
def var(n, o): return ('+' if n >= o else '&minus;')+n2(abs(n/o-1)*100,1)+'%'
MARG = 11.08; MCUP = 8.64
neto = U*MARG-a['g']; netoc = U*MCUP-a['g']
conv = a['p']/a['c']; lo, hi = wil(a['p'], a['c'])
cpc = a['g']/a['c']; ctr = a['c']/a['i']; acos = a['g']/a['v']; roas = a['v']/a['g']
# campañas
def camp(nom):
    rr = [r for r in A if r['Nombre de la campaña'].lower().startswith(nom)]
    return tot(rr), sum(f(r,'Unidades vendidas') for r in rr)
M, Mu = camp('manual'); AU, Au = camp('camp')
# segmentación
def seg(nom): return [r for r in T if r['Segmentación'] == nom]
def st(nom): return tot(seg(nom))
ts = st('tongue scraper'); tsl = wil(ts['p'], ts['c'])
resto = {k: M[k]-ts[k] for k in 'icgpv'}
lm, cm = st('loose-match'), st('close-match')
# ubicación
def pl(cl, pref=None):
    rr = [r for r in P if r['Clasificación del emplazamiento'] == cl and (pref is None or r['Nombre de la campaña'].lower().startswith(pref))]
    return tot(rr)
ub = {k: pl(k) for k in ['Top of Search on-Amazon', 'Other on-Amazon', 'Detail Page on-Amazon', 'Off Amazon']}
mt = pl('Top of Search on-Amazon', 'manual'); at = pl('Top of Search on-Amazon', 'camp')
mo = pl('Other on-Amazon', 'manual'); ao = pl('Other on-Amazon', 'camp')
md = pl('Detail Page on-Amazon', 'manual'); ad = pl('Detail Page on-Amazon', 'camp')
# semana 15 y 14 (de la hoja anterior)
w15 = dict(g=111.93, c=108, cpc=1.04, p=24, v=477.36, acos=23.4, roas=4.26, neto=153.99, gd=13.99, i=20022)
w14 = dict(g=84.94, c=88, cpc=.97, p=11, v=238.68, acos=35.6, roas=2.81, neto=23.06, gd=10.62, i=14518)
dias = 8
print('totales ok', a, 'U', U, 'neto', round(neto,2), 'acos', round(acos*100,2), 'conv', round(conv*100,2), round(lo*100,1), round(hi*100,1))
print('manual', M, Mu, 'auto', AU, Au, 'resto', resto, 'ts', ts, tsl)
print('top', ub['Top of Search on-Amazon'], mt, at)
if '--check' in sys.argv: sys.exit()

def tr(cells, cab):
    out = '<tr>'
    for i, (c, h) in enumerate(zip(cells, cab)):
        out += f'<td>{c}</td>' if i == 0 else f'<td data-t="{h}">{c}</td>'
    return out+'</tr>\n'
def tabla(cab, filas, total=None):
    s = '<table class="tarj">\n<tr class="cab">'+''.join(f'<th>{h}</th>' for h in cab)+'</tr>\n'
    for r in filas: s += tr(r, cab)
    if total: s += tr(total, cab).replace('<tr>', '<tr class="row-total">', 1)
    return s+'</table>\n'
def comp(n, o, v, d=2): return f'{v} <span class="meta">({var(n, o)})</span>'

head = (R/'reporte-campanas-zriceros-semana-15.html').read_text(encoding='utf-8').split('<h2><span class="num">1.</span>')[0]
head = head.replace('Semana 15 — Seguimiento', 'Semana 16 — Seguimiento').replace('semana 15 &middot; actualizado el 15-12-2026', 'semana 16 &middot; actualizado el 28-12-2026')
head = head.replace('Esta hoja es la de la semana 15', 'Esta hoja es la de la semana 16').replace('decisiones de la semana 14', 'decisiones de la semana 14')
head = head.replace('class="zm-aqui"', '').replace(' aria-current="page"', '')

b = []
b.append(f'<h2><span class="num">1.</span> Resumen en cifras &mdash; 15 al 22 de diciembre de 2026</h2>\n<div class="kpis">\n'
 f'  <div class="kpi"><span class="big">{usd(a["v"])}</span><span class="lbl">Ventas por anuncios</span><span class="sub">{int(a["p"])} compras, {int(U)} raspadores &middot; semana 15: {usd(w15["v"])} y {w15["p"]} compras ({var(a["v"], w15["v"])})</span></div>\n'
 f'  <div class="kpi"><span class="big">{usd(a["g"])}</span><span class="lbl">Gasto en anuncios, 8 días</span><span class="sub">semana 15: {usd(w15["g"])} ({var(a["g"], w15["g"])}) &middot; {usd(a["g"]/dias)} por día</span></div>\n'
 f'  <div class="kpi"><span class="big">{pc(acos)}</span><span class="lbl">ACoS</span><span class="sub">ROAS {n2(roas)} &middot; semana 15: {n2(w15["acos"],1)}% &middot; equilibrio 55,7% (43,4% con cupón)</span></div>\n'
 f'  <div class="kpi"><span class="big pos">+{usd(neto)}</span><span class="lbl">Neto de los anuncios</span><span class="sub">antes del cupón &middot; con cupón en las {int(U)}, +{usd(netoc)} &middot; semana 15: +{usd(w15["neto"])}</span></div>\n</div>\n\n')
b.append('<div class="parcial" id="parcial">\n<p><strong>Qué mide cada fuente.</strong> Anuncios: informes de producto anunciado, segmentación y ubicación del 15 al 22-12 (bajados el 28-12; ocho días). El 15-12 también cuenta en la <a href="reporte-campanas-zriceros-semana-15.html">semana 15</a>, cuyo informe se bajó ese mismo día con el día incompleto: no se puede partir. Los días 23 al 28-12 todavía no están medidos. Siguen <span class="tbd">sin confirmar</span> las ventas totales del panel, el informe de términos de búsqueda, los canjes del cupón, el stock y la posición sin anuncio: no llegaron datos nuevos de esas fuentes. <strong>Cuadre:</strong> los tres informes dan lo mismo en impresiones ('+n2(a["i"],0)+'), clics ('+n2(a["c"],0)+'), gasto ('+usd(a["g"])+'), compras ('+n2(a["p"],0)+') y ventas ('+usd(a["v"])+'). Las unidades vendidas ('+n2(U,0)+') superan en una a las compras: un pedido llevó dos raspadores.</p>\n</div>\n\n')
b.append(f'''<div class="card summary" id="resumen">
<h2>Resumen</h2>
<ol>
<li><strong>Más gasto y las mismas ventas</strong>: {usd(a["g"])} gastados (+{n2((a["g"]/w15["g"]-1)*100,0)}%) para {usd(a["v"])} vendidos ({var(a["v"], w15["v"])}). El ACoS subió de {n2(w15["acos"],1)}% a {pc(acos)} y el neto bajó de +{usd(w15["neto"])} a +{usd(neto)} (con costo de {usd(1.72)} por unidad). Sigue lejos del equilibrio de 55,7%.</li>
<li><strong>Hubo más clics y menos compras</strong>: {int(a["c"])} clics (+{n2((a["c"]/w15["c"]-1)*100,0)}%) con {int(a["p"])} compras (&minus;{n2((1-a["p"]/w15["p"])*100,0)}%). La conversión pasó de 22,2% a {pc(conv)} (rango {pc(lo,0)} a {pc(hi,0)}). Las impresiones bajaron {n2((1-a["i"]/w15["i"])*100,0)}%, sobre todo en páginas de producto.</li>
<li><strong>Una sola palabra sostiene casi todo</strong>: «tongue scraper» exacta vendió {int(ts["p"])} de las {int(a["p"])} compras ({usd(ts["v"])}) con {usd(ts["g"])}: ACoS {pc(ts["g"]/ts["v"])}, contra 18,2% la semana anterior.</li>
<li><strong>Se corta</strong>: «loose-match» de la automática ({int(lm["c"])} clics, {usd(lm["g"])}, 1 compra, ACoS {pc(lm["g"]/lm["v"],0)}); el informe todavía la muestra en $0,80, o sea que el recorte propuesto el 15-12 no figura cargado. Las otras exactas gastaron {usd(resto["g"])} con {int(resto["p"])} compras.</li>
<li><strong>Parte superior de la búsqueda</strong>: {int(ub["Top of Search on-Amazon"]["i"])} impresiones (94 la semana anterior), {int(ub["Top of Search on-Amazon"]["c"])} clics, CPC {usd(ub["Top of Search on-Amazon"]["g"]/ub["Top of Search on-Amazon"]["c"])}. Las páginas de producto bajaron a {int(ub["Detail Page on-Amazon"]["c"])} clics.</li>
<li><strong>Gasto sobre el tope</strong>: {usd(a["g"]/dias*7,0)} por siete días, contra el tope de $110 que se habilita con ACoS bajo 33%. Dos semanas sumadas, el ACoS es 27,8% (el 15-12 cuenta dos veces): se puede sostener, no seguir subiendo sin freno.</li>
<li><strong>Sin dato nuevo</strong>: ventas totales, promoción, stock y puesto sin anuncio (secciones 6, 7 y 8).</li>
</ol>
</div>

''')
cab = ['', 'Semana 14 (1 al 8-12)', 'Semana 15 (8 al 15-12)', 'Semana 16 (15 al 22-12)']
fil = [
 ['Gasto', usd(w14['g']), usd(w15['g']), f'<strong>{usd(a["g"])}</strong> ({var(a["g"], w15["g"])})'],
 ['Clics', '88', '108', f'<strong>{int(a["c"])}</strong> ({var(a["c"], w15["c"])})'],
 ['CPC', usd(w14['cpc']), usd(w15['cpc']), f'<strong>{usd(cpc)}</strong> ({var(cpc, w15["g"]/w15["c"])})'],
 ['Compras', '11', '24', f'<strong>{int(a["p"])}</strong> ({var(a["p"], w15["p"])})'],
 ['Conversión (rango 95%)', '12,5% (7% a 21%)', '22,2% (15% a 31%)', f'<strong>{pc(conv)} ({pc(lo,0)} a {pc(hi,0)})</strong>'],
 ['Ventas por anuncios', usd(w14['v']), usd(w15['v']), f'<strong>{usd(a["v"])}</strong> ({var(a["v"], w15["v"])})'],
 ['ACoS', '35,6%', '23,4%', f'<strong>{pc(acos)}</strong> (+{n2(acos*100-23.4,1)} puntos)'],
 ['ROAS', '2,81', '4,26', f'<strong>{n2(roas)}</strong>'],
 ['Neto de anuncios', '+$23,06', '+$153,99', f'<strong>+{usd(neto)}</strong> ({var(neto, w15["neto"])})'],
 ['Gasto por día', usd(w14['gd']), usd(w15['gd']), f'<strong>{usd(a["g"]/dias)}</strong> ({var(a["g"]/dias, w15["gd"])})'],
 ['Impresiones', '14.518', '20.022', f'<strong>{n2(a["i"],0)}</strong> ({var(a["i"], w15["i"])}; CTR {pc(ctr,2)})'],
]
b.append('<h2><span class="num">2.</span> Cifras de la semana, lado a lado</h2>\n<div class="card tabla">\n'+tabla(cab, fil))
b.append(f'''<p class="meta">Semana 16: informes de producto anunciado, segmentación y ubicación del 15 al 22-12; coinciden en {int(a["c"])} clics, {usd(a["g"])} y {int(a["p"])} compras. Son ocho días: por siete días, &asymp;{usd(a["g"]/dias*7,0)} de gasto (la semana 15 también tenía ocho). Neto = raspadores ({int(U)}) &times; $11,08 &minus; gasto (sección 7); semana 15 se muestra con 24 unidades. Un solo producto anunciado (B0H6QZGX56) en las dos campañas. Rango de conversión: Wilson 95%; con {int(a["c"])} clics, dos compras más o menos mueven la conversión unos 1,5 puntos.</p>
</div>

''')
def fcamp(n, c, d, u): return [n, usd(c['g']), str(int(c['c'])), f'{int(c["p"])} ({pc(c["p"]/c["c"])}; rango {pc(wil(c["p"],c["c"])[0],0)} a {pc(wil(c["p"],c["c"])[1],0)})', usd(c['v']), f'<span class="{d}">{pc(c["g"]/c["v"])}</span>', n2(c['v']/c['g'])]
cab3 = ['Campaña', 'Gasto', 'Clics', 'Compras', 'Ventas', 'ACoS', 'ROAS']
t3 = tabla(cab3, [fcamp('Manual exacta', M, 'pos', Mu), fcamp('Automática', AU, 'neg', Au)], ['Total', usd(a['g']), str(int(a['c'])), str(int(a['p'])), usd(a['v']), pc(acos), n2(roas)])
t3 = re.sub(r'<td data-t="ACoS"><span class="(\w+)">(.*?)</span></td>', lambda m: f'<td data-t="ACoS" class="{m.group(1)}">{m.group(2)}</td>', t3)
b.append('<h2 id="rinde"><span class="num">3.</span> Qué campaña y qué palabra rinde</h2>\n<div class="card tabla">\n'+t3)
b.append(f'<p class="meta">Informe de producto anunciado, 15 al 22-12. Semana 15: manual exacta $85,93, 84 clics, 23 compras, ACoS 18,8%; automática $26,00, 24 clics, 1 compra, ACoS 130,7%. La automática descubre y la manual exacta cosecha: no se juzgan con la misma vara. Con 24 clics y una compra, la automática no alcanza para decidir nada sobre ella; sí para ajustar la puja (sección 4).</p>\n\n<h3>Las palabras de la manual exacta</h3>\n')
cab4 = ['Palabra (exacta)', 'Puja', 'Impresiones', 'Clics', 'Gasto', 'Compras', 'Ventas', 'ACoS']
def w(nom, label=None, extra=''):
    rr = seg(nom)[0]; s = tot([rr]); pu = float(rr['Puja objetivo'])
    return [label or nom, usd(pu), n2(s['i'],0), str(int(s['c'])), usd(s['g']), str(int(s['p']))+extra, usd(s['v']) if s['p'] else '&mdash;', pc(s['g']/s['v']) if s['p'] else '&mdash;']
filas = [[f'<strong>tongue scraper</strong>', '$0,74', n2(ts['i'],0), str(int(ts['c'])), usd(ts['g']), f'{int(ts["p"])} ({pc(ts["p"]/ts["c"])}; {pc(tsl[0],0)} a {pc(tsl[1],0)})', usd(ts['v']), f'<span class="pos">{pc(ts["g"]/ts["v"])}</span>'],
         w('tongue scraper black'), w('tongue scraper with case'), w('tongue scrapper'), w('tongue scraper stainless steel'), w('tongue cleaner'), w('tung scraper'), w('tongue brush'), w('tongue scraper travel'),
         ['raspador de lengua / dr tung / raspalenguas', '$0,70', '23 / 1 / 0', '0', '$0,00', '0', '&mdash;', '&mdash;']]
t4 = tabla(cab4, filas)
t4 = re.sub(r'<td data-t="ACoS"><span class="(\w+)">(.*?)</span></td>', lambda m: f'<td data-t="ACoS" class="{m.group(1)}">{m.group(2)}</td>', t4)
b.append(t4)
b.append(f'''<p class="meta">Informe de segmentación, 15 al 22-12. «tongue scraper» es {int(ts["c"])} de los {int(M["c"])} clics y {int(ts["p"])} de las {int(M["p"])} compras de la manual. Cada clic de esa palabra deja &asymp;{usd(ts["p"]/ts["c"]*MARG)} de ganancia bruta esperada ({pc(ts["p"]/ts["c"])} &times; $11,08) y cuesta {usd(ts["g"]/ts["c"])}: el clic empata en {usd(ts["p"]/ts["c"]*MARG)} ({usd(tsl[0]*MARG)} con el piso del rango, {pc(tsl[0],0)}). Las otras once exactas juntan {int(resto["c"])} clics, {usd(resto["g"])} y {int(resto["p"])} compras (semana 15: 12 clics, $13,60 y 3 compras por $59,67). El CPC de «tongue scraper» ({usd(ts["g"]/ts["c"])}) queda sobre la puja de $0,74 por los ajustes por ubicación. Poca muestra: «tung scraper», «tongue brush» y «tongue scraper travel» vendieron una vez cada una la semana 15 y esta semana no recibieron clics; ninguna de las dos lecturas alcanza para concluir.</p>
</div>

''')
cab5 = ['Qué', 'Dato', 'Decisión']
f5 = [
 ['<strong>loose-match</strong> (automática)', f'{n2(lm["i"],0)} impresiones, {int(lm["c"])} clics, {usd(lm["g"])}, 1 compra ({usd(lm["v"])}). ACoS {pc(lm["g"]/lm["v"],0)}; CPC {usd(lm["g"]/lm["c"])}. Es el {pc(lm["g"]/AU["g"],0)} del gasto de la automática. Entre las semanas 15 y 16: &asymp;45 clics y 2 compras.', '<strong>Se recorta</strong>: puja de $0,80 a $0,70 (&minus;12,5%), la misma propuesta de la semana 15 (el informe la muestra todavía en $0,80). No se pausa: lejos de los 100 clics y 10 compras que pide la regla. Para empatar con ese CPC hace falta una conversión de 10,3%; hoy &asymp;4%.'],
 ['close-match (automática)', f'{int(cm["i"])} impresiones, {int(cm["c"])} clics, {usd(cm["g"])}, 0 compras.', 'Sin cambios: muestra chica.'],
 ['tongue scraper black', f'{int(st("tongue scraper black")["c"])} clics, {usd(st("tongue scraper black")["g"])} (CPC {usd(st("tongue scraper black")["g"]/6)}), 0 compras. Con la semana 15, &asymp;$9 sin compra.', '<strong>Se recorta</strong>: puja de $0,70 a $0,60. Tope de $10 por palabra sin compra: si junta $10 más sin vender, se pausa.'],
 ['tongue scraper with case, stainless steel, tongue scrapper, tongue cleaner', f'{int(sum(st(x)["c"] for x in ["tongue scraper with case","tongue scraper stainless steel","tongue scrapper","tongue cleaner"]))} clics en total, {usd(sum(st(x)["g"] for x in ["tongue scraper with case","tongue scraper stainless steel","tongue scrapper","tongue cleaner"]))}, 0 compras (1 a 4 clics cada una).', '<strong>Se observan</strong> con el mismo freno de $10 sin compra. Con 1 a 4 clics, una venta cambiaría el resultado.'],
 ['tung scraper, tongue brush, tongue scraper travel', '0 clics; 249, 68 y 11 impresiones. La semana 15 tuvieron 1 compra cada una con 5, 1 y 1 clics.', 'Se mantienen y se prueban con más puja (<a href="#pasos">paso 4</a>): con $0,70 casi no salen.'],
 ['raspador de lengua, dr tung, raspalenguas, complements', '0 clics y $0,00.', 'Sin costo: no hay nada que cortar.'],
]
b.append('<h2 id="pierde"><span class="num">4.</span> Lo que pierde plata y se recorta</h2>\n<div class="card tabla">\n'+tabla(cab5, f5))
b.append(f'<p class="meta">Gasto sin ninguna compra: {usd(resto["g"]+cm["g"])} (exactas chicas y close-match), más {usd(lm["g"])} de loose-match con una sola compra: en total &asymp;{usd(resto["g"]+cm["g"]+lm["g"])}, el {pc((resto["g"]+cm["g"]+lm["g"])/a["g"],0)} del gasto de la semana. Es la plata que financia el ajuste de puja de «tongue scraper» (sección 9). Los $18 de la automática sin compra siguen siendo el freno: si junta $18 sin ninguna compra desde la carga del cambio, la puja baja otro 15% (a $0,60).</p>\n</div>\n\n')
cab6 = ['Ubicación', 'Impresiones', 'Clics', 'Gasto', 'CPC', 'CTR', 'Compras']
def frow(n, s, cp=None):
    return [n, n2(s['i'],0), str(int(s['c'])), usd(s['g']), usd(s['g']/s['c']) if s['c'] else '&mdash;', pc(s['c']/s['i']) if s['c'] else '&mdash;', str(int(s['p'])) if cp is None else cp]
T_, O_, D_, X_ = (ub[k] for k in ['Top of Search on-Amazon', 'Other on-Amazon', 'Detail Page on-Amazon', 'Off Amazon'])
tot_row = ['Total', n2(a['i'],0), str(int(a['c'])), usd(a['g']), usd(cpc), pc(ctr,2), str(int(a['p']))]
b.append('<h2 id="ubicacion"><span class="num">5.</span> Emplazamientos: dónde salió el anuncio</h2>\n<div class="card tabla">\n'+tabla(cab6, [frow('Parte superior de la búsqueda', T_), frow('Resto de la búsqueda', O_), frow('Páginas de producto', D_), frow('Fuera de Amazon', X_)], tot_row))
b.append(f'''<p class="meta">Informe de ubicación, 15 al 22-12, las dos campañas sumadas (semana 15: parte superior 94 impresiones, 14 clics, $17,74, 2 compras; resto de la búsqueda 10.193 impresiones, 83 clics, $86,39, 20 compras; páginas de producto 9.728 impresiones, 11 clics, $7,80, 2 compras). Las compras vienen en filas aparte, sin clics y con rangos de fechas más cortos: no se calcula conversión por ubicación.
En la manual: parte superior {int(mt["i"])} impresiones, {int(mt["c"])} clics (CTR {pc(mt["c"]/mt["i"])}, CPC {usd(mt["g"]/mt["c"])}, {usd(mt["g"])}, {int(mt["p"])} compra); resto de la búsqueda {int(mo["c"])} clics, {usd(mo["g"])}, {int(mo["p"])} compras; páginas de producto {int(md["c"])} clics, {usd(md["g"])}, {int(md["p"])} compra. En la automática: resto de la búsqueda {int(ao["c"])} clics, {usd(ao["g"])}; parte superior {int(at["c"])} clics, {usd(at["g"])}, {int(at["p"])} compra; páginas de producto {int(ad["i"])} impresiones y ningún clic.</p>
<ul>
<li><strong>Las páginas de producto siguen sin ser el problema</strong>: {int(D_["c"])} clics de {int(a["c"])} ({pc(D_["c"]/a["c"],0)}) y {pc(D_["g"]/a["g"],0)} del gasto; las impresiones cayeron de 9.728 a {n2(D_["i"],0)}. Dejaron una compra con {usd(D_["g"])}.</li>
<li><strong>La parte superior creció</strong>: {int(T_["i"])} impresiones (+{n2((T_["i"]/94-1)*100,0)}%) y {int(T_["c"])} clics (14 antes), con CTR {pc(T_["c"]/T_["i"])} contra {pc(O_["c"]/O_["i"],2)} en el resto de la búsqueda. El CPC de {usd(mt["g"]/mt["c"])} en la manual es compatible con $0,70 &times; 1,90 ($1,33): el aumento de +90% está cargado. Con 2 compras en {int(T_["c"])} clics es poca muestra: se mide una semana más sin cambiar el porcentaje.</li>
<li><strong>Casi todo se vende en el resto de la búsqueda</strong> ({int(O_["p"])} de {int(a["p"])} compras), a {usd(O_["g"]/O_["c"])} por clic; ahí se fue el {pc(O_["g"]/a["g"],0)} del gasto.</li>
</ul>
</div>

''')
b.append(f'''<h2 id="promo"><span class="num">6.</span> La promoción del 10%: cuánto costó realmente</h2>
<div class="card tabla">
<p><span class="tbd">Sin dato nuevo</span>: no llegó el panel de promociones de esta semana. Último dato (15-12): 19 canjes, costo de $51,31 a $52,26 (descuento más tarifas), &asymp;$2,70 por canje, y quedaban $62,19 de los $100 de presupuesto. A ese ritmo el presupuesto se agota hacia el 3-01; la promoción corre hasta el 1-01-2027 y no se renueva ni se amplía.</p>
<p class="meta">Con las {int(U)} unidades de la semana, aun si todas hubieran usado el cupón, el neto sería +{usd(netoc)} ({int(U)} &times; $8,64 &minus; {usd(a["g"])}; $8,64 = $11,08 &minus; $2,44 de descuento y tarifa variable): sigue sin hacer falta apagarlo. Los canjes reales de la semana se cierran con el informe comercial.</p>
</div>

<h2 id="margen"><span class="num">7.</span> Margen: ganancia por unidad y de la semana</h2>
<div class="card tabla">
<table class="tarj">
<tr class="cab"><th>Concepto</th><th>Por unidad</th><th>Fuente</th></tr>
<tr><td>Precio</td><td data-t="Por unidad">$19,89</td><td data-t="Fuente">Ventas de los informes: {usd(a["v"])} &divide; {int(U)} unidades = $19,89</td></tr>
<tr><td>Tarifas de Amazon (comisión, logística $4,11, resto)</td><td data-t="Por unidad">&minus;$7,09</td><td data-t="Fuente">Gestionar productos, «Tarifas totales» por unidad (15-12; sin dato nuevo)</td></tr>
<tr><td>Costo del producto puesto en Amazon (envío incluido)</td><td data-t="Por unidad">&minus;$1,72</td><td data-t="Fuente"><strong>Costo definitivo</strong>: US$3.438 por 2.000 unidades (15-12)</td></tr>
<tr class="row-total"><td>Ganancia por unidad antes de publicidad</td><td data-t="Por unidad"><strong>$11,08</strong></td><td data-t="Fuente">55,7% del precio. ACoS de equilibrio: 11,08 &divide; 19,89 = <strong>55,7%</strong></td></tr>
<tr><td>Con cupón</td><td data-t="Por unidad">$8,64</td><td data-t="Fuente">$11,08 &minus; $1,99 &minus; 2,5% de $17,90; equilibrio 43,4% (más $5 fijos por la promoción)</td></tr>
</table>
<p class="meta">Stock: <span class="tbd">sin dato nuevo</span>. Al 15-12 «Disponible» marcaba 1.802 de 2.000 unidades; con las {int(U)} de esta semana por anuncios (más las ventas sin anuncio, que no se miden esta semana) el stock sigue lejos de cortarse. Falta confirmar con el historial de envíos cuántas llegaron a Amazon.</p>
</div>
<div class="card tabla">
<table class="tarj">
<tr class="cab"><th>Ganancia de la semana</th><th>Cuenta</th><th>Resultado</th></tr>
<tr><td><strong>Anuncios, a precio de lista</strong></td><td data-t="Cuenta">{int(U)} &times; $11,08 &minus; {usd(a["g"])}</td><td data-t="Resultado" class="pos"><strong>+{usd(neto)}</strong></td></tr>
<tr><td>Anuncios, todas con cupón</td><td data-t="Cuenta">{int(U)} &times; $8,64 &minus; {usd(a["g"])}</td><td data-t="Resultado" class="pos">+{usd(netoc)}</td></tr>
<tr><td>Cuenta completa (ventas con y sin anuncio)</td><td data-t="Cuenta">necesita las ventas totales del panel</td><td data-t="Resultado"><span class="tbd">sin confirmar</span>: no llegó el panel de ventas</td></tr>
</table>
<p class="meta">Semana 15 con el mismo cálculo: 24 &times; $11,08 &minus; $111,93 = +$153,99. La diferencia de &minus;{usd(w15["neto"]-neto)} sale de {usd(a["g"]-w15["g"])} más de gasto y 1 raspador menos.</p>
</div>

<h2 id="organica"><span class="num">8.</span> Posición sin anuncio y qué la mueve</h2>
<div class="card tips">
<p><strong>Hoy</strong>: <span class="tbd">sin dato nuevo</span>. La última medición (15-12) puso «tongue scraper» sin anuncio en la página 2, puesto 90.</p>
<p><strong>Qué señales mueven la posición</strong> (hipótesis; Amazon no publica el peso de cada una):</p>
<ul>
<li><strong>Ventas recientes de esa palabra.</strong> «tongue scraper» exacta vendió {int(ts["p"])} raspadores en 8 días con {pc(ts["p"]/ts["c"])} de conversión, un volumen parecido al de la semana 15 (20).</li>
<li><strong>Conversión y clics</strong> sobre la ficha: {pc(conv)} de los clics de anuncios compró (22,2% la semana 15); si baja más, pesa contra la posición.</li>
<li><strong>Calificaciones</strong>: 8 el 15-12, sin dato nuevo.</li>
</ul>
<p><strong>Cómo se mide</strong>: puesto sin anuncio de «tongue scraper» cada martes (mismo horario, sin sesión iniciada) y ventas sin anuncio = ventas totales &minus; ventas por anuncios (esta semana no se puede calcular).</p>
</div>

''')
def paso(tit, etq, cl, tag, filas, crec=False):
    s = f'<li{" class=\"p-crec\"" if crec else ""}><span class="p-tit">{tit} <span class="etq etq-{etq}">{cl}</span></span>\n<span class="p-tag">{tag}</span>\n<table class="p-tab">\n'
    for h, v in filas: s += f'<tr><th>{h}</th><td>{v}</td></tr>\n'
    return s+'</table></li>\n\n'
H = ['Dónde', 'Qué poner', 'Resultado esperado', 'Cómo y cuándo se mide', 'Qué cambia la decisión']
CMP = 'advertising.amazon.com &rarr; <em>Campañas</em> &rarr; '
b.append(f'''<h2 id="pasos"><span class="num">9.</span> Qué hacer la semana 17: seis recomendaciones, por prioridad</h2>
<div class="card tips">
<p>Pujas y presupuestos que se sugieren: <strong>manual exacta</strong> «tongue scraper» $0,74 hoy y $0,85 desde hoy (paso 3); «tongue scraper black» $0,60; «tung scraper», «tongue brush» y «tongue scraper travel» $0,80; demás exactas $0,70 (sin cambio); presupuesto diario $18 (gastó &asymp;{usd(M["g"]/dias)} por día; no limita). <strong>Automática</strong>: loose-match $0,70 (baja), presupuesto diario $6 (gastó &asymp;{usd(AU["g"]/dias)} por día). <strong>Tope de anuncios</strong>: se gastó &asymp;{usd(a["g"]/dias*7,0)} por siete días con ACoS {pc(acos)}, sobre los $110 por semana que se habilitan con ACoS menor a 33%. Dos semanas sumadas dan 27,8% (el 15-12 cuenta dos veces): se sostiene mientras esa suma siga debajo de 33%; si pasa, se vuelve a las pujas anteriores (frenos de cada paso).</p>

<ol class="pasos">
''')
b.append(paso('Automática: loose-match de $0,80 a $0,70', 'ahorro', 'Cortar gasto', '3 min · hoy 28-12', [
 (H[0], CMP+'<strong>Campaña - 9/1/2026 automatica</strong> &rarr; grupo <em>Grupo RASPADOR - 9/1/2026</em> &rarr; <em>Segmentación</em> &rarr; fila «loose-match» &rarr; puja.'),
 (H[1], '0,70. Close-match y complements quedan como están. Presupuesto de $6 sin cambio. Anotar la fecha de la carga.'),
 (H[2], f'Ahorra &asymp;{usd(lm["g"]*.125)} por semana al ritmo actual ({usd(lm["g"])} &times; 12,5%), sin perder el descubrimiento. Hoy: {int(lm["c"])} clics y 1 compra.'),
 (H[3], 'Informe de segmentación del martes 5-01: clics, gasto y compras de loose-match.'),
 (H[4], '<strong>Freno:</strong> si junta $18 sin compra desde la carga, $0,60. No se pausa hasta 100 clics acumulados con menos de 10 compras.')]))
b.append(paso('Exactas sin venta: «tongue scraper black» a $0,60', 'ahorro', 'Cortar gasto', '3 min · hoy 28-12', [
 (H[0], CMP+'<strong>MANUAL EXACTA - 11/4/2026 - ZRICEROS</strong> &rarr; <em>Segmentación</em> &rarr; fila «tongue scraper black» (exacta) &rarr; puja.'),
 (H[1], '0,60 (&minus;14%). «tongue scraper with case», «stainless steel», «tongue scrapper» y «tongue cleaner» no se tocan: 1 a 4 clics cada una es poca muestra.'),
 (H[2], f'Menos clics a {usd(st("tongue scraper black")["g"]/6)} cada uno en una palabra con 0 compras en 7 clics. Ahorro chico (&asymp;$1 por semana); el objetivo es cortar la fuga más cara por clic.'),
 (H[3], 'Informe de segmentación del martes 5-01.'),
 (H[4], '<strong>Freno:</strong> pausar la palabra si junta $10 más sin compra. Si vende una vez, vuelve a $0,70.')]))
b.append(paso('«tongue scraper» exacta: subir la puja de $0,74 a $0,85', 'crec', 'Crecer', '2 min · hoy 28-12, después del paso 1', [
 (H[0], 'La misma campaña, pestaña <em>Segmentación</em> &rarr; fila «tongue scraper» (exacta). Es la propuesta de la semana 15 para el 22-12: el informe la muestra todavía en $0,74.'),
 (H[1], f'0,85 (+15%). Cada unidad deja $11,08: el clic empata en {usd(ts["p"]/ts["c"]*MARG)} a {pc(ts["p"]/ts["c"])} de conversión y en {usd(tsl[0]*MARG)} con el piso del rango ({pc(tsl[0],0)}); hoy cuesta {usd(ts["g"]/ts["c"])}. A $0,85 el clic ronda $1,15.'),
 (H[2], f'Más impresiones y compras en la palabra que vende ({int(ts["p"])} compras, ACoS {pc(ts["g"]/ts["v"])}). Con la conversión actual cada clic extra deja &asymp;{usd(ts["p"]/ts["c"]*MARG-1.15)} netos. El gasto semanal sube &asymp;$10 a $15 sobre el tope: se sostiene con el recorte de los pasos 1 y 2.'),
 (H[3], 'Informe de segmentación del martes 5-01: clics, compras, CPC y ACoS de esa fila.'),
 (H[4], '<strong>Freno:</strong> vuelve a $0,74 si junta $25 sin compra, o 40 clics con menos de 6 compras, o si el ACoS de dos semanas sumadas pasa de 33%. Con dos semanas bajo 33% y 10 compras, otro +10%.')], crec=True))
b.append(paso('Probar más puja en tres exactas que ya vendieron', 'crec', 'Crecer', '3 min · hoy 28-12', [
 (H[0], 'La misma campaña, pestaña <em>Segmentación</em> &rarr; filas «tung scraper», «tongue brush» y «tongue scraper travel».'),
 (H[1], '0,80 (+14%) en las tres. Cada una vendió una vez la semana 15 y esta semana no recibió ningún clic con $0,70 (249, 68 y 11 impresiones). <strong>Poca muestra</strong>: es una prueba, no una conclusión.'),
 (H[2], 'Que salgan más veces y se vea si convierten como «tongue scraper». Gasto máximo de la prueba: $8 por palabra.'),
 (H[3], 'Informe de segmentación del martes 5-01 (dos semanas con la misma puja, antes de decidir).'),
 (H[4], '<strong>Freno:</strong> cada palabra vuelve a $0,70 si junta $8 sin compra. Se deja en $0,80 sólo la que venda con ACoS menor a 33% y 4 clics o más.')], crec=True))
b.append(paso('Cosechar palabras nuevas desde la automática', 'med', 'Medir', '15 min · martes 29-12', [
 (H[0], 'advertising.amazon.com &rarr; <em>Medición e informes</em> &rarr; <em>Informes de publicidad</em> &rarr; <em>Términos de búsqueda</em> &rarr; Sponsored Products, 15 al 22-12 (después, 22 al 29-12), lunes a domingo.'),
 (H[1], 'Filtrar los términos con 1 compra o más. Cada uno se agrega como exacta en la manual, a la puja que pagó en la automática, sin negativa en la automática hasta 10 clics y 17% de conversión.'),
 (H[2], f'Más palabras como «tongue scraper», que vende con {pc(ts["p"]/ts["c"])} de conversión. Hoy no hay informe de términos de esta semana: no se puede nombrar ninguna palabra nueva.'),
 (H[3], 'Informe de términos del martes 5-01: las nuevas exactas con clics y compras.'),
 (H[4], 'Una palabra con 1 clic y 1 compra no alcanza: se agrega con puja baja y se mide dos semanas. «for adults» sigue en la automática.')]))
b.append(paso('Ubicación: dejar el +90% en la parte superior y medir', 'med', 'Medir', '2 min · martes 29-12 y cada martes', [
 (H[0], CMP+'<strong>MANUAL EXACTA - 11/4/2026 - ZRICEROS</strong> &rarr; <em>Configuración</em> &rarr; <em>Ajustes de puja por ubicación</em>.'),
 (H[1], 'Parte superior 90, resto de la búsqueda 43, páginas de producto 0: no se cambia nada. Bajar también los informes del martes 29-12 (producto anunciado, segmentación y ubicación, 22 al 28-12), el panel de ventas, promociones y la posición sin anuncio.'),
 (H[2], f'La parte superior ({int(T_["c"])} clics, CPC {usd(mt["g"]/mt["c"])}) y el resto de la búsqueda ({int(O_["c"])} clics, {usd(O_["g"]/O_["c"])}) se comparan una semana más; en el resto salen {pc(O_["g"]/a["g"],0)} del gasto y {int(O_["p"])} de {int(a["p"])} compras.'),
 (H[3], 'Informe de ubicación del martes 5-01: fila «Parte superior de la búsqueda» de la manual (clics, gasto, compras).'),
 (H[4], '<strong>Freno:</strong> la parte superior vuelve a 43 si la manual junta $27 ahí sin compra o 30 clics con menos de 5 compras. Si sube el gasto del resto de la búsqueda sin ventas, se baja el +43%.')]))
b.append(f'''</ol>
</div>

<div class="card tabla">
<h2 id="cambia">Qué cambiaría estas conclusiones</h2>
<ul>
<li>Que el informe comercial dé ventas totales distintas de las de anuncios más las orgánicas esperadas: cambia la ganancia de la cuenta completa, no la de los anuncios.</li>
<li>Que la semana 17 devuelva el ACoS a 23% con la misma plata: el 32,3% sería ruido de una semana con {int(a["c"])} clics y no un piso nuevo. Que lo mantenga o lo suba con más gasto: la puja de «tongue scraper» no escala y se vuelve a $0,74.</li>
<li>Que la tarifa de logística del 15-01-2027 cambie los $7,09 de tarifas: se rehace el margen de $11,08 y el equilibrio de 55,7%.</li>
<li>Que la prueba de precio del 4-01 ($16,99 hasta el 17-01) cambie la conversión: los pasos 3 y 4 se reevalúan con la conversión de esas dos semanas.</li>
<li>Que la factura de la compra difiera de los US$3.438 informados: cambia el margen.</li>
</ul>
<p class="meta">Fuentes: informes de producto anunciado, segmentación y ubicación del 15 al 22-12 (bajados el 28-12); la semana 15 y anteriores salen de sus hojas; costo, tarifas y promoción, del último dato del 15-12.</p>
</div>

<!-- pie-menu -->
<nav class="zp" aria-label="Hoja anterior y siguiente"><a href="reporte-campanas-zriceros-semana-15.html"><small>← Anterior</small>Seguimiento de Ads · Semana 15</a></nav>
<!-- /pie-menu -->

<footer>Zriceros Tongue Scraper · B0H6QZGX56 · avances de Amazon Ads ·
semana 16 (15 – 22 dic 2026) · actualizado 2026-12-28</footer>
</body>
</html>
''')
(R/'reporte-campanas-zriceros-semana-16.html').write_text(head+''.join(b), encoding='utf-8')
print('escrito')
import subprocess,sys; subprocess.run([sys.executable,"-I",str(R/"scripts"/"historico_semanas.py")],check=True)
