"""
knife: the kitchen knife of v2_small.py on its own, for a hand (scripts/ch1_b/nightmare.gd). Origin = middle of the handle, point to -Y.

Run: "C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe" -b --python-exit-code 1 -P blender\\scripts\\build_knife.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import furniture  # noqa: E402,F401
import props as P  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

if __name__ == "__main__":
    C.init(ROOT, "knife")
    P.reset()
    P._with_v2(lambda: P.knife(0, 0, 0))()
    C.bpy.context.view_layer.update()
    C.merge_static()
    C.stats()
    C.export_glb()
    C.save_blend()
