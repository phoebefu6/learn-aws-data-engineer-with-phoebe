import runpy, sys
from pathlib import Path
here = Path(__file__).parent; sys.path.insert(0, str(here))
which = sys.argv[1:] or ["all"]
for f in sorted(here.glob("s0[1-6].py")):
    if "all" in which or f.stem[1:] in which: runpy.run_path(str(f))
