# Build the case and export print/*.stl + print/charge_kit.3mf.
# Run: cd <repo> && blender -b --python build.py
import bpy, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + "/case.py").read())
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
base, lid, tan, yellow, hinge = build()
os.makedirs(HERE + "/print", exist_ok=True)
P = HERE + "/print/"
hinge.rotation_euler.x = math.radians(-180); bpy.context.view_layer.update()
def stl(path, names):
    bpy.ops.object.select_all(action="DESELECT")
    for n in names: bpy.data.objects[n].select_set(True)
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)
stl(P + "case_black.stl", ["Base", "Lid"])
stl(P + "case_tan.stl", ["Lid_Tan"])
stl(P + "case_yellow.stl", ["Lid_Yellow"])
stl(P + "case_onecolor.stl", ["Base", "Lid", "Lid_Tan", "Lid_Yellow"])
for n in ("Base", "Lid", "Lid_Tan", "Lid_Yellow"):
    o = bpy.data.objects[n]; zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    ys = [(o.matrix_world @ v.co).y for v in o.data.vertices]
    print(n, "z", round(min(zs), 2), round(max(zs), 2), "y", round(min(ys), 1), round(max(ys), 1))
hinge.rotation_euler.x = 0
bpy.context.view_layer.update()
export_3mf(P + "charge_kit.3mf")
if os.environ.get("SAVE_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=HERE + "/charge_kit.blend")
