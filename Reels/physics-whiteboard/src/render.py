import cairocffi as cairo, numpy as np, math, subprocess, sys
from fontTools.ttLib import TTFont

W, H, FPS = 1080, 1920, 30
SPEED = 1.2                      # voiceover is sped up by this factor
END_ORIG = 56.5
DY = 40                  # last moment, in original-audio seconds
DUR = END_ORIG / SPEED

INK = (0.16, 0.16, 0.20); BLUE = (0.16, 0.40, 0.84); RED = (0.88, 0.25, 0.27)
GREEN = (0.10, 0.58, 0.36); GREY = (0.55, 0.55, 0.60); HL = (1.0, 0.86, 0.25)

# ---------- fonts with per-glyph fallback ----------
def fc_file(fam, bold=False):
    q = fam + (":bold" if bold else "")
    return subprocess.check_output(["fc-match", "-f", "%{file}", q]).decode()
CMAPS = {}
for fam in ["Caveat", "Kalam", "Comic Relief", "DejaVu Sans"]:
    CMAPS[fam] = set(TTFont(fc_file(fam)).getBestCmap().keys())
FALLBACK = ["Comic Relief", "DejaVu Sans"]

def set_font(ctx, fam, size, bold):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def runs_layout(ctx, runs, fam, size, bold):
    """runs: list of (text, style) style n|sub|sup -> list of glyph pieces (txt, fam, size, dx, dy)"""
    out, x = [], 0.0
    for txt, st in runs:
        sz = size * (0.62 if st != "n" else 1.0)
        dy = size * 0.22 if st == "sub" else (-size * 0.42 if st == "sup" else 0)
        # split into chunks by font
        chunk, cfam = "", None
        def flush():
            nonlocal x, chunk
            if not chunk: return
            set_font(ctx, cfam, sz, bold)
            adv = ctx.text_extents(chunk)[4]
            out.append((chunk, cfam, sz, x, dy))
            x += adv
            chunk = ""
        for ch in txt:
            f = fam if ord(ch) in CMAPS[fam] or ch == " " else next(
                (g for g in FALLBACK if ord(ch) in CMAPS[g]), FALLBACK[-1])
            if f != cfam:
                flush(); cfam = f
            chunk += ch
        flush()
    return out, x

class Tip:  # where the marker currently is
    pos = None

def text(ctx, x, y, runs, size, color, p=1.0, fam="Kalam", bold=False, align="left", alpha=1.0, pen=True):
    if p <= 0 or alpha <= 0: return 0
    if isinstance(runs, str): runs = [(runs, "n")]
    pieces, w = runs_layout(ctx, runs, fam, size, bold)
    if align == "center": x -= w / 2
    elif align == "right": x -= w
    ctx.save()
    if p >= 1 and alpha >= 1:
        ctx.set_source_rgb(*color)
        for t, f, sz, dx, dy in pieces:
            set_font(ctx, f, sz, bold)
            ctx.move_to(x + dx, y + dy); ctx.show_text(t)
        ctx.restore(); return w
    ctx.rectangle(x - 30, y - size * 1.4, w + 60, size * 2.1); ctx.clip()
    ctx.push_group()
    ctx.set_source_rgb(*color)
    for t, f, sz, dx, dy in pieces:
        set_font(ctx, f, sz, bold)
        ctx.move_to(x + dx, y + dy); ctx.show_text(t)
    pat = ctx.pop_group()
    ctx.set_source(pat)
    if p >= 1:
        ctx.paint_with_alpha(alpha)
    else:
        xr = x - 10 + (w + 20) * p
        g = cairo.LinearGradient(xr - 36, 0, xr, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, alpha); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.mask(g)
        if pen: Tip.pos = (xr - 10, y - size * 0.25)
    ctx.restore()
    return w

# ---------- hand-drawn strokes ----------
def wob_path(pts, step=5.0, amp=1.1, seed=0):
    pts = np.array(pts, float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(L / step))
        for i in range(1, n + 1): out.append(a + (b - a) * i / n)
    out = np.array(out)
    d = np.diff(out, axis=0); seg = np.linalg.norm(d, axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    if amp > 0 and len(out) > 2:
        nrm = np.zeros_like(out)
        dd = np.gradient(out, axis=0); ln = np.linalg.norm(dd, axis=1) + 1e-9
        nrm[:, 0] = -dd[:, 1] / ln; nrm[:, 1] = dd[:, 0] / ln
        rng = np.random.RandomState(seed); ph = rng.rand(2) * 6.28
        off = amp * (np.sin(cum / 37 + ph[0]) * 0.7 + np.sin(cum / 13 + ph[1]) * 0.3)
        off[0] = off[-1] = 0
        out = out + nrm * off[:, None]
    return out, cum

def stroke(ctx, path, p, color=INK, width=6, alpha=1.0, dash=None, pen=True):
    if p <= 0: return
    pts, cum = path
    L = cum[-1] * min(p, 1)
    k = np.searchsorted(cum, L)
    ctx.save()
    ctx.set_source_rgba(*color, alpha); ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if dash: ctx.set_dash(dash)
    ctx.move_to(*pts[0])
    for q in pts[1:k]: ctx.line_to(*q)
    if 0 < k < len(pts):
        a, b = pts[k - 1], pts[k]; s = (L - cum[k - 1]) / max(cum[k] - cum[k - 1], 1e-9)
        end = a + (b - a) * s; ctx.line_to(*end)
    else:
        end = pts[min(k, len(pts) - 1)]
    ctx.stroke(); ctx.restore()
    if p < 1 and pen: Tip.pos = tuple(end)

def clamp(v, a=0, b=1): return max(a, min(b, v))
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)
def O(t): return t / SPEED              # original-audio seconds -> video seconds
def pr(t, a, b): return ease((t - O(a)) / (O(b) - O(a)))
def lin(t, a, b): return clamp((t - O(a)) / (O(b) - O(a)))

# ---------- scene geometry ----------
P = {}
def mk(name, pts, **kw): P[name] = wob_path(pts, seed=len(P) * 7 + 3, **kw)
# battery (left, + on top)
mk("bat_w1", [(200, 420), (200, 568)]); mk("bat_long", [(158, 568), (242, 568)], amp=0.4)
mk("bat_short", [(180, 604), (220, 604)], amp=0.3); mk("bat_w2", [(200, 604), (200, 760)])
# top wire, switch, resistor
mk("top1", [(200, 420), (300, 420)]); mk("top2", [(400, 420), (470, 420)])
zz = [(470, 420), (485, 420)]
for i in range(11): zz.append((500 + i * 13.5, 420 + (-24 if i % 2 == 0 else 24)))
zz += [(648, 420), (660, 420)]
mk("res", zz, amp=0.3); mk("top3", [(660, 420), (780, 420)])
# capacitor (right)
mk("cap_w1", [(780, 420), (780, 570)]); mk("cap_p1", [(732, 570), (828, 570)], amp=0.4)
mk("cap_p2", [(732, 610), (828, 610)], amp=0.4); mk("cap_w2", [(780, 610), (780, 760)])
mk("bot", [(780, 760), (200, 760)])
# charge bar
BX0, BX1, BY0, BY1 = 885, 935, 455, 735
mk("bar", [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1), (BX0, BY0)], amp=0.6)
# graph
OX, OY, SX, SV = 170, 1250, 146, 33.0
def gpt(t, v): return (OX + t * SX, OY - v * SV)
mk("yax", [(OX, OY + 12), (OX, 868)]); mk("xax", [(OX - 12, OY), (940, OY)])
mk("yarr", [(OX - 12, 884), (OX, 866), (OX + 12, 884)], amp=0); mk("xarr", [(924, OY - 12), (942, OY), (924, OY + 12)], amp=0)
mk("asym", [gpt(0, 10), gpt(5.2, 10)], amp=0)
TAU = gpt(1, 10 * (1 - math.exp(-1)))
mk("tau_v", [TAU, (TAU[0], OY)], amp=0); mk("tau_h", [TAU, (OX, TAU[1])], amp=0)
curve_t = np.linspace(0, 5, 400)
CURVE = np.array([gpt(t, 10 * (1 - math.exp(-t))) for t in curve_t])
# formula box
mk("fbox", [(130, 1408), (900, 1408), (900, 1548), (130, 1548), (130, 1408)], amp=0.8)

# loop path for moving current dots: + terminal -> up -> across -> capacitor top plate ; bottom plate -> back
LOOP_A = wob_path([(200, 568), (200, 420), (780, 420), (780, 570)], amp=0)
LOOP_B = wob_path([(780, 610), (780, 760), (200, 760), (200, 604)], amp=0)

# ---------- timeline helpers ----------
def tsim(t):
    """charging 'clock' (seconds, tau = 1 s) shown as a time-lapse"""
    if t < O(11.6): return 0.0
    if t < O(18.6): return 0.03 * lin(t, 11.6, 18.6)
    if t < O(21.6): return 0.03 + 0.97 * lin(t, 18.6, 21.6)
    if t < O(27.0): return 1.0 + 4.0 * ease(lin(t, 21.64, 27.0) ** 0.9)
    return 5.0

KEYS = [(0, 1.0, 960), (3.9, 1.0, 960), (4.8, 1.10, 700), (17.2, 1.10, 700), (18.0, 1.06, 1060),
        (27.6, 1.06, 1060), (28.4, 1.12, 1300), (35.3, 1.12, 1300), (35.9, 1.09, 1080),
        (44.5, 1.09, 1080), (45.2, 1.10, 1300), (51.8, 1.10, 1300), (52.4, 1.0, 960)]
def camera(t):
    to = t * SPEED
    for (a, s0, y0), (b, s1, y1) in zip(KEYS[:-1], KEYS[1:]):
        if to <= b:
            e = ease((to - a) / (b - a)); s = s0 + (s1 - s0) * e; cy = y0 + (y1 - y0) * e; break
    else:
        s, cy = KEYS[-1][1], KEYS[-1][2]
    cy = clamp(cy, 960 / s, H - 960 / s)
    return s, 540, cy

# ---------- background ----------
rng = np.random.RandomState(1)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.07 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 4
noise = rng.normal(0, 2.2, (H, W))
base = np.stack([244, 247, 251], -1)[None, None, :] * vig[..., None] + noise[..., None]
bg = np.zeros((H, W, 4), np.uint8); bg[..., :3] = np.clip(base, 0, 255); bg[..., 3] = 255
BGBUF = bytearray(bg.tobytes())
BG = cairo.ImageSurface.create_for_data(BGBUF, cairo.FORMAT_ARGB32, W, H, W * 4)

def pill(ctx, x, y, w, h, r, fill, alpha=1):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path(); ctx.set_source_rgba(*fill, alpha); ctx.fill()

def marker(ctx, x, y):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-38))
    ctx.set_source_rgba(0, 0, 0, 0.12)
    pill(ctx, 4, 6, 24, 118, 10, (0, 0, 0), 0.10)
    ctx.move_to(-5, 0); ctx.line_to(5, 0); ctx.line_to(9, 18); ctx.line_to(-9, 18); ctx.close_path()
    ctx.set_source_rgb(0.15, 0.15, 0.18); ctx.fill()
    pill(ctx, -14, 14, 28, 116, 11, (0.20, 0.20, 0.24))
    pill(ctx, -12, 16, 24, 112, 9, (0.80, 0.82, 0.86))
    pill(ctx, -12, 16, 24, 26, 6, BLUE)
    pill(ctx, -12, 104, 24, 24, 9, (0.20, 0.20, 0.24))
    ctx.restore()

# ---------- frame ----------
class State: cur_s = 0.0; last_t = 0.0

def draw(ctx, t):
    Tip.pos = None
    ctx.set_source_surface(BG); ctx.paint()
    s, cx, cy = camera(t)
    ctx.save()
    ctx.translate(W / 2, H / 2); ctx.scale(s, s); ctx.translate(-cx, -cy + DY)

    # header
    a = pr(t, 0, 0.5)
    if a > 0:
        pill(ctx, 70, 128, 520, 58, 29, (0.86, 0.91, 1.0), a)
        text(ctx, 330, 168, "Class 12 · Physics · Ch 2", 32, BLUE, 1, "Kalam", True, "center", a)
        text(ctx, 1010, 168, "StudentCurio", 44, BLUE, 1, "Caveat", True, "right", a)
    text(ctx, 70, 272, "Charging a capacitor", 96, INK, pr(t, 0.1, 2.1), "Caveat", True)
    text(ctx, 74, 340, [("Goal:  V", "n"), ("C", "sub"), ("(t) = ?", "n")], 46, BLUE, pr(t, 2.3, 3.6), "Kalam")

    # circuit — battery
    stroke(ctx, P["bat_w1"], pr(t, 5.3, 5.8)); stroke(ctx, P["bat_long"], pr(t, 5.8, 6.0), width=7)
    stroke(ctx, P["bat_short"], pr(t, 6.0, 6.15), width=12); stroke(ctx, P["bat_w2"], pr(t, 6.15, 6.6))
    text(ctx, 250, 560, "+", 40, RED, pr(t, 6.0, 6.2), "Kalam", True)
    text(ctx, 60, 600, "10 V", 48, INK, pr(t, 5.4, 6.0), "Kalam", True)
    # switch + resistor
    stroke(ctx, P["top1"], pr(t, 6.7, 6.95))
    sw = pr(t, 6.95, 7.1)
    if sw > 0:
        ang = math.radians(22) * (1 - pr(t, 11.45, 11.75))
        ex, ey = 300 + 100 * math.cos(ang), 420 - 100 * math.sin(ang)
        ctx.set_source_rgba(*INK, sw); ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(300, 420); ctx.line_to(300 + (ex - 300) * sw, 420 + (ey - 420) * sw); ctx.stroke()
        for px in (300, 400):
            ctx.arc(px, 420, 8, 0, 6.29); ctx.set_source_rgba(1, 1, 1, sw); ctx.fill_preserve()
            ctx.set_source_rgba(*INK, sw); ctx.set_line_width(4); ctx.stroke()
    text(ctx, 336, 480, "S", 42, INK, pr(t, 7.0, 7.2), "Kalam")
    stroke(ctx, P["top2"], pr(t, 7.1, 7.3)); stroke(ctx, P["res"], pr(t, 7.3, 7.9), width=6)
    stroke(ctx, P["top3"], pr(t, 7.9, 8.2))
    text(ctx, 565, 372, "10 kΩ", 48, INK, pr(t, 7.0, 7.6), "Kalam", True, "center")
    # capacitor
    stroke(ctx, P["cap_w1"], pr(t, 8.6, 9.0)); stroke(ctx, P["cap_p1"], pr(t, 9.0, 9.2), width=8)
    stroke(ctx, P["cap_p2"], pr(t, 9.2, 9.4), width=8); stroke(ctx, P["cap_w2"], pr(t, 9.4, 9.7))
    stroke(ctx, P["bot"], pr(t, 9.7, 10.4))
    text(ctx, 712, 604, "100 µF", 46, INK, pr(t, 9.1, 9.8), "Kalam", True, "right")

    ts = tsim(t); q = 1 - math.exp(-ts); cur = math.exp(-ts) if t >= O(11.6) else 0.0
    # plate charges
    n = int(round(q * 4))
    for i in range(n):
        text(ctx, 752 + i * 18 - (n - 1) * 9 + 18, 556, "+", 30, RED, 1, "Kalam", True, "center", pen=False)
        text(ctx, 752 + i * 18 - (n - 1) * 9 + 18, 646, "−", 30, BLUE, 1, "Kalam", True, "center", pen=False)
    # moving current dots
    dt = t - State.last_t; State.last_t = t
    State.cur_s += 170 * cur * max(dt, 0)
    if cur > 0.02:
        on = pr(t, 11.6, 12.0)
        for path in (LOOP_A, LOOP_B):
            pts, cum = path; L = cum[-1]
            for k in range(int(L // 56) + 1):
                d = (k * 56 + State.cur_s) % L
                j = np.searchsorted(cum, d); j = clamp(j, 1, len(pts) - 1)
                a0, b0 = pts[j - 1], pts[j]; f = (d - cum[j - 1]) / max(cum[j] - cum[j - 1], 1e-9)
                px, py = a0 + (b0 - a0) * f
                ctx.arc(px, py, 7.5, 0, 6.29); ctx.set_source_rgba(*BLUE, 0.85 * on * min(1, cur * 1.6)); ctx.fill()
    # current label
    text(ctx, 200, 845, [("i", "n"), ("0", "sub"), (" = V/R", "n")], 50, INK, pr(t, 13.7, 15.6), "Kalam", True)
    text(ctx, 392, 845, " = 1 mA", 50, BLUE, pr(t, 16.4, 17.3), "Kalam", True)
    text(ctx, 650, 845, "current ↓", 44, RED, pr(t, 24.0, 24.7), "Kalam", True)

    # charge bar
    stroke(ctx, P["bar"], pr(t, 17.64, 18.2), width=4)
    if t > O(17.9):
        fh = (BY1 - BY0 - 8) * q
        done = pr(t, 43.4, 44.0)
        col = tuple(BLUE[i] + (GREEN[i] - BLUE[i]) * done for i in range(3))
        if fh > 0.5:
            ctx.rectangle(BX0 + 4, BY1 - 4 - fh, BX1 - BX0 - 8, fh); ctx.set_source_rgba(*col, 0.85); ctx.fill()
        a = pr(t, 17.9, 18.3)
        text(ctx, (BX0 + BX1) / 2, 438, "charge", 30, GREY, a, "Kalam", True, "center", pen=False)
        text(ctx, (BX0 + BX1) / 2, 784, f"{int(q * 100 + 0.5)}%", 40, col, a, "Kalam", True, "center", pen=False)

    # graph
    stroke(ctx, P["yax"], pr(t, 17.64, 18.1), width=5); stroke(ctx, P["xax"], pr(t, 17.9, 18.5), width=5)
    stroke(ctx, P["yarr"], pr(t, 18.1, 18.2), width=5, pen=False); stroke(ctx, P["xarr"], pr(t, 18.5, 18.6), width=5, pen=False)
    a = pr(t, 18.2, 18.6)
    text(ctx, OX + 24, 884, "V (volt)", 36, GREY, a, "Kalam", True, pen=False)
    text(ctx, 950, OY - 22, "t (s)", 36, GREY, a, "Kalam", True, "right", pen=False)
    if a > 0:
        for k in range(1, 6):
            x = OX + k * SX
            ctx.move_to(x, OY - 8); ctx.line_to(x, OY + 8); ctx.set_source_rgba(*INK, a); ctx.set_line_width(4); ctx.stroke()
            text(ctx, x, OY + 44, str(k), 34, GREY, a, "Kalam", True, "center", pen=False)
    stroke(ctx, P["asym"], pr(t, 18.4, 18.9), GREY, 3, dash=[12, 10], pen=False)
    text(ctx, OX - 14, 932, "10 V", 34, GREY, pr(t, 18.5, 18.9), "Kalam", True, "right", pen=False)
    if ts > 0.031:
        m = int(np.searchsorted(curve_t, ts)); m = max(m, 2)
        ctx.save(); ctx.set_source_rgb(*BLUE); ctx.set_line_width(8)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(*CURVE[0])
        for pnt in CURVE[1:m]: ctx.line_to(*pnt)
        ctx.stroke(); ctx.restore()
        if ts < 5: Tip.pos = tuple(CURVE[m - 1])
    text(ctx, 252, 1205, "fast!", 44, BLUE, pr(t, 20.5, 21.1), "Kalam", True)
    text(ctx, 610, 1012, "slow...", 44, BLUE, pr(t, 26.5, 27.2), "Kalam", True)

    # tau point
    stroke(ctx, P["tau_v"], pr(t, 35.9, 36.4), RED, 3, dash=[10, 8], pen=False)
    stroke(ctx, P["tau_h"], pr(t, 36.1, 36.6), RED, 3, dash=[10, 8], pen=False)
    a = pr(t, 35.85, 36.1)
    if a > 0:
        r = 13 * (1 + 0.5 * math.sin(math.pi * a))
        ctx.arc(*TAU, r, 0, 6.29); ctx.set_source_rgb(*RED); ctx.fill()
        text(ctx, TAU[0] + 14, OY + 44, "= τ", 34, RED, a, "Kalam", True, "left", pen=False)
    text(ctx, 336, 1098, "63% at τ", 46, RED, pr(t, 37.4, 38.3), "Kalam", True)
    text(ctx, OX - 14, TAU[1] + 12, "6.3", 36, RED, pr(t, 40.0, 40.7), "Kalam", True, "right")
    # 5 tau
    a = pr(t, 42.2, 42.5)
    if a > 0:
        g5 = gpt(5, 10 * (1 - math.exp(-5)))
        ctx.arc(*g5, 12 * a, 0, 6.29); ctx.set_source_rgb(*GREEN); ctx.fill()
    text(ctx, 905, 898, "≈ 99% at 5τ", 44, GREEN, pr(t, 42.3, 43.3), "Kalam", True, "right")

    # formula 1  (tau = RC = ...), revealed in three spoken parts
    f1 = [("τ = RC", "n"), ("  = 10 kΩ × 100 µF", "n"), ("  = 1 s", "n")]
    ctx.save(); _, w1 = runs_layout(ctx, f1[:1], "Kalam", 54, True); _, w2 = runs_layout(ctx, f1[:2], "Kalam", 54, True)
    _, w3 = runs_layout(ctx, f1, "Kalam", 54, True); ctx.restore()
    rv = (w1 * pr(t, 28.6, 31.0) + (w2 - w1) * pr(t, 31.4, 33.9) + (w3 - w2) * pr(t, 34.5, 35.3)) / w3
    hl = pr(t, 35.0, 35.6)
    if hl > 0:
        ctx.save(); ctx.set_source_rgba(*HL, 0.55)
        ctx.rectangle(108, 1328, (w3 + 24) * hl, 54); ctx.fill(); ctx.restore()
    text(ctx, 120, 1370, f1, 54, INK, rv if rv < 0.999 else 1, "Kalam", True)

    # formula 2 in a box
    stroke(ctx, P["fbox"], pr(t, 45.0, 46.3), BLUE, 5)
    f2 = [("V = V", "n"), ("0", "sub"), (" (1 − e", "n"), ("−t/RC", "sup"), (")", "n")]
    text(ctx, 515, 1505, f2, 80, INK, pr(t, 46.4, 51.7), "Caveat", True, "center")

    ctx.restore()
    if Tip.pos is not None:
        tx, ty = Tip.pos
        marker(ctx, (tx - cx) * s + W / 2, (ty - cy + DY) * s + H / 2)

    # end card
    e = pr(t, 52.0, 52.6)
    if e > 0:
        ctx.set_source_rgba(0.97, 0.975, 0.985, 0.88 * e); ctx.paint()
        e = pr(t, 52.4, 52.8)
        if e <= 0: return
        ctx.save(); ctx.translate(540, 925); k = 0.9 + 0.1 * e; ctx.scale(k, k); ctx.translate(-540, -925)
        pill(ctx, 140, 760, 800, 330, 40, (0.10, 0.12, 0.18), e)
        text(ctx, 540, 860, "Next: Discharging a capacitor", 48, (0.75, 0.85, 1.0), e, "Kalam", True, "center", pen=False)
        text(ctx, 540, 975, "Follow @studentcurio_", 80, (1, 1, 1), e, "Caveat", True, "center", pen=False)
        text(ctx, 540, 1045, "chapter-wise Class 12 Physics", 38, (0.75, 0.78, 0.85), e, "Kalam", False, "center", pen=False)
        ctx.restore()

def surface():
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        for to in map(float, sys.argv[2:]):
            sf = surface(); ctx = cairo.Context(sf)
            # warm up the dot integrator so dots are placed plausibly
            State.last_t = O(to); draw(ctx, O(to)); sf.write_to_png(f"still_{to:05.1f}.png")
    else:
        out = sys.argv[2]
        n = int(DUR * FPS)
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                               "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        sf = surface(); ctx = cairo.Context(sf)
        for i in range(n):
            draw(ctx, i / FPS)
            sf.flush(); ff.stdin.write(bytes(sf.get_data()))
        ff.stdin.close(); sys.exit(ff.wait())
