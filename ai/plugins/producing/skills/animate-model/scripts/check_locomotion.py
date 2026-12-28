"""Check one straight gait plan or measure its evaluated Blender action."""

import argparse
from collections import namedtuple
import json
import math
from pathlib import Path
import sys


Joint = namedtuple('Joint', ['position', 'rotation', 'local'])
CHECKS = ('slide_m', 'limit_deg', 'speed_deg_s', 'jump_deg_s', 'jump_m_s')
LOOP_CHECKS = ('seam_m', 'seam_deg', 'seam_m_s', 'seam_deg_s')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def vector(value, size):
    return isinstance(value, list) and len(value) == size and all(map(number, value))


def named(value):
    return isinstance(value, str) and bool(value.strip())


def validate_plan(plan):
    """Check the measurement inputs without claiming evidence about a clip."""
    require(isinstance(plan, dict), 'Expected a gait plan object')
    for key in ('movement', 'action', 'armature', 'source', 'observation'):
        require(named(plan.get(key)), f'Missing {key}')
    if 'slot' in plan:
        require(named(plan['slot']), 'Missing action slot identifier')
    for key in ('fps', 'stride_m', 'cadence_spm', 'steps_per_stride'):
        require(number(plan.get(key)) and plan[key] > 0, f'Invalid {key}')
    require(type(plan['steps_per_stride']) is int, 'Use a whole step count')
    require(number(plan.get('torso_lean_deg')), 'Missing torso lean in degrees')
    require(vector(plan.get('follow_through_frames'), 2), 'Supply both arm offsets')
    require(type(plan.get('loop')) is bool, 'Specify loop behavior')
    require(plan.get('mode') in ('root_motion', 'in_place'), 'Unknown travel mode')
    require(
        vector(plan.get('direction'), 3) and any(plan['direction']),
        'Expected a nonzero travel direction',
    )
    start, end = plan.get('start'), plan.get('end')
    require(
        type(start) is int and type(end) is int and end - start >= 2,
        'Need at least three ordered frame samples',
    )

    contacts = plan.get('contacts')
    require(isinstance(contacts, list) and contacts, 'Missing contact windows')
    for contact in contacts:
        require(
            isinstance(contact, dict)
            and named(contact.get('bone'))
            and vector(contact.get('offset'), 3),
            'Invalid contact marker',
        )
        a, b = contact.get('start'), contact.get('end')
        require(
            type(a) is int
            and type(b) is int
            and start <= a <= end
            and start <= b <= end
            and (a < b or (plan['loop'] and 0 < a - b < end - start)),
            'Contact needs at least two distinct samples in the clip',
        )

    limits = plan.get('limits_deg')
    require(isinstance(limits, dict) and limits, 'Missing joint limits')
    for bone, axes in limits.items():
        require(named(bone) and isinstance(axes, dict) and axes, 'Missing joint axes')
        for axis, bounds in axes.items():
            require(
                axis in ('X', 'Y', 'Z')
                and vector(bounds, 2)
                and -180 <= bounds[0] <= bounds[1] <= 180,
                f'Invalid limits for {bone} {axis}',
            )
    tolerances = plan.get('tolerances')
    require(isinstance(tolerances, dict), 'Missing tolerances')
    for key in CHECKS + (LOOP_CHECKS if plan['loop'] else ()):
        require(number(tolerances.get(key)) and tolerances[key] >= 0, f'Invalid {key}')
    period = 60 * plan['steps_per_stride'] / plan['cadence_spm']
    stride_frames = period * plan['fps']
    speed = plan['stride_m'] / period
    require(0 < stride_frames < math.inf and 0 < speed < math.inf, 'Invalid gait timing')
    if plan['loop']:
        strides = round((end - start) / stride_frames)
        require(
            strides >= 1 and abs(end - start - strides * stride_frames) <= 0.5,
            'Loop duration must match whole strides to the nearest frame',
        )
    return {'status': 'plan_only', 'stride_frames': stride_frames, 'speed_m_s': speed}


def rotation_step(first, second):
    """Shortest rotation vector in degrees, including the sign of each axis."""
    from mathutils import Vector

    delta = first.rotation_difference(second)
    if delta.w < 0:
        delta = -delta
    # atan2 retains tiny seam errors even when the scalar part rounds to 1.
    axis = Vector((delta.x, delta.y, delta.z))
    sine = axis.length
    if sine == 0:
        return axis
    return axis * (math.degrees(2 * math.atan2(sine, delta.w)) / sine)


def sample_joint(rig, name, scale):
    bone = rig.pose.bones[name]
    world = rig.matrix_world @ bone.matrix
    parent = bone.parent
    kwargs = {}
    if parent:
        kwargs = dict(parent_matrix=parent.matrix, parent_matrix_local=parent.bone.matrix_local)
    local = bone.bone.convert_local_to_pose(
        bone.matrix, bone.bone.matrix_local, invert=True, **kwargs
    )
    return Joint(world.translation * scale, world.to_quaternion(), local.to_quaternion())


def bound_curves(animation):
    # Action.frame_range can include other slots or a manually set range.
    action = animation.action
    if not hasattr(animation, 'action_slot'):
        yield from action.fcurves
        return
    for layer in action.layers:
        for strip in layer.strips:
            bag = strip.channelbag(animation.action_slot)
            if bag:
                yield from bag.fcurves


def check_binding(rig, plan):
    require(rig and rig.type == 'ARMATURE', 'Missing armature in active view layer')
    animation = rig.animation_data
    require(
        animation and animation.action and animation.action.name == plan['action'],
        'Bind the specified action before sampling',
    )
    if hasattr(animation, 'action_slot'):
        slot = animation.action_slot
        require(slot is not None, 'No action slot bound')
        if 'slot' in plan or len(animation.action.slots) > 1:
            require(plan.get('slot') == slot.identifier, 'Specify the active slot identifier')
    else:
        require('slot' not in plan, 'Cannot verify the action slot in this Blender version')
    ranges = [
        curve.range()
        for curve in bound_curves(animation)
        if not curve.mute and not curve.is_empty
    ]
    require(ranges, 'No usable animation curves in the bound action slot')
    first = min(span[0] for span in ranges)
    last = max(span[1] for span in ranges)
    require(
        first <= plan['start'] and plan['end'] <= last,
        f'Plan outside the bound action slot frame range {first:g}–{last:g}',
    )
    require(
        not animation.use_nla
        or not any(track.strips and not track.mute for track in animation.nla_tracks),
        'Isolate the active action from NLA tracks on the verification copy',
    )
    require(rig.data.pose_position == 'POSE', 'Armature must evaluate the pose')


def check_seam(first, second, penultimate, last, displacement, fps, end, record):
    for name in first:
        a, b, c, d = first[name], second[name], penultimate[name], last[name]
        record('seam_m', (d.position - a.position - displacement).length, name, end)
        record('seam_deg', rotation_step(a.rotation, d.rotation).length, name, end)
        linear = (d.position - c.position) - (b.position - a.position)
        record('seam_m_s', linear.length * fps, name, end)
        incoming = rotation_step(c.rotation, d.rotation)
        outgoing = rotation_step(a.rotation, b.rotation)
        record('seam_deg_s', (incoming - outgoing).length * fps, name, end)


def check_clip(plan):
    import bpy
    from mathutils import Vector

    timing = validate_plan(plan)
    scene = bpy.context.scene
    fps = scene.render.fps / scene.render.fps_base
    require(math.isclose(fps, plan['fps'], rel_tol=1e-5), 'Scene fps mismatch')
    rig = bpy.context.view_layer.objects.get(plan['armature'])
    check_binding(rig, plan)
    limits, contacts = plan['limits_deg'], plan['contacts']
    names = {bone.name for bone in rig.data.bones if bone.use_deform}
    names.update(limits)
    names.update(c['bone'] for c in contacts)
    require(names <= set(rig.pose.bones.keys()), 'Missing measured bone on armature')
    names = sorted(names)
    start, end = plan['start'], plan['end']
    scale = scene.unit_settings.scale_length
    length = math.hypot(*plan['direction'])
    require(math.isfinite(length), 'Invalid travel direction')
    direction = Vector([component / length for component in plan['direction']])
    travel = direction * (timing['speed_m_s'] * (end - start) / fps)
    in_place = plan['mode'] == 'in_place'
    peaks = {}

    def record(metric, value, bone, frame):
        require(math.isfinite(value), f'Invalid {metric} on {bone} at {frame}')
        if metric not in peaks or value > peaks[metric]['value']:
            peaks[metric] = dict(
                value=value, bone=bone, frame=frame, threshold=plan['tolerances'][metric]
            )

    previous, velocities = {}, {}
    plants = [{} for _ in contacts]
    saved = scene.frame_current, scene.frame_subframe
    try:
        for frame in range(start, end + 1):
            scene.frame_set(frame)
            require(scene.frame_current == frame, 'Requested frame outside Blender range')
            pose = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
            current = {name: sample_joint(pose, name, scale) for name in names}
            for name, (position, rotation, local) in current.items():
                require(
                    all(map(math.isfinite, (*position, *rotation, *local))),
                    f'Nonfinite pose on {name} at {frame}',
                )
                if name in limits:
                    angles = local.to_euler('XYZ')
                    for axis, (low, high) in limits[name].items():
                        angle = math.degrees(angles['XYZ'.index(axis)])
                        record(
                            'limit_deg',
                            max(0, low - angle, angle - high),
                            f'{name}.{axis}',
                            frame,
                        )
                if previous:
                    angular = rotation_step(previous[name].local, local) * fps
                    linear = (position - previous[name].position) * fps
                    record('speed_deg_s', angular.length, name, frame)
                    if name in velocities:
                        last_angular, last_linear = velocities[name]
                        record('jump_deg_s', (angular - last_angular).length, name, frame)
                        record('jump_m_s', (linear - last_linear).length, name, frame)
                    velocities[name] = angular, linear
            for contact, points in zip(contacts, plants):
                a, b = contact['start'], contact['end']
                wrapped = a > b and frame <= b
                if not (a <= frame <= b or wrapped or (a > b and frame >= a)):
                    continue
                matrix = pose.matrix_world @ pose.pose.bones[contact['bone']].matrix
                point = (matrix @ Vector(contact['offset'])) * scale
                if in_place:
                    point += travel * ((frame - start) / (end - start))
                if wrapped:
                    point += travel
                points[frame] = point
            if frame == start:
                first = current
            elif frame == start + 1:
                second = current
            if frame == end - 1:
                penultimate = current
            previous = current
    finally:
        scene.frame_set(saved[0], subframe=saved[1])

    for contact, points in zip(contacts, plants):
        anchor = points[contact['start']]
        for frame, point in points.items():
            record('slide_m', (point - anchor).length, contact['bone'], frame)

    if plan['loop']:
        displacement = Vector((0, 0, 0)) if in_place else travel
        check_seam(first, second, penultimate, current, displacement, fps, end, record)

    failures = [key for key, peak in peaks.items() if peak['value'] > peak['threshold']]
    return dict(
        status='fail' if failures else 'pass',
        action=plan['action'],
        samples=end - start + 1,
        fps=fps,
        peaks=peaks,
        failures=failures,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', action='store_true', help='validate plan only')
    parser.add_argument('file', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else None)
    plan = json.loads(args.file.read_text(encoding='utf-8'))
    result = validate_plan(plan) if args.plan else check_clip(plan)
    print(json.dumps(result, allow_nan=False), flush=True)
    if result['status'] == 'fail':
        raise RuntimeError('Failed locomotion checks: ' + ', '.join(result['failures']))


if __name__ == '__main__':
    main()
