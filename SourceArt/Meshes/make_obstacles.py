"""Vygeneruje 3 tvary překážek jako .obj (kvádry s UV podle skutečné velikosti).

Pivot (0,0,0) je v OSE STUDNY - stačí překážku postavit doprostřed studny
a náhodně ji otočit (Yaw), sama se objeví na náhodném místě.
  SM_Ledge - římsa trčící ze zdi do studny
  SM_Beam  - trám napříč celou studnou
  SM_Block - plovoucí balvan v půlce cesty mezi středem a zdí
Spuštění:  python make_obstacles.py
"""
import os

TEX = 200.0  # 1 opakování textury = 2 m

SHAPES = {
    'SM_Ledge': (280, 800, -150, 150, -40, 40),
    'SM_Beam': (-800, 800, -75, 75, -40, 40),
    'SM_Block': (120, 420, -150, 150, -60, 60),
}

def box(x0, x1, y0, y1, z0, z1):
    v, vt, vn, f = [], [], [], []
    # každá stěna: normála + 4 rohy proti směru hodinových ručiček (při pohledu zvenku)
    faces = [
        ((1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 'yz'),
        ((-1, 0, 0), [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'yz'),
        ((0, 1, 0), [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'xz'),
        ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'xz'),
        ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'xy'),
        ((0, 0, -1), [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], 'xy'),
    ]
    for n, pts, plane in faces:
        vn.append(n)
        idx = []
        for p in pts:
            v.append(p)
            a, b = {'yz': (p[1], p[2]), 'xz': (p[0], p[2]), 'xy': (p[0], p[1])}[plane]
            vt.append((a / TEX, -b / TEX))
            idx.append((len(v), len(vt), len(vn)))
        f.append(idx)
    return v, vt, vn, f

here = os.path.dirname(os.path.abspath(__file__))
for name, dims in SHAPES.items():
    v, vt, vn, f = box(*dims)
    with open(os.path.join(here, name + '.obj'), 'w') as fh:
        fh.write('o %s\n' % name)
        for x in v: fh.write('v %.3f %.3f %.3f\n' % x)
        for x in vt: fh.write('vt %.5f %.5f\n' % x)
        for x in vn: fh.write('vn %d %d %d\n' % x)
        for face in f:
            fh.write('f ' + ' '.join('%d/%d/%d' % c for c in face) + '\n')
    print('ok', name)
