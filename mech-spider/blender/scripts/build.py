"""Regenerates spider.blend (walk cycle), spider_exploded.blend and the web GLB.
run:  python build.py      (pip bpy==5.2.5 in a venv; WEB_OUT=<dir> for the GLB)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from spider import *

OUT = '/mnt/project-files/mech-spider/blender'
WEB = os.environ.get('WEB_OUT', '/home/claude/work/web')
os.makedirs(OUT, exist_ok=True)
os.makedirs(WEB, exist_ok=True)


def finish_scene(target, dist, h, frames=240, lens=50):
    studio(target, dist, h, lens=lens)
    softboxes(target, 0.6)
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.6
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    sc.frame_end = frames
    sc.render.fps = 30
    sc.camera.data.clip_start = 0.005
    sc.camera.data.dof.use_dof = True
    sc.camera.data.dof.aperture_fstop = 5.6
    sc.camera.data.dof.focus_distance = dist


def save(name):
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name), compress=True)


def interp_linear(objs):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            try:
                for fc in ad.action.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = 'LINEAR'
            except Exception:
                pass


# ---- 1. walking scene ----
reset()
root, body, legs = build_spider()
g = Gait()
g.init()
FR = 240
for f in range(1, FR + 1):
    t = (f - 1) / 30
    v = 0.0 if t < 0.4 else min(26.0, (t - 0.4) * 40)
    w = 0.0 if t < 3.5 else (0.32 if t < 6.5 else 0.0)
    if f > 1:
        g.step(1 / 30, v, w)
    body.location = g.pos
    body.rotation_euler = (0, 0, g.head)
    body.keyframe_insert('location', frame=f)
    body.keyframe_insert('rotation_euler', index=2, frame=f)
    apply_pose(legs, body, g.P, g.pose(), frame=f)
finish_scene((0.0, -0.06, 0.02), 0.34, 0.16, FR, lens=45)
cam = bpy.context.scene.camera
cam.location = (0.24, -0.27, 0.13)
cam.rotation_euler = (Vector((-0.01, -0.07, 0.015)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.focus_distance = (Vector((-0.01, -0.07, 0.02)) - cam.location).length
bpy.context.scene.frame_set(90)
save('spider.blend')

# ---- 2. exploded scene ----
reset()
root, body, legs = build_spider()
stand(legs, body)
compute_explode(body)
bpy.context.view_layer.update()
bw = body.matrix_world.copy()
moves = []
for o in PART_LIST:
    w_off = bw.to_3x3() @ Vector(o['ex'])
    l_off = o.parent.matrix_world.to_3x3().inverted() @ w_off
    moves.append((o, l_off))
for o, l in moves:
    o.location = o.location + l * 1.6
finish_scene((0, 0, 0.03), 0.42, 0.22, 1, lens=40)
save('spider_exploded.blend')

# ---- 3. GLB (rest pose: every animated node at identity rotation) ----
reset()
root, body, legs = build_spider()
stand(legs, body)
compute_explode(body)
for nm, L in legs.items():
    for k in ('yaw', 'femur', 'tibia', 'drive'):
        L[k].rotation_euler = (0, 0, 0)
    for k in ('pc', 'pr'):
        L[k].location = (0, 0, 0)
        L[k].rotation_euler = (0, 0, 0)
for nm in ('CrownPivot', 'B_Pivot', 'A_Pivot', 'MotorRotor'):
    bpy.data.objects[nm].rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for o in [root] + list(root.children_recursive):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(WEB, 'spider.glb'), export_format='GLB', use_selection=True, export_apply=True,
                          export_animations=False, export_yup=True, export_cameras=False, export_lights=False,
                          export_extras=True, export_image_format='AUTO')
print('parts', len(PART_LIST))
print('done')
