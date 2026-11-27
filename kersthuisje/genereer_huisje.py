#!/usr/bin/env python3
"""
Kersthuisje voor de lasersnijder - generator voor SVG-snijbestanden.

Huisje: 4 wanden + zadeldak (2 identieke dakdelen), geen vloer.
  - Wanden verbonden met vingerverbindingen (5 vingers).
  - Dak 45 graden: de twee dakdelen staan haaks op elkaar, dus de nok is
    ook een gewone vingerverbinding. Beide dakdelen zijn IDENTIEK.
  - Lipjes op de schuine randen van de voor/achtergevel vallen in open
    inkepingen van het dak, zodat het dak niet kan verschuiven.

Alleen standaard Python 3 nodig (geen extra pakketten).

Voorbeelden:
  python3 genereer_huisje.py                      # 1 huisje + plaat 600x400
  python3 genereer_huisje.py --dikte 2.9 --kerf 0.15
  python3 genereer_huisje.py --plaat 400x300 --uit mijn_plaat.svg
  python3 genereer_huisje.py --plaat 600x400 --aantal 8
"""
import argparse
import math

SQ2 = math.sqrt(2)


class P:
    """Alle maten in mm."""
    def __init__(self, a):
        self.T = a.dikte          # houtdikte
        self.W = a.breedte        # buitenmaat breedte (voor/achter)
        self.D = a.diepte         # buitenmaat diepte (zijkanten)
        self.H = a.wandhoogte     # hoogte van de wanden tot de dakrand
        self.e = a.dakoverstek    # overstek van het dak bij de dakgoot
        self.nw = a.vingers_wand  # aantal vakken op de wandhoek (oneven)
        self.nr = a.vingers_nok   # aantal vakken op de nok (even)
        self.tl = a.lip_lengte    # lengte lipje gevel -> dak
        self.to = a.lip_afstand   # afstand lipje vanaf de dakrand
        self.kerf = a.kerf        # breedte snijlijn van de laser
        self.g = a.tussenruimte   # ruimte tussen onderdelen op de plaat
        self.m = a.rand           # rand van de plaat
        if self.nw % 2 == 0:
            raise SystemExit("--vingers-wand moet oneven zijn")
        if self.nr % 2 == 1:
            raise SystemExit("--vingers-nok moet even zijn (dan zijn beide dakdelen gelijk)")
        self.Ls = self.W / SQ2                    # schuine lengte gevel (binnenkant dak)
        self.L = self.T + self.Ls + self.e        # lengte dakdeel (nok -> goot)
        self.Hg = self.H + self.W / 2             # hoogte gevel tot de top
        if self.to + self.tl > self.Ls / 2:
            raise SystemExit("lipje te lang/ver voor deze breedte")

    @property
    def totale_hoogte(self):
        return self.Hg + self.T * SQ2


# ---------------------------------------------------------------- onderdelen
# Alle vormen tegen de klok in, y-as omhoog.

def gevel(p):
    """Voor- en achtergevel (2x). x = breedte, y = hoogte."""
    T, W, H, n = p.T, p.W, p.H, p.nw
    h = H / n
    pts = [(0, 0), (W, 0)]
    for k in range(n):                      # rechterhoek omhoog
        x = W if k % 2 == 0 else W - T
        pts += [(x, k * h), (x, (k + 1) * h)]
    # rechter dakhelling (dakrand -> top), lipje bij de dakrand
    s1, s2 = p.to, p.to + p.tl
    def R(s, o=0.0):
        return (W - s / SQ2 + o / SQ2, H + s / SQ2 + o / SQ2)
    pts += [(W, H), R(s1), R(s1, T), R(s2, T), R(s2), (W / 2, p.Hg)]
    def Lh(s, o=0.0):
        return (s / SQ2 - o / SQ2, H + s / SQ2 + o / SQ2)
    pts += [Lh(s2), Lh(s2, T), Lh(s1, T), Lh(s1), (0, H)]
    for k in reversed(range(n)):            # linkerhoek omlaag
        x = 0 if k % 2 == 0 else T
        pts += [(x, (k + 1) * h), (x, k * h)]
    return pts


def zijwand(p):
    """Zijwand (2x). x = diepte, y = hoogte."""
    T, D, H, n = p.T, p.D, p.H, p.nw
    h = H / n
    pts = [(T, 0), (D - T, 0)]
    for k in range(n):
        x = D if k % 2 == 1 else D - T
        pts += [(x, k * h), (x, (k + 1) * h)]
    pts += [(D - T, H), (T, H)]
    for k in reversed(range(n)):
        x = 0 if k % 2 == 1 else T
        pts += [(x, (k + 1) * h), (x, k * h)]
    return pts


def dakdeel(p):
    """Dakdeel (2x, identiek). x = diepte, y = 0 bij de goot, y = L bij de nok."""
    T, D, L, m = p.T, p.D, p.L, p.nr
    b1, b2 = p.e + p.to, p.e + p.to + p.tl    # inkeping voor het gevel-lipje
    w = D / m
    pts = [(0, 0), (D, 0), (D, b1), (D - T, b1), (D - T, b2), (D, b2)]
    for k in reversed(range(m)):              # nok, van achter naar voor
        y = L if k % 2 == 0 else L - T
        pts += [((k + 1) * w, y), (k * w, y)]
    pts += [(0, b2), (T, b2), (T, b1), (0, b1)]
    return pts


# ---------------------------------------------------------------- geometrie

def opschonen(pts, eps=1e-9):
    out = []
    for q in pts:
        if not out or abs(q[0] - out[-1][0]) > eps or abs(q[1] - out[-1][1]) > eps:
            out.append(q)
    if abs(out[0][0] - out[-1][0]) < eps and abs(out[0][1] - out[-1][1]) < eps:
        out.pop()
    changed = True
    while changed:                              # punten op een rechte lijn weg
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-9:
                out.pop(i)
                changed = True
                break
    return out


def verschuif(pts, d):
    """Contour d mm naar buiten (kerf-compensatie), scherpe hoeken."""
    pts = opschonen(pts)
    if d == 0:
        return pts
    n = len(pts)
    lijnen = []
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        l = math.hypot(dx, dy)
        nx, ny = dy / l, -dx / l                 # buitenkant bij tegen-de-klok
        lijnen.append(((x1 + nx * d, y1 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p1, r1), (p2, r2) = lijnen[i - 1], lijnen[i]
        den = r1[0] * r2[1] - r1[1] * r2[0]
        t = ((p2[0] - p1[0]) * r2[1] - (p2[1] - p1[1]) * r2[0]) / den
        out.append((p1[0] + r1[0] * t, p1[1] + r1[1] * t))
    return out


def plaats(pts, x, y, draai=0, bw=0, bh=0):
    """draai: 0, 90 of 180 graden. bw/bh = maat van het onderdeel vóór draaien."""
    res = []
    for (a, b) in pts:
        if draai == 180:
            a, b = bw - a, bh - b
        elif draai == 90:
            a, b = bh - b, a
        res.append((a + x, b + y))
    return res


# ---------------------------------------------------------------- indeling

def indeling(p, N, Uw, dak_gedraaid):
    """Geeft lijst (naam, punten) en gebruikte hoogte. Uw = bruikbare breedte."""
    g = p.g + p.kerf
    W, D, Hg, L = p.W, p.D, p.Hg, p.L
    delen = []
    y = 0.0
    # 1) gevels: volle rijen, punten omhoog, met daartussen gevels op de kop
    n_op = int((Uw + g) // (W + g))
    n_neer = int((Uw - W / 2 - g / 2 - W) // (W + g)) + 1 if Uw >= 1.5 * W + g / 2 else 0
    rest = 2 * N
    while n_op >= 2 and rest >= n_op:
        for i in range(n_op):
            delen.append(("gevel", plaats(gevel(p), i * (W + g), y)))
        rest -= n_op
        if rest == 0:
            y += Hg + g
            break
        yt = y + p.H - g / 2 + SQ2 * (p.T + g)   # punt van de omgekeerde gevel
        k = min(n_neer, rest)
        for i in range(k):
            delen.append(("gevel", plaats(gevel(p), W / 2 + g / 2 + i * (W + g), yt, 180, W, Hg)))
        rest -= k
        y = yt + Hg + g
    # 2) de rest op planken (hoogste eerst)
    stukken = [("gevel", W, Hg)] * rest + [("zijwand", D, p.H)] * (2 * N)
    stukken += [("dak", L, D) if dak_gedraaid else ("dak", D, L)] * (2 * N)
    stukken.sort(key=lambda s: -s[2])
    planken = []                               # [y, hoogte, x_gebruikt]
    for naam, w, h in stukken:
        for pl in planken:
            if h <= pl[1] + 1e-9 and pl[2] + w <= Uw + 1e-9:
                break
        else:
            pl = [y, h, 0.0]
            planken.append(pl)
            y += h + g
        x0 = pl[2]
        if naam == "gevel":
            delen.append((naam, plaats(gevel(p), x0, pl[0])))
        elif naam == "zijwand":
            delen.append((naam, plaats(zijwand(p), x0, pl[0])))
        else:
            if dak_gedraaid:
                delen.append((naam, plaats(dakdeel(p), x0, pl[0], 90, D, L)))
            else:
                delen.append((naam, plaats(dakdeel(p), x0, pl[0])))
        pl[2] += w + g
    return delen, y - g


def beste_indeling(p, N, Uw):
    opties = [indeling(p, N, Uw, d) for d in (False, True)]
    return min(opties, key=lambda o: o[1])


# ---------------------------------------------------------------- SVG

def svg(delen, breedte, hoogte, ox, oy, kerf, titel):
    regels = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{breedte:.2f}mm" height="{hoogte:.2f}mm" '
        f'viewBox="0 0 {breedte:.3f} {hoogte:.3f}">',
        f'  <title>{titel}</title>',
        '  <g id="snijden" fill="none" stroke="#FF0000" stroke-width="0.1">',
    ]
    for naam, pts in delen:
        pts = verschuif(pts, kerf / 2)
        d = "M " + " L ".join(f"{x + ox:.3f},{hoogte - (y + oy):.3f}" for x, y in pts) + " Z"
        regels.append(f'    <path class="{naam}" d="{d}"/>')
    regels += ['  </g>', '</svg>', '']
    return "\n".join(regels)


def maak_plaat(p, Sw, Sh, N=None):
    """Meeste huisjes op een plaat (of precies N). Probeert beide richtingen."""
    beste = None
    for (bw, bh) in ((Sw, Sh), (Sh, Sw)):
        Uw, Uh = bw - 2 * p.m, bh - 2 * p.m
        if N is not None:
            delen, h = beste_indeling(p, N, Uw)
            kand = (N, delen, h, bw, bh) if h <= Uh else None
        else:
            kand, n = None, 1
            while True:
                delen, h = beste_indeling(p, n, Uw)
                if h > Uh:
                    break
                kand = (n, delen, h, bw, bh)
                n += 1
        if kand and (beste is None or kand[0] > beste[0]):
            beste = kand
    return beste


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dikte", type=float, default=3.0, help="houtdikte in mm (meet na!)")
    ap.add_argument("--breedte", type=float, default=40.0)
    ap.add_argument("--diepte", type=float, default=50.0)
    ap.add_argument("--wandhoogte", type=float, default=40.0)
    ap.add_argument("--dakoverstek", type=float, default=3.0)
    ap.add_argument("--vingers-wand", type=int, default=5)
    ap.add_argument("--vingers-nok", type=int, default=4)
    ap.add_argument("--lip-lengte", type=float, default=10.0)
    ap.add_argument("--lip-afstand", type=float, default=3.0)
    ap.add_argument("--kerf", type=float, default=0.1, help="snijbreedte laser in mm (0 = geen compensatie)")
    ap.add_argument("--tussenruimte", type=float, default=2.0)
    ap.add_argument("--rand", type=float, default=5.0)
    ap.add_argument("--plaat", default="600x400", help="plaatmaat BxH in mm")
    ap.add_argument("--aantal", type=int, default=None, help="aantal huisjes (standaard: zoveel mogelijk)")
    ap.add_argument("--uit", default=None, help="naam van het plaat-bestand")
    a = ap.parse_args()
    p = P(a)

    opp = 0.0
    for f in (gevel, zijwand, dakdeel):
        q = opschonen(f(p))
        opp += 2 * abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))) / 2
    print(f"Huisje: {p.W:g} x {p.D:g} mm, totale hoogte {p.totale_hoogte:.1f} mm, "
          f"hout per huisje {opp / 100:.0f} cm2")

    # 1 huisje, zo compact mogelijk
    r = 2.0
    kandidaten = []
    for Uw in sorted({2 * max(p.W, p.D, p.L) + p.g + p.kerf + 1e-6,
                      2 * p.W + p.g + p.kerf + 1e-6,
                      2 * p.D + p.g + p.kerf + 1e-6,
                      p.W + p.D + p.g + p.kerf + 1e-6}):
        delen, h = beste_indeling(p, 1, Uw)
        kandidaten.append(((Uw + 2 * r) * (h + 2 * r), Uw, delen, h))
    _, Uw, delen, h = min(kandidaten, key=lambda k: k[0])
    bw, bh = Uw + 2 * r, h + 2 * r
    open("kersthuisje_1x.svg", "w").write(svg(delen, bw, bh, r, r, p.kerf, "Kersthuisje 1x"))
    print(f"kersthuisje_1x.svg: {bw:.0f} x {bh:.0f} mm")

    Sw, Sh = (float(v) for v in a.plaat.lower().split("x"))
    res = maak_plaat(p, Sw, Sh, a.aantal)
    if not res:
        raise SystemExit(f"Past niet op een plaat van {a.plaat} mm")
    n, delen, h, bw, bh = res
    naam = a.uit or f"kersthuisje_plaat_{a.plaat}_{n}x.svg"
    open(naam, "w").write(svg(delen, bw, bh, p.m, p.m, p.kerf, f"Kersthuisje {n}x"))
    print(f"{naam}: {n} huisjes op {bw:g} x {bh:g} mm "
          f"({100 * n * opp / (bw * bh):.0f}% van de plaat is huisje)")


if __name__ == "__main__":
    main()
