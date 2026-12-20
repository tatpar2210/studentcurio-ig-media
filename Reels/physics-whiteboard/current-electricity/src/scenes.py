from engine import *

def s01(c, A):  # drift velocity
    t = Ctx.t
    stroke(c, [(150, 420), (930, 420), (930, 600), (150, 600), (150, 420)], 1.0, 2.6, INK, 6)
    text(c, 150, 395, "metal wire", 38, GREY, 1.6, 2.2, pen=False)
    rs = np.random.RandomState(5); base = rs.rand(16, 2) * [740, 140] + [170, 440]; ph = rs.rand(16, 2) * 6.28
    tf = A("battery"); td = A("drift")
    if t > 2.2:
        a = pr(2.2, 2.8)
        for i, (bx, by) in enumerate(base):
            jx = 26 * math.sin(t * 3.1 + ph[i, 0]) + 14 * math.sin(t * 7.3 + ph[i, 1])
            jy = 16 * math.sin(t * 2.7 + ph[i, 1]) + 8 * math.sin(t * 6.1 + ph[i, 0])
            drift = 70 * max(0.0, t - td) if t > td else 0
            x = 170 + ((bx - 170 - drift) % 740)
            dot(c, x + jx * 0.6, min(588, max(432, by + jy)), 10, BLUE, a)
    text(c, 540, 690, "random motion → net current = 0", 46, INK, A("net"), A("zero", end=True), align="center")
    arrow(c, 300, 760, 780, 760, tf, tf + 0.9, RED, 6)
    text(c, 800, 772, "E", 52, RED, tf + 0.6, tf + 1.0, "Caveat")
    arrow(c, 760, 840, 420, 840, td, td + 0.8, BLUE, 6)
    text(c, 300, 852, "v_d", 52, BLUE, td + 0.4, td + 0.9, "Caveat")
    text(c, 120, 960, "τ = average time between collisions", 44, GREY, A("relaxation"), A("tau", end=True))
    hl(c, 108, 1010, 560, 84, A("v"), A("m", end=True))
    text(c, 120, 1075, "v_d = eEτ/m", 72, BLUE, A("velocity"), A("m", end=True))
    ta = A("area")
    c.save(); p = pr(ta, ta + 0.6)
    if p > 0:
        c.new_path(); c.set_source_rgba(*ORANGE, 0.9); c.set_line_width(5); c.save(); c.translate(820, 510); c.scale(28, 90)
        c.arc(0, 0, 1, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p); c.restore(); c.stroke()
    c.restore()
    text(c, 860, 400, "A", 50, ORANGE, ta + 0.3, ta + 0.6, "Caveat")
    hl(c, 108, 1125, 520, 84, A("current", 2), A("d", 2, end=True))
    text(c, 120, 1190, "I = neAv_d", 72, BLUE, A("current", 2), A("d", 2, end=True))
    text(c, 120, 1275, "v_d ≈ 10^{−4} m/s (very slow!)", 50, INK, A("drift", 3), A("second", end=True))
    text(c, 120, 1345, "but the field spreads at ≈ speed of light", 44, RED, A("bulb"), A("speed", end=True))
    text(c, 120, 1405, "→ bulb glows instantly", 44, RED, A("speed"), A("फैल", end=True))
    tc = A("copper")
    box(c, 100, 1440, 880, 120, tc, tc + 0.8, GREEN, 4)
    text(c, 130, 1492, "1.5 A, copper, A = 1 mm², n = 8.5 × 10^{28}", 38, INK, tc + 0.3, A("ampere", end=True))
    text(c, 130, 1542, "v_d = 1.1 × 10^{−4} m/s", 42, GREEN, A("one", 2), A("second", 2, end=True))

def s02(c, A):  # mobility, ohm, resistivity
    text(c, 100, 420, "μ = v_d / E = eτ/m", 70, BLUE, A("mu"), A("m", end=True))
    text(c, 840, 420, "mobility", 40, GREY, A("mobility"), A("mobility") + 0.6, pen=False)
    text(c, 100, 540, "I = neAv_d", 56, INK, A("v", 2), A("रखो", end=True))
    text(c, 470, 540, "+  E = V/l", 56, INK, A("e", 4) - 0.1, A("l", end=True))
    arrow(c, 300, 575, 300, 650, A("l", end=True), A("मिलता"), GREY, 5)
    hl(c, 88, 670, 420, 92, A("v", 5), A("r", end=True))
    text(c, 100, 742, "V = I R", 84, BLUE, A("v", 5), A("r", end=True))
    text(c, 540, 738, "Ohm's law", 56, RED, A("ohm's"), A("law", end=True), "Caveat")
    text(c, 100, 880, "R = ρ l / A", 66, INK, A("r", 2), A("a", 1, end=True) if False else A("resistivity") - 0.2)
    text(c, 100, 980, "ρ = m / (ne²τ)", 66, INK, A("resistivity"), A("tau", 2, end=True))
    text(c, 100, 1070, "ρ depends on material & temperature,", 44, GREY, A("rho", 3), A("depend", end=True))
    text(c, 100, 1130, "not on the wire's shape", 44, GREY, A("wire"), A("नहीं", end=True))
    ts = A("stretch"); te = A("double")
    p = pr(ts, te)
    L0, L1 = 260, 520; h0, h1 = 44, 22
    L = L0 + (L1 - L0) * p; h = h0 + (h1 - h0) * p
    if Ctx.t > A("trick") - 0.2:
        a = pr(A("trick") - 0.2, A("trick") + 0.3)
        c.rectangle(140, 1260 - h / 2, L, h); c.set_source_rgba(0.85, 0.55, 0.25, 0.85 * a); c.fill_preserve()
        c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
    text(c, 140, 1340, "l → n l   ⇒   R′ = n² R", 54, INK, A("n", 3), A("times", 2, end=True))
    hl(c, 128, 1400, 560, 80, A("double"), A("resistance", 2, end=True))
    text(c, 140, 1460, "2× length → R′ = 4R", 60, RED, A("double"), A("resistance", 2, end=True))

def s03(c, A):  # V–I characteristics
    ox, oy = 470, 820
    X = lambda v: ox + v * 95; Y = lambda i: oy - i * 85
    ta = A("v")
    axes(c, ox, oy, 960, 390, ta, ta + 1.0, "V", "I", xneg=120, yneg=1100)
    curve(c, lambda v: 0.9 * v, -3.4, 5.0, X, Y, A("straight"), A("origin", end=True), BLUE, 7)
    text(c, 905, 455, "ohmic", 44, BLUE, A("origin"), A("origin") + 0.5, "Caveat", align="right")
    text(c, 120, 1175, "ohmic: slope of I–V = 1/R", 50, BLUE, A("slope"), A("r", end=True))
    curve(c, lambda v: math.copysign(1.55 * abs(v) ** 0.55, v), -3.4, 5.0, X, Y, A("filament"), A("मुड़", end=True), ORANGE, 7)
    text(c, 960, 590, "filament bulb", 42, ORANGE, A("मुड़"), A("मुड़") + 0.6, "Caveat", align="right")
    curve(c, lambda v: 0.0 if v < 0.6 else min(5.0, 0.18 * (math.exp(2.6 * (v - 0.6)) - 1)), -3.4, 2.0, X, Y, A("diode"), A("चलता", end=True), GREEN, 7)
    text(c, 690, 420, "diode", 44, GREEN, A("चलता"), A("चलता") + 0.5, "Caveat")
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
    stroke(c, [(gx(1.5), gy(gaas(1.5)) - 18), (gx(2.4), gy(gaas(2.4)) - 18)], tn - 0.6, tn, RED, 4, dash=[8, 8], amp=0)
    text(c, 560, 1320, "current falls as V rises", 42, RED, tn - 0.8, tn + 0.4)
    text(c, 560, 1375, "(negative resistance)", 38, RED, tn, tn + 0.6, pen=False)
    text(c, 120, 1540, "straight line = ohmic", 48, BLUE, A("straight", 2), A("ohmic", 2, end=True))
    text(c, 120, 1610, "anything else = non-ohmic", 48, INK, A("बाकी"), A("non-ohmic", end=True))

def s04(c, A):  # resistivity & temperature
    ox, oy = 170, 860
    X = lambda T: ox + T * 7.2; Y = lambda r: oy - r * 4.2
    axes(c, ox, oy, 960, 420, A("temperature"), A("होगा", end=True), "T", "ρ")
    curve(c, lambda T: 20 + 0.55 * T, 0, 105, X, Y, A("metals"), A("बढ़ती", end=True), BLUE, 7)
    text(c, 950, 535, "metal", 46, BLUE, A("बढ़ती") - 0.3, A("बढ़ती") + 0.2, "Caveat", align="right")
    text(c, 100, 960, "ions vibrate ↑ → collisions ↑ → τ ↓ → ρ ↑", 42, INK, A("ions"), A("बढ़ती", end=True))
    hl(c, 88, 1015, 760, 86, A("formula"), A("zero", 2, end=True))
    text(c, 100, 1080, "ρ_T = ρ_0 [1 + α(T − T_0)]", 64, BLUE, A("formula"), A("zero", 2, end=True))
    curve(c, lambda T: 12 + 70 * math.exp(-T / 28), 0, 105, X, Y, A("semiconductors"), A("घटती", end=True), RED, 7)
    text(c, 950, 790, "semiconductor", 44, RED, A("घटती") - 0.3, A("घटती") + 0.3, "Caveat", align="right")
    curve(c, lambda T: 45 + 0.03 * T, 0, 105, X, Y, A("nichrome"), A("छोटा", end=True), GREEN, 7)
    text(c, 950, 650, "alloys (nichrome, manganin)", 40, GREEN, A("छोटा") - 0.3, A("छोटा") + 0.4, "Caveat", align="right")
    text(c, 100, 1190, "metals α > 0 · semiconductors α < 0 · alloys α ≈ 0", 38, GREY, A("alloys"), A("होता", 2, end=True))
    te = A("example")
    box(c, 90, 1250, 900, 210, te, te + 0.8, GREEN, 4)
    text(c, 120, 1320, "R = 20 Ω at 20 °C, α = 4 × 10^{−3} /°C", 44, INK, A("twenty"), A("three", end=True))
    text(c, 120, 1410, "R_70 = 20(1 + 0.004 × 50) = 24 Ω", 52, GREEN, A("seventy"), A("ohm", 2, end=True))

def s05(c, A):  # series, parallel, power
    tS = A("series")
    stroke(c, [(140, 450), (290, 450)], tS, tS + 0.4); stroke(c, zig(290, 450, 450, 450), tS + 0.4, tS + 0.9)
    stroke(c, [(450, 450), (620, 450)], tS + 0.9, tS + 1.2); stroke(c, zig(620, 450, 780, 450), tS + 1.2, tS + 1.7)
    stroke(c, [(780, 450), (940, 450)], tS + 1.7, tS + 2.0)
    text(c, 370, 405, "R_1", 44, INK, tS + 0.6, tS + 1.0, "Caveat", align="center")
    text(c, 700, 405, "R_2", 44, INK, tS + 1.4, tS + 1.8, "Caveat", align="center")
    arrow(c, 160, 495, 260, 495, A("current"), A("current") + 0.5, RED, 5); text(c, 270, 510, "I", 42, RED, A("current"), A("current") + 0.5, "Caveat")
    arrow(c, 820, 495, 920, 495, A("current") + 0.2, A("current") + 0.7, RED, 5)
    hl(c, 88, 540, 420, 80, A("r", 1), A("two", end=True))
    text(c, 100, 600, "R = R_1 + R_2", 62, BLUE, A("r", 1), A("two", end=True))
    tP = A("parallel")
    stroke(c, [(140, 760), (260, 760)], tP, tP + 0.3)
    stroke(c, [(260, 680), (260, 840)], tP + 0.3, tP + 0.5); stroke(c, [(820, 680), (820, 840)], tP + 0.3, tP + 0.5)
    stroke(c, [(260, 680), (450, 680)], tP + 0.5, tP + 0.7); stroke(c, zig(450, 680, 630, 680), tP + 0.7, tP + 1.1); stroke(c, [(630, 680), (820, 680)], tP + 1.1, tP + 1.3)
    stroke(c, [(260, 840), (450, 840)], tP + 0.5, tP + 0.7); stroke(c, zig(450, 840, 630, 840), tP + 0.7, tP + 1.1); stroke(c, [(630, 840), (820, 840)], tP + 1.1, tP + 1.3)
    stroke(c, [(820, 760), (940, 760)], tP + 1.3, tP + 1.5)
    text(c, 540, 650, "R_1", 42, INK, tP + 0.9, tP + 1.2, "Caveat", align="center"); text(c, 540, 900, "R_2", 42, INK, tP + 0.9, tP + 1.2, "Caveat", align="center")
    text(c, 880, 730, "same V", 40, RED, A("voltage"), A("voltage") + 0.6, "Caveat")
    hl(c, 88, 940, 600, 80, A("one"), A("two", 2, end=True))
    text(c, 100, 1000, "1/R = 1/R_1 + 1/R_2", 62, BLUE, A("one"), A("two", 2, end=True))
    text(c, 100, 1120, "P = VI = I²R = V²/R", 62, INK, A("power"), A("r", 9, end=True) if False else A("एक") - 0.3)
    tb = A("hundred")
    box(c, 90, 1180, 900, 290, tb, tb + 0.8, GREEN, 4)
    text(c, 120, 1250, "100 W, 220 V bulb: R = 220²/100 = 484 Ω", 42, INK, tb, A("ohm", end=True))
    text(c, 120, 1330, "on 110 V: P = 110²/484 = 25 W", 50, GREEN, A("इसे"), A("watt", 2, end=True))
    text(c, 120, 1420, "V halved → P becomes ¼", 50, RED, A("voltage", 2), A("चौथाई", end=True))

def s06(c, A):  # emf & internal resistance
    tc = 0.9
    # loop: left side x=200 cell, right side x=900 resistor R
    battery_v(c, 200, 470, 620, tc, tc + 0.8)
    stroke(c, [(200, 470), (200, 430), (900, 430), (900, 520)], tc + 0.8, tc + 1.5)
    stroke(c, zig(900, 520, 900, 700, amp=24), tc + 1.5, tc + 2.0)
    stroke(c, [(900, 700), (900, 820), (200, 820), (200, 760)], tc + 2.0, tc + 2.6)
    text(c, 960, 625, "R", 54, INK, tc + 1.8, tc + 2.2, "Caveat")
    text(c, 280, 560, "ε", 60, RED, A("emf"), A("epsilon") if False else A("emf") + 0.6, "Caveat")
    ti = A("internal")
    stroke(c, zig(200, 620, 200, 760, n=5, amp=18), ti - 0.6, ti + 0.2, INK, 5)
    text(c, 240, 710, "r", 54, RED, ti, ti + 0.4, "Caveat")
    stroke(c, [(120, 450), (330, 450), (330, 790), (120, 790), (120, 450)], ti, ti + 0.9, GREY, 3, dash=[10, 9], amp=0)
    text(c, 120, 422, "cell", 38, GREY, ti + 0.5, ti + 0.9, pen=False)
    tcur = A("current", 2)
    arrow(c, 420, 395, 640, 395, tcur, tcur + 0.6, RED, 5); text(c, 660, 405, "I", 46, RED, tcur + 0.3, tcur + 0.6, "Caveat")
    text(c, 100, 920, "ε = p.d. across the cell when no current flows", 38, GREY, A("voltage"), A("रहा", end=True))
    text(c, 100, 990, "inside the cell: Ir is lost", 44, INK, A("i"), A("जाता", end=True))
    hl(c, 88, 1030, 440, 84, A("terminal"), A("r", 3, end=True) if False else A("और", 1) if False else A("current", 3) - 0.1)
    text(c, 100, 1095, "V = ε − Ir", 70, BLUE, A("terminal"), A("current", 3) - 0.1)
    text(c, 560, 1095, "I = ε/(R + r)", 62, BLUE, A("current", 3), A("plus", end=True))
    te = A("example")
    box(c, 90, 1160, 900, 250, te, te + 0.8, GREEN, 4)
    text(c, 120, 1230, "ε = 12 V, r = 0.5 Ω, R = 5.5 Ω", 46, INK, A("twelve"), A("ohm", 2, end=True))
    text(c, 120, 1305, "I = 12 / (5.5 + 0.5) = 2 A", 48, GREEN, A("current", 4), A("ampere", end=True))
    text(c, 120, 1380, "V = 12 − 2 × 0.5 = 11 V", 48, GREEN, A("terminal", 2), A("volt", 2, end=True))
    text(c, 100, 1490, "charging: V = ε + Ir", 56, RED, A("charging"), A("r", 99) if False else A("plus", 2, end=True))

def s07(c, A):  # kirchhoff
    tj = A("junction")
    dot(c, 280, 600, 12 * pr(tj, tj + 0.3), INK)
    arrow(c, 90, 600, 262, 600, tj, tj + 0.6, RED, 5); text(c, 120, 580, "I_1", 46, RED, tj + 0.3, tj + 0.6, "Caveat")
    arrow(c, 295, 588, 430, 470, tj + 0.5, tj + 1.1, BLUE, 5); text(c, 420, 450, "I_2", 46, BLUE, tj + 0.8, tj + 1.1, "Caveat")
    arrow(c, 295, 612, 430, 730, tj + 0.7, tj + 1.3, BLUE, 5); text(c, 420, 780, "I_3", 46, BLUE, tj + 1.0, tj + 1.3, "Caveat")
    text(c, 90, 860, "I_1 = I_2 + I_3", 52, INK, A("जितना"), A("है", 2, end=True) + 0.8)
    hl(c, 78, 900, 380, 70, A("sum"), A("zero", end=True))
    text(c, 90, 955, "ΣI = 0", 60, BLUE, A("sum"), A("zero", end=True))
    text(c, 90, 1020, "charge conserved", 40, GREY, A("charge"), A("conservation", end=True))
    tl = A("loop")
    battery_v(c, 600, 470, 760, tl, tl + 0.7, plus_top=True)
    stroke(c, [(600, 470), (600, 440), (680, 440)], tl + 0.6, tl + 0.8)
    stroke(c, zig(680, 440, 860, 440), tl + 0.8, tl + 1.2); stroke(c, [(860, 440), (960, 440), (960, 470)], tl + 1.2, tl + 1.4)
    battery_v(c, 960, 470, 760, tl + 1.4, tl + 2.0, plus_top=True)
    stroke(c, [(960, 760), (960, 790), (600, 790), (600, 760)], tl + 2.0, tl + 2.4)
    text(c, 520, 625, "10 V", 40, INK, tl + 0.4, tl + 0.8, "Caveat", align="right") if False else None
    text(c, 640, 630, "10 V", 40, INK, tl + 0.4, tl + 0.8, "Caveat")
    text(c, 870, 630, "4 V", 40, INK, tl + 1.6, tl + 2.0, "Caveat", align="right")
    text(c, 770, 405, "3 Ω", 40, INK, tl + 1.0, tl + 1.3, "Caveat", align="center")
    hl(c, 548, 900, 300, 70, A("sum", 2), A("zero", 2, end=True))
    text(c, 560, 955, "ΣΔV = 0", 60, BLUE, A("sum", 2), A("zero", 2, end=True))
    text(c, 560, 1020, "energy conserved", 40, GREY, A("energy"), A("conservation", 2, end=True))
    text(c, 90, 1130, "across R (along I):  − IR", 52, INK, A("direction"), A("r", end=True) if False else A("और", 1) if False else A("cell") - 0.1)
    text(c, 90, 1210, "cell from − to +:  + ε", 52, INK, A("cell"), A("e", 99) if False else A("example") - 0.3)
    te = A("example")
    box(c, 90, 1270, 900, 230, te, te + 0.8, GREEN, 4)
    text(c, 120, 1340, "10 V vs 4 V (opposing), total 3 Ω", 44, INK, A("ten"), A("ohm", end=True))
    text(c, 120, 1420, "10 − 4 − 3I = 0", 54, INK, A("ten", 2), A("zero", 3, end=True))
    text(c, 560, 1420, "⇒  I = 2 A", 56, GREEN, A("equals", 3), A("ampere", end=True))

def s08(c, A):  # wheatstone
    Ax, Ay = 170, 650; Bx, By = 540, 430; Cx, Cy = 910, 650; Dx, Dy = 540, 870
    t0 = A("चार")
    def arm(p, q, a, lab, lx, ly):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        dx, dy = q[0] - p[0], q[1] - p[1]
        stroke(c, [p, (p[0] + dx * 0.3, p[1] + dy * 0.3)], a, a + 0.3)
        stroke(c, zig(p[0] + dx * 0.3, p[1] + dy * 0.3, p[0] + dx * 0.7, p[1] + dy * 0.7, n=6, amp=18, lead=0.05), a + 0.3, a + 0.7)
        stroke(c, [(p[0] + dx * 0.7, p[1] + dy * 0.7), q], a + 0.7, a + 0.9)
        text(c, lx, ly, lab, 52, INK, a + 0.5, a + 0.9, "Caveat", align="center")
    arm((Ax, Ay), (Bx, By), A("p"), "P", 300, 500)
    arm((Bx, By), (Cx, Cy), A("q"), "Q", 790, 500)
    arm((Ax, Ay), (Dx, Dy), A("r"), "R", 300, 845)
    arm((Dx, Dy), (Cx, Cy), A("s"), "S", 790, 845)
    for (x, y), lab in [((Ax, Ay), "A"), ((Bx, By), "B"), ((Cx, Cy), "C"), ((Dx, Dy), "D")]:
        if Ctx.t > t0: dot(c, x, y, 9, INK)
    tg = A("galvanometer")
    stroke(c, [(Bx, By), (Bx, 600)], tg - 0.3, tg); stroke(c, [(Dx, 700), (Dx, Dy)], tg - 0.3, tg)
    p = pr(tg, tg + 0.5)
    if p > 0:
        c.new_path(); c.set_source_rgba(*INK, 1); c.set_line_width(5); c.arc(540, 650, 50, -math.pi / 2, -math.pi / 2 + 6.283 * p); c.stroke()
    text(c, 540, 668, "G", 50, INK, tg + 0.3, tg + 0.6, "Caveat", align="center")
    stroke(c, [(Ax, Ay), (Ax, 960)], tg + 0.5, tg + 0.8); battery_h(c, 170, 910, 960, tg + 0.8, tg + 1.4)
    stroke(c, [(Cx, 960), (Cx, Cy)], tg + 1.4, tg + 1.7)
    tz = A("zero")
    text(c, 620, 610, "I_g = 0", 44, RED, tz, tz + 0.6, "Caveat")
    text(c, 100, 1060, "V_B = V_D  (same potential)", 48, INK, A("same"), A("potential", end=True))
    text(c, 100, 1130, "balanced bridge", 44, GREY, A("balanced"), A("bridge", 2, end=True))
    hl(c, 88, 1170, 440, 96, A("condition"), A("s", 2, end=True))
    text(c, 100, 1245, "P/Q = R/S", 84, BLUE, A("condition"), A("s", 2, end=True))
    text(c, 100, 1335, "independent of cell emf and G's resistance", 40, GREY, A("balance", 2), A("नहीं", 2, end=True))
    te = A("example")
    box(c, 90, 1380, 900, 190, te, te + 0.8, GREEN, 4)
    text(c, 120, 1445, "P = 10 Ω, Q = 20 Ω, R = 15 Ω", 46, INK, A("p", 3), A("ohm", 3, end=True))
    text(c, 120, 1525, "S = QR/P = 20 × 15/10 = 30 Ω", 50, GREEN, A("s", 3), A("ohm", 4, end=True))
    text(c, 100, 1640, "metre bridge works on the same principle", 40, GREY, A("metre"), A("है", 99) if False else A("principle", end=True))

def s09(c, A):  # toolkit
    ox, oy = 170, 760
    E_, r = 12.0, 2.0
    Pf = lambda R: E_ * E_ * R / (R + r) ** 2
    X = lambda R: ox + R * 92; Y = lambda P: oy - P * 18
    tm = A("maximum")
    axes(c, ox, oy, 960, 400, tm, tm + 0.9, "R", "P")
    curve(c, Pf, 0, 8.4, X, Y, A("जब"), A("r", 2, end=True), BLUE, 7)
    tr = A("r", 2)
    stroke(c, [(X(2), Y(18)), (X(2), oy)], tr, tr + 0.5, RED, 3, dash=[10, 8], amp=0)
    text(c, X(2), oy + 50, "R = r", 42, RED, tr, tr + 0.5, "Caveat", align="center")
    if Ctx.t > tr: dot(c, X(2), Y(18), 11, RED)
    text(c, 470, 640, "P_max = ε²/4r", 60, BLUE, A("होती"), A("r", 3, end=True))
    tt = A("twelve")
    text(c, 100, 900, "12 V, 2 Ω cell → P_max = 144/8 = 18 W", 46, GREEN, tt, A("watt", end=True))
    tw = A("wire")
    stroke(c, [(140, 1010), (940, 1010)], tw, tw + 0.6, ORANGE, 10, amp=0.5)
    tb = A("bundle")
    for i in range(4):
        x0 = 140 + i * 200
        if Ctx.t > tb - 0.4:
            a = pr(tb - 0.4, tb + 0.4)
            if i < 3: c.new_path(); c.set_source_rgba(0.96, 0.965, 0.975, a); c.rectangle(x0 + 188, 995, 24, 30); c.fill()
        stroke(c, [(360, 1070 + i * 16), (640, 1070 + i * 16)], tb, tb + 0.5, ORANGE, 10, amp=0.3, pen=(i == 0))
    text(c, 700, 1110, "n parts, bundled", 38, GREY, tb + 0.3, tb + 0.7, pen=False)
    hl(c, 88, 1150, 360, 86, A("r", 4), A("square", 2, end=True))
    text(c, 100, 1215, "R′ = R/n²", 66, BLUE, A("r", 4), A("square", 2, end=True))
    text(c, 100, 1330, "same-potential points: join or split freely", 44, INK, A("same"), A("बदलता", end=True))
    ti = A("ideal"); ti2 = A("ideal", 2)
    for (cy_, lab, t0, t1, s_) in [(1440, "A", ti, A("zero", end=True), "ideal ammeter: 0 Ω"), (1545, "V", ti2, A("infinite", end=True), "ideal voltmeter: ∞")]:
        p = pr(t0, t0 + 0.5)
        if p > 0:
            c.new_path(); c.set_source_rgba(*INK, p); c.set_line_width(5); c.arc(160, cy_, 42, 0, 6.283); c.stroke()
            text(c, 160, cy_ + 17, lab, 50, INK, -1, -1, "Caveat", align="center", alpha=p, pen=False)
        text(c, 230, cy_ + 16, s_, 48, INK, t0, t1)

SCENES = [s01, s02, s03, s04, s05, s06, s07, s08, s09]

if __name__ == "__main__":
    idx = int(sys.argv[1]) - 1; mode = sys.argv[2]
    run(idx, SCENES[idx], mode, sys.argv[3:])
