"""
Runner for the data-driven locations (props.py based).

    blender -b -P blender\\scripts\\build_location.py -- l08_roadside_alice l10_familiar_street

One location per call is the most reliable; tools\\build_locations.ps1 loops over all of them.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import props as P
import locs_ch1, locs_ch2, locs_ch3, locs_ch4  # noqa: F401  (register builders)

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ids = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sorted(P.REG)
for loc_id in ids:
    fn, title = P.REG[loc_id]
    print("LOCATION:", loc_id)
    C.init(ROOT, loc_id)
    P.reset()
    fn()
    P.finish(loc_id, title)
