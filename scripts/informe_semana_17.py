#!/usr/bin/python3
"""Genera reporte-campanas-zriceros-semana-17.html desde los CSV de datos/ (ubicación y segmentación; cuadra totales antes de escribir)."""
import csv, math, sys
from pathlib import Path
R = Path('/home/hpp/amazon'); D = R/'datos'
def rd(f): return list(csv.DictReader(open(D/f, encoding='utf-8-sig')))
T = rd('semana-17_2026-12-22_2026-12-29_segmentacion.csv'); P = rd('semana-17_2026-12-22_2026-12-29_ubicacion.csv')
T16 = rd('semana-16_2026-12-15_2026-12-22_segmentacion.csv'); P16 = rd('semana-16_2026-12-15_2026-12-22_ubicacion.csv')
f = lambda r, k: float((r.get(k) or '0').replace('%', '') or 0)
COL = [('i','Impresiones'),('c','Clics'),('g','Coste total'),('p','Compras'),('v','Ventas'),('u','Unidades vendidas')]
def tot(rows): return {k: sum(f(r, c) for r in rows) for k, c in COL}
a, t = tot(P), tot(T)
for k in 'icgpvu':
    if k != 'i': assert abs(a[k]-t[k]) < .005, ('no cuadra', k, a[k], t[k])
def wil(k, n, z=1.96):
    q = k/n; d = 1+z*z/n; c = (q+z*z/2/n)/d; h = z*math.sqrt(q*(1-q)/n+z*z/4/n/n)/d; return c-h, c+h
def n2(x, d=2): return f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def usd(x, d=2): return '$'+n2(x, d)
def pc(x, d=1): return n2(x*100, d)+'%'
def var(n, o): return ('+' if n >= o else '&minus;')+n2(abs(n/o-1)*100, 1)+'%'
def tabla(cab, filas, total=None):
    def tr(cells):
        return '<tr>'+''.join(f'<td>{c}</td>' if i == 0 else f'<td data-t="{h}">{c}</td>' for i, (c, h) in enumerate(zip(cells, cab)))+'</tr>\n'
    s = '<table class="tarj">\n<tr class="cab">'+''.join(f'<th>{h}</th>' for h in cab)+'</tr>\n'+''.join(tr(r) for r in filas)
    if total: s += tr(total).replace('<tr>', '<tr class="row-total">', 1)
    return s+'</table>\n'
MARG = 11.08
U = a['u']; neto = U*MARG-a['g']
conv = a['p']/a['c']; lo, hi = wil(a['p'], a['c']); acos = a['g']/a['v']; roas = a['v']/a['g']; cpc = a['g']/a['c']; dias = 8
# semana 16 desde sus CSV (ubicación y segmentación)
b16 = tot(P16); u16 = 23; neto16 = u16*MARG-b16['g']; acos16 = b16['g']/b16['v']
w15 = dict(g=111.93, c=108, p=24, v=477.36, acos=23.4, neto=153.99, i=20022)
def seg(rows, n): return tot([r for r in rows if r['Segmentación'] == n])
ts, ts16 = seg(T, 'tongue scraper'), seg(T16, 'tongue scraper'); tsl = wil(ts['p'], ts['c'])
lm, cm = seg(T, 'loose-match'), seg(T, 'close-match')
AU = tot([r for r in P if r['Nombre de la campaña'].lower().startswith('camp')]); M = {k: a[k]-AU[k] for k in a}
def pl(rows, cl, pref=None): return tot([r for r in rows if r['Clasificación del emplazamiento'] == cl and (pref is None or r['Nombre de la campaña'].lower().startswith(pref))])
CL = ['Top of Search on-Amazon', 'Other on-Amazon', 'Detail Page on-Amazon', 'Off Amazon']
ub = {k: pl(P, k) for k in CL}; ub16 = {k: pl(P16, k) for k in CL}
Tp, Op, Dp = ub[CL[0]], ub[CL[1]], ub[CL[2]]
resto_g = M['g']-ts['g']; resto_p = M['p']-ts['p']; resto_c = M['c']-ts['c']
acos2 = (a['g']+b16['g'])/(a['v']+b16['v'])
print('ok', {k: round(v, 2) for k, v in a.items()}, 'neto', round(neto, 2), 'acos', round(acos*100, 2), 'S16', round(neto16, 2), round(acos16*100, 2), 'acos2', round(acos2*100, 2))
if '--check' in sys.argv: sys.exit()

head = (R/'reporte-campanas-zriceros-semana-16.html').read_text(encoding='utf-8').split('<h2><span class="num">1.</span>')[0]
head = head.replace('Semana 16 — Seguimiento', 'Semana 17 — Seguimiento').replace('semana 16 &middot; actualizado el 28-12-2026', 'semana 17 &middot; actualizado el 30-12-2026')
head = head.replace('Esta hoja es la de la semana 16', 'Esta hoja es la de la semana 17')
head = head.replace('class="zm-aqui"', '').replace(' aria-current="page"', '')
def kpi(big, lbl, sub, cl=''): return f'  <div class="kpi"><span class="big{cl}">{big}</span><span class="lbl">{lbl}</span><span class="sub">{sub}</span></div>\n'
b = []
b.append('<h2><span class="num">1.</span> Resumen en cifras &mdash; 22 al 29 de diciembre de 2026</h2>\n<div class="kpis">\n'
 + kpi(usd(a['v']), 'Ventas por anuncios', f'{int(a["p"])} compras, {int(U)} raspadores &middot; semana 16: {usd(b16["v"])} ({var(a["v"], b16["v"])})')
 + kpi(usd(a['g']), 'Gasto en anuncios, 8 días', f'semana 16: {usd(b16["g"])} ({var(a["g"], b16["g"])}) &middot; {usd(a["g"]/dias)} por día')
 + kpi(pc(acos), 'ACoS', f'ROAS {n2(roas)} &middot; semana 16: {pc(acos16)} &middot; equilibrio 55,7%')
 + kpi('+'+usd(neto), 'Neto de los anuncios', f'antes del cupón &middot; semana 16: +{usd(neto16)}', ' pos') + '</div>\n\n')
b.append(f'''<div class="parcial" id="parcial">
<p><strong>Qué mide cada fuente.</strong> Anuncios: informes de segmentación y de ubicación del 22 al 29-12 (bajados el 30-12; ocho días). Los dos coinciden en {n2(a["c"],0)} clics, {usd(a["g"])}, {int(a["p"])} compras y {usd(a["v"])}. El 22-12 también cuenta en la <a href="reporte-campanas-zriceros-semana-16.html">semana 16</a>: no se puede partir por día. El informe de producto anunciado que llegó cubre <strong>sólo el 30-12</strong> (un día, incompleto: 1.236 impresiones, 7 clics, $8,29, 1 compra de $19,89) y no entra en los totales. Posición sin anuncio de «tongue cleaner»: puesto 200, quinta página (dato del 30-12, sin captura). <span class="tbd">Sin dato nuevo</span>: términos de búsqueda y calificaciones.</p>
</div>

<div class="card summary" id="resumen">
<h2>Resumen</h2>
<ol>
<li><strong>Semana récord de la serie, con ACoS parecido</strong>: {usd(a["v"])} vendidos ({var(a["v"], b16["v"])}) con {usd(a["g"])} de gasto ({var(a["g"], b16["g"])}); el ACoS bajó apenas, de {pc(acos16)} a {pc(acos)}, y el neto subió de +{usd(neto16)} a <strong>+{usd(neto)}</strong> con costo de $1,72 por unidad.</li>
<li><strong>Más clics y mejor conversión</strong>: {int(a["c"])} clics ({var(a["c"], b16["c"])}) y {int(a["p"])} compras ({var(a["p"], b16["p"])}); conversión {pc(conv)} (rango {pc(lo,0)} a {pc(hi,0)}) contra {pc(b16["p"]/b16["c"])} la semana 16.</li>
<li><strong>«tongue scraper» exacta, a $0,85, vendió {int(ts["p"])} de las {int(a["p"])} compras</strong> ({usd(ts["v"])} con {usd(ts["g"])}): ACoS {pc(ts["g"]/ts["v"])}, conversión {pc(ts["p"]/ts["c"])}. El clic pasó de {usd(ts16["g"]/ts16["c"])} a {usd(ts["g"]/ts["c"])}; la suba de puja se nota y sigue rindiendo.</li>
<li><strong>Parte superior de la búsqueda empata, no gana</strong>: {int(Tp["c"])} clics, {usd(Tp["g"])}, {int(Tp["p"])} compras, ACoS {pc(Tp["g"]/Tp["v"],0)} (equilibrio 55,7%). Las páginas de producto dieron {int(Dp["p"])} compras con {int(Dp["c"])} clics ({usd(Dp["g"])}).</li>
<li><strong>Gasto muy sobre el tope</strong>: &asymp;{usd(a["g"]/dias*7,0)} por siete días contra el tope de $110. Dos semanas sumadas el ACoS es {pc(acos2)} (menor a 33%, el 22-12 cuenta dos veces): rinde, pero el tope no se respeta.</li>
<li><strong>Panel de Seller del 30-12</strong>: promoción del 10% con presupuesto agotado ($93,53 de $100; 47 canjes, $841,30 vendidos); ventas totales de 30 días $2.292,00 con 131 unidades; disponible 1.726 (1.802 al 15-12).</li>
</ol>
</div>

''')
cab = ['', 'Semana 15 (8 al 15-12)', 'Semana 16 (15 al 22-12)', 'Semana 17 (22 al 29-12)']
fil = [
 ['Gasto', usd(w15['g']), usd(b16['g']), f'<strong>{usd(a["g"])}</strong> ({var(a["g"], b16["g"])})'],
 ['Clics', '108', str(int(b16['c'])), f'<strong>{int(a["c"])}</strong> ({var(a["c"], b16["c"])})'],
 ['CPC', '$1,04', usd(b16['g']/b16['c']), f'<strong>{usd(cpc)}</strong> ({var(cpc, b16["g"]/b16["c"])})'],
 ['Compras', '24', str(int(b16['p'])), f'<strong>{int(a["p"])}</strong> ({var(a["p"], b16["p"])})'],
 ['Conversión', '22,2%', pc(b16['p']/b16['c']), f'<strong>{pc(conv)}</strong> ({pc(lo,0)} a {pc(hi,0)})'],
 ['Ventas por anuncios', usd(w15['v']), usd(b16['v']), f'<strong>{usd(a["v"])}</strong> ({var(a["v"], b16["v"])})'],
 ['ACoS', '23,4%', pc(acos16), f'<strong>{pc(acos)}</strong>'],
 ['Neto de anuncios', '+$153,99', '+'+usd(neto16), f'<strong>+{usd(neto)}</strong> ({var(neto, neto16)})'],
 ['Impresiones', '20.022', n2(b16['i'], 0), f'<strong>{n2(a["i"],0)}</strong> ({var(a["i"], b16["i"])}; CTR {pc(a["c"]/a["i"],2)})'],
]
b.append('<h2><span class="num">2.</span> Cifras de la semana, lado a lado</h2>\n<div class="card tabla">\n'+tabla(cab, fil))
b.append(f'''<details class="nota"><summary>Márgenes de error y coincidencias a tener en cuenta</summary>
<p class="meta">Neto = raspadores ({int(U)}) &times; $11,08 &minus; gasto. Son ocho días (la semana 16 también): por siete días, &asymp;{usd(a["g"]/dias*7,0)} de gasto. Rango de conversión: Wilson 95%; con {int(a["c"])} clics, dos compras más o menos mueven la conversión unos 1,5 puntos. La fila de parte superior de la búsqueda trae las mismas impresiones, clics y compras que la semana 16 (161, 16 y 2) con distinto gasto; como el 22-12 está en ambos informes, conviene confirmar con el informe del martes 5-01. Los dos informes de la semana cuadran entre sí en todo.</p>
</details>
</div>

''')
cab3 = ['Campaña', 'Gasto', 'Clics', 'Compras', 'Ventas', 'ACoS']
def fc(n, c): return [n, usd(c['g']), str(int(c['c'])), f'{int(c["p"])} ({pc(c["p"]/c["c"])})', usd(c['v']), pc(c['g']/c['v'])]
b.append('<h2 id="rinde"><span class="num">3.</span> Qué campaña y qué palabra rinde</h2>\n<div class="card tabla">\n'+tabla(cab3, [fc('Manual exacta', M), fc('Automática', AU)], ['Total', usd(a['g']), str(int(a['c'])), str(int(a['p'])), usd(a['v']), pc(acos)]))
cab4 = ['Palabra', 'Puja', 'Impresiones', 'Clics', 'Gasto', 'Compras', 'Ventas', 'ACoS']
def w(nom):
    r = [x for x in T if x['Segmentación'] == nom][0]; s = tot([r])
    return [nom, usd(float(r['Puja objetivo'])), n2(s['i'], 0), str(int(s['c'])), usd(s['g']), str(int(s['p'])), usd(s['v']) if s['p'] else '&mdash;', pc(s['g']/s['v']) if s['p'] else '&mdash;']
filas = [[f'<strong>tongue scraper</strong> (exacta)', '$0,85', n2(ts['i'], 0), str(int(ts['c'])), usd(ts['g']), f'{int(ts["p"])} ({pc(ts["p"]/ts["c"])})', usd(ts['v']), f'<span class="pos">{pc(ts["g"]/ts["v"])}</span>'],
         w('tongue scraper black'), w('tongue scraper with case'), w('tongue cleaner'), w('tongue scraper stainless steel'), w('tung scraper'), w('tongue brush'), w('loose-match'), w('close-match')]
t4 = tabla(cab4, filas)
b.append('<h3>Las palabras</h3>\n'+t4)
b.append(f'''<details class="nota"><summary>Detalle de las palabras con poco volumen</summary>
<p class="meta">Informe de segmentación, 22 al 29-12. «tongue scraper» es {int(ts["c"])} de los {int(M["c"])} clics de la manual y {int(ts["p"])} de sus {int(M["p"])} compras. Cada clic deja &asymp;{usd(ts["p"]/ts["c"]*MARG)} de ganancia bruta esperada ({pc(ts["p"]/ts["c"])} &times; $11,08; {usd(tsl[0]*MARG)} con el piso del rango, {pc(tsl[0],0)}) y cuesta {usd(ts["g"]/ts["c"])}. Las otras exactas juntan {int(resto_c)} clics, {usd(resto_g)} y {int(resto_p)} compra. «tongue scrapper», «raspador de lengua», «tongue scraper travel» y «dr tung» no tuvieron clics; «tongue brush», «tung scraper» y «raspalenguas», uno cada una. Con tan pocos clics no se concluye nada de ellas.</p>
</details>
</div>

''')
cab6 = ['Ubicación', 'Impresiones', 'Clics', 'Gasto', 'CPC', 'Compras', 'ACoS', 'Semana 16']
def fr(n, k):
    s, o = ub[k], ub16[k]
    return [n, n2(s['i'], 0), str(int(s['c'])), usd(s['g']), usd(s['g']/s['c']) if s['c'] else '&mdash;', str(int(s['p'])), pc(s['g']/s['v'], 0) if s['p'] else '&mdash;',
            f'{int(o["c"])} clics, {usd(o["g"])}, {int(o["p"])} compras']
b.append('<h2 id="ubicacion"><span class="num">4.</span> Emplazamientos: dónde salió el anuncio</h2>\n<div class="card tabla">\n'+tabla(cab6, [fr('Parte superior de la búsqueda', CL[0]), fr('Resto de la búsqueda', CL[1]), fr('Páginas de producto', CL[2]), fr('Fuera de Amazon', CL[3])]))
b.append(f'''<p class="meta">Informe de ubicación, 22 al 29-12, las dos campañas sumadas. Las compras vienen en filas aparte, sin clics: no se calcula conversión por ubicación. El resto de la búsqueda concentra el {pc(Op["g"]/a["g"],0)} del gasto y {int(Op["p"])} de {int(a["p"])} compras. Las páginas de producto cuestan {usd(Dp["g"]/Dp["c"])} por clic y dieron {int(Dp["p"])} compras con {int(Dp["c"])} clics; es poca muestra, pero es la ubicación más barata y la semana pasada dio 1 compra con 3 clics.</p>
</div>

<h2 id="promo"><span class="num">5.</span> Seller Central del 30-12: promoción, productos y posición</h2>
<div class="card tabla">
<table class="tarj">
<tr class="cab"><th>Dato</th><th>Valor</th><th>Fuente</th></tr>
<tr><td>Promoción «10% on zriceros»</td><td data-t="Valor">Estado «Presupuesto agotado»; 4-12 al 1-01-2027; <strong>47 canjes</strong>, 85 activaciones, $841,30 de ventas; presupuesto usado $93,53 de $100</td><td data-t="Fuente">Gestión de promociones (captura del 30-12). El 15-12 eran 19 canjes</td></tr>
<tr><td>Producto activo</td><td data-t="Valor">Ventas de 30 días <strong>$2.292,00</strong>, 131 unidades; precio $19,89 con oferta destacada; tarifas $7,09 (logística $4,11); precio para empresas $18,89</td><td data-t="Fuente">Gestionar productos (captura del 30-12)</td></tr>
<tr><td>Inventario</td><td data-t="Valor"><strong>1.726</strong> disponibles, 0 enviados a Amazon</td><td data-t="Fuente">Gestionar productos; 1.802 al 15-12 (&minus;76 en 15 días)</td></tr>
<tr><td>Otra ficha</td><td data-t="Valor">Inactiva («Corregir»), precio $10,99, sin stock ni ventas</td><td data-t="Fuente">Gestionar productos; creada el 3-04-2026</td></tr>
<tr><td>Posición sin anuncio</td><td data-t="Valor">«tongue cleaner»: <strong>puesto 200, quinta página</strong></td><td data-t="Fuente">Medición del 30-12 (sin captura). Última de «tongue scraper»: puesto 90, página 2 (15-12)</td></tr>
</table>
<details class="nota"><summary>Cómo leer estos datos</summary>
<p class="meta">Con el presupuesto agotado, las ventas nuevas ya no llevan el descuento del cupón: valen los $11,08 por unidad (con cupón, $8,64). Las ventas de 30 días ($2.292,00 por 131 unidades, &asymp;$17,50 cada una) incluyen cupones y todas las vías, no sólo anuncios. Los 76 raspadores menos en 15 días superan las 56 unidades vendidas por anuncios en las semanas 16 y 17 (23 y 33): el resto serían ventas sin anuncio, a confirmar con el informe comercial. «tongue cleaner» es otra palabra que «tongue scraper»: el puesto 200 no es comparable con el 90 anterior; la palabra «tongue cleaner» exacta casi no recibe clics ({int(seg(T,"tongue cleaner")["c"])} en la semana).</p>
</details>
</div>

<h2 id="margen"><span class="num">6.</span> Margen y neto</h2>
<div class="card tabla">
<table class="tarj">
<tr class="cab"><th>Concepto</th><th>Cuenta</th><th>Resultado</th></tr>
<tr><td>Ganancia por unidad antes de publicidad</td><td data-t="Cuenta">$19,89 &minus; $7,09 &minus; $1,72</td><td data-t="Resultado"><strong>$11,08</strong> (55,7%)</td></tr>
<tr><td><strong>Anuncios, a precio de lista</strong></td><td data-t="Cuenta">{int(U)} &times; $11,08 &minus; {usd(a["g"])}</td><td data-t="Resultado" class="pos"><strong>+{usd(neto)}</strong></td></tr>
<tr><td>Anuncios, todas con cupón</td><td data-t="Cuenta">{int(U)} &times; $8,64 &minus; {usd(a["g"])}</td><td data-t="Resultado" class="pos">+{usd(U*8.64-a["g"])}</td></tr>
</table>
<p class="meta">Semana 16 con el mismo cálculo: {int(u16)} &times; $11,08 &minus; {usd(b16["g"])} = +{usd(neto16)}. La suba de +{usd(neto-neto16)} sale de {int(U-u16)} raspadores más con {usd(a["g"]-b16["g"])} más de gasto. Ventas totales de la semana: <span class="tbd">sin confirmar</span> (no llegó el informe comercial).</p>
</div>

''')
def paso(tit, etq, cl, tag, filas, crec=False):
    s = f'<li{" class=\"p-crec\"" if crec else ""}><span class="p-tit">{tit} <span class="etq etq-{etq}">{cl}</span></span>\n<span class="p-tag">{tag}</span>\n<table class="p-tab">\n'
    for h, v in filas: s += f'<tr><th>{h}</th><td>{v}</td></tr>\n'
    return s+'</table></li>\n\n'
H = ['Dónde', 'Qué poner', 'Resultado esperado', 'Cómo y cuándo se mide', 'Qué cambia la decisión']
CMP = 'advertising.amazon.com &rarr; <em>Campañas</em> &rarr; '
b.append(f'''<h2 id="pasos"><span class="num">7.</span> Qué hacer la semana 18: tres recomendaciones</h2>
<div class="card tips">
<p>Pujas vigentes que no cambian: «tongue scraper» exacta $0,85, loose-match $0,70, demás exactas $0,70. El gasto fue &asymp;{usd(a["g"]/dias*7,0)} por siete días con ACoS {pc(acos)}: se sostiene mientras las dos semanas sumadas den menos de 33%; no se sube ninguna puja más hasta confirmar la semana 18.</p>
<ol class="pasos">
''')
b.append(paso('Palabras: «tongue cleaner» exacta de $0,63 a $0,70', 'crec', 'Crecer', '2 min · hoy 30-12', [
 (H[0], CMP+'<strong>MANUAL EXACTA - 11/4/2026 - ZRICEROS</strong> &rarr; <em>Segmentación</em> &rarr; fila «tongue cleaner» (exacta) &rarr; puja.'),
 (H[1], f'0,70 (+11%), igual que las demás exactas. Hoy tiene {int(seg(T,"tongue cleaner")["i"])} impresiones, {int(seg(T,"tongue cleaner")["c"])} clics, 0 compras y la posición sin anuncio de esa palabra es el puesto 200: la puja baja la deja casi sin salir. Se deja «tongue scraper black» ($0,70): 7 clics, 1 compra, CTR 18,9%.'),
 (H[2], 'Entre 3 y 5 clics más por semana en una palabra que ya describe el producto. Gasto máximo de la prueba: $8.'),
 (H[3], 'Informe de segmentación del martes 5-01: clics, compras y CPC de esa fila.'),
 (H[4], '<strong>Freno:</strong> vuelve a $0,63 si junta $8 sin compra. Si vende una vez con ACoS menor a 33%, queda en $0,70.')], crec=True))
b.append(paso('Pujas: close-match de la automática de $0,80 a $0,70', 'ahorro', 'Cortar gasto', '2 min · hoy 30-12', [
 (H[0], CMP+'<strong>Campaña - 9/1/2026 automatica</strong> &rarr; grupo <em>Grupo RASPADOR</em> &rarr; <em>Segmentación</em> &rarr; fila «close-match» &rarr; puja.'),
 (H[1], f'0,70 (&minus;12,5%), como ya quedó loose-match. Close-match juntó {int(cm["c"])} clics, {usd(cm["g"])} y 0 compras (CPC {usd(cm["g"]/cm["c"])}). Loose-match ({int(lm["c"])} clics, {usd(lm["g"])}, 3 compras, ACoS {pc(lm["g"]/lm["v"],0)}) se queda: dejó de ser la pérdida de las semanas anteriores.'),
 (H[2], f'Ahorra &asymp;{usd(cm["g"]*.125)} por semana sin perder el descubrimiento; con {int(cm["c"])} clics no se pausa. «tongue scraper» exacta queda en $0,85 y no se sube.'),
 (H[3], 'Informe de segmentación del martes 5-01: clics y compras de close-match.'),
 (H[4], '<strong>Freno:</strong> si close-match junta $18 sin compra desde la carga, $0,60. Si el ACoS de dos semanas sumadas pasa de 33%, «tongue scraper» vuelve a $0,74.')]))
b.append(paso('Ubicaciones: parte superior de +90% a +60%', 'ahorro', 'Cortar gasto', '3 min · hoy 30-12', [
 (H[0], CMP+'<strong>MANUAL EXACTA - 11/4/2026 - ZRICEROS</strong> &rarr; <em>Configuración</em> &rarr; <em>Ajustes de puja por ubicación</em> &rarr; <em>Parte superior de la búsqueda</em>.'),
 (H[1], f'60 (hoy 90). Dos semanas seguidas la parte superior dio 2 compras con 16 clics; esta semana cuesta {usd(Tp["g"]/Tp["c"])} por clic y su ACoS es {pc(Tp["g"]/Tp["v"],0)}, pegado al equilibrio de 55,7%. Resto de la búsqueda (+43) y páginas de producto (sin ajuste) no se tocan.'),
 (H[2], f'Menos gasto donde no gana ({usd(Tp["g"])} esta semana) y más peso para el resto de la búsqueda, que vendió {int(Op["p"])} compras con ACoS {pc(Op["g"]/Op["v"],0)}.'),
 (H[3], 'Informe de ubicación del martes 5-01: fila «Parte superior de la búsqueda» de la manual (clics, gasto, compras).'),
 (H[4], '<strong>Freno:</strong> vuelve a 90 si en la semana 18 la parte superior da 3 compras o más con ACoS menor a 40%. Se mide una semana antes de otro cambio.')]))
b.append(f'''</ol>
</div>

<div class="card tabla">
<h2 id="cambia">Qué cambiaría estas conclusiones</h2>
<ul>
<li>Que el informe del martes 5-01 muestre en la parte superior de la búsqueda cifras distintas de las coincidentes de esta semana: cambia el paso 3.</li>
<li>Que las ventas totales del informe comercial no acompañen: cambia la ganancia de la cuenta completa, no la de los anuncios.</li>
<li>Que la prueba de precio del 4-01 ($16,99 hasta el 17-01) mueva la conversión: se reevalúan los pasos 1 y 2 con esas dos semanas.</li>
<li>Que la tarifa de logística del 15-01-2027 cambie los $7,09: se rehace el margen de $11,08.</li>
</ul>
<p class="meta">Fuentes: informes de segmentación y ubicación del 22 al 29-12 (bajados el 30-12); capturas de Seller Central del 30-12; semanas 15 y 16 de sus hojas.</p>
</div>

<!-- pie-menu -->
<nav class="zp" aria-label="Hoja anterior y siguiente"><a href="reporte-campanas-zriceros-semana-16.html"><small>← Anterior</small>Seguimiento de Ads · Semana 16</a></nav>
<!-- /pie-menu -->

<footer>Zriceros Tongue Scraper · B0H6QZGX56 · avances de Amazon Ads ·
semana 17 (22 – 29 dic 2026) · actualizado 2026-12-30</footer>
</body>
</html>
''')
(R/'reporte-campanas-zriceros-semana-17.html').write_text(head+''.join(b), encoding='utf-8')
print('escrito')
