"""render a still: python rset.py -- file.blend out.png frame [res samples] [cam x,y,z target x,y,z lens fstop]"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
sc = bpy.context.scene
sc.render.resolution_x = int(a[3]) if len(a) > 3 else 1280
sc.render.resolution_y = sc.render.resolution_x * 3 // 4
sc.cycles.samples = int(a[4]) if len(a) > 4 else 96
sc.cycles.use_denoising = True
sc.frame_set(int(a[2]))
cam = sc.camera
if len(a) > 6:
    loc = Vector(tuple(float(x) for x in a[5].split(',')))
    tgt = Vector(tuple(float(x) for x in a[6].split(',')))
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.focus_distance = (tgt - loc).length
    if len(a) > 7:
        cam.data.lens = float(a[7])
    if len(a) > 8:
        cam.data.dof.aperture_fstop = float(a[8])
sc.render.filepath = a[1]
bpy.ops.render.render(write_still=True)
