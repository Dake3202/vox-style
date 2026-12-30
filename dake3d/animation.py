"""Performances: functions that pose the rig at a frame, then get keyframed."""
import math

import bpy
from mathutils import Quaternion, Vector

WAVE_FRAMES = 105    # 3.5 seconds at 30 fps


def curve(f, *keys):
    """Ease smoothly between (frame, value) keys."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b:
            t = (f - a) / (b - a)
            return x + (y - x) * t * t * (3 - 2 * t)
    return keys[-1][1]


class Pose:
    """Rotate bones around world axes (degrees), whatever way each bone points."""

    def __init__(self, rig):
        self.rig = rig
        self.q = {b.name: Quaternion() for b in rig.pose.bones}
        self.loc = {}

    def turn(self, bone, x=0, y=0, z=0):
        for axis, a in (((1, 0, 0), x), ((0, 1, 0), y), ((0, 0, 1), z)):
            if a:
                self.q[bone] = Quaternion(axis, math.radians(a)) @ self.q[bone]

    def twist(self, bone, a):
        b = self.rig.data.bones[bone]
        axis = (b.tail_local - b.head_local).normalized()
        self.q[bone] = self.q[bone] @ Quaternion(axis, math.radians(a))

    def move(self, bone, x=0, y=0, z=0):
        self.loc[bone] = Vector((x, y, z))

    def apply(self, frame=None):
        for pb in self.rig.pose.bones:
            rest = pb.bone.matrix_local.to_quaternion()
            q = rest.inverted() @ self.q[pb.name] @ rest
            if q.dot(pb.rotation_quaternion) < 0:
                q.negate()
            pb.rotation_quaternion = q
            pb.location = rest.inverted() @ self.loc.get(pb.name, Vector())
            if frame is not None:
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                if pb.name in self.loc:
                    pb.keyframe_insert("location", frame=frame)


def wave_pose(rig, f):
    """DAKE notices us, throws his hand up, waves three times and settles."""
    p = Pose(rig)
    sec = f / 30
    breath = math.sin(sec * 2 * math.pi / 1.75)
    # anticipation dip, lift with overshoot, hold, settle
    up = curve(f, (8, 0), (13, -.12), (24, 1.08), (30, 1), (80, 1), (96, -.03), (103, 0))
    joy = curve(f, (8, 0), (20, 1), (82, 1), (101, 0))
    amp = curve(f, (22, 0), (30, 1), (68, 1), (80, 0))
    ph = (f - 24) / 14.5 * 2 * math.pi

    def swing(lag):                       # each joint trails the one before it
        return amp * math.sin(ph - lag)

    # body: weight shift, squash on the anticipation, counter-lean
    dip = curve(f, (6, 0), (13, 1), (21, -.25), (30, 0), (84, 0), (94, .45), (103, 0))
    p.move("hips", x=.006 * joy, z=-.014 * dip + .002 * breath)
    p.turn("hips", y=1.5 * joy)
    for b in ("thigh", "shin", "foot"):   # legs absorb the dip, feet stay planted
        a = {"thigh": -17, "shin": 34, "foot": -17}[b] * dip * .45
        for s in "LR":
            p.turn(f"{b}.{s}", x=a, y=-1.5 * joy if b == "thigh" else 0)
    p.turn("spine", x=2 * dip - .8 * breath, y=2.5 * joy + .8 * swing(.2))
    p.turn("chest", x=-2.5 * joy - .8 * breath, y=1.5 * joy + 1.2 * swing(0), z=-3 * joy)
    p.turn("head", x=4 * dip - 2 * joy, y=1.5 * joy + 1.8 * swing(-.5), z=2 * joy)

    # waving arm (his right)
    p.turn("upper_arm.R", x=24 * joy, y=-27 + 66 * up + 2.5 * swing(0))
    p.turn("forearm.R", x=-8 + 22 * up, y=-4 + 57 * up + 11 * swing(.35))
    p.twist("hand.R", -100 * (1 - min(max(up, 0), 1)))
    p.turn("hand.R", y=4 * up + 17 * swing(.95))
    for i, spread in enumerate((-16, -9, 0, 9)):
        p.turn(f"finger{i}.R", x=-22 * (1 - joy), y=-spread * joy + 6 * swing(1.4))

    # resting arm swings a little against the body
    p.turn("upper_arm.L", x=2 * dip, y=27 - 5 * joy - 1.5 * swing(.6) + .8 * breath)
    p.turn("forearm.L", x=-9 - 4 * joy, y=5 + 4 * joy)
    p.twist("hand.L", 100)
    for i in range(4):
        p.turn(f"finger{i}.L", x=-20 + 6 * joy)

    # face
    talk = sum(curve(f, (a, 0), (a + 4, h), (a + 9, 0)) for a, h in ((26, 1), (34, .8), (42, .55)))
    p.turn("jaw", x=-6.5 * (1 - .8 * joy) + 7 * talk)
    p.move("tongue", y=.045 * (1 - joy), z=-.012 * (1 - joy))
    blink = max(curve(f, (a, 0), (a + 2, 1), (a + 3, 1), (a + 7, 0)) for a in (11, 57, 91))
    smile = curve(f, (46, 0), (54, 1), (68, 1), (76, 0))
    for s, sg in (("L", 1), ("R", -1)):
        p.turn(f"lid_up.{s}", x=-60 + 9 * (1 - joy) + 62 * blink + 9 * smile * (1 - blink))
        p.turn(f"lid_low.{s}", x=43 - 38 * blink - 15 * smile * (1 - blink))
        lift = .024 * joy + .012 * talk - .010 * blink
        p.move(f"brow.{s}", z=lift, y=.4 * lift)
        p.turn(f"eye.{s}", x=.5, z=sg * .8 - 2.0 * joy)
        p.turn(f"ear.{s}", y=sg * (3 * dip - 5 * joy) + 2.5 * swing(-1.2), x=3 * dip)

    for i in range(5):                    # tail: a travelling wave
        a = sec * 2 * math.pi / 1.75 - i * .7
        p.turn(f"tail{i}", y=(3 + 2 * joy) * math.sin(a), z=4 * math.sin(a * 1 + .6))
    return p


def animate_wave(rig):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, WAVE_FRAMES
    for f in range(1, WAVE_FRAMES + 1):
        wave_pose(rig, f).apply(f)


def animate_camera(cam):
    """Slow push-in over the whole shot."""
    start = cam.location.copy()
    for f in range(1, WAVE_FRAMES + 1):
        cam.location = start + Vector((0, curve(f, (1, 0), (WAVE_FRAMES, .20)), 0))
        cam.keyframe_insert("location", frame=f)
