"""Universal Articulated 2D Storybook Character Rig & Animation Engine.

Matches the reference animated-series style:
- Stylized 2D storybook-anime proportions (~5.5-6 heads tall)
- Delicate dark-umber outlines (#3A241B)
- Soft gradient cel-shading + subtle rim highlights
- Expressive eyes (iris, pupil, specular glint, auto-blink, gaze) & lip-sync mouth
- Articulated 2-segment arms & legs for walk, run, fly, fight, kneel, embrace, offer
- Distinct presets (rama, lakshman, hanuman, ravana, sita) + universal CharacterSpec
"""
from dataclasses import dataclass
import math
import cairo

INK = (0.227, 0.141, 0.106, 1.0)  # #3A241B delicate umber outline


def hx(h: str, a: float = 1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)


def mix(c1, c2, t: float):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def grad_fill_stroke(c, path_fn, col_hi, col_lo, x0, y0, x1, y1, lw=2.4):
    path_fn()
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0.0, *col_hi)
    g.add_color_stop_rgba(1.0, *col_lo)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*INK)
    c.set_line_width(lw)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def rrect(c, x, y, w, h, r):
    r = min(r, abs(w) / 2.0, abs(h) / 2.0)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


@dataclass
class CharacterSpec:
    name: str
    skin: str
    robe: str
    sash: str
    hair: str = "#1f1817"
    eye_iris: str = "#3d2318"
    headgear: str = "mukut"     # mukut | jata | crown10 | tikka | turban | none
    costume: str = "dhoti"      # dhoti | saree | armor | tunic
    species: str = "human"      # human | vanara
    prop: str = "none"          # bow | gada | sword | none
    tilak: str = "vaishnav"     # vaishnav | bindi | tripundra | none
    mustache: bool = False
    necklace: str = "rudraksha" # rudraksha | gold | none
    width_scale: float = 1.0


CHARACTERS = {
    "rama": CharacterSpec(
        name="Rama", skin="#66aca6", robe="#e3a83b", sash="#c96b28",
        hair="#1c1616", headgear="mukut", costume="dhoti", prop="bow",
        tilak="vaishnav", necklace="rudraksha", width_scale=1.0
    ),
    "lakshman": CharacterSpec(
        name="Lakshman", skin="#d99a70", robe="#9c4c2e", sash="#b85d35",
        hair="#1f1817", headgear="jata", costume="dhoti", prop="bow",
        tilak="vaishnav", necklace="rudraksha", width_scale=0.97
    ),
    "hanuman": CharacterSpec(
        name="Hanuman", skin="#dca158", robe="#c9362b", sash="#f2b838",
        hair="#2a1d17", headgear="mukut", costume="dhoti", species="vanara",
        prop="gada", tilak="vaishnav", necklace="gold", width_scale=1.06
    ),
    "ravana": CharacterSpec(
        name="Ravana", skin="#8c5638", robe="#381920", sash="#d49b2a",
        hair="#171212", headgear="crown10", costume="armor", prop="sword",
        tilak="tripundra", mustache=True, necklace="gold", width_scale=1.18
    ),
    "sita": CharacterSpec(
        name="Sita", skin="#ebb992", robe="#c93838", sash="#f0b63a",
        hair="#1a1414", headgear="tikka", costume="saree", prop="none",
        tilak="bindi", necklace="gold", width_scale=0.88
    ),
}


def pose_angles(pose: str, t: float):
    """Return (ba1, ba2, fa1, fa2, leg_l1, leg_l2, leg_r1, leg_r2, body_tilt)."""
    if pose == "walk":
        s = math.sin(t * 5.2)
        return (0.28 * s, -0.25, -0.28 * s, -0.30, 0.32 * s, max(0, -0.25 * s), -0.32 * s, max(0, 0.25 * s), 0.03)
    if pose == "run":
        s = math.sin(t * 9.0)
        return (0.55 * s, -0.75, -0.55 * s, -0.75, 0.55 * s, max(0, -0.5 * s), -0.55 * s, max(0, 0.5 * s), 0.10)
    if pose == "fly":
        return (0.45, 0.15, -2.35, -0.15, 0.22, 0.18, 0.38, 0.28, 0.42)
    if pose == "fight":
        return (0.28, -0.45, -0.85, -0.55, 0.18, 0.12, -0.18, 0.12, 0.04)
    if pose == "kneel":
        return (-0.35, -0.55, -0.55, -0.55, -0.65, 1.15, -0.15, 0.25, 0.06)
    if pose == "embrace":
        return (-0.55, -0.55, -0.65, -0.55, 0.0, 0.0, 0.0, 0.0, 0.02)
    if pose == "offer":
        return (-0.32, -0.55, -0.52, -0.55, 0.0, 0.0, 0.0, 0.0, 0.02)
    if pose == "explain":
        g = math.sin(t * 3.2) * 0.14
        return (0.14, -0.20, -0.58 + g, -0.68 + g * 0.4, 0.0, 0.0, 0.0, 0.0, 0.0)
    if pose == "vow":
        return (0.16, -0.22, -0.78, -0.85, 0.0, 0.0, 0.0, 0.0, 0.0)
    return (0.12, -0.18, -0.14, -0.20, 0.0, 0.0, 0.0, 0.0, 0.0)


def draw_limb_seg(c, w_top, w_bot, length, col_hi, col_lo, lw=2.3):
    def p():
        c.new_sub_path()
        c.move_to(-w_top / 2, 0)
        c.line_to(w_top / 2, 0)
        c.curve_to(w_top / 2, length * 0.4, w_bot / 2, length * 0.7, w_bot / 2, length)
        c.arc(0, length, w_bot / 2, 0, math.pi)
        c.curve_to(-w_bot / 2, length * 0.7, -w_top / 2, length * 0.4, -w_top / 2, 0)
        c.close_path()
    grad_fill_stroke(c, p, col_hi, col_lo, -w_top / 2, 0, w_top / 2, length, lw=lw)


def draw_arm(c, sx, sy, a1, a2, skin_hi, skin_lo, sleeve_hi, sleeve_lo, ua=76, fa=68, ws=1.0):
    c.save()
    c.translate(sx, sy); c.rotate(a1)
    draw_limb_seg(c, 22 * ws, 18 * ws, ua, sleeve_hi, sleeve_lo, lw=2.2)
    # Subtle joint cap
    c.set_source_rgba(*INK); c.set_line_width(1.5)
    c.arc(0, ua, 7 * ws, 0.3, math.pi - 0.3); c.stroke()

    c.translate(0, ua)
    c.rotate(a2)
    draw_limb_seg(c, 18 * ws, 13 * ws, fa, skin_hi, skin_lo, lw=2.2)
    # Stylized hand
    c.translate(0, fa)
    grad_fill_stroke(c, lambda: rrect(c, -8 * ws, -2, 16 * ws, 20 * ws, 7 * ws), skin_hi, skin_lo, -8, 0, 8, 18, lw=2.0)
    c.restore()


def draw_leg(c, lx, ly, a1, a2, robe_hi, robe_lo, skin_hi, skin_lo, ws=1.0):
    c.save()
    c.translate(lx, ly); c.rotate(a1)
    draw_limb_seg(c, 28 * ws, 22 * ws, 68, robe_hi, robe_lo, lw=2.3)
    c.translate(0, 66); c.rotate(a2)
    draw_limb_seg(c, 20 * ws, 15 * ws, 62, skin_hi, skin_lo, lw=2.2)
    # Foot
    c.translate(0, 62)
    grad_fill_stroke(c, lambda: rrect(c, -10 * ws, -4, 28 * ws, 13, 6), skin_hi, skin_lo, -10, 0, 18, 12, lw=2.1)
    c.restore()


def draw_face(c, spec: CharacterSpec, t: float, expr: str, mouth: str, blink: bool, look_x: float, look_y: float):
    skin = hx(spec.skin)
    skin_hi = mix(skin, (1, 0.96, 0.90, 1), 0.18)
    skin_lo = mix(skin, (0.18, 0.10, 0.08, 1), 0.22)
    hair = hx(spec.hair)
    hair_lo = mix(hair, (0, 0, 0, 1), 0.35)
    gold = hx("#f5c242")
    gold_lo = hx("#b87c16")

    # Back hair (for Sita / long-haired characters)
    if spec.costume == "saree" or spec.name in ("Rama", "Lakshman"):
        c.save()
        w_h = 46 if spec.costume == "saree" else 42
        h_len = 85 if spec.costume == "saree" else 42
        grad_fill_stroke(c, lambda: rrect(c, -w_h, -15, w_h * 2, h_len, 22), hair, hair_lo, 0, -15, 0, h_len)
        c.restore()

    # Ears + earrings
    for side in (-1, 1):
        grad_fill_stroke(c, lambda s=side: c.arc(s * 38, 4, 8, 0, 2 * math.pi), skin_hi, skin_lo, side * 32, -4, side * 44, 12, lw=2.0)
        grad_fill_stroke(c, lambda s=side: c.arc(s * 39, 14, 5.5, 0, 2 * math.pi), gold, gold_lo, side * 34, 9, side * 44, 19, lw=1.6)

    # Head shape (soft oval jawline)
    def head_path():
        c.new_sub_path()
        c.move_to(-36, -12)
        c.curve_to(-38, -46, 38, -46, 36, -12)
        c.curve_to(36, 20, 18, 38, 0, 40)
        c.curve_to(-18, 38, -36, 20, -36, -12)
        c.close_path()
    grad_fill_stroke(c, head_path, skin_hi, skin_lo, -24, -40, 28, 36, lw=2.4)

    # Vanara muzzle if Hanuman
    if spec.species == "vanara":
        muz_hi = mix(skin, (1, 0.92, 0.80, 1), 0.38)
        muz_lo = mix(skin, (0.35, 0.20, 0.12, 1), 0.15)
        grad_fill_stroke(c, lambda: c.arc(0, 15, 20, 0, 2 * math.pi), muz_hi, muz_lo, -15, 0, 15, 32, lw=1.8)

    # Hairline / bangs
    def bangs_path():
        c.new_sub_path()
        c.move_to(-37, -10)
        c.curve_to(-36, -48, 36, -48, 37, -10)
        c.curve_to(24, -28, 8, -22, 0, -28)
        c.curve_to(-8, -22, -24, -28, -37, -10)
        c.close_path()
    grad_fill_stroke(c, bangs_path, hair, hair_lo, -30, -45, 30, -15, lw=2.2)

    # Tilak / Bindi
    if spec.tilak == "vaishnav":
        c.set_source_rgba(0.98, 0.96, 0.90, 1.0); c.set_line_width(2.2)
        c.move_to(-4, -25); c.line_to(-2, -12); c.line_to(2, -12); c.line_to(4, -25); c.stroke()
        c.set_source_rgba(0.84, 0.18, 0.14, 1.0); c.set_line_width(2.0)
        c.move_to(0, -24); c.line_to(0, -13); c.stroke()
    elif spec.tilak == "bindi":
        c.set_source_rgba(0.85, 0.14, 0.14, 1.0); c.arc(0, -17, 3.6, 0, 2 * math.pi); c.fill()
    elif spec.tilak == "tripundra":
        c.set_source_rgba(0.96, 0.95, 0.92, 0.95); c.set_line_width(2.0)
        for ty in (-24, -20, -16): c.move_to(-10, ty); c.line_to(10, ty); c.stroke()
        c.set_source_rgba(0.86, 0.16, 0.14, 1.0); c.arc(0, -20, 3.2, 0, 2 * math.pi); c.fill()

    # Expressive Anime-Storybook Eyes + Auto-blink + Gaze
    auto_blink = blink or ((t % 3.7) < 0.14)
    iris_col = hx(spec.eye_iris)
    for side in (-1, 1):
        ex = side * 14.5
        ey = -3.0
        if auto_blink:
            c.set_source_rgba(*INK); c.set_line_width(2.6)
            c.move_to(ex - 8, ey); c.curve_to(ex - 3, ey + 4, ex + 3, ey + 4, ex + 8, ey); c.stroke()
        else:
            # Sclera
            c.set_source_rgba(0.99, 0.98, 0.96, 1.0)
            c.save(); c.translate(ex, ey); c.scale(1.0, 0.78); c.arc(0, 0, 8.2, 0, 2 * math.pi); c.fill(); c.restore()
            # Iris + Pupil
            gx = max(-2.2, min(2.2, look_x * 2.2))
            gy = max(-1.5, min(1.5, look_y * 1.5))
            c.set_source_rgba(*iris_col); c.arc(ex + gx, ey + gy, 4.8, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.08, 0.05, 0.04, 1.0); c.arc(ex + gx, ey + gy, 2.6, 0, 2 * math.pi); c.fill()
            # Specular highlight glint
            c.set_source_rgba(1, 1, 1, 0.95); c.arc(ex + gx - 1.6, ey + gy - 1.6, 1.6, 0, 2 * math.pi); c.fill()
            # Upper lash line
            c.set_source_rgba(*INK); c.set_line_width(2.4)
            c.move_to(ex - 9, ey - 1); c.curve_to(ex - 4, ey - 8, ex + 4, ey - 8, ex + 9, ey - 1); c.stroke()

        # Eyebrows (inner = -side, outer = +side)
        c.set_source_rgba(*INK); c.set_line_width(2.8)
        if expr == "angry":
            c.move_to(ex - side * 8, ey - 9); c.line_to(ex + side * 8, ey - 15)
        elif expr == "sad":
            c.move_to(ex - side * 8, ey - 15); c.line_to(ex + side * 8, ey - 10)
        elif expr == "determined":
            c.move_to(ex - side * 8, ey - 11); c.line_to(ex + side * 8, ey - 13)
        elif expr == "surprised":
            c.move_to(ex - 8, ey - 16); c.curve_to(ex - 3, ey - 20, ex + 3, ey - 20, ex + 8, ey - 16)
        else:
            c.move_to(ex - 8, ey - 12); c.curve_to(ex - 3, ey - 15, ex + 3, ey - 15, ex + 8, ey - 12)
        c.stroke()

    # Subtle nose
    c.set_source_rgba(*INK); c.set_line_width(1.8)
    c.move_to(0, 2); c.line_to(-2, 10); c.line_to(2, 11); c.stroke()

    # Mustache (for Ravana / warriors)
    if spec.mustache:
        c.set_source_rgba(*hair); c.set_line_width(3.4)
        for s in (-1, 1):
            c.move_to(0, 15); c.curve_to(s * 10, 13, s * 18, 19, s * 24, 13); c.stroke()

    # Animated Mouth / Lip-Sync
    talk_open = (0.5 + 0.5 * math.sin(t * 14.0)) if mouth == "talk" else 0.0
    c.set_source_rgba(*INK); c.set_line_width(2.2)
    if mouth == "talk" or mouth == "open":
        mh = 5.5 * (talk_open if mouth == "talk" else 1.0) + 1.5
        c.set_source_rgba(0.55, 0.16, 0.16, 1.0)
        c.save(); c.translate(0, 21); c.scale(1.0, mh / 6.0); c.arc(0, 0, 7.5, 0, 2 * math.pi); c.fill_preserve()
        c.set_source_rgba(*INK); c.set_line_width(1.8); c.stroke(); c.restore()
    elif mouth == "smile" or expr == "warm":
        c.move_to(-9, 19); c.curve_to(-3, 24, 3, 24, 9, 19); c.stroke()
    elif mouth == "sad" or expr == "sad":
        c.move_to(-8, 22); c.curve_to(-3, 18, 3, 18, 8, 22); c.stroke()
    else:
        c.move_to(-8, 20); c.line_to(8, 20); c.stroke()

    # Headgear (jata | mukut | crown10 | tikka)
    if spec.headgear == "jata":
        grad_fill_stroke(c, lambda: rrect(c, -15, -62, 30, 32, 14), hair, hair_lo, -15, -62, 15, -30, lw=2.2)
    elif spec.headgear == "mukut":
        def mk():
            c.new_sub_path(); c.move_to(-30, -28); c.line_to(-22, -62); c.line_to(0, -88); c.line_to(22, -62); c.line_to(30, -28); c.close_path()
        grad_fill_stroke(c, mk, gold, gold_lo, -25, -88, 25, -28, lw=2.2)
        c.set_source_rgba(0.85, 0.18, 0.16, 1.0); c.arc(0, -48, 5.5, 0, 2 * math.pi); c.fill()
    elif spec.headgear == "crown10":
        # Grand golden Ravana crown + flanking miniature heads arc
        for ang_deg in (-65, -45, -25, 25, 45, 65):
            rad = math.radians(ang_deg)
            hx_m, hy_m = math.sin(rad) * 62, -26 - math.cos(rad) * 32
            grad_fill_stroke(c, lambda x=hx_m, y=hy_m: c.arc(x, y, 11, 0, 2 * math.pi), gold, gold_lo, hx_m - 10, hy_m - 10, hx_m + 10, hy_m + 10, lw=1.6)
        def mk10():
            c.new_sub_path(); c.move_to(-34, -26); c.line_to(-26, -68); c.line_to(0, -96); c.line_to(26, -68); c.line_to(34, -26); c.close_path()
        grad_fill_stroke(c, mk10, gold, gold_lo, -30, -96, 30, -26, lw=2.4)
    elif spec.headgear == "tikka":
        grad_fill_stroke(c, lambda: c.arc(0, -28, 6, 0, 2 * math.pi), gold, gold_lo, -6, -34, 6, -22, lw=1.8)
        c.set_source_rgba(*gold); c.set_line_width(2.0); c.move_to(0, -34); c.line_to(0, -44); c.stroke()


def draw_character(c, char_id, x, y, t=0.0, scale=1.0, flip=False, pose="stand",
                   expr="calm", mouth="closed", blink=False, look_x=0.0, look_y=0.0, alpha=1.0):
    """Render an articulated, cel-shaded 2D storybook character from CHARACTERS or a CharacterSpec."""
    spec = CHARACTERS[char_id] if isinstance(char_id, str) else char_id
    ws = spec.width_scale

    skin = hx(spec.skin, alpha)
    skin_hi = mix(skin, (1, 0.96, 0.90, alpha), 0.16)
    skin_lo = mix(skin, (0.16, 0.08, 0.06, alpha), 0.22)
    robe = hx(spec.robe, alpha)
    robe_hi = mix(robe, (1, 0.95, 0.85, alpha), 0.15)
    robe_lo = mix(robe, (0.12, 0.06, 0.05, alpha), 0.30)
    sash = hx(spec.sash, alpha)
    sash_hi = mix(sash, (1, 0.95, 0.85, alpha), 0.18)
    sash_lo = mix(sash, (0.15, 0.07, 0.05, alpha), 0.28)
    gold = hx("#f5c242", alpha)
    gold_lo = hx("#b57816", alpha)

    ba1, ba2, fa1, fa2, ll1, ll2, rl1, rl2, tilt = pose_angles(pose, t)
    breath = 1.0 + math.sin(t * 2.2) * 0.012
    bob = math.sin(t * 2.2) * 1.6

    c.save()
    c.translate(x, y)
    c.rotate(tilt * (-1 if flip else 1))
    c.scale(scale * (-1 if flip else 1), scale)

    # Vanara tail behind body
    if spec.species == "vanara":
        c.set_source_rgba(*skin_lo); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-22, -135); c.curve_to(-115, -170, -130, -310, -58, -365 + math.sin(t * 3.0) * 9); c.stroke()
        c.set_source_rgba(*skin); c.set_line_width(8)
        c.move_to(-22, -135); c.curve_to(-115, -170, -130, -310, -58, -365 + math.sin(t * 3.0) * 9); c.stroke()

    # Legs
    draw_leg(c, -20 * ws, -134, ll1, ll2, robe_hi, robe_lo, skin_hi, skin_lo, ws)
    draw_leg(c, 20 * ws, -134, rl1, rl2, robe_hi, robe_lo, skin_hi, skin_lo, ws)

    # Back Arm
    sleeve_hi = robe_hi if spec.costume == "armor" else skin_hi
    sleeve_lo = robe_lo if spec.costume == "armor" else skin_lo
    draw_arm(c, -40 * ws, -248 + bob, ba1, ba2, skin_hi, skin_lo, sleeve_hi, sleeve_lo, ws=ws)

    # Torso + Flowing Dhoti/Saree Skirt
    c.save(); c.translate(0, -195 + bob); c.scale(1.0, breath)
    if spec.costume == "armor":
        grad_fill_stroke(c, lambda: rrect(c, -42 * ws, -68, 84 * ws, 132, 18), robe_hi, robe_lo, -42, -68, 42, 64, lw=2.4)
        grad_fill_stroke(c, lambda: rrect(c, -34 * ws, -58, 68 * ws, 78, 12), gold, gold_lo, -34, -58, 34, 20, lw=2.0)
    elif spec.costume == "saree":
        grad_fill_stroke(c, lambda: rrect(c, -34 * ws, -64, 68 * ws, 76, 16), robe_hi, robe_lo, -34, -64, 34, 12, lw=2.3)
        # Flowing saree drape
        def sk():
            c.new_sub_path(); c.move_to(-34 * ws, 8); c.line_to(34 * ws, 8); c.line_to(44 * ws, 128); c.line_to(-44 * ws, 128); c.close_path()
        grad_fill_stroke(c, sk, robe_hi, robe_lo, -40, 8, 40, 128, lw=2.3)
    else:
        grad_fill_stroke(c, lambda: rrect(c, -38 * ws, -66, 76 * ws, 124, 18), skin_hi, skin_lo, -38, -66, 38, 58, lw=2.3)
        # Dhoti wrap
        def dh():
            c.new_sub_path(); c.move_to(-38 * ws, 12); c.line_to(38 * ws, 12); c.line_to(42 * ws, 92); c.line_to(4, 102); c.line_to(-4, 102); c.line_to(-42 * ws, 92); c.close_path()
        grad_fill_stroke(c, dh, robe_hi, robe_lo, -40, 12, 40, 102, lw=2.3)

    # Diagonal Angavastram Sash
    def sh():
        c.new_sub_path(); c.move_to(-36 * ws, -62); c.line_to(-18 * ws, -64); c.line_to(38 * ws, 26); c.line_to(20 * ws, 42); c.close_path()
    grad_fill_stroke(c, sh, sash_hi, sash_lo, -36, -64, 38, 42, lw=2.0)

    # Necklace
    if spec.necklace == "rudraksha":
        c.set_source_rgba(0.32, 0.16, 0.10, alpha)
        for bi in range(-4, 5):
            bx = bi * 5.2; by = -54 + (16 - abs(bi) * 2.5)
            c.arc(bx, by, 3.0, 0, 2 * math.pi); c.fill()
    elif spec.necklace == "gold":
        c.set_source_rgba(*gold); c.set_line_width(4.0)
        c.arc(0, -60, 22 * ws, 0.25, math.pi - 0.25); c.stroke()
    c.restore()

    # Head
    c.save(); c.translate(0, -296 + bob * 1.1)
    c.rotate(math.sin(t * 1.4) * 0.025)
    draw_face(c, spec, t, expr, mouth, blink, look_x, look_y)
    c.restore()

    # Front Arm
    draw_arm(c, 40 * ws, -248 + bob, fa1, fa2, skin_hi, skin_lo, sleeve_hi, sleeve_lo, ws=ws)

    # Story Props (bow | gada | sword)
    if spec.prop == "bow":
        c.save(); c.translate(-48 * ws, -220 + bob); c.rotate(-0.12)
        c.set_source_rgba(0.92, 0.88, 0.80, 0.85 * alpha); c.set_line_width(1.6)
        c.move_to(0, -110); c.line_to(0, 110); c.stroke()
        c.set_source_rgba(*gold); c.set_line_width(5.5)
        c.move_to(0, -110); c.curve_to(-32, -50, -32, 50, 0, 110); c.stroke()
        c.restore()
    elif spec.prop == "gada":
        c.save(); c.translate(58 * ws, -155 + bob); c.rotate(0.15)
        grad_fill_stroke(c, lambda: rrect(c, -4, -65, 8, 95, 4), gold, gold_lo, -4, -65, 4, 30, lw=2.0)
        grad_fill_stroke(c, lambda: c.arc(0, -78, 22, 0, 2 * math.pi), gold, gold_lo, -22, -100, 22, -56, lw=2.2)
        c.restore()
    elif spec.prop == "sword":
        c.save(); c.translate(56 * ws, -195 + bob); c.rotate(0.25)
        grad_fill_stroke(c, lambda: rrect(c, -6, -115, 12, 105, 4), hx("#cfd8e3", alpha), hx("#7a8694", alpha), -6, -115, 6, -10, lw=2.0)
        grad_fill_stroke(c, lambda: rrect(c, -16, -12, 32, 8, 3), gold, gold_lo, -16, -12, 16, -4, lw=1.8)
        c.restore()

    c.restore()
