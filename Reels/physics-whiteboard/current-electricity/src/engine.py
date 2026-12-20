import cairocffi as cairo, numpy as np, math, subprocess, sys, json, re
from fontTools.ttLib import TTFont

W, H, FPS = 1080, 1920, 30
SPEED = 1.1
DY = 40
INK = (0.16, 0.16, 0.20); BLUE = (0.16, 0.40, 0.84); RED = (0.88, 0.25, 0.27)
GREEN = (0.10, 0.56, 0.34); GREY = (0.50, 0.50, 0.56); ORANGE = (0.90, 0.46, 0.12); HL = (1.0, 0.86, 0.25)
PURPLE = (0.50, 0.30, 0.78)

TOPICS = [
    ("01", "Current & drift velocity"), ("02", "Mobility, Ohm's law & resistivity"), ("03", "V–I characteristics"),
    ("04", "Resistivity & temperature"), ("05", "Combinations & power"), ("06", "EMF & internal resistance"),
    ("07", "Kirchhoff's rules"), ("08", "Wheatstone bridge"), ("09", "Problem toolkit & traps")]

# ---------------- fonts ----------------
def fc_file(fam):
    return subprocess.check_output(["fc-match", "-f", "%{file}", fam]).decode()
CMAPS = {f: set(TTFont(fc_file(f)).getBestCmap().keys()) for f in ["Caveat", "Kalam", "Comic Relief", "DejaVu Sans"]}
FALLBACK = ["Comic Relief", "DejaVu Sans"]

def set_font(ctx, fam, size, bold):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def parse(s):
    """'v_d = eEτ/m', '10^{−4}', 'R_1' -> runs"""
    if not isinstance(s, str): return s
    runs, i, buf = [], 0, ""
    while i < len(s):
        c = s[i]
        if c in "_^" and i + 1 < len(s):
            if buf: runs.append((buf, "n")); buf = ""
            st = "sub" if c == "_" else "sup"
            if s[i + 1] == "{":
                j = s.index("}", i); runs.append((s[i + 2:j], st)); i = j + 1
            else:
                m = re.match(r"[\-−]?[0-9A-Za-zα-ω]+", s[i + 1:]) if st == "sup" else re.match(r"[0-9A-Za-zα-ω]+", s[i + 1:])
                tok = m.group(0) if m else s[i + 1]
                runs.append((tok, st)); i += 1 + len(tok)
            continue
        buf += c; i += 1
    if buf: runs.append((buf, "n"))
    return runs

def layout(ctx, runs, fam, size, bold):
    out, x = [], 0.0
    for txt, st in runs:
        sz = size * (0.62 if st != "n" else 1.0)
        dy = size * 0.22 if st == "sub" else (-size * 0.42 if st == "sup" else 0)
        chunk, cf = "", None
        def flush():
            nonlocal x, chunk
            if not chunk: return
            set_font(ctx, cf, sz, bold); adv = ctx.text_extents(chunk)[4]
            out.append((chunk, cf, sz, x, dy)); x += adv; chunk = ""
        for ch in txt:
            f = fam if (ord(ch) in CMAPS[fam] or ch == " ") else next((g for g in FALLBACK if ord(ch) in CMAPS[g]), FALLBACK[-1])
            if f != cf: flush(); cf = f
            chunk += ch
        flush()
    return out, x

class Tip: pos = None

def clamp(v, a=0, b=1): return max(a, min(b, v))
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)

class Ctx:
    """per-frame state: t (orig seconds)"""
    t = 0.0
def pr(a, b): return ease((Ctx.t - a) / max(b - a, 1e-6))
def lin(a, b): return clamp((Ctx.t - a) / max(b - a, 1e-6))

def text(ctx, x, y, s, size, color, a, b, fam="Kalam", bold=True, align="left", alpha=1.0, pen=True, pop=False):
    p = pr(a, b) if b > a else (1.0 if Ctx.t >= a else 0.0)
    if p <= 0: return 0
    runs = parse(s)
    pieces, w = layout(ctx, runs, fam, size, bold)
    if align == "center": x -= w / 2
    elif align == "right": x -= w
    ctx.save()
    if pop and b < Ctx.t < b + 0.45:
        k = 1 + 0.14 * math.sin(math.pi * (Ctx.t - b) / 0.45)
        cx_, cy_ = x + w / 2, y - size * 0.3
        ctx.translate(cx_, cy_); ctx.scale(k, k); ctx.translate(-cx_, -cy_)
    if p >= 1:
        ctx.set_source_rgba(*color, alpha)
        for t_, f, sz, dx, dy in pieces:
            set_font(ctx, f, sz, bold); ctx.move_to(x + dx, y + dy); ctx.show_text(t_)
        ctx.restore(); return w
    ctx.rectangle(x - 30, y - size * 1.4, w + 60, size * 2.1); ctx.clip()
    ctx.push_group(); ctx.set_source_rgba(*color, alpha)
    for t_, f, sz, dx, dy in pieces:
        set_font(ctx, f, sz, bold); ctx.move_to(x + dx, y + dy); ctx.show_text(t_)
    pat = ctx.pop_group(); ctx.set_source(pat)
    xr = x - 10 + (w + 20) * p
    g = cairo.LinearGradient(xr - 36, 0, xr, 0); g.add_color_stop_rgba(0, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.mask(g); ctx.restore()
    if pen: Tip.pos = (xr - 10, y - size * 0.25)
    return w

_PC = {}
def wob(pts, amp=1.0, step=5.0):
    key = (tuple(map(tuple, pts)), amp)
    if key in _PC: return _PC[key]
    pts = np.array(pts, float); out = [pts[0]]
    for a_, b_ in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b_ - a_); n = max(1, int(L / step))
        for i in range(1, n + 1): out.append(a_ + (b_ - a_) * i / n)
    out = np.array(out); seg = np.linalg.norm(np.diff(out, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    if amp > 0 and len(out) > 2:
        dd = np.gradient(out, axis=0); ln = np.linalg.norm(dd, axis=1) + 1e-9
        nrm = np.stack([-dd[:, 1] / ln, dd[:, 0] / ln], 1)
        ph = (len(_PC) * 1.7) % 6.28
        off = amp * (np.sin(cum / 37 + ph) * 0.7 + np.sin(cum / 13 + ph * 2) * 0.3); off[0] = off[-1] = 0
        out = out + nrm * off[:, None]
    _PC[key] = (out, cum); return _PC[key]

def stroke(ctx, pts, a, b, color=INK, width=6, alpha=1.0, dash=None, amp=1.0, pen=True):
    p = pr(a, b) if b > a else (1.0 if Ctx.t >= a else 0.0)
    if p <= 0: return
    P, cum = wob(pts, amp)
    L = cum[-1] * min(p, 1); k = np.searchsorted(cum, L)
    ctx.save(); ctx.set_source_rgba(*color, alpha); ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if dash: ctx.set_dash(dash)
    ctx.move_to(*P[0])
    for q in P[1:k]: ctx.line_to(*q)
    if 0 < k < len(P):
        s_ = (L - cum[k - 1]) / max(cum[k] - cum[k - 1], 1e-9); end = P[k - 1] + (P[k] - P[k - 1]) * s_; ctx.line_to(*end)
    else: end = P[min(k, len(P) - 1)]
    ctx.stroke(); ctx.restore()
    if p < 1 and pen: Tip.pos = tuple(end)

def zig(x0, y0, x1, y1, n=7, amp=22, lead=0.18):
    d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d); u = d / L; v = np.array([-u[1], u[0]])
    p0 = np.array([x0, y0], float); pts = [p0, p0 + u * L * lead]
    for i in range(n):
        f = lead + (1 - 2 * lead) * (i + 0.5) / n
        pts.append(p0 + u * L * f + v * amp * (1 if i % 2 == 0 else -1))
    pts += [p0 + u * L * (1 - lead), p0 + d]
    return [tuple(q) for q in pts]

def arrow(ctx, x0, y0, x1, y1, a, b, color=INK, width=5, head=18):
    stroke(ctx, [(x0, y0), (x1, y1)], a, b, color, width, amp=0.5)
    if Ctx.t >= b - 0.05:
        ang = math.atan2(y1 - y0, x1 - x0)
        h1 = (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
        h2 = (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
        stroke(ctx, [h1, (x1, y1), h2], b - 0.05, b + 0.1, color, width, amp=0, pen=False)

def battery_v(ctx, x, yt, yb, a, b, plus_top=True, color=INK):
    """vertical wire segment from yt..yb with a cell in the middle"""
    ym = (yt + yb) / 2; m = a + (b - a) * 0.35; n = a + (b - a) * 0.65
    stroke(ctx, [(x, yt), (x, ym - 18)], a, m, color)
    stroke(ctx, [(x - 40, ym - 18), (x + 40, ym - 18)] if plus_top else [(x - 20, ym - 18), (x + 20, ym - 18)], m, m + 0.1, color, 7 if plus_top else 12, amp=0.3)
    stroke(ctx, [(x - 20, ym + 18), (x + 20, ym + 18)] if plus_top else [(x - 40, ym + 18), (x + 40, ym + 18)], m + 0.1, m + 0.2, color, 12 if plus_top else 7, amp=0.3)
    stroke(ctx, [(x, ym + 18), (x, yb)], n, b, color)

def battery_h(ctx, xl, xr, y, a, b, plus_left=True, color=INK):
    xm = (xl + xr) / 2; m = a + (b - a) * 0.35; n = a + (b - a) * 0.65
    stroke(ctx, [(xl, y), (xm - 16, y)], a, m, color)
    stroke(ctx, [(xm - 16, y - (38 if plus_left else 20)), (xm - 16, y + (38 if plus_left else 20))], m, m + 0.1, color, 7 if plus_left else 12, amp=0.3)
    stroke(ctx, [(xm + 16, y - (20 if plus_left else 38)), (xm + 16, y + (20 if plus_left else 38))], m + 0.1, m + 0.2, color, 12 if plus_left else 7, amp=0.3)
    stroke(ctx, [(xm + 16, y), (xr, y)], n, b, color)

def dot(ctx, x, y, r, color, alpha=1.0):
    ctx.arc(x, y, r, 0, 6.2832); ctx.set_source_rgba(*color, alpha); ctx.fill()

def hl(ctx, x, y, w, h, a, b, color=HL, alpha=0.5):
    p = pr(a, b)
    if p <= 0: return
    ctx.rectangle(x, y, w * p, h); ctx.set_source_rgba(*color, alpha); ctx.fill()

def box(ctx, x, y, w, h, a, b, color=BLUE, width=5):
    stroke(ctx, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], a, b, color, width, amp=0.8)

def curve(ctx, fn, x0, x1, X, Y, a, b, color, width=8, n=300):
    """fn over data x in [x0,x1]; X,Y map data->px; revealed left->right"""
    p = pr(a, b)
    if p <= 0: return
    xs = np.linspace(x0, x0 + (x1 - x0) * p, max(2, int(n * p)))
    ctx.save(); ctx.set_source_rgb(*color); ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, xv in enumerate(xs):
        px, py = X(xv), Y(fn(xv))
        (ctx.move_to if i == 0 else ctx.line_to)(px, py)
    ctx.stroke(); ctx.restore()
    if p < 1: Tip.pos = (X(xs[-1]), Y(fn(xs[-1])))

def axes(ctx, ox, oy, x1, y1, a, b, xl="", yl="", xneg=None, yneg=None):
    stroke(ctx, [(xneg if xneg else ox - 10, oy), (x1, oy)], a, a + (b - a) * 0.5, INK, 5, amp=0.4)
    stroke(ctx, [(ox, yneg if yneg else oy + 10), (ox, y1)], a + (b - a) * 0.4, b, INK, 5, amp=0.4)
    if Ctx.t >= b:
        stroke(ctx, [(x1 - 18, oy - 12), (x1, oy), (x1 - 18, oy + 12)], b, b + 0.1, INK, 5, amp=0, pen=False)
        stroke(ctx, [(ox - 12, y1 + 18), (ox, y1), (ox + 12, y1 + 18)], b, b + 0.1, INK, 5, amp=0, pen=False)
    text(ctx, x1, oy + 50, xl, 40, GREY, b, b + 0.3, "Kalam", True, "right", pen=False)
    text(ctx, ox + 20, y1 + 10, yl, 40, GREY, b, b + 0.3, "Kalam", True, "left", pen=False)

# ---------------- background ----------------
rng = np.random.RandomState(1)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.07 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 4
base = np.stack([244, 247, 251], -1)[None, None, :] * vig[..., None] + rng.normal(0, 2.2, (H, W))[..., None]
bg = np.zeros((H, W, 4), np.uint8); bg[..., :3] = np.clip(base, 0, 255); bg[..., 3] = 255
BGBUF = bytearray(bg.tobytes()); BG = cairo.ImageSurface.create_for_data(BGBUF, cairo.FORMAT_ARGB32, W, H, W * 4)

def pill(ctx, x, y, w, h, r, fill, alpha=1):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path(); ctx.set_source_rgba(*fill, alpha); ctx.fill()

def marker(ctx, x, y):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-38))
    pill(ctx, 4, 6, 24, 118, 10, (0, 0, 0), 0.10)
    ctx.move_to(-5, 0); ctx.line_to(5, 0); ctx.line_to(9, 18); ctx.line_to(-9, 18); ctx.close_path()
    ctx.set_source_rgb(0.15, 0.15, 0.18); ctx.fill()
    pill(ctx, -14, 14, 28, 116, 11, (0.20, 0.20, 0.24)); pill(ctx, -12, 16, 24, 112, 9, (0.80, 0.82, 0.86))
    pill(ctx, -12, 16, 24, 26, 6, BLUE); pill(ctx, -12, 104, 24, 24, 9, (0.20, 0.20, 0.24))
    ctx.restore()

# ---------------- anchors ----------------
class Anchors:
    def __init__(self, words):
        self.w = [(re.sub(r"[.,!?:…]+$", "", x["text"]).lower(), x["start"], x["end"]) for x in words]
    def __call__(self, tok, n=1, end=False):
        tok = tok.lower(); c = 0
        for t_, s, e in self.w:
            if (t_ == tok) if len(tok) <= 2 else t_.startswith(tok):
                c += 1
                if c == n: return e if end else s
        raise KeyError(f"anchor {tok}#{n}")

# ---------------- frame ----------------
def frame(ctx, t_video, idx, scene, A, dur_orig):
    Ctx.t = t_video * SPEED; Tip.pos = None
    ctx.set_source_surface(BG); ctx.paint()
    ctx.save()
    keys = scene.cam(A) if hasattr(scene, "cam") else None
    if keys:
        to = Ctx.t; s_, cy = keys[-1][1], keys[-1][2]
        for (a0, s0, y0), (b0, s1, y1) in zip(keys[:-1], keys[1:]):
            if to <= b0:
                e_ = ease((to - a0) / max(b0 - a0, 1e-6)) if to >= a0 else 0.0
                s_ = s0 + (s1 - s0) * e_; cy = y0 + (y1 - y0) * e_; break
        cy = clamp(cy, 960 / s_, H - 960 / s_)
        ctx.translate(W / 2, H / 2); ctx.scale(s_, s_); ctx.translate(-540, -cy)
    ctx.translate(0, DY)
    num, title = TOPICS[idx]
    a = pr(0, 0.4)
    if a > 0:
        pill(ctx, 70, 98, 610, 58, 29, (0.86, 0.91, 1.0), a)
        text(ctx, 375, 138, f"Class 12 · Physics · Ch 3 · Topic {num}/9", 31, BLUE, -1, -1, "Kalam", True, "center", a, pen=False)
        text(ctx, 1010, 138, "StudentCurio", 44, BLUE, -1, -1, "Caveat", True, "right", a, pen=False)
    tsz = 92 if len(title) < 24 else 80
    text(ctx, 70, 250, title, tsz, INK, 0.05, 1.3, "Caveat", True)
    scene(ctx, A)
    tipdev = ctx.user_to_device(*Tip.pos) if Tip.pos is not None else None
    ctx.restore()
    if tipdev is not None:
        marker(ctx, tipdev[0], tipdev[1])
    # end card
    e0 = dur_orig + 0.25
    e = pr(e0, e0 + 0.5)
    if e > 0:
        ctx.set_source_rgba(0.97, 0.975, 0.985, 0.88 * e); ctx.paint()
        e2 = pr(e0 + 0.3, e0 + 0.8)
        if e2 > 0:
            ctx.save(); ctx.translate(540, 925); k = 0.9 + 0.1 * e2; ctx.scale(k, k); ctx.translate(-540, -925)
            pill(ctx, 120, 740, 840, 370, 40, (0.10, 0.12, 0.18), e2)
            nxt = TOPICS[idx + 1][1] if idx < 8 else "Back to the full mind map"
            lab = "Next topic" if idx < 8 else "That's the chapter!"
            text(ctx, 540, 830, lab, 40, (0.75, 0.85, 1.0), -1, -1, "Kalam", True, "center", e2, pen=False)
            text(ctx, 540, 912, nxt, 58 if len(nxt) < 26 else 50, (1, 1, 1), -1, -1, "Caveat", True, "center", e2, pen=False)
            text(ctx, 540, 1010, "Follow @studentcurio_", 64, (1, 1, 1), -1, -1, "Caveat", True, "center", e2, pen=False)
            text(ctx, 540, 1068, "Current Electricity · Class 12 Physics", 34, (0.75, 0.78, 0.85), -1, -1, "Kalam", False, "center", e2, pen=False)
            ctx.restore()

def run(idx, scene, mode, args):
    key = TOPICS[idx][0]
    vo = json.load(open(f"vo/{key}.json")); A = Anchors(vo["words"]); dur = vo["words"][-1]["end"]
    total = (dur + 2.9) / SPEED
    if mode == "stills":
        for tv in args:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(sf)
            frame(ctx, float(tv) / SPEED, idx, scene, A, dur); sf.write_to_png(f"out/{key}_still_{float(tv):04.1f}.png")
    else:
        out = args[0]
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(sf)
        for i in range(int(total * FPS)):
            frame(ctx, i / FPS, idx, scene, A, dur); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
        ff.stdin.close(); sys.exit(ff.wait())


# ---------------- live widgets ----------------
def path_at(pts, d):
    P, cum = wob(pts, 0)
    d = d % cum[-1]
    j = int(np.searchsorted(cum, d)); j = max(1, min(j, len(P) - 1))
    f = (d - cum[j - 1]) / max(cum[j] - cum[j - 1], 1e-9)
    return P[j - 1] + (P[j] - P[j - 1]) * f, cum[-1]

def flow(c, pts, t0, speed, spacing=56, color=BLUE, r=7.5, alpha=0.9, t1=None, closed=True):
    t = Ctx.t
    if t < t0: return
    a = alpha * pr(t0, t0 + 0.4) * (1 - (pr(t1, t1 + 0.4) if t1 else 0))
    if a <= 0: return
    P, cum = wob(pts, 0); L = cum[-1]
    off = (t - t0) * speed
    n = int(L // spacing) + 1
    for k in range(n):
        d = k * spacing + off
        if not closed and (d % (L + spacing)) > L: continue
        p_, _ = path_at(pts, d if closed else d % (L + spacing))
        c.new_path(); c.arc(p_[0], p_[1], r, 0, 6.2832); c.set_source_rgba(*color, a); c.fill()

def glow(c, x, y, rad, color, a):
    if a <= 0: return
    g = cairo.RadialGradient(x, y, 0, x, y, rad)
    g.add_color_stop_rgba(0, *color, 0.75 * a); g.add_color_stop_rgba(1, *color, 0)
    c.new_path(); c.arc(x, y, rad, 0, 6.2832); c.set_source(g); c.fill()

def bulb(c, x, y, b, a=1.0, scale=1.0):
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(scale, scale)
    glow(c, 0, 0, 120, (1.0, 0.82, 0.2), b * a)
    c.new_path(); c.arc(0, 0, 44, 0, 6.2832)
    c.set_source_rgba(1.0, 0.97, 0.75, (0.15 + 0.7 * b) * a); c.fill_preserve()
    c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke()
    fc = (0.35 + 0.65 * b, 0.35 + 0.35 * b, 0.35 - 0.2 * b)
    c.new_path(); c.move_to(-16, 14); c.line_to(-10, -8); c.line_to(-4, 6); c.line_to(2, -8); c.line_to(8, 6); c.line_to(16, -8)
    c.set_source_rgba(*fc, a); c.set_line_width(4); c.stroke()
    c.new_path(); c.rectangle(-20, 42, 40, 26); c.set_source_rgba(0.45, 0.45, 0.5, a); c.fill()
    c.restore()

def meter(c, x, y, r, val, a=1.0, label="", color=INK):
    """dial: val in [-1,1] -> needle -60..+60 deg from vertical"""
    if a <= 0: return
    c.save()
    c.new_path(); c.arc(x, y, r, math.pi, 2 * math.pi); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.85 * a); c.fill_preserve(); c.set_source_rgba(*color, a); c.set_line_width(5); c.stroke()
    for k in range(-3, 4):
        ang = -math.pi / 2 + k * math.radians(20)
        c.new_path(); c.move_to(x + math.cos(ang) * r * 0.78, y + math.sin(ang) * r * 0.78)
        c.line_to(x + math.cos(ang) * r * 0.92, y + math.sin(ang) * r * 0.92)
        c.set_line_width(3 if k else 5); c.stroke()
    ang = -math.pi / 2 + clamp(val, -1, 1) * math.radians(60)
    c.new_path(); c.move_to(x, y); c.line_to(x + math.cos(ang) * r * 0.85, y + math.sin(ang) * r * 0.85)
    c.set_source_rgba(*RED, a); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.new_path(); c.arc(x, y, 8, 0, 6.2832); c.set_source_rgba(*INK, a); c.fill()
    c.restore()
    if label: text(c, x, y + 46, label, 40, color, -1, -1, "Caveat", True, "center", a, pen=False)

def readout(c, x, y, s, a=1.0, color=INK, size=40, bg=(1, 1, 1)):
    if a <= 0: return
    c.save(); c.set_font_size(size)
    pieces, w = layout(c, parse(s), "Kalam", size, True)
    pill(c, x - 16, y - size * 0.95, w + 32, size * 1.35, 12, bg, 0.92 * a)
    c.new_path()
    c.restore()
    text(c, x, y, s, size, color, -1, -1, "Kalam", True, "left", a, pen=False)

def ring(c, x, y, t0, color=RED, rmax=70, dur=0.7):
    p = lin(t0, t0 + dur)
    if p <= 0 or p >= 1: return
    c.new_path(); c.arc(x, y, 12 + rmax * p, 0, 6.2832); c.set_source_rgba(*color, 1 - p); c.set_line_width(6); c.stroke()

def tick(c, x, y, t0, color=GREEN, size=40):
    stroke(c, [(x, y), (x + size * 0.35, y + size * 0.35), (x + size, y - size * 0.45)], t0, t0 + 0.35, color, 7, amp=0, pen=False)

def cross(c, x, y, t0, color=RED, size=34):
    stroke(c, [(x, y - size / 2), (x + size, y + size / 2)], t0, t0 + 0.2, color, 7, amp=0, pen=False)
    stroke(c, [(x + size, y - size / 2), (x, y + size / 2)], t0 + 0.2, t0 + 0.4, color, 7, amp=0, pen=False)

def thermo(c, x, y, h, level, a=1.0):
    if a <= 0: return
    c.save()
    pill(c, x - 16, y - h, 32, h, 16, (1, 1, 1), 0.9 * a)
    c.new_path(); c.arc(x, y + 14, 28, 0, 6.2832); c.set_source_rgba(*RED, a); c.fill()
    lh = (h - 20) * clamp(level)
    c.new_path(); c.rectangle(x - 7, y - lh, 14, lh + 4); c.set_source_rgba(*RED, a); c.fill()
    c.new_path(); c.move_to(x - 16, y - h + 16); c.line_to(x - 16, y); c.arc_negative(x, y + 14, 28, math.radians(-125), math.radians(-55))
    c.line_to(x + 16, y - h + 16); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
    c.restore()
