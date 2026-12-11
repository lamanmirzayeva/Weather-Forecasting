"""Execute the current GP-centered demo, retaining actual outputs."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("execute_gp_demo.py")), run_name="__main__")
