"""In-memory measurement cases for Blender, never a production gait."""

import json
from math import radians
import os
from pathlib import Path
import runpy
import sys

import bpy
from mathutils import Quaternion


plan = json.loads(Path(sys.argv[-1]).read_text())
script = sys.argv[sys.argv.index('--') - 1]
checker = runpy.run_path(script)
measure = checker['check_clip']
scene = bpy.context.scene
scene.render.fps = 24
scene.unit_settings.scale_length = 0.5
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = plan['armature']
bones = rig.data.edit_bones
root = bones[0]
root.name = 'Root'
root.tail = (0, 1, 0)
for name in plan['limits_deg']:
    bone = bones.new(name)
    bone.head, bone.tail = (0, 0, 0), (0, 1, 0)
    bone.parent = root
bpy.ops.object.mode_set(mode='OBJECT')


def key(frame, name, degrees=0, offset=0):
    joint = rig.pose.bones[name]
    joint.rotation_mode = 'XYZ'
    joint.rotation_euler.x = radians(degrees)
    joint.keyframe_insert('rotation_euler', frame=frame)
    joint.location.x = offset
    joint.keyframe_insert('location', frame=frame)


def gait(travel=False):
    for i in range(25):
        key(i + 1, 'Root', offset=0.1 * i if travel else 0)
        for side, phase in [('L', 1), ('R', 13)]:
            t = (i + phase) % 24
            key(i + 1, 'Foot.' + side, offset=-0.1 * min(t, 24 - t))
        key(i + 1, 'Wrist.L')
        key(i + 1, 'Elbow.R')


def expect(*failures, **changes):
    scene.frame_set(7, subframe=0.25)
    report = measure(dict(plan, **changes))
    assert scene.frame_current == 7 and scene.frame_subframe == 0.25
    assert set(report['failures']) == set(failures), report
    assert report['status'] == ('fail' if failures else 'pass')
    return report


gait()
rig.animation_data.action.name = plan['action']
expect()
step = checker['rotation_step']
q = Quaternion((1, 0, 0), radians(23))
assert step(q, -q).length < 0.001
short = step(Quaternion((1, 0, 0), radians(179)), Quaternion((1, 0, 0), radians(-179)))
assert abs(short.x - 2) < 0.001, short
wrap = dict(plan['contacts'][0], start=24, end=4)
expect(contacts=[wrap, plan['contacts'][1]])
gait(travel=True)
expect(mode='root_motion')
expect(mode='root_motion', contacts=[wrap, plan['contacts'][1]])
expect('slide_m', 'seam_m')
gait()

# A rotating foot can move the sole without moving the ankle.
key(5, 'Foot.L', degrees=5, offset=-0.5)
expect()
sole = dict(plan['contacts'][0], offset=[0, 0.2, 0])
expect('slide_m', contacts=[sole, plan['contacts'][1]])
key(5, 'Foot.L', offset=-0.5)

# A reversal can snap even when both angular speeds are below the cap.
key(8, 'Wrist.L', 10)
expect('jump_deg_s')
key(8, 'Wrist.L', 100)
expect('jump_deg_s', 'speed_deg_s', 'limit_deg')
key(8, 'Wrist.L', 0)
key(7, 'Elbow.R', -5)
expect('limit_deg')
key(7, 'Elbow.R', 0)
key(9, 'Wrist.L', offset=0.2)
expect('jump_m_s')
key(9, 'Wrist.L', 0)

# Equal endpoint poses do not guarantee either velocity matches.
key(24, 'Wrist.L', 4, 0.02)
expect('seam_deg_s', 'seam_m_s')
expect(loop=False)
key(24, 'Wrist.L', 0)
key(25, 'Wrist.L', 3, 0.02)
expect('seam_deg', 'seam_m', 'seam_deg_s', 'seam_m_s')
key(25, 'Wrist.L', 0.01)
expect('seam_deg', tolerances=dict(plan['tolerances'], seam_deg=0.005))
key(25, 'Wrist.L', 0)
for change in [
    dict(action='Other'),
    dict(slot='Other'),
    dict(fps=60),
    dict(limits_deg={'Missing': {'Z': [-1, 1]}}),
]:
    try:
        measure(dict(plan, **change))
    except ValueError:
        pass
    else:
        raise AssertionError(change)

# Only another slot spans these samples. The active one would extrapolate a
# static pose that passes every contact and snap check on a one-shot.
shifted = dict(plan, start=101, end=125, mode='root_motion', loop=False)
shifted['contacts'] = [
    dict(c, start=c['start'] + 100, end=c['end'] + 100) for c in plan['contacts']
]
animation = rig.animation_data
original = animation.action
if hasattr(animation, 'action_slot'):
    multi = original.copy()
    other = multi.slots.new('OBJECT', 'Other')
    bag = multi.layers[0].strips[0].channelbag(other, ensure=True)
    curve = bag.fcurves.new('location')
    curve.keyframe_points.add(2)
    curve.keyframe_points[0].co = 101, 0
    curve.keyframe_points[1].co = 125, 1
    animation.action = multi
    animation.action_slot = multi.slots[0]
    shifted.update(action=multi.name, slot=animation.action_slot.identifier)
    expect(action=multi.name, slot=shifted['slot'])
try:
    result = measure(shifted)
except ValueError as error:
    assert 'range' in str(error)
else:
    raise AssertionError(result)
finally:
    animation.action = original

if os.environ['BREAK_PLANT'] == '1':
    key(5, 'Foot.L', offset=-0.45)
