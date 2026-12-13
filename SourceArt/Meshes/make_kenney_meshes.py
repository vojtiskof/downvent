"""Vygeneruje low-poly modely šachty a překážek v temném industriálním sci-fi stylu.

Barvy se berou z palety colormap.png, ale místo dětských barev používají
tmavý gunmetal, titan, karbon, ocel a tlumené industriální výstražné pruhy.

Výstup (.obj vedle skriptu):
  SM_ShaftSection - 10 m vysoký kus šachty, 16 stěn, vnitřní poloměr 9,0 m (18m průměr)
  SM_ObstBeam     - masivní ocelový trám přes celou šachtu s industriálním značením
  SM_ObstBlock    - plovoucí zpevněný blok
  SM_ObstFan      - těžká 2-lopatková ventilační turbína
  SM_Drone        - taktický stealth dron s rotory a senzorem
  SM_DroneProjectile - energetická plazmová střela
  SM_LaserBeam    - 3D válec zaměřovacího laseru

Spuštění:  python make_kenney_meshes.py
"""
import math, os

# --- Temná industriální paleta ze vzorníku colormap.png (512 x 512 px) ---
SW = {
    'PANEL':       ( 40, 344),  # #3a3a3f - Tmavý grafit / titanový ocelový panel
    'FRAME':       ( 40, 376),  # #353539 - Matný gunmetal rám
    'DARK':        ( 72,   8),  # #000000 - Černý karbon / stíny
    'STEEL_LIGHT': ( 40, 280),  # #44444d - Kartáčované tmavé železo
    'STEEL_MID':   ( 40, 312),  # #3f3f46 - Masivní konstrukční ocel
    'SLATE':       (168, 376),  # #3c3e4a - Břidlicová slitina
    'HAZARD_AMBER':(424, 504),  # #cf8749 - Tlumená zvětralá industriální výstražná jantarová
    'HAZARD_DARK': ( 72,   8),  # #000000 - Černé výstražné pruhy
    'DANGER_RED':  (264, 136),  # #cf534f - Výstražná červená pro senzor
    'LIGHT':       (392, 136),  # #d0e8ff - Emisní světelný pruh
}

def uv(name):
    x, y = SW[name]
    return (x / 512.0, 1.0 - y / 512.0)


class Mesh:
    def __init__(self):
        self.v, self.vt, self.vn = [], [], []
        self.faces = {}            # slot -> list of faces

    def quad(self, pts, color, hint, slot='Metal'):
        """4 body + barva + směr, kam má plocha koukat (hint)."""
        a, b, c = pts[0], pts[1], pts[3]
        e1 = [b[i] - a[i] for i in range(3)]
        e2 = [c[i] - a[i] for i in range(3)]
        n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]
        if sum(n[i] * hint[i] for i in range(3)) < 0:
            pts = list(reversed(pts)); n = [-x for x in n]
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        n = tuple(x / ln for x in n)
        self.vn.append(n); ni = len(self.vn)
        self.vt.append(uv(color)); ti = len(self.vt)
        idx = []
        for p in pts:
            self.v.append(tuple(p)); idx.append((len(self.v), ti, ni))
        self.faces.setdefault(slot, []).append(idx)

    def box(self, x0, x1, y0, y1, z0, z1, color, top=None, slot='Metal'):
        """Kvádr. top = seznam (x0,x1,y0,y1,barva) pro rozdělení horní plochy."""
        P = lambda x, y, z: (x, y, z)
        self.quad([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], color, (0, 0, -1), slot=slot)
        self.quad([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], color, (0, -1, 0), slot=slot)
        self.quad([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], color, (0, 1, 0), slot=slot)
        self.quad([P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)], color, (-1, 0, 0), slot=slot)
        self.quad([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], color, (1, 0, 0), slot=slot)
        for (a0, a1, b0, b1, col) in (top or [(x0, x1, y0, y1, color)]):
            self.quad([P(a0, b0, z1), P(a1, b0, z1), P(a1, b1, z1), P(a0, b1, z1)], col, (0, 0, 1), slot=slot)

    def save(self, path, name):
        mtl = os.path.splitext(path)[0] + '.mtl'
        with open(mtl, 'w') as fh:
            for slot in self.faces:
                fh.write('newmtl %s\nKd 1 1 1\n\n' % slot)
        with open(path, 'w') as fh:
            fh.write('# Dropper - %s (Dark Industrial Sci-Fi)\n' % name)
            fh.write('mtllib %s\no %s\n' % (os.path.basename(mtl), name))
            for x in self.v: fh.write('v %.3f %.3f %.3f\n' % x)
            for x in self.vt: fh.write('vt %.5f %.5f\n' % x)
            for x in self.vn: fh.write('vn %.5f %.5f %.5f\n' % x)
            for slot, faces in self.faces.items():
                fh.write('usemtl %s\n' % slot)
                for f in faces:
                    fh.write('f ' + ' '.join('%d/%d/%d' % c for c in f) + '\n')


# ------------------------------------------------------------------ šachta
R = 900.0        # vnitřní poloměr (rohy mnohoúhelníku) - 18m šachta
R_OUT = 1000.0   # vnější poloměr (tloušťka zdi 100 cm)
N = 16           # počet stěn
H = 1000.0       # výška kusu
RIB_H = 100.0    # výška pruhu nahoře
FRAME_W, RECESS = 20.0, 15.0    # šířka rámu panelu, hloubka zapuštění
LIP = 30.0                      # spodní hrana zapuštění

def shaft():
    m = Mesh()
    ang = [2 * math.pi * i / N for i in range(N + 1)]
    for i in range(N):
        a0, a1 = ang[i], ang[i + 1]
        am = (a0 + a1) / 2
        out = (math.cos(am), math.sin(am), 0.0)        # ven ze šachty
        inn = (-out[0], -out[1], 0.0)                 # do šachty (viditelná strana)
        V0 = (R * math.cos(a0), R * math.sin(a0))
        V1 = (R * math.cos(a1), R * math.sin(a1))
        def F(t, z, d=0.0):
            return (V0[0] + (V1[0] - V0[0]) * t + out[0] * d,
                    V0[1] + (V1[1] - V0[1]) * t + out[1] * d, z)
        # --- horní výstražný lem: tlumený jantar / černý karbon ---
        for h in range(2):
            b0 = a0 + (a1 - a0) * h / 2
            b1 = a0 + (a1 - a0) * (h + 1) / 2
            col = 'HAZARD_AMBER' if (2 * i + h) % 2 == 0 else 'HAZARD_DARK'
            o0 = (R * math.cos(b0), R * math.sin(b0))
            o1 = (R * math.cos(b1), R * math.sin(b1))
            m.quad([(o0[0], o0[1], -RIB_H), (o1[0], o1[1], -RIB_H), (o1[0], o1[1], 0), (o0[0], o0[1], 0)], col, inn)

        # --- dva zapuštěné grafitové panely nad sebou s matným rámem ---
        w = math.dist(V0, V1)
        mt = FRAME_W / w
        top = -RIB_H
        half = (H - RIB_H) / 2
        for z0, z1 in [(-H, -H + half), (-H + half, top)]:
            pz0, pz1 = z0 + FRAME_W, z1 - FRAME_W
            # gunmetal rám
            m.quad([F(0, z0), F(mt, z0), F(mt, z1), F(0, z1)], 'FRAME', inn)
            m.quad([F(1 - mt, z0), F(1, z0), F(1, z1), F(1 - mt, z1)], 'FRAME', inn)
            m.quad([F(mt, z0), F(1 - mt, z0), F(1 - mt, pz0), F(mt, pz0)], 'FRAME', inn)
            m.quad([F(mt, pz1), F(1 - mt, pz1), F(1 - mt, z1), F(mt, z1)], 'FRAME', inn)
            # zapuštěná plocha: tmavý grafitový titanový panel
            pzl = pz0 + LIP
            m.quad([F(mt, pzl, RECESS), F(1 - mt, pzl, RECESS), F(1 - mt, pz1, RECESS), F(mt, pz1, RECESS)], 'PANEL', inn)
            # tmavé zkosené boky zapuštění
            m.quad([F(mt, pz0), F(1 - mt, pz0), F(1 - mt, pzl, RECESS), F(mt, pzl, RECESS)], 'DARK', (inn[0], inn[1], 1))
            m.quad([F(mt, pz1), F(1 - mt, pz1), F(1 - mt, pz1, RECESS), F(mt, pz1, RECESS)], 'DARK', (0, 0, -1))
            side = (V1[0] - V0[0], V1[1] - V0[1], 0)
            m.quad([F(mt, pz0), F(mt, pz1), F(mt, pz1, RECESS), F(mt, pzl, RECESS)], 'DARK', side)
            m.quad([F(1 - mt, pz0), F(1 - mt, pz1), F(1 - mt, pz1, RECESS), F(1 - mt, pzl, RECESS)], 'DARK', tuple(-x for x in side))

        # --- vertikální svítící pruh na každé 4. stěně ---
        if i % 4 == 0:
            m.quad([F(0.42, -420, RECESS - 3), F(0.58, -420, RECESS - 3), F(0.58, -180, RECESS - 3), F(0.42, -180, RECESS - 3)], 'LIGHT', inn, slot='Lights')

        # --- masivní vnější zeď (100 cm) a okraje ---
        W0 = (R_OUT * math.cos(a0), R_OUT * math.sin(a0))
        W1 = (R_OUT * math.cos(a1), R_OUT * math.sin(a1))
        m.quad([(W0[0], W0[1], -H), (W1[0], W1[1], -H), (W1[0], W1[1], 0), (W0[0], W0[1], 0)], 'DARK', out)
        m.quad([(V0[0], V0[1], 0), (V1[0], V1[1], 0), (W1[0], W1[1], 0), (W0[0], W0[1], 0)], 'FRAME', (0, 0, 1))
        m.quad([(V1[0], V1[1], -H), (V0[0], V0[1], -H), (W0[0], W0[1], -H), (W1[0], W1[1], -H)], 'FRAME', (0, 0, -1))
    return m

# ------------------------------------------------------------------ překážky
def stripes_x(x0, x1, y0, y1, n, a='HAZARD_AMBER', b='HAZARD_DARK'):
    step = (x1 - x0) / n
    return [(x0 + k * step, x0 + (k + 1) * step, y0, y1, a if k % 2 == 0 else b) for k in range(n)]

def beam():
    m = Mesh()
    # Těžký industriální ocelový I-nosník přes celou šachtu s horním výstražným pruhem
    top = stripes_x(-910, 910, -70, 70, 26, 'HAZARD_AMBER', 'HAZARD_DARK')
    m.box(-910, 910, -70, 70, -40, 40, 'STEEL_MID', top)
    return m

def block():
    m = Mesh()
    f = 25
    # Těžký pancéřovaný blok s tmavým rámem a břidlicovým středem
    top = [
        (150, 550, -160, -160 + f, 'FRAME'),
        (150, 550, 160 - f, 160, 'FRAME'),
        (150, 150 + f, -160 + f, 160 - f, 'FRAME'),
        (550 - f, 550, -160 + f, 160 - f, 'FRAME'),
        (150 + f, 550 - f, -160 + f, 160 - f, 'SLATE')
    ]
    m.box(150, 550, -160, 160, -60, 60, 'STEEL_MID', top)
    return m

def fan():
    m = Mesh()
    # Centrální náboj turbíny
    m.box(-70, 70, -70, 70, -35, 35, 'FRAME', [( -70, 70, -70, 70, 'STEEL_LIGHT')])
    # 2 těžké ocelové lopatky s výstražnými špičkami
    # Lopatka 1: kladná osa X
    top_pos = [
        (70, 680, -55, 55, 'STEEL_MID'),
        (680, 850, -55, 55, 'HAZARD_AMBER')
    ]
    m.box(70, 850, -55, 55, -25, 25, 'STEEL_MID', top_pos)
    # Lopatka 2: záporná osa X
    top_neg = [
        (-680, -70, -55, 55, 'STEEL_MID'),
        (-850, -680, -55, 55, 'HAZARD_AMBER')
    ]
    m.box(-850, -70, -55, 55, -25, 25, 'STEEL_MID', top_neg)
    return m

def drone():
    m = Mesh()
    # Taktický vojenský stealth dron: matné černé tělo
    top_body = [(-60, 60, -60, 60, 'DARK')]
    m.box(-60, 60, -60, 60, -30, 30, 'FRAME', top_body)
    # Senzor/hlaveň mířící NAHORU (+Z)
    P = lambda x, y, z: (x, y, z)
    m.quad([P(-25, -25, 30.5), P(25, -25, 30.5), P(25, 25, 30.5), P(-25, 25, 30.5)], 'DANGER_RED', (0, 0, 1), slot='Lights')
    # 4 ramena s rotory / tryskami
    for sx, sy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
        cx, cy = sx * 90, sy * 90
        m.box(min(sx*50, cx), max(sx*50, cx), min(sy*15, -sy*15), max(sy*15, -sy*15), -10, 10, 'DARK')
        m.box(cx - 30, cx + 30, cy - 30, cy + 30, -15, 15, 'STEEL_MID')
        m.quad([P(cx-20, cy-20, 15.5), P(cx+20, cy-20, 15.5), P(cx+20, cy+20, 15.5), P(cx-20, cy+20, 15.5)], 'LIGHT', (0, 0, 1), slot='Lights')
    return m

def drone_projectile():
    m = Mesh()
    # Plazmová energetická střela letící podél +X
    m.box(-40, 40, -15, 15, -15, 15, 'DANGER_RED', [(35, 40, -12, 12, 'LIGHT')], slot='Lights')
    return m

def laser_beam():
    m = Mesh()
    seg = 8
    P = lambda x, y, z: (x, y, z)
    for i in range(seg):
        th0 = 2 * math.pi * i / seg
        th1 = 2 * math.pi * (i + 1) / seg
        y0, z0 = 3.5 * math.cos(th0), 3.5 * math.sin(th0)
        y1, z1 = 3.5 * math.cos(th1), 3.5 * math.sin(th1)
        ny, nz = math.cos((th0+th1)/2), math.sin((th0+th1)/2)
        m.quad([P(0, y0, z0), P(100, y0, z0), P(100, y1, z1), P(0, y1, z1)], 'LIGHT', (0, ny, nz), slot='Lights')
        m.quad([P(100, 0, 0), P(100, y0, z0), P(100, y1, z1), P(100, y1, z1)], 'LIGHT', (1, 0, 0), slot='Lights')
    return m

here = os.path.dirname(os.path.abspath(__file__))
ITEMS = [
    ('SM_ShaftSection', shaft),
    ('SM_ObstBeam', beam),
    ('SM_ObstBlock', block),
    ('SM_ObstFan', fan),
    ('SM_Drone', drone),
    ('SM_DroneProjectile', drone_projectile),
    ('SM_LaserBeam', laser_beam)
]

if __name__ == '__main__':
    for name, fn in ITEMS:
        mesh = fn()
        mesh.save(os.path.join(here, name + '.obj'), name)
        print('ok', name, len(mesh.v), 'vertices', sum(len(f) for f in mesh.faces.values()), 'quads')
