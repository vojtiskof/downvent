"""Vygeneruje low-poly fazetovany fialovy krystal SM_GemCrystal.obj.

Tvar: prodlouzeny osmihranovy bipyramid se skosenou korunou (bevelled rings),
vycentrovany v (0, 0, 0), celkova vyska 116 cm (Z od -58 do +58).
Plochy pouzivaji per-face flat normaly pro ostre krystalove fasety.
"""
import math
import os


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def normalize(v):
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / ln, v[1] / ln, v[2] / ln)


class CrystalMesh:
    def __init__(self):
        self.v = []
        self.vt = []
        self.vn = []
        self.faces = []

    def add_face(self, pts, uvs):
        # Compute flat outward normal relative to origin (0,0,0)
        e1 = sub(pts[1], pts[0])
        e2 = sub(pts[2], pts[0])
        n = cross(e1, e2)
        center = (
            sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts),
            sum(p[2] for p in pts) / len(pts),
        )
        if dot(n, center) < 0:
            pts = list(reversed(pts))
            uvs = list(reversed(uvs))
            n = (-n[0], -n[1], -n[2])
        n = normalize(n)
        self.vn.append(n)
        ni = len(self.vn)

        face_refs = []
        for p, uv in zip(pts, uvs):
            self.v.append(p)
            vi = len(self.v)
            self.vt.append(uv)
            ti = len(self.vt)
            face_refs.append((vi, ti, ni))
        self.faces.append(face_refs)

    def save(self, obj_path):
        mtl_path = os.path.splitext(obj_path)[0] + ".mtl"
        with open(mtl_path, "w", encoding="utf-8") as fh:
            fh.write("newmtl Crystal\nKd 0.55 0.15 0.95\n\n")
        with open(obj_path, "w", encoding="utf-8") as fh:
            fh.write("# Dropper - SM_GemCrystal\n")
            fh.write(f"mtllib {os.path.basename(mtl_path)}\no SM_GemCrystal\n")
            for p in self.v:
                fh.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
            for uv in self.vt:
                fh.write(f"vt {uv[0]:.5f} {uv[1]:.5f}\n")
            for n in self.vn:
                fh.write(f"vn {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}\n")
            fh.write("usemtl Crystal\n")
            for f in self.faces:
                fh.write("f " + " ".join(f"{vi}/{ti}/{ni}" for vi, ti, ni in f) + "\n")


def build_crystal():
    m = CrystalMesh()
    sides = 8
    top_tip = (0.0, 0.0, 58.0)
    bot_tip = (0.0, 0.0, -58.0)

    def ring(z, r, phase=0.0):
        pts = []
        for i in range(sides):
            ang = 2.0 * math.pi * i / sides + phase
            pts.append((r * math.cos(ang), r * math.sin(ang), z))
        return pts

    r_top_crown = ring(36.0, 18.0, 0.0)
    r_mid_upper = ring(18.0, 28.0, 0.0)
    r_mid_lower = ring(-18.0, 28.0, 0.0)
    r_bot_crown = ring(-36.0, 18.0, 0.0)

    for i in range(sides):
        j = (i + 1) % sides
        u0 = i / sides
        u1 = (i + 1) / sides
        um = (u0 + u1) * 0.5

        # Top pyramid facet
        m.add_face(
            [top_tip, r_top_crown[i], r_top_crown[j]],
            [(um, 1.0), (u0, 0.8), (u1, 0.8)],
        )
        # Upper bevel ring
        m.add_face(
            [r_top_crown[i], r_mid_upper[i], r_mid_upper[j], r_top_crown[j]],
            [(u0, 0.8), (u0, 0.65), (u1, 0.65), (u1, 0.8)],
        )
        # Mid prism body
        m.add_face(
            [r_mid_upper[i], r_mid_lower[i], r_mid_lower[j], r_mid_upper[j]],
            [(u0, 0.65), (u0, 0.35), (u1, 0.35), (u1, 0.65)],
        )
        # Lower bevel ring
        m.add_face(
            [r_mid_lower[i], r_bot_crown[i], r_bot_crown[j], r_mid_lower[j]],
            [(u0, 0.35), (u0, 0.2), (u1, 0.2), (u1, 0.35)],
        )
        # Bottom pyramid facet
        m.add_face(
            [r_bot_crown[i], bot_tip, r_bot_crown[j]],
            [(u0, 0.2), (um, 0.0), (u1, 0.2)],
        )

    return m


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out_obj = os.path.join(here, "SM_GemCrystal.obj")
    mesh = build_crystal()
    mesh.save(out_obj)
    print(f"Generated {out_obj}: {len(mesh.v)} vertices, {len(mesh.faces)} faces")
