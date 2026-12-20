from engine import *

def cam_of(*keys):
    def f(A): return [(k[0](A) if callable(k[0]) else k[0], k[1], k[2]) for k in keys]
    return f

# ======================= 01 drift velocity =======================
def s01(c, A):
    t = Ctx.t
    X0, X1, Y0, Y1 = 150, 930, 420, 600
    stroke(c, [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)], 1.0, 2.4, INK, 6)
    text(c, X0, 395, "copper wire", 38, GREY, 1.6, 2.2, pen=False)
    tf, td, tr = A("battery"), A("drift"), A("relaxation")
    # faint field arrows inside wire
    fa = pr(tf, tf + 0.8)
    if fa > 0:
        for yy in (455, 565):
            c.save(); c.set_source_rgba(*RED, 0.22 * fa); c.set_line_width(4)
            c.new_path(); c.move_to(200, yy); c.line_to(880, yy); c.stroke()
            c.new_path(); c.move_to(860, yy - 10); c.line_to(880, yy); c.line_to(860, yy + 10); c.stroke(); c.restore()
    rs = np.random.RandomState(5); base = rs.rand(18, 2) * [740, 140] + [170, 440]; ph = rs.rand(18, 2) * 6.28
    slab_on = A("area") < t < A("drift", 3)
    slabL = 0
    if t > A("area"): slabL = 300 * pr(A("area") + 0.4, A("गिनो", end=True))
    if t > 2.2:
        a = pr(2.2, 2.8)
        for i, (bx, by) in enumerate(base):
            jx = 26 * math.sin(t * 3.1 + ph[i, 0]) + 14 * math.sin(t * 7.3 + ph[i, 1])
            jy = 16 * math.sin(t * 2.7 + ph[i, 1]) + 8 * math.sin(t * 6.1 + ph[i, 0])
            drift = 75 * max(0.0, t - td)
            x = 170 + ((bx - 170 - drift) % 740) + jx * 0.6
            y = min(588, max(432, by + jy))
            inside = slab_on and 820 - slabL < x < 820
            dot(c, x, y, 11 if inside else 10, ORANGE if inside else BLUE, a)
    text(c, 540, 690, "random motion → net current = 0", 46, INK, A("net"), A("zero", end=True), align="center")
    arrow(c, 300, 760, 780, 760, tf, tf + 0.9, RED, 7)
    text(c, 800, 774, "E", 56, RED, tf + 0.6, tf + 1.0, "Caveat", pop=True)
    ring(c, 780, 760, tf + 0.9)
    arrow(c, 760, 840, 420, 840, td, td + 0.8, BLUE, 7)
    text(c, 300, 856, "v_d", 56, BLUE, td + 0.4, td + 0.9, "Caveat", pop=True)
    # one highlighted electron bouncing between collisions (relaxation time)
    zz = [(250, 470), (360, 560), (430, 455), (560, 570), (640, 470), (760, 560)]
    if tr - 0.6 < t < A("drift", 2) + 0.8:
        ap = pr(tr - 0.6, tr - 0.2) * (1 - pr(A("drift", 2), A("drift", 2) + 0.8))
        p = lin(tr - 0.4, A("tau", end=True))
        P, cum = wob(zz, 0); L = cum[-1] * p
        k = int(np.searchsorted(cum, L)); k = max(1, min(k, len(P) - 1))
        c.save(); c.set_source_rgba(*ORANGE, 0.8 * ap); c.set_line_width(4); c.set_dash([10, 8])
        c.new_path(); c.move_to(*P[0])
        for q in P[1:k]: c.line_to(*q)
        c.stroke(); c.restore()
        cumv = np.concatenate([[0], np.cumsum([math.dist(zz[i], zz[i + 1]) for i in range(len(zz) - 1)])])
        for j in range(1, len(zz) - 1):
            if L >= cumv[j]:
                vx, vy = zz[j]
                c.save(); c.set_source_rgba(*RED, ap); c.set_line_width(4)
                for ang in range(0, 360, 60):
                    c.new_path(); c.move_to(vx, vy); c.line_to(vx + 14 * math.cos(math.radians(ang)), vy + 14 * math.sin(math.radians(ang))); c.stroke()
                c.restore()
        hp = P[min(k, len(P) - 1)]
        dot(c, hp[0], hp[1], 14, ORANGE, ap)
        text(c, 395, 655, "τ = time between collisions", 40, ORANGE, tr, A("tau", end=True), align="left", alpha=ap)
    text(c, 120, 975, "τ = relaxation time", 44, GREY, A("tau", end=True), A("tau", end=True) + 0.5, pen=False)
    hl(c, 108, 1015, 560, 84, A("v"), A("m", end=True))
    text(c, 120, 1080, "v_d = eEτ/m", 74, BLUE, A("velocity"), A("m", end=True), pop=True)
    # cross-section + slab
    ta = A("area")
    p = pr(ta, ta + 0.6)
    if p > 0:
        c.new_path(); c.set_source_rgba(*ORANGE, 0.95); c.set_line_width(5); c.save(); c.translate(820, 510); c.scale(28, 90)
        c.arc(0, 0, 1, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p); c.restore(); c.stroke()
    text(c, 770, 400, "A", 52, ORANGE, ta + 0.3, ta + 0.6, "Caveat")
    if slab_on and slabL > 2:
        c.new_path(); c.rectangle(820 - slabL, 424, slabL, 172); c.set_source_rgba(*ORANGE, 0.14); c.fill()
        text(c, 820 - slabL / 2, 645, "length = v_d t", 38, ORANGE, A("गिनो") - 0.2, A("गिनो") + 0.3, align="center", pen=False)
    hl(c, 108, 1130, 520, 84, A("current", 2), A("d", 2, end=True))
    text(c, 120, 1195, "I = neAv_d", 74, BLUE, A("current", 2), A("d", 2, end=True), pop=True)
    text(c, 120, 1290, "v_d ≈ 10^{−4} m/s · slower than a snail!", 46, INK, A("drift", 3), A("second", end=True))
    # field pulse racing along wire + bulb
    tb, tl = A("bulb"), A("light")
    bulb(c, 845, 318, pr(tl + 0.6, tl + 1.2), pr(tb, tb + 0.4), 0.7)
    if tb < t:
        stroke(c, [(X1, Y0), (X1, 318), (880, 318)], tb, tb + 0.4, INK, 5, pen=False)
    pp = lin(tl - 0.3, tl + 0.6)
    if 0 < pp < 1:
        xp = X0 + (X1 - X0) * pp
        g = cairo.LinearGradient(xp - 120, 0, xp, 0); g.add_color_stop_rgba(0, 1, 0.85, 0.2, 0); g.add_color_stop_rgba(1, 1, 0.85, 0.2, 0.75)
        c.new_path(); c.rectangle(xp - 120, Y0 + 4, 120, Y1 - Y0 - 8); c.set_source(g); c.fill()
    text(c, 120, 1365, "but the field moves at ≈ speed of light", 44, RED, tb, A("speed", end=True))
    text(c, 120, 1425, "→ bulb glows instantly", 44, RED, A("speed"), A("फैल", end=True), pop=True)
    tc = A("copper")
    box(c, 100, 1460, 880, 120, tc, tc + 0.8, GREEN, 4)
    text(c, 130, 1510, "1.5 A, copper, A = 1 mm², n = 8.5 × 10^{28}", 38, INK, tc + 0.3, A("ampere", end=True))
    text(c, 130, 1562, "v_d = 1.1 × 10^{−4} m/s", 44, GREEN, A("one", 2), A("second", 2, end=True), pop=True)
s01.cam = cam_of((0, 1, 960), (2.0, 1, 960), (3.0, 1.12, 640), (lambda A: A("tau", end=True), 1.12, 640),
                 (lambda A: A("velocity"), 1.08, 1100), (lambda A: A("area") - 0.3, 1.08, 1100), (lambda A: A("area") + 0.3, 1.12, 640),
                 (lambda A: A("current", 2), 1.08, 1100), (lambda A: A("bulb") - 0.4, 1.08, 1100), (lambda A: A("bulb"), 1.1, 700),
                 (lambda A: A("copper") - 0.4, 1.1, 700), (lambda A: A("copper") + 0.2, 1.06, 1250))

# ======================= 02 mobility / Ohm =======================
def s02(c, A):
    t = Ctx.t
    stroke(c, [(140, 360), (940, 360), (940, 450), (140, 450), (140, 360)], 0.3, 1.3, INK, 5)
    rs = np.random.RandomState(8); base = rs.rand(14, 2) * [770, 60] + [155, 375]
    if t > 1.0:
        a = pr(1.0, 1.4)
        for i, (bx, by) in enumerate(base):
            x = 155 + ((bx - 155 - 90 * max(0, t - 2.0)) % 770)
            dot(c, x, by + 6 * math.sin(t * 5 + i), 9, BLUE, a)
    arrow(c, 340, 500, 740, 500, 2.0, 2.8, RED, 6); text(c, 760, 512, "E", 50, RED, 2.5, 2.9, "Caveat")
    text(c, 100, 610, "μ = v_d / E = eτ/m", 70, BLUE, A("mu"), A("m", end=True), pop=True)
    text(c, 700, 610, "mobility", 42, GREY, A("mobility"), A("mobility") + 0.6, "Caveat", pen=False)
    text(c, 100, 720, "I = neAv_d", 56, INK, A("v", 2), A("रखो", end=True))
    text(c, 470, 720, "+  E = V/l", 56, INK, A("e", 4) - 0.1, A("l", end=True))
    arrow(c, 300, 750, 300, 800, A("l", end=True), A("मिलता"), GREY, 5)
    hl(c, 88, 820, 420, 92, A("v", 5), A("r", end=True))
    text(c, 100, 892, "V = I R", 86, BLUE, A("v", 5), A("r", end=True), pop=True)
    to = A("ohm's")
    if t > to:
        k = 1.6 - 0.6 * pr(to, to + 0.35); a = pr(to, to + 0.2)
        c.save(); c.translate(700, 868); c.rotate(math.radians(-8)); c.scale(k, k)
        pill(c, -150, -46, 300, 80, 14, (1, 1, 1), 0.0)
        c.new_path(); c.rectangle(-150, -46, 300, 80); c.set_source_rgba(*RED, a); c.set_line_width(5); c.stroke()
        text(c, 0, 14, "OHM'S LAW", 50, RED, -1, -1, "Kalam", True, "center", a, pen=False)
        c.restore()
    text(c, 100, 1020, "R = ρ l / A", 64, INK, A("r", 2), A("resistivity") - 0.2)
    text(c, 520, 1020, "ρ = m / (ne²τ)", 64, INK, A("resistivity"), A("tau", 2, end=True), pop=True)
    # same material, different shapes -> same rho
    tm = A("rho", 3)
    pa = pr(tm, tm + 0.5)
    if pa > 0:
        c.new_path(); c.rectangle(110, 1090, 420, 26); c.set_source_rgba(0.85, 0.55, 0.25, 0.85 * pa); c.fill()
        c.new_path(); c.rectangle(620, 1078, 180, 52); c.set_source_rgba(0.85, 0.55, 0.25, 0.85 * pa); c.fill()
    text(c, 100, 1180, "different shapes, same material → same ρ", 42, GREY, tm, A("नहीं", end=True))
    ts, te = A("stretch"), A("double")
    tt = A("trick")
    if t > tt - 0.2:
        a = pr(tt - 0.2, tt + 0.3)
        p = pr(ts, te)
        L = 260 + 260 * p; h = 44 - 22 * p
        c.new_path(); c.rectangle(140, 1290 - h / 2, L, h); c.set_source_rgba(0.85, 0.55, 0.25, 0.9 * a); c.fill_preserve()
        c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
        ratio = (L / 260) ** 2
        readout(c, 700, 1305, f"R = {ratio:.1f} R_0", a, RED if ratio > 3.9 else INK, 44)
    text(c, 140, 1390, "l → n l   ⇒   R′ = n² R", 54, INK, A("n", 3), A("times", 2, end=True))
    hl(c, 128, 1435, 560, 80, A("double"), A("resistance", 2, end=True))
    text(c, 140, 1495, "2× length → R′ = 4R", 60, RED, A("double"), A("resistance", 2, end=True), pop=True)
s02.cam = cam_of((0, 1.12, 640), (lambda A: A("v", 2) - 0.3, 1.12, 640), (lambda A: A("v", 2) + 0.3, 1.08, 900),
                 (lambda A: A("trick") - 0.3, 1.08, 900), (lambda A: A("trick") + 0.3, 1.1, 1300))

# ======================= 03 V-I =======================
def s03(c, A):
    t = Ctx.t
    ox, oy = 470, 820
    X = lambda v: ox + v * 95; Y = lambda i: oy - i * 85
    ta = A("v")
    axes(c, ox, oy, 960, 390, ta, ta + 1.0, "V", "I", xneg=120, yneg=1100)
    lin_f = lambda v: 0.9 * v
    fil_f = lambda v: math.copysign(1.55 * abs(v) ** 0.55, v)
    dio_f = lambda v: 0.0 if v < 0.6 else min(5.0, 0.18 * (math.exp(2.6 * (v - 0.6)) - 1))
    t1, t2 = A("straight"), A("origin", end=True)
    curve(c, lin_f, -3.4, 5.0, X, Y, t1, t2, BLUE, 7)
    text(c, 905, 455, "ohmic", 44, BLUE, t2, t2 + 0.5, "Caveat", align="right")
    # tracer on ohmic line
    def tracer(f, va, vb, a, b, col, fade):
        if a < t < fade:
            v = va + (vb - va) * pr(a, b)
            x, y = X(v), Y(f(v)); al = pr(a, a + 0.3) * (1 - pr(fade - 0.3, fade))
            dot(c, x, y, 13, col, al)
            readout(c, 150, 450, f"V = {v:.1f} V   I = {max(f(v), -9):.1f} A", al, col, 36)
    tracer(lin_f, 0, 4.4, A("i"), A("r", end=True), BLUE, A("filament"))
    text(c, 120, 1175, "ohmic: slope of I–V = 1/R", 50, BLUE, A("slope"), A("r", end=True), pop=True)
    tf, tm = A("filament"), A("मुड़", end=True)
    curve(c, fil_f, -3.4, 5.0, X, Y, tf, tm, ORANGE, 7)
    text(c, 960, 590, "filament bulb", 42, ORANGE, tm, tm + 0.6, "Caveat", align="right")
    if tf < t < A("diode"):
        v = 5.0 * pr(tf + 0.2, tm)
        al = pr(tf, tf + 0.3) * (1 - pr(A("diode") - 0.4, A("diode")))
        bulb(c, 250, 600, v / 5.0, al, 0.9)
        dot(c, X(v), Y(fil_f(v)), 13, ORANGE, al)
        text(c, 250, 720, "heats up → R ↑", 38, ORANGE, -1, -1, "Caveat", True, "center", al, pen=False)
    td, tc = A("diode"), A("चलता", end=True)
    curve(c, dio_f, -3.4, 2.0, X, Y, td, tc, GREEN, 7)
    text(c, 690, 420, "diode", 44, GREEN, tc, tc + 0.5, "Caveat")
    if td < t < A("gaas"):
        al = pr(td, td + 0.3) * (1 - pr(A("gaas") - 0.4, A("gaas")))
        # diode symbol + one-way arrows
        c.save(); c.set_source_rgba(*GREEN, al); c.set_line_width(5)
        c.new_path(); c.move_to(170, 600); c.line_to(370, 600); c.stroke()
        c.new_path(); c.move_to(245, 560); c.line_to(245, 640); c.line_to(300, 600); c.close_path(); c.fill()
        c.new_path(); c.move_to(305, 560); c.line_to(305, 640); c.stroke(); c.restore()
        flow(c, [(170, 600), (370, 600)], td + 0.3, 120, 50, GREEN, 7, al, closed=False)
        text(c, 270, 690, "only one way", 38, GREEN, -1, -1, "Caveat", True, "center", al, pen=False)
    def gaas(v):
        if v < 0: return 0.25 * v
        return 2.2 * math.exp(-((v - 1.4) ** 2) / 0.5) + 0.12 * v ** 2 + 0.3 * v
    tg = A("gaas")
    gx = lambda v: 150 + (v + 0.5) * 62; gy = lambda i: 1450 - i * 40
    stroke(c, [(130, 1450), (520, 1450)], tg, tg + 0.4, INK, 4, amp=0.3, pen=False)
    stroke(c, [(gx(0), 1470), (gx(0), 1240)], tg, tg + 0.4, INK, 4, amp=0.3, pen=False)
    curve(c, gaas, -0.4, 5.3, gx, gy, tg + 0.3, tg + 1.8, RED, 6)
    text(c, 130, 1250, "GaAs", 44, RED, tg, tg + 0.5, "Caveat")
    tn = A("घटता")
    if t > tn - 0.8:
        pul = 0.5 + 0.5 * math.sin((t - tn) * 8)
        c.save(); c.set_source_rgba(*RED, 0.18 + 0.25 * pul * pr(tn - 0.8, tn)); c.new_path()
        c.rectangle(gx(1.45), 1240, gx(2.5) - gx(1.45), 210); c.fill(); c.restore()
    text(c, 560, 1320, "current falls as V rises", 42, RED, tn - 0.8, tn + 0.4)
    text(c, 560, 1375, "(negative resistance)", 38, RED, tn, tn + 0.6, pen=False)
    ts2 = A("straight", 2)
    text(c, 175, 1540, "straight line = ohmic", 48, BLUE, ts2, A("ohmic", 2, end=True))
    tick(c, 110, 1525, ts2)
    tb = A("बाकी")
    text(c, 175, 1610, "anything else = non-ohmic", 48, INK, tb, A("non-ohmic", end=True))
    cross(c, 115, 1595, tb)
s03.cam = cam_of((0, 1, 960), (lambda A: A("v"), 1, 960), (lambda A: A("v") + 0.8, 1.1, 700),
                 (lambda A: A("gaas") - 0.3, 1.1, 700), (lambda A: A("gaas") + 0.4, 1.08, 1260))

# ======================= 04 resistivity & temperature =======================
def s04(c, A):
    t = Ctx.t
    tmet, tsem = A("metals"), A("semiconductors")
    semi = t > tsem - 0.3
    heat = pr(tmet + 0.5, A("बढ़ती")) if not semi else pr(tsem + 1.0, A("घटती"))
    # lattice box
    stroke(c, [(110, 350), (560, 350), (560, 640), (110, 640), (110, 350)], 0.5, 1.4, INK, 5)
    lab = "metal: ions vibrate" if not semi else "semiconductor: carriers freed"
    text(c, 110, 330, lab, 38, BLUE if not semi else RED, 1.4 if not semi else tsem, 1.9 if not semi else tsem + 0.5, pen=False)
    if t > 1.2:
        a = pr(1.2, 1.6)
        amp = 3 + 13 * heat
        for i in range(5):
            for j in range(3):
                x0, y0 = 160 + i * 90, 410 + j * 85
                c.new_path(); c.arc(x0 + amp * math.sin(t * 11 + i * 1.3 + j), y0 + amp * math.cos(t * 9 + j * 2.1 + i), 18, 0, 6.283)
                c.set_source_rgba(0.55, 0.55, 0.62, a); c.fill()
        n = 6 if not semi else int(2 + 12 * heat)
        rs = np.random.RandomState(3)
        for k in range(n):
            bx, by = rs.rand() * 420 + 120, rs.rand() * 260 + 365
            speed = 160 * (1 - 0.55 * heat) if not semi else 140
            x = 120 + ((bx - 120 + speed * t) % 430)
            dot(c, x, by + 10 * math.sin(t * 6 + k), 8, BLUE, a)
    # thermometer + readouts
    thermo(c, 680, 600, 230, 0.15 + 0.8 * heat, pr(1.0, 1.4))
    if t > 1.4:
        T = 20 + 80 * heat
        readout(c, 740, 440, f"T = {T:.0f} °C", pr(1.4, 1.8), RED, 42)
        arrow_txt = "ρ ↑" if not semi else "ρ ↓"
        if (not semi and t > tmet) or semi:
            readout(c, 740, 530, arrow_txt, pr(tmet, tmet + 0.4), BLUE if not semi else RED, 50)
    ox, oy = 170, 1000
    X = lambda T: ox + T * 7.2; Y = lambda r: oy - r * 3.1
    axes(c, ox, oy, 960, 690, tmet - 0.6, tmet, "T", "ρ")
    curve(c, lambda T: 20 + 0.55 * T, 0, 105, X, Y, tmet, A("बढ़ती", end=True), BLUE, 7)
    text(c, 950, 760, "metal", 44, BLUE, A("बढ़ती") - 0.3, A("बढ़ती") + 0.2, "Caveat", align="right")
    hl(c, 88, 1050, 760, 86, A("formula"), A("zero", 2, end=True))
    text(c, 100, 1115, "ρ_T = ρ_0 [1 + α(T − T_0)]", 64, BLUE, A("formula"), A("zero", 2, end=True), pop=True)
    curve(c, lambda T: 12 + 70 * math.exp(-T / 28), 0, 105, X, Y, tsem, A("घटती", end=True), RED, 7)
    text(c, 950, 960, "semiconductor", 42, RED, A("घटती") - 0.3, A("घटती") + 0.3, "Caveat", align="right")
    curve(c, lambda T: 45 + 0.03 * T, 0, 105, X, Y, A("nichrome"), A("छोटा", end=True), GREEN, 7)
    text(c, 950, 840, "alloys (nichrome, manganin)", 38, GREEN, A("छोटा") - 0.3, A("छोटा") + 0.4, "Caveat", align="right")
    text(c, 100, 1210, "metals α > 0 · semiconductors α < 0 · alloys α ≈ 0", 38, GREY, A("alloys"), A("होता", 2, end=True))
    te = A("example")
    box(c, 90, 1260, 900, 220, te, te + 0.8, GREEN, 4)
    text(c, 120, 1330, "R = 20 Ω at 20 °C, α = 4 × 10^{−3} /°C", 44, INK, A("twenty"), A("three", end=True))
    tsv = A("seventy")
    if t > tsv:
        Rv = 20 + 4 * pr(tsv + 0.3, A("ohm", 2, end=True))
        text(c, 120, 1420, f"R_70 = 20(1 + 0.004 × 50) = {Rv:.1f} Ω", 52, GREEN, tsv, tsv + 0.6)
        if t > A("ohm", 2, end=True): ring(c, 860, 1405, A("ohm", 2, end=True), GREEN)
s04.cam = cam_of((0, 1.1, 660), (lambda A: A("formula") - 0.3, 1.1, 660), (lambda A: A("formula") + 0.2, 1.06, 1000),
                 (lambda A: A("semiconductors") - 0.3, 1.06, 1000), (lambda A: A("semiconductors") + 0.3, 1.1, 660),
                 (lambda A: A("example") - 0.4, 1.06, 900), (lambda A: A("example") + 0.3, 1.08, 1250))

# ======================= 05 combinations & power =======================
def s05(c, A):
    t = Ctx.t
    tS = A("series")
    battery_v(c, 140, 380, 560, tS - 0.6, tS)
    stroke(c, [(140, 380), (140, 360), (290, 360)], tS, tS + 0.3); stroke(c, zig(290, 360, 450, 360), tS + 0.3, tS + 0.7)
    stroke(c, [(450, 360), (620, 360)], tS + 0.7, tS + 0.9); stroke(c, zig(620, 360, 780, 360), tS + 0.9, tS + 1.3)
    stroke(c, [(780, 360), (940, 360), (940, 580), (140, 580), (140, 560)], tS + 1.3, tS + 1.8)
    text(c, 370, 320, "R_1", 44, INK, tS + 0.5, tS + 0.9, "Caveat", align="center")
    text(c, 700, 320, "R_2", 44, INK, tS + 1.1, tS + 1.5, "Caveat", align="center")
    loopS = [(140, 380), (140, 360), (940, 360), (940, 580), (140, 580), (140, 560)]
    flow(c, loopS, A("current"), 150, 60, RED, 7, 0.9, A("parallel") + 4)
    text(c, 540, 470, "same I through both", 44, RED, A("same"), A("current", end=True), "Caveat", align="center")
    hl(c, 88, 615, 420, 80, A("r", 1), A("two", end=True))
    text(c, 100, 675, "R = R_1 + R_2", 62, BLUE, A("r", 1), A("two", end=True), pop=True)
    tP = A("parallel")
    stroke(c, [(140, 840), (260, 840)], tP, tP + 0.3)
    stroke(c, [(260, 760), (260, 920)], tP + 0.3, tP + 0.5); stroke(c, [(820, 760), (820, 920)], tP + 0.3, tP + 0.5)
    stroke(c, [(260, 760), (450, 760)], tP + 0.5, tP + 0.7); stroke(c, zig(450, 760, 630, 760), tP + 0.7, tP + 1.1); stroke(c, [(630, 760), (820, 760)], tP + 1.1, tP + 1.3)
    stroke(c, [(260, 920), (450, 920)], tP + 0.5, tP + 0.7); stroke(c, zig(450, 920, 630, 920), tP + 0.7, tP + 1.1); stroke(c, [(630, 920), (820, 920)], tP + 1.1, tP + 1.3)
    stroke(c, [(820, 840), (940, 840)], tP + 1.3, tP + 1.5)
    text(c, 540, 730, "R_1", 42, INK, tP + 0.9, tP + 1.2, "Caveat", align="center"); text(c, 540, 980, "R_2", 42, INK, tP + 0.9, tP + 1.2, "Caveat", align="center")
    t0 = tP + 1.5
    flow(c, [(140, 840), (260, 840)], t0, 150, 40, RED, 7, 0.9, A("power"), False)
    flow(c, [(260, 840), (260, 760), (820, 760), (820, 840)], t0 + 0.8, 110, 70, RED, 7, 0.9, A("power"), False)
    flow(c, [(260, 840), (260, 920), (820, 920), (820, 840)], t0 + 0.8, 110, 70, RED, 7, 0.9, A("power"), False)
    flow(c, [(820, 840), (940, 840)], t0 + 1.6, 150, 40, RED, 7, 0.9, A("power"), False)
    text(c, 880, 815, "same V", 40, RED, A("voltage"), A("voltage") + 0.6, "Caveat")
    hl(c, 88, 1015, 600, 80, A("one"), A("two", 2, end=True))
    text(c, 100, 1075, "1/R = 1/R_1 + 1/R_2", 62, BLUE, A("one"), A("two", 2, end=True), pop=True)
    text(c, 100, 1180, "P = VI = I²R = V²/R", 62, INK, A("power"), A("एक") - 0.3, pop=True)
    tb, ti = A("hundred"), A("इसे")
    a1 = pr(tb, tb + 0.4)
    bulb(c, 270, 1330, 1.0 if t > tb + 0.5 else 0.0, a1, 1.0)
    text(c, 270, 1450, "220 V", 40, INK, tb, tb + 0.3, "Caveat", align="center", pen=False)
    if t > tb + 0.6:
        readout(c, 190, 1510, "100 W", a1, ORANGE, 42)
    text(c, 420, 1300, "R = 220²/100 = 484 Ω", 44, INK, tb + 0.6, A("ohm", end=True))
    a2 = pr(ti, ti + 0.4)
    bulb(c, 780, 1330, 0.25 if t > ti + 0.4 else 0, a2, 1.0)
    text(c, 780, 1450, "110 V", 40, INK, ti, ti + 0.3, "Caveat", align="center", pen=False)
    if t > ti + 0.4:
        Pv = 100 - 75 * pr(ti + 0.6, A("watt", 2, end=True))
        readout(c, 700, 1510, f"{Pv:.0f} W", a2, ORANGE, 42)
    tv = A("voltage", 2)
    text(c, 420, 1380, "V ½ → P ¼", 56, RED, tv, A("चौथाई", end=True), pop=True)
s05.cam = cam_of((0, 1.1, 620), (lambda A: A("parallel") - 0.3, 1.1, 620), (lambda A: A("parallel") + 0.3, 1.1, 900),
                 (lambda A: A("power") - 0.3, 1.1, 900), (lambda A: A("power") + 0.3, 1.06, 1250))

# ======================= 06 EMF & internal resistance =======================
def s06(c, A):
    t = Ctx.t
    tc = 0.9
    battery_v(c, 200, 470, 620, tc, tc + 0.8)
    stroke(c, [(200, 470), (200, 430), (900, 430), (900, 520)], tc + 0.8, tc + 1.5)
    stroke(c, zig(900, 520, 900, 700, amp=24), tc + 1.5, tc + 2.0)
    stroke(c, [(900, 700), (900, 820), (200, 820), (200, 760)], tc + 2.0, tc + 2.6)
    text(c, 960, 625, "R", 54, INK, tc + 1.8, tc + 2.2, "Caveat")
    text(c, 280, 560, "ε", 60, RED, A("emf"), A("emf") + 0.6, "Caveat", pop=True)
    ti = A("internal")
    stroke(c, zig(200, 620, 200, 760, n=5, amp=18), ti - 0.6, ti + 0.2, INK, 5)
    text(c, 240, 710, "r", 54, RED, ti, ti + 0.4, "Caveat", pop=True)
    stroke(c, [(120, 450), (330, 450), (330, 790), (120, 790), (120, 450)], ti, ti + 0.9, GREY, 3, dash=[10, 9], amp=0)
    text(c, 120, 422, "cell", 38, GREY, ti + 0.5, ti + 0.9, pen=False)
    tcur, tch = A("current", 2), A("charging")
    loop = [(200, 470), (200, 430), (900, 430), (900, 820), (200, 820), (200, 760)]
    flow(c, loop, tcur, 140, 60, BLUE, 8, 0.9, tch - 0.3)
    if t > tch:
        flow(c, list(reversed(loop)), tch, 140, 60, PURPLE, 8, 0.9)
        text(c, 560, 395, "charging: current reversed", 40, PURPLE, tch, tch + 0.6, "Caveat", align="center")
    # heat on r while current flows
    if t > tcur:
        glow(c, 200, 690, 90, (1.0, 0.35, 0.2), 0.6 * pr(tcur, tcur + 1.0) * (0.75 + 0.25 * math.sin(t * 7)))
        text(c, 360, 795, "I r lost inside", 40, RED, A("i"), A("जाता", end=True), "Caveat")
    # voltmeter across terminals
    am = pr(A("voltage"), A("voltage") + 0.5)
    if am > 0:
        stroke(c, [(330, 480), (560, 480)], A("voltage"), A("voltage") + 0.3, GREY, 3, dash=[8, 6], amp=0, pen=False)
        stroke(c, [(330, 760), (560, 760), (560, 690)], A("voltage"), A("voltage") + 0.3, GREY, 3, dash=[8, 6], amp=0, pen=False)
        if t < tcur: V = 12.0
        elif t < tch: V = 12.0 - 1.0 * pr(A("terminal"), A("terminal") + 1.2)
        else: V = 11.0 + 2.0 * pr(tch + 0.3, A("plus", 2, end=True))
        meter(c, 600, 640, 80, (V - 11.5) / 1.5, am)
        readout(c, 520, 720, f"V = {V:.1f} V", am, RED if V < 11.95 else INK, 40)
    text(c, 100, 920, "ε = p.d. across the cell when no current flows", 38, GREY, A("voltage"), A("रहा", end=True))
    hl(c, 88, 1030, 440, 84, A("terminal"), A("current", 3) - 0.1)
    text(c, 100, 1095, "V = ε − Ir", 70, BLUE, A("terminal"), A("current", 3) - 0.1, pop=True)
    text(c, 560, 1095, "I = ε/(R + r)", 62, BLUE, A("current", 3), A("plus", end=True), pop=True)
    te = A("example")
    box(c, 90, 1160, 900, 250, te, te + 0.8, GREEN, 4)
    text(c, 120, 1230, "ε = 12 V, r = 0.5 Ω, R = 5.5 Ω", 46, INK, A("twelve"), A("ohm", 2, end=True))
    text(c, 120, 1305, "I = 12 / (5.5 + 0.5) = 2 A", 48, GREEN, A("current", 4), A("ampere", end=True), pop=True)
    text(c, 120, 1380, "V = 12 − 2 × 0.5 = 11 V", 48, GREEN, A("terminal", 2), A("volt", 2, end=True), pop=True)
    text(c, 100, 1490, "charging: V = ε + Ir", 56, PURPLE, tch, A("plus", 2, end=True), pop=True)
s06.cam = cam_of((0, 1.12, 640), (lambda A: A("terminal") - 0.3, 1.12, 640), (lambda A: A("terminal") + 0.3, 1.06, 1000),
                 (lambda A: A("charging") - 0.4, 1.06, 1000), (lambda A: A("charging"), 1.08, 900))

# ======================= 07 Kirchhoff =======================
def s07(c, A):
    t = Ctx.t
    tj = A("junction")
    dot(c, 280, 600, 12 * pr(tj, tj + 0.3), INK)
    arrow(c, 90, 600, 262, 600, tj, tj + 0.6, RED, 5)
    arrow(c, 295, 588, 430, 470, tj + 0.5, tj + 1.1, BLUE, 5)
    arrow(c, 295, 612, 430, 730, tj + 0.7, tj + 1.3, BLUE, 5)
    tw = A("जितना")
    flow(c, [(90, 600), (280, 600)], tw, 130, 38, RED, 8, 0.9, A("loop"), False)
    flow(c, [(280, 600), (430, 470)], tw + 1.0, 130, 60, BLUE, 8, 0.9, A("loop"), False)
    flow(c, [(280, 600), (430, 730)], tw + 1.0, 130, 90, BLUE, 8, 0.9, A("loop"), False)
    text(c, 110, 570, "5 A", 46, RED, tw, tw + 0.4, "Caveat", pop=True)
    text(c, 420, 450, "3 A", 46, BLUE, tw + 1.0, tw + 1.4, "Caveat", pop=True)
    text(c, 420, 785, "2 A", 46, BLUE, tw + 1.2, tw + 1.6, "Caveat", pop=True)
    text(c, 90, 860, "in = out:  5 = 3 + 2", 50, INK, A("उतना"), A("है", 2, end=True) + 0.8)
    hl(c, 78, 900, 380, 70, A("sum"), A("zero", end=True))
    text(c, 90, 955, "ΣI = 0", 60, BLUE, A("sum"), A("zero", end=True), pop=True)
    text(c, 90, 1020, "charge conserved", 40, GREY, A("charge"), A("conservation", end=True))
    tl = A("loop")
    battery_v(c, 600, 470, 760, tl, tl + 0.7, plus_top=True)
    stroke(c, [(600, 470), (600, 440), (680, 440)], tl + 0.6, tl + 0.8)
    stroke(c, zig(680, 440, 860, 440), tl + 0.8, tl + 1.2); stroke(c, [(860, 440), (960, 440), (960, 470)], tl + 1.2, tl + 1.4)
    battery_v(c, 960, 470, 760, tl + 1.4, tl + 2.0, plus_top=True)
    stroke(c, [(960, 760), (960, 790), (600, 790), (600, 760)], tl + 2.0, tl + 2.4)
    text(c, 640, 630, "10 V", 40, INK, tl + 0.4, tl + 0.8, "Caveat")
    text(c, 870, 630, "4 V", 40, INK, tl + 1.6, tl + 2.0, "Caveat", align="right")
    text(c, 770, 405, "3 Ω", 40, INK, tl + 1.0, tl + 1.3, "Caveat", align="center")
    # walker around the loop with running sum
    w0, w1 = A("closed"), A("energy") + 0.6
    loop = [(600, 760), (600, 440), (960, 440), (960, 790), (600, 790), (600, 760)]
    if w0 < t < A("example") + 6:
        p = pr(w0, w1)
        P, cum = wob(loop, 0)
        pos, L = path_at(loop, cum[-1] * min(p, 0.999))
        al = pr(w0, w0 + 0.3)
        if p < 1: dot(c, pos[0], pos[1], 15, ORANGE, al)
        segs = [(0.18, "+10"), (0.48, " − 6"), (0.75, " − 4")]
        s_ = "".join(v for th, v in segs if p >= th)
        if s_:
            done = p >= 0.98
            readout(c, 610, 865, s_ + (" = 0" if done else ""), al, GREEN if done else ORANGE, 44)
            if done: tick(c, 920, 850, w1 - 0.1)
    hl(c, 548, 900, 300, 70, A("sum", 2), A("zero", 2, end=True))
    text(c, 560, 955, "ΣΔV = 0", 60, BLUE, A("sum", 2), A("zero", 2, end=True), pop=True)
    text(c, 560, 1020, "energy conserved", 40, GREY, A("energy"), A("conservation", 2, end=True))
    text(c, 90, 1130, "across R (along I):  − IR", 52, INK, A("direction"), A("cell") - 0.1)
    text(c, 90, 1210, "cell from − to +:  + ε", 52, INK, A("cell"), A("example") - 0.3)
    te = A("example")
    box(c, 90, 1270, 900, 230, te, te + 0.8, GREEN, 4)
    text(c, 120, 1340, "10 V vs 4 V (opposing), total 3 Ω", 44, INK, A("ten"), A("ohm", end=True))
    text(c, 120, 1420, "10 − 4 − 3I = 0", 54, INK, A("ten", 2), A("zero", 3, end=True))
    text(c, 560, 1420, "⇒  I = 2 A", 56, GREEN, A("equals", 3), A("ampere", end=True), pop=True)
s07.cam = cam_of((0, 1.1, 650), (lambda A: A("direction") - 0.3, 1.1, 650), (lambda A: A("direction") + 0.3, 1.06, 1150))

# ======================= 08 Wheatstone =======================
def s08(c, A):
    t = Ctx.t
    Ax, Ay = 170, 650; Bx, By = 540, 430; Cx, Cy = 910, 650; Dx, Dy = 540, 870
    def arm(p, q, a, lab, lx, ly):
        dx, dy = q[0] - p[0], q[1] - p[1]
        stroke(c, [p, (p[0] + dx * 0.3, p[1] + dy * 0.3)], a, a + 0.3)
        stroke(c, zig(p[0] + dx * 0.3, p[1] + dy * 0.3, p[0] + dx * 0.7, p[1] + dy * 0.7, n=6, amp=18, lead=0.05), a + 0.3, a + 0.7)
        stroke(c, [(p[0] + dx * 0.7, p[1] + dy * 0.7), q], a + 0.7, a + 0.9)
        text(c, lx, ly, lab, 52, INK, a + 0.5, a + 0.9, "Caveat", align="center")
    arm((Ax, Ay), (Bx, By), A("p"), "P", 300, 500)
    arm((Bx, By), (Cx, Cy), A("q"), "Q", 790, 500)
    arm((Ax, Ay), (Dx, Dy), A("r"), "R", 300, 845)
    arm((Dx, Dy), (Cx, Cy), A("s"), "S", 790, 845)
    if t > A("चार"):
        for x, y in [(Ax, Ay), (Bx, By), (Cx, Cy), (Dx, Dy)]: dot(c, x, y, 9, INK)
    tg = A("galvanometer")
    stroke(c, [(Bx, By), (Bx, 580)], tg - 0.3, tg); stroke(c, [(Dx, 720), (Dx, Dy)], tg - 0.3, tg)
    stroke(c, [(Ax, Ay), (Ax, 980)], tg + 0.5, tg + 0.8); battery_h(c, 170, 910, 980, tg + 0.8, tg + 1.4)
    stroke(c, [(Cx, 980), (Cx, Cy)], tg + 1.4, tg + 1.7)
    # current flow through arms
    tf = tg + 1.8
    flow(c, [(Ax, Ay), (Bx, By), (Cx, Cy)], tf, 120, 70, RED, 7, 0.85, None, False)
    flow(c, [(Ax, Ay), (Dx, Dy), (Cx, Cy)], tf, 120, 70, RED, 7, 0.85, None, False)
    # galvanometer as a dial: deflects then settles to zero; later the example tunes S
    te, ts3 = A("example"), A("s", 3)
    if t < te: val = 0.8 * math.exp(-max(0, t - (tg + 0.6)) * 0.0) * (1 - pr(A("zero") - 0.6, A("zero") + 0.4)) * (1 if t > tg + 0.6 else 0) + 0.06 * math.sin(t * 9) * (1 - pr(A("zero"), A("zero") + 0.6)) * (1 if t > tg + 0.6 else 0)
    else:
        Sv = 10 + 20 * pr(A("s", 3), A("ohm", 4, end=True)) if t > A("p", 3) else 10
        val = (15 / Sv - 0.5) * 0.9
    meter(c, 540, 690, 70, val, pr(tg, tg + 0.4))
    text(c, 540, 600, "G", 46, INK, tg + 0.2, tg + 0.5, "Caveat", align="center")
    tz = A("zero")
    if tz < t < te:
        text(c, 640, 640, "I_g = 0", 46, RED, tz, tz + 0.5, "Caveat", pop=True)
        ring(c, 540, 690, tz + 0.4, GREEN, 90)
    if t > A("p", 3):
        Sv = 10 + 20 * pr(A("s", 3), A("ohm", 4, end=True))
        readout(c, 700, 920, f"S = {Sv:.0f} Ω", pr(A("p", 3), A("p", 3) + 0.4), GREEN if Sv > 29.5 else INK, 42)
        if Sv > 29.5: tick(c, 890, 905, A("ohm", 4, end=True))
    text(c, 100, 1080, "V_B = V_D  (same potential)", 48, INK, A("same"), A("potential", end=True))
    text(c, 100, 1150, "balanced bridge", 44, GREY, A("balanced"), A("bridge", 2, end=True))
    hl(c, 88, 1190, 440, 96, A("condition"), A("s", 2, end=True))
    text(c, 100, 1265, "P/Q = R/S", 84, BLUE, A("condition"), A("s", 2, end=True), pop=True)
    text(c, 100, 1350, "independent of cell emf and G's resistance", 40, GREY, A("balance", 2), A("नहीं", 2, end=True))
    box(c, 90, 1390, 900, 180, te, te + 0.8, GREEN, 4)
    text(c, 120, 1450, "P = 10 Ω, Q = 20 Ω, R = 15 Ω", 46, INK, A("p", 3), A("ohm", 3, end=True))
    text(c, 120, 1530, "S = QR/P = 20 × 15/10 = 30 Ω", 50, GREEN, ts3, A("ohm", 4, end=True), pop=True)
    text(c, 100, 1640, "metre bridge works on the same principle", 40, GREY, A("metre"), A("principle", end=True))
s08.cam = cam_of((0, 1.1, 690), (lambda A: A("condition") - 0.3, 1.1, 690), (lambda A: A("condition") + 0.3, 1.06, 1100),
                 (lambda A: A("example") - 0.3, 1.06, 1100), (lambda A: A("example") + 0.3, 1.08, 1000))

# ======================= 09 toolkit =======================
def s09(c, A):
    t = Ctx.t
    ox, oy = 170, 760
    E_, r = 12.0, 2.0
    Pf = lambda R: E_ * E_ * R / (R + r) ** 2
    X = lambda R: ox + R * 92; Y = lambda P: oy - P * 18
    tm = A("maximum")
    axes(c, ox, oy, 960, 400, tm, tm + 0.9, "R", "P")
    tj, tr = A("जब"), A("r", 2)
    curve(c, Pf, 0, 8.4, X, Y, tj, tr + 0.3, BLUE, 7)
    # tracer sweeps R and settles at the peak
    tt = A("twelve")
    if tj < t:
        if t < tr + 0.3: Rv = 8.4 * pr(tj, tr + 0.3)
        elif t < A("होती"): Rv = 8.4 - 6.4 * pr(tr + 0.3, A("होती"))
        else: Rv = 2.0
        al = pr(tj, tj + 0.3) * (1 - pr(A("wire") - 0.3, A("wire")))
        dot(c, X(Rv), Y(Pf(Rv)), 13, ORANGE, al)
        readout(c, 600, 470, f"R = {Rv:.1f} Ω   P = {Pf(Rv):.1f} W", al, ORANGE if abs(Rv - 2) > 0.05 else RED, 36)
    stroke(c, [(X(2), Y(18)), (X(2), oy)], tr, tr + 0.5, RED, 3, dash=[10, 8], amp=0)
    text(c, X(2), oy + 50, "R = r", 42, RED, tr, tr + 0.5, "Caveat", align="center", pop=True)
    if t > tr: dot(c, X(2), Y(18), 11, RED)
    ring(c, X(2), Y(18), A("होती"), RED, 80)
    text(c, 470, 640, "P_max = ε²/4r", 60, BLUE, A("होती"), A("r", 3, end=True), pop=True)
    text(c, 100, 900, "12 V, 2 Ω cell → P_max = 144/8 = 18 W", 46, GREEN, tt, A("watt", end=True), pop=True)
    # wire cut into 4 and bundled
    tw, tb = A("wire"), A("bundle")
    stroke(c, [(140, 1010), (940, 1010)], tw, tw + 0.6, ORANGE, 10, amp=0.5) if t < tw + 1.4 else None
    if t >= tw + 1.4:
        cut = pr(tw + 1.4, tb - 0.2); bun = pr(tb - 0.2, tb + 0.8)
        for i in range(4):
            x0 = 140 + i * 200 + 12 * cut * (i - 1.5)
            xs = x0 + (390 - x0) * bun; ys = 1010 + (1060 + i * 18 - 1010) * bun
            c.new_path(); c.move_to(xs + 8, ys); c.line_to(xs + 192 - 8, ys)
            c.set_source_rgb(*ORANGE); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        if cut > 0 and bun < 1: text(c, 540, 975, "cut into n parts", 38, GREY, tw + 1.4, tw + 1.8, "Caveat", align="center", pen=False)
    text(c, 640, 1100, "n parts, bundled", 38, GREY, tb + 0.3, tb + 0.7, pen=False)
    hl(c, 88, 1150, 360, 86, A("r", 4), A("square", 2, end=True))
    text(c, 100, 1215, "R′ = R/n²", 66, BLUE, A("r", 4), A("square", 2, end=True), pop=True)
    ts = A("same")
    text(c, 160, 1330, "same-potential points: join or split freely", 44, INK, ts, A("बदलता", end=True))
    tick(c, 95, 1315, A("बदलता", end=True))
    ti, ti2 = A("ideal"), A("ideal", 2)
    for (cy_, lab, t0, t1, s_, v) in [(1440, "A", ti, A("zero", end=True), "ideal ammeter: 0 Ω", 0.0), (1545, "V", ti2, A("infinite", end=True), "ideal voltmeter: ∞", 1.0)]:
        p = pr(t0, t0 + 0.5)
        if p > 0:
            c.new_path(); c.set_source_rgba(*INK, p); c.set_line_width(5); c.arc(160, cy_, 42, 0, 6.283); c.stroke()
            text(c, 160, cy_ + 17, lab, 50, INK, -1, -1, "Caveat", align="center", alpha=p, pen=False)
        text(c, 230, cy_ + 16, s_, 48, INK, t0, t1, pop=True)
s09.cam = cam_of((0, 1, 960), (lambda A: A("maximum"), 1, 960), (lambda A: A("maximum") + 0.7, 1.12, 640),
                 (lambda A: A("wire") - 0.3, 1.12, 640), (lambda A: A("wire") + 0.3, 1.06, 1200))

SCENES = [s01, s02, s03, s04, s05, s06, s07, s08, s09]

if __name__ == "__main__":
    idx = int(sys.argv[1]) - 1; mode = sys.argv[2]
    run(idx, SCENES[idx], mode, sys.argv[3:])
