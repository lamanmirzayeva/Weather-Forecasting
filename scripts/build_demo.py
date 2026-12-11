"""Build the current GP-centered demo notebook."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("build_gp_demo.py")), run_name="__main__")
