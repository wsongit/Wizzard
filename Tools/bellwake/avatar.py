"""Author the tracked palms and adjustable-length sleeves from the courier's atelier."""
import bpy
from atelier import batches, finish, init, mats
from bellrunner import Tailor, arm, hand


def make_avatar(library):
    for key in ("LeftPalm","RightPalm","RunnerArm"):
        init(library,61)
        t=Tailor(bpy.context.scene.collection,mats["BellrunnerCloth"])
        if key=="RunnerArm":
            arm(t)
        else:
            hand(t,-1 if key=="LeftPalm" else 1)
        batches["Set"].extend(bpy.context.scene.collection.objects)
        finish(key)
