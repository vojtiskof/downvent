"""Vygeneruje jednu sekci studny (dutý válec / tubus) jako .obj soubor.

Sekce: vnitřní poloměr 750 cm (průměr 15 m), tloušťka zdi 100 cm, výška 1000 cm.
Pivot (0,0,0) je uprostřed HORNÍHO okraje, sekce jde dolů do z = -1000.
Spuštění:  python make_well_section.py   -> vytvoří SM_WellSection.obj vedle skriptu
"""
import math, os

R_IN = 750.0      # vnitřní poloměr (cm)
R_OUT = 850.0     # vnější poloměr (cm)
H = 1000.0        # výška sekce (cm)
SEG = 48          # počet dílků po obvodu (víc = kulatější)
U_TILES = 24      # kolikrát se textura opakuje dokola
V_TILES = 5       # kolikrát se textura opakuje na výšku

v, vt, vn, f = [], [], [], []

def vert(x, y, z):
    v.append((x, y, z)); return len(v)

def uv(u, w):
    vt.append((u, w)); return len(vt)

def nrm(x, y, z):
    vn.append((x, y, z)); return len(vn)

def quad(p, t, n):
    # p, t, n: 4 indexy (vrcholy, uv, normály) v pořadí proti směru hodinových ručiček
    f.append([(p[i], t[i], n[i]) for i in range(4)])

for i in range(SEG):
    a0 = 2 * math.pi * i / SEG
    a1 = 2 * math.pi * (i + 1) / SEG
    c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
    u0, u1 = U_TILES * i / SEG, U_TILES * (i + 1) / SEG

    # vnitřní stěna (normála míří do středu)
    p = [vert(R_IN * c1, R_IN * s1, -H), vert(R_IN * c0, R_IN * s0, -H),
         vert(R_IN * c0, R_IN * s0, 0), vert(R_IN * c1, R_IN * s1, 0)]
    t = [uv(u1, V_TILES), uv(u0, V_TILES), uv(u0, 0), uv(u1, 0)]
    n = [nrm(-c1, -s1, 0), nrm(-c0, -s0, 0), nrm(-c0, -s0, 0), nrm(-c1, -s1, 0)]
    quad(p, t, n)

    # vnější stěna (normála ven)
    p = [vert(R_OUT * c0, R_OUT * s0, -H), vert(R_OUT * c1, R_OUT * s1, -H),
         vert(R_OUT * c1, R_OUT * s1, 0), vert(R_OUT * c0, R_OUT * s0, 0)]
    t = [uv(u0, V_TILES), uv(u1, V_TILES), uv(u1, 0), uv(u0, 0)]
    n = [nrm(c0, s0, 0), nrm(c1, s1, 0), nrm(c1, s1, 0), nrm(c0, s0, 0)]
    quad(p, t, n)

    # horní okraj (normála nahoru)
    k = (R_OUT - R_IN) / 200.0
    p = [vert(R_IN * c0, R_IN * s0, 0), vert(R_OUT * c0, R_OUT * s0, 0),
         vert(R_OUT * c1, R_OUT * s1, 0), vert(R_IN * c1, R_IN * s1, 0)]
    t = [uv(u0, 0), uv(u0, k), uv(u1, k), uv(u1, 0)]
    n = [nrm(0, 0, 1)] * 4
    quad(p, t, n)

    # spodní okraj (normála dolů)
    p = [vert(R_IN * c1, R_IN * s1, -H), vert(R_OUT * c1, R_OUT * s1, -H),
         vert(R_OUT * c0, R_OUT * s0, -H), vert(R_IN * c0, R_IN * s0, -H)]
    t = [uv(u1, 0), uv(u1, k), uv(u0, k), uv(u0, 0)]
    n = [nrm(0, 0, -1)] * 4
    quad(p, t, n)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'SM_WellSection.obj')
with open(out, 'w') as fh:
    fh.write('# Dropper - sekce studny\no SM_WellSection\n')
    for x in v: fh.write('v %.4f %.4f %.4f\n' % x)
    for x in vt: fh.write('vt %.5f %.5f\n' % x)
    for x in vn: fh.write('vn %.5f %.5f %.5f\n' % x)
    for face in f:
        fh.write('f ' + ' '.join('%d/%d/%d' % c for c in face) + '\n')
print('ok', out, len(v), 'vertices', len(f), 'quads')
