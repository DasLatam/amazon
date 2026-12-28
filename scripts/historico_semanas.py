#!/usr/bin/python3 -I
"""Inserta en la hoja de la semana 16 la sección histórica (semanas 1 a 16) calculada desde los CSV de datos/.
Idempotente: reemplaza lo que haya entre <!-- historico --> y <!-- /historico -->."""
import csv, glob, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
def num(s):
    s = (s or '').replace('%', '').replace('$', '').strip()
    try: return float(s)
    except ValueError: return 0.0
def suma(f):
    rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
    return {k: sum(num(r[c]) for r in rows) for k, c in
            dict(i='Impresiones', c='Clics', g='Coste total', p='Compras', v='Ventas', u='Unidades vendidas').items()}
def un(pat):
    return sorted(glob.glob(str(R/'datos'/pat)))[0]
# (n, fechas, archivo, con impresiones completas)
W = []
fechas = {1:'31-08 al 6-09',2:'7 al 13-09',3:'14 al 20-09',4:'21 al 27-09',5:'28-09 al 6-10 (9 días)',6:'7 al 13-10',7:'13 al 19-10',
          8:'20 al 26-10',9:'27-10 al 2-11',10:'3 al 9-11',11:'10 al 16-11',12:'17 al 23-11',13:'24 al 30-11',14:'1 al 8-12 (8 días)',
          15:'8 al 15-12 (8 días)',16:'15 al 22-12 (8 días)'}
for n in range(1, 14):
    f = un(f'semana-{n}_*_terminos.csv') if n != 12 else un('semana-12_*_producto-anunciado.csv')
    d = suma(f); d['imp'] = n >= 12; W.append((n, d))
d = suma(un('semana-14_*_ubicacion.csv')); d['imp'] = True; W.append((14, d))
# semana 15: sin CSV archivado en datos/; cifras de la hoja publicada de la semana 15
W.append((15, dict(i=20022, c=108, g=111.93, p=24, v=477.36, u=24, imp=True)))
d = suma(un('semana-16_*_ubicacion.csv')); d['imp'] = True; W.append((16, d))
def f2(x, k=2): return f'{x:,.{k}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
rows = []
for n, d in W:
    acos = d['g']/d['v']*100 if d['v'] else 0
    imp = f2(d['i'], 0) if d['imp'] else '&mdash;'
    ctr = f"{f2(d['c']/d['i']*100)}%" if d['imp'] else '&mdash;'
    cab = f'Semana {n} ({fechas[n]})'
    cells = [f'Semana {n}<br><small>{fechas[n]}</small>', f'${f2(d["g"])}', f'${f2(d["v"])}', f'{int(d["p"])} / {int(d["u"])}',
             f'{f2(acos,1)}%', f2(d['v']/d['g']), f2(d['c'], 0), imp, ctr, f'${f2(d["g"]/d["c"])}']
    strong = n == 16
    rows.append('<tr>' + ''.join(
        f'<td data-t="{h}">' + (f'<strong>{c}</strong>' if strong else c) + '</td>' if i else f'<td>' + (f'<strong>{c}</strong>' if strong else c) + '</td>'
        for i, (h, c) in enumerate(zip(['Semana','Gasto','Ventas por anuncios','Compras / unidades','ACoS','ROAS','Clics','Impresiones','CTR','CPC'], cells))) + '</tr>')
cab = ['Semana','Gasto','Ventas por anuncios','Compras / unidades','ACoS','ROAS','Clics','Impresiones','CTR','CPC']
tabla = '<table class="tarj">\n<tr class="cab">' + ''.join(f'<th>{h}</th>' for h in cab) + '</tr>\n' + '\n'.join(rows) + '\n</table>'
w = {n: d for n, d in W}
tot = lambda a, b, k: sum(w[n][k] for n in range(a, b+1))
def acos(a, b): return tot(a, b, 'g')/tot(a, b, 'v')*100
html = f'''<!-- historico -->
<h2 id="historico">Las 23 unidades y cómo viene frente a las semanas anteriores</h2>
<div class="card">
<p><strong>Qué son las 23 unidades.</strong> Son los raspadores vendidos <strong>por anuncios</strong> del 15 al 22-12 (ocho días): 22 compras, una con dos raspadores. Los tres informes de Amazon Ads (producto anunciado, segmentación y ubicación) dan lo mismo: 137 clics, $147,84 y $457,47 &divide; $19,89 = 23 unidades. <strong>No son las ventas totales del producto</strong>: no incluyen las ventas sin anuncio (orgánicas), que no se pueden medir esta semana porque no hay informe comercial ni panel de ventas de Seller Central posterior al 14-12. «Neto» es la ganancia de esas 23 unidades luego del gasto: 23 &times; $11,08 &minus; $147,84 = +$107,00 (sin cupón, sin ventas sin anuncio).</p>
<p><strong>Dato disponible de ventas totales.</strong> Sólo la semana 15: panel de Seller del 8 al 14-12, $716,04, de los cuales $477,36 fueron por anuncios (66,7%). Para la semana 16 la cifra se baja en Seller Central &rarr; Informes &rarr; Informes comerciales &rarr; <em>Ventas y tráfico</em> &rarr; <em>Detalle de ventas y tráfico por artículo</em> (principal o secundario); rango 15 al 22-12; en la fila del ASIN B0H6QZGX56, «Unidades pedidas» y «Ventas de productos pedidos» (la pantalla puede variar de nombre). Con eso, ventas sin anuncio = unidades pedidas &minus; 23.</p>
<div class="tabla">
{tabla}
<p class="meta">Semanas 12 a 16 vienen de informes de producto anunciado y ubicación (impresiones completas). Las semanas 1 a 11 vienen del informe de términos de búsqueda, que sólo lista búsquedas con al menos un clic: no tiene impresiones completas (se omiten impresiones y CTR) y atribuye compras hasta siete días después del clic; la semana 5 tiene nueve días y la 7 muestra 18 compras en el archivo (la hoja de entonces dio 17 pedidos). La semana 15 sale de su hoja publicada (el archivo no se conservó). Compras / unidades: unidades superan a compras cuando un pedido lleva más de un raspador. ACoS = gasto &divide; ventas; ROAS = ventas &divide; gasto. Sólo hay ventas por anuncios: ventas totales, sólo la semana 15 ($716,04).</p>
</div>
<ul>
<li><strong>Frente a la semana 15</strong>: más gasto (+32%), menos ventas por anuncios (&minus;4%) y una unidad menos (23 contra 24); el ACoS pasa de 23,4% a 32,3%. Es la segunda semana con más ventas por anuncios de toda la serie.</li>
<li><strong>Frente a todo lo anterior</strong>: de la semana 1 a la 11 el ACoS promedió {f2(acos(1,11),1)}% y la mejor semana vendió 18 unidades; de la 12 a la 14, {f2(acos(12,14),1)}%; con las semanas 15 y 16 juntas, {f2(acos(15,16),1)}% y 47 unidades en 16 días. Desde la semana 13 las unidades por semana son 16, 12, 24, 23, contra 4 a 9 en las semanas 8 a 12: la tendencia es de <strong>mejora sostenida</strong>, con la última semana algo por debajo del pico.</li>
<li><strong>Qué cambió</strong>: cupón o promoción del 10% (17-11 al 2-12 y desde el 4-12), la campaña manual exacta creada el 4-11 que hoy cosecha «tongue scraper» (21 de las 22 compras de la semana 16), el gasto que subió de ≈$72 a $148 y 8 calificaciones de 4,8 desde la semana 9; el precio de lista fue siempre $19,89. La cercanía de Navidad (semanas 15 y 16) pudo sumar demanda, pero no se puede separar con estos datos; la comparación contra el año anterior no existe porque el producto se lanzó este año.</li>
</ul>
</div>
<!-- /historico -->
'''
p = R/'reporte-campanas-zriceros-semana-16.html'
t = p.read_text(encoding='utf-8')
t = re.sub(r'<!-- historico -->.*?<!-- /historico -->\n?', '', t, flags=re.S)
marca = '<h2 id="rinde">'
assert marca in t
t = t.replace(marca, html + '\n' + marca, 1)
p.write_text(t, encoding='utf-8')
print('ok')
