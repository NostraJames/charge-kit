# charge-kit: field case for a WHOOP 4.0 slide-on puck, a Garmin Fenix charger
# clip, a Garmin Rally 210 pedal adapter and about 2 m of cable.
# Scheme A "Nostromo Issue": black shell, tan lettering/plates, yellow hazard band.
# Printed lying open with a print-in-place hinge; tan and yellow are inlaid only
# in the first 0.6 mm of the lid top, so just a few colour changes.
#
# Units: 1 Blender unit = 1 mm. Run: blender -b --python build.py

import bpy, bmesh, math
from mathutils import Vector

# ---- Parameters (mm) ----------------------------------------------------
# Pocket sizes are GUESSES (puck measured by spec sheet, the rest not measured).
WHOOP = (46.0, 45.0)             # puck 35-43 x 37-42 x 20 mm, plus play
FENIX = (35.0, 29.6)             # proprietary charging clip, guess
RALLY = (25.0, 25.0)             # Rally 210 adapter, ~20 x 20 plus play
L_OUT, W_OUT = 130.0, 86.0
H_BASE, H_LID = 26.0, 14.0       # closed: 40 mm tall
WALL_BASE, WALL_LID = 4.5, 3.0
FLOOR, TOP = 3.0, 4.0
CORNER = 7.0
LIP_H, LIP_GAP = 3.0, 0.3
DIVIDER, DIV_H = 2.4, 12.0       # pocket walls, height above the floor
POST_D, POST_H = 22.0, 14.0      # cable spool post
HINGE_R, PIN_R, PIN_GAP = 4.5, 2.0, 0.4
KNUCKLES, KNUCKLE_GAP, HINGE_SPAN = 5, 0.6, 100.0
AXIS_Y = W_OUT / 2 + HINGE_R + 0.5
AXIS_Z = (H_BASE + H_LID) / 2
INLAY = 0.6
LATCH_W, LATCH_T = 34.0, 2.0
LATCH_GAP = 0.15
HOOK = 1.5
HOOK_Z = 9.9
HOOK_RAMP, HOOK_FLAT, HOOK_CATCH = 1.2, 0.4, 0.25
LATCH_FIT = 0.2
FONT = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"

L_IN = L_OUT - 2 * WALL_BASE
W_IN = W_OUT - 2 * WALL_BASE
Z_TOP = H_BASE + H_LID

# Interior layout, in mm from the interior front-left corner (x right, y towards the hinge).
X_SPINE = WHOOP[0]                                   # wall between the left column and the rest
Y_WHOOP0 = W_IN - WHOOP[1]
X_RALLY0 = X_SPINE + DIVIDER
X_RALLY1 = X_RALLY0 + RALLY[0]
Y_RALLY0 = W_IN - RALLY[1]
POST_XY = (92.0, 25.0)


def I(ix, iy):
    """Interior coordinates -> case coordinates."""
    return (-L_IN / 2 + ix, -W_IN / 2 + iy)


def solver():
    items = [i.identifier for i in bpy.types.BooleanModifier.bl_rna.properties["solver"].enum_items]
    return "MANIFOLD" if "MANIFOLD" in items else "EXACT"


def octo(name, cx, cy, lx, ly, z0, z1, c):
    """A prism with a chamfered-rectangle footprint."""
    hx, hy = lx / 2, ly / 2
    c = min(c, hx - 0.01, hy - 0.01) if c > 0 else 0
    if c > 0:
        pts = [(-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c),
               (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c)]
    else:
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    return prism(name, [(cx + x, cy + y) for x, y in pts], z0, z1)


def prism(name, pts, z0, z1):
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def cyl_x(name, x0, x1, y, z, r, seg=48):
    """A cylinder along X."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=x1 - x0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "Y"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=((x0 + x1) / 2, y, z))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def cyl_z(name, x, y, z0, z1, r, seg=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0 + z1) / 2))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def prism_x(name, pts_yz, x0, x1):
    """A prism with a (y, z) profile, running along X."""
    ob = prism(name, [(y, z) for y, z in pts_yz], x0, x1)
    # (y, z, x) -> (x, y, z): a cyclic swap, so faces keep their winding.
    from mathutils import Matrix
    ob.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    ob.data.update()
    return ob


def boolean(target, tools, op):
    for t in tools if isinstance(tools, (list, tuple)) else [tools]:
        m = target.modifiers.new("b", "BOOLEAN")
        m.operation = op
        m.solver = solver()
        m.object = t
        with bpy.context.temp_override(object=target, active_object=target, selected_objects=[target]):
            bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(t, do_unlink=True)
    return target


def knuckle_spans():
    k = (HINGE_SPAN - (KNUCKLES - 1) * KNUCKLE_GAP) / KNUCKLES
    x = -HINGE_SPAN / 2
    spans = []
    for i in range(KNUCKLES):
        spans.append((x, x + k))
        x += k + KNUCKLE_GAP
    return spans



# ---- Base ---------------------------------------------------------------
def build_base():
    base = octo("Base", 0, 0, L_OUT, W_OUT, 0, H_BASE, CORNER)
    inset = WALL_LID + LIP_GAP
    lip = octo("lip", 0, 0, L_OUT - 2 * inset, W_OUT - 2 * inset, H_BASE - 0.01, H_BASE + LIP_H, CORNER - inset * 0.6)
    boolean(base, lip, "UNION")
    cav = octo("cav", 0, 0, L_IN, W_IN, FLOOR, H_BASE + LIP_H + 1, CORNER - WALL_BASE * 0.6)
    boolean(base, cav, "DIFFERENCE")

    def wall(x0, x1, y0, y1, name="w"):
        cx, cy = I((x0 + x1) / 2, (y0 + y1) / 2)
        return octo(name, cx, cy, x1 - x0, y1 - y0, FLOOR - 0.01, FLOOR + DIV_H, 0)

    walls = [
        wall(X_SPINE, X_SPINE + DIVIDER, -0.2, W_IN + 0.2),                   # spine
        wall(-0.2, X_SPINE, Y_WHOOP0 - DIVIDER, Y_WHOOP0),                    # whoop / fenix
        wall(X_RALLY0 - 0.2, X_RALLY1 + DIVIDER, Y_RALLY0 - DIVIDER, Y_RALLY0),   # under the rally pocket
        wall(X_RALLY1, X_RALLY1 + DIVIDER, Y_RALLY0 - DIVIDER, W_IN + 0.2),    # right of the rally pocket
    ]
    for w in walls:
        boolean(base, w, "UNION")
    # Finger scoops: through the spine beside the puck, and the whoop/fenix wall.
    sx, sy = I(X_SPINE + DIVIDER / 2, Y_WHOOP0 + WHOOP[1] / 2)
    boolean(base, octo("n1", sx, sy, DIVIDER + 2, 14, FLOOR + DIV_H - 7, FLOOR + DIV_H + 1, 3), "DIFFERENCE")
    sx, sy = I(WHOOP[0] / 2, Y_WHOOP0 - DIVIDER / 2)
    boolean(base, octo("n2", sx, sy, 14, DIVIDER + 2, FLOOR + DIV_H - 7, FLOOR + DIV_H + 1, 3), "DIFFERENCE")

    # Spool post in the cable bay, with a slot to tuck a plug end in.
    px, py = I(*POST_XY)
    boolean(base, cyl_z("post", px, py, FLOOR - 0.01, FLOOR + POST_H, POST_D / 2), "UNION")
    boolean(base, cyl_z("core", px, py, FLOOR + 2, FLOOR + POST_H + 1, POST_D / 2 - 2.2), "DIFFERENCE")
    boolean(base, octo("slot", px, py - POST_D / 2, 6, POST_D / 2, FLOOR + 4, FLOOR + POST_H + 1, 0), "DIFFERENCE")

    # Two grooves around the sides.
    for zg in (7.0, 13.0):
        g_out = octo("g", 0, 0, L_OUT + 4, W_OUT + 4, zg - 0.6, zg + 0.6, CORNER + 2)
        g_in = octo("gi", 0, 0, L_OUT - 1.6, W_OUT - 1.6, zg - 1, zg + 1, CORNER - 0.6)
        boolean(g_out, g_in, "DIFFERENCE")
        boolean(base, g_out, "DIFFERENCE")
    # Vent slots on the front, either side of the latch.
    vents = []
    for side in (-1, 1):
        for k in range(8):
            vents.append(octo("v", side * (22 + k * 4.2), -W_OUT / 2, 1.8, 1.6, 16.0, 24.0, 0))
    boolean(base, vents, "DIFFERENCE")
    # Latch groove.
    face = -W_OUT / 2
    z0, z3 = HOOK_Z - LATCH_FIT, HOOK_Z + HOOK_RAMP + HOOK_FLAT + HOOK_CATCH + LATCH_FIT
    z1, z2 = HOOK_Z + HOOK_RAMP - LATCH_FIT * 0.4, HOOK_Z + HOOK_RAMP + HOOK_FLAT + LATCH_FIT * 0.6
    d = HOOK + LATCH_FIT
    groove = prism_x("lg", [(face - 1, z0), (face, z0), (face + d, z1), (face + d, z2),
                            (face + d * 0.3, z3), (face - 1, z3)], -LATCH_W / 2 - 1, LATCH_W / 2 + 1)
    boolean(base, groove, "DIFFERENCE")
    # Hinge: base knuckles 1, 3, 5 and the continuous pin.
    spans = knuckle_spans()
    for i, (x0, x1) in enumerate(spans):
        if i % 2 == 0:
            boolean(base, cyl_x("k", x0, x1, AXIS_Y, AXIS_Z, HINGE_R), "UNION")
            br = octo("br", (x0 + x1) / 2, (W_OUT / 2 - 0.5 + AXIS_Y) / 2, x1 - x0, AXIS_Y - W_OUT / 2 + 0.5,
                      AXIS_Z - HINGE_R, AXIS_Z + HINGE_R, 0)
            boolean(base, br, "UNION")
    boolean(base, cyl_x("pin", spans[0][0] + 1, spans[-1][1] - 1, AXIS_Y, AXIS_Z, PIN_R), "UNION")
    return base


def text_mesh(text, size, cx, cy, z0, z1, align="CENTER", flip=False):
    """Text as a mesh from z0 to z1, centred on (cx, cy). flip=True turns it over
    (reads from below), for the labels engraved into the lid ceiling."""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = text
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x, cu.align_y = align, "CENTER"
    cu.extrude = (z1 - z0) / 2
    tob = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(tob)
    tob.location = (cx, cy, (z0 + z1) / 2)
    if flip:
        tob.rotation_euler.x = math.pi
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(dg))
    mob = bpy.data.objects.new("txt_mesh", me)
    mob.matrix_world = tob.matrix_world
    bpy.context.collection.objects.link(mob)
    bpy.data.objects.remove(tob, do_unlink=True)
    me.transform(mob.matrix_world); mob.matrix_world.identity()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bm.to_mesh(me); bm.free()
    return mob


# ---- Lid (modelled closed, on top of the base) ---------------------------
def build_lid():
    lid = octo("Lid", 0, 0, L_OUT, W_OUT, H_BASE, Z_TOP, CORNER)
    cav = octo("cav", 0, 0, L_OUT - 2 * WALL_LID, W_OUT - 2 * WALL_LID, H_BASE - 1, Z_TOP - TOP,
               CORNER - WALL_LID * 0.6)
    boolean(lid, cav, "DIFFERENCE")
    zg = H_BASE + 6
    g_out = octo("g", 0, 0, L_OUT + 4, W_OUT + 4, zg - 0.6, zg + 0.6, CORNER + 2)
    g_in = octo("gi", 0, 0, L_OUT - 1.6, W_OUT - 1.6, zg - 1, zg + 1, CORNER - 0.6)
    boolean(g_out, g_in, "DIFFERENCE")
    boolean(lid, g_out, "DIFFERENCE")
    # Pocket labels engraved 0.4 mm into the lid ceiling (readable when the lid is open).
    ceil = Z_TOP - TOP
    for text, size, ix, iy in (("01 WHOOP", 5.0, WHOOP[0] / 2, Y_WHOOP0 + WHOOP[1] / 2),
                               ("02 FENIX", 5.0, FENIX[0] / 2, FENIX[1] / 2),
                               ("03 RALLY", 4.0, (X_RALLY0 + X_RALLY1) / 2, Y_RALLY0 + RALLY[1] / 2),
                               ("CABLE STOW", 4.0, 98.0, 63.0)):
        x, y = I(ix, iy)
        boolean(lid, text_mesh(text, size, x, y, ceil - 0.1, ceil + 0.4, flip=True), "DIFFERENCE")
    # Latch on the front.
    face = -W_OUT / 2
    y_in = face - LATCH_GAP
    tab_bot = HOOK_Z - 0.5
    boolean(lid, octo("tab", 0, y_in - LATCH_T / 2, LATCH_W, LATCH_T, tab_bot, H_BASE + 3, 0), "UNION")
    boolean(lid, octo("tj", 0, face + WALL_LID / 2 - 0.5, LATCH_W, WALL_LID + 1, H_BASE, H_BASE + 3, 0), "UNION")
    gus = prism_x("gus", [(y_in - LATCH_T + 0.01, H_BASE + 3), (y_in - LATCH_T - 1.5, H_BASE + 3),
                          (y_in - LATCH_T + 0.01, H_BASE - 1.5)], -LATCH_W / 2, LATCH_W / 2)
    boolean(lid, gus, "UNION")
    z1 = HOOK_Z + HOOK_RAMP; z2 = z1 + HOOK_FLAT; z3 = z2 + HOOK_CATCH
    hook = prism_x("hook", [(y_in - 0.5, HOOK_Z), (y_in, HOOK_Z), (face + HOOK, z1),
                            (face + HOOK, z2), (y_in, z3), (y_in - 0.5, z3)], -LATCH_W / 2 + 2, LATCH_W / 2 - 2)
    boolean(lid, hook, "UNION")
    boolean(lid, octo("pull", 0, y_in - LATCH_T - 0.6, LATCH_W, 1.6, tab_bot, tab_bot + 1.8, 0), "UNION")
    # Hinge: lid knuckles 2 and 4.
    for i, (x0, x1) in enumerate(knuckle_spans()):
        if i % 2 == 1:
            boolean(lid, cyl_x("k", x0, x1, AXIS_Y, AXIS_Z, HINGE_R), "UNION")
            a = octo("ba", (x0 + x1) / 2, (W_OUT / 2 + 0.5 + AXIS_Y) / 2, x1 - x0, AXIS_Y - W_OUT / 2 - 0.5,
                     AXIS_Z, H_BASE + 3, 0)
            boolean(lid, a, "UNION")
            b = octo("bb", (x0 + x1) / 2, (W_OUT / 2 - 1.5 + AXIS_Y) / 2, x1 - x0, AXIS_Y - W_OUT / 2 + 1.5,
                     H_BASE + 0.3, H_BASE + 3, 0)
            boolean(lid, b, "UNION")
            boolean(lid, cyl_x("bore", x0 - 1, x1 + 1, AXIS_Y, AXIS_Z, PIN_R + PIN_GAP), "DIFFERENCE")
    return lid


# ---- Lid top artwork: tan (lettering, plates, logo) and yellow (hazard band) ----
def P(cx, cy):
    """Mockup canvas coordinates (130 x 86, y down, top = hinge side) -> case x, y."""
    return (cx - L_OUT / 2, W_OUT / 2 - cy)


def seg(p0, p1, w, z0, z1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ox, oy = -dy / n * w / 2, dx / n * w / 2
    ex, ey = dx / n * w * .3, dy / n * w * .3          # square the ends a little so joints overlap
    pts = [(x0 - ex + ox, y0 - ey + oy), (x1 + ex + ox, y1 + ey + oy), (x1 + ex - ox, y1 + ey - oy), (x0 - ex - ox, y0 - ey - oy)]
    return prism("seg", pts, z0, z1)


def poly_line(pts, w, z0, z1):
    return [seg(pts[i], pts[i + 1], w, z0, z1) for i in range(len(pts) - 1)]


def hexagon(cx, cy, r, z0, z1):
    return prism("hex", [(cx + r * math.cos(math.pi / 3 * i + math.pi / 6), cy + r * math.sin(math.pi / 3 * i + math.pi / 6)) for i in range(6)], z0, z1)


def union_all(parts):
    first = parts[0]
    if len(parts) > 1:
        boolean(first, parts[1:], "UNION")
    return first


def build_art(lid):
    z0, z1 = Z_TOP - INLAY, Z_TOP + 0.01
    zt = Z_TOP + 0.01
    tan, plate_txt, yel = [], [], []
    # frame
    fo = octo("fo", 0, 0, L_OUT - 10, W_OUT - 10, z0, zt, 0)
    boolean(fo, octo("fi", 0, 0, L_OUT - 11.8, W_OUT - 11.8, z0 - 1, zt + 1, 0), "DIFFERENCE")
    tan.append(fo)
    # logo: hexagon ring, W chevrons, underline
    cx, cy = P(24, 26); r = 14.0
    ring = hexagon(cx, cy, r, z0, zt)
    boolean(ring, hexagon(cx, cy, r * 0.84, z0 - 1, zt + 1), "DIFFERENCE")
    tan.append(ring)
    w_pts = [(cx - .55 * r, cy + .35 * r), (cx - .27 * r, cy - .4 * r), (cx, cy + .1 * r), (cx + .27 * r, cy - .4 * r), (cx + .55 * r, cy + .35 * r)]
    tan += poly_line(w_pts, r * .17, z0, zt)
    tan.append(octo("ul", cx, cy - .6 * r, 1.1 * r, r * .12, z0, zt, 0))
    # header text
    for s, size, x, y in (("NOSTROMO", 11.0, 44, 20), ("POWER SYSTEMS", 7.5, 44, 30), ("UNIT PWR-03 // FIELD KIT", 3.9, 44, 38)):
        tx, ty = P(x, y)
        tan.append(text_mesh(s, size, tx, ty, z0, zt, align="LEFT"))
    # circuit lines and dots
    for pts in ([(106, 12), (116, 12), (120, 16), (120, 36)], [(106, 18), (112, 18), (115, 21), (115, 36)], [(106, 24), (108, 24), (110, 26), (110, 36)]):
        tan += poly_line([P(*p) for p in pts], 0.8, z0, zt)
    for dx in (120, 115, 110):
        x, y = P(dx, 38)
        yel.append(cyl_z("dot", x, y, z0, zt, 1.6, 24))
    # label plates, text knocked out of them
    for i, (n, name, sub) in enumerate((("01", "WHOOP 4.0", "SLIDE-ON PUCK"), ("02", "FENIX", "PROPRIETARY CLIP"), ("03", "RALLY 210", "PEDAL ADAPTER"))):
        px, py = 9 + i * 39.5, 45
        x, y = P(px + 18.25, py + 8)
        tan.append(octo("plate", x, y, 36.5, 16, z0, zt, 0))
        for s, size, ox, oy in ((n, 4.0, 2, 3.8), (name, 5.4, 2, 9), (sub, 3.1, 2, 13.4)):
            tx, ty = P(px + ox, py + oy)
            plate_txt.append(text_mesh(s, size, tx, ty, z0 - 0.5, zt + 0.5, align="LEFT"))
    # warning line
    tx, ty = P(10, 65.5)
    tan.append(text_mesh("WARNING: LI-ION / KEEP DRY / SN 0173-MMXII", 3.3, tx, ty, z0, zt, align="LEFT"))
    # yellow hazard band: x 5..125, canvas y 69..77, stripes lean like the mockup
    bx, by = P(5, 77)
    h = 8.0; s = h * .9; stripes = []
    i = -h
    while i < 120 + h:
        a, b = P(5 + i, 77), P(5 + i + s * .8, 77)
        c, d = P(5 + i + s * .8 + h, 69), P(5 + i + h, 69)
        stripes.append(prism("st", [a, b, c, d], z0, zt)); i += s * 1.6
    band = union_all(stripes)
    cxb, cyb = P(65, 73)
    boolean(band, octo("clip", cxb, cyb, 120, h, z0 - 1, zt + 1, 0), "INTERSECT")
    yel.append(band)

    tan_o = union_all(tan)
    ptxt = union_all(plate_txt)
    boolean(tan_o, ptxt, "DIFFERENCE")
    yel_o = union_all(yel)
    keep = octo("keep", 0, 0, L_OUT - 2, W_OUT - 2, z0, Z_TOP, CORNER - 1)
    for o in (tan_o, yel_o):
        cutter = o.copy(); cutter.data = o.data.copy()
        bpy.context.collection.objects.link(cutter)
        boolean(lid, cutter, "DIFFERENCE")
        k = keep.copy(); k.data = keep.data.copy(); bpy.context.collection.objects.link(k)
        boolean(o, k, "INTERSECT")
    bpy.data.objects.remove(keep, do_unlink=True)
    tan_o.name, yel_o.name = "Lid_Tan", "Lid_Yellow"
    return tan_o, yel_o


def materials():
    def mat(name, rgb, rough):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = (*rgb, 1)
        p.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*rgb, 1)
        return m
    return (mat("WY Black", (0.018, 0.018, 0.02), 0.55), mat("WY Tan", (0.58, 0.44, 0.23), 0.55),
            mat("WY Yellow", (0.95, 0.62, 0.02), 0.45))


def build():
    for name in ("Base", "Lid", "Lid_Tan", "Lid_Yellow", "Hinge"):
        if (o := bpy.data.objects.get(name)):
            bpy.data.objects.remove(o, do_unlink=True)
    black, tan_m, yellow_m = materials()
    base = build_base()
    lid = build_lid()
    tan, yellow = build_art(lid)
    for o, m in ((base, black), (lid, black), (tan, tan_m), (yellow, yellow_m)):
        o.data.materials.clear(); o.data.materials.append(m)
    hinge = bpy.data.objects.new("Hinge", None)
    bpy.context.collection.objects.link(hinge)
    hinge.location = (0, AXIS_Y, AXIS_Z)
    hinge.empty_display_type = "ARROWS"; hinge.empty_display_size = 10
    bpy.context.view_layer.update()
    for o in (lid, tan, yellow):
        o.parent = hinge
        o.matrix_parent_inverse = hinge.matrix_world.inverted()
    return base, lid, tan, yellow, hinge


def export_3mf(path, objects=None, open_angle=-180):
    """Writes the case in its print layout (lid open flat) as a 3MF: one
    object per Blender object, coloured by its material, so a slicer (or
    Oma3dprint) knows which filament each part takes."""
    import zipfile
    hinge = bpy.data.objects["Hinge"]
    names = objects or ["Base", "Lid", "Lid_Tan", "Lid_Yellow"]
    # Pose the lid open without touching its animation.
    ad = hinge.animation_data
    action, slot = (ad.action, getattr(ad, "action_slot", None)) if ad else (None, None)
    if ad:
        ad.action = None
    saved = hinge.rotation_euler.x
    hinge.rotation_euler.x = math.radians(open_angle)
    bpy.context.view_layer.update()

    def srgb(c):
        c = max(0.0, min(1.0, c))
        return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

    colors, objs = [], []
    for n in names:
        ob = bpy.data.objects[n]
        mat = ob.active_material
        rgb = tuple(mat.diffuse_color[:3]) if mat else (0.5, 0.5, 0.5)
        hexc = "#%02X%02X%02X" % tuple(round(srgb(c) * 255) for c in rgb)
        label = mat.name if mat else n
        if hexc not in [c for c, _ in colors]:
            colors.append((hexc, label))
        me = ob.data.copy()
        me.transform(ob.matrix_world)
        me.calc_loop_triangles()
        verts = "".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % v.co[:] for v in me.vertices)
        tris = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t.vertices) for t in me.loop_triangles)
        objs.append((n, [c for c, _ in colors].index(hexc), verts, tris))
        bpy.data.meshes.remove(me)

    hinge.rotation_euler.x = saved
    if ad:
        ad.action = action
        if slot is not None:
            ad.action_slot = slot
    bpy.context.view_layer.update()

    bases = "".join('<base name="%s" displaycolor="%s"/>' % (label, c) for c, label in colors)
    objects_xml = "".join(
        '<object id="%d" name="%s" type="model" pid="1" pindex="%d"><mesh><vertices>%s</vertices>'
        '<triangles>%s</triangles></mesh></object>' % (i + 2, n, idx, v, t)
        for i, (n, idx, v, t) in enumerate(objs))
    items = "".join('<item objectid="%d"/>' % (i + 2) for i in range(len(objs)))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">Blender charge-kit</metadata>'
             '<resources><basematerials id="1">%s</basematerials>%s</resources>'
             '<build>%s</build></model>' % (bases, objects_xml, items))
    content_types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                     '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    tmp = path + ".part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
    # Written beside, then moved in, so a watcher never sees half a file.
    import os
    os.replace(tmp, path)
    return [c for c, _ in colors]
