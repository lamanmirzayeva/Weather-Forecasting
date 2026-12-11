"""Execute the GP notebook in-process with IPython and retain rich outputs.

No network kernel or Jupyter server is needed; every code cell really executes.
"""
from pathlib import Path
import os
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT=Path(__file__).resolve().parents[1]
# A shared or globally installed Python need not have a local .venv directory.
# Create the profile explicitly in the project's ignored temporary directory.
profile_dir=ROOT/'tmp/ipython'
profile_dir.mkdir(parents=True,exist_ok=True)
os.environ['IPYTHONDIR']=str(profile_dir)
path=ROOT/'notebooks/temperature_forecasting_demo.ipynb'
nb=nbformat.read(path,as_version=4)
shell=InteractiveShell.instance()
count=0
for cell in nb.cells:
    if cell.cell_type!='code':
        continue
    count+=1
    with capture_output() as captured:
        result=shell.run_cell(cell.source,store_history=True)
    if result.error_before_exec or result.error_in_exec:
        raise RuntimeError(f'GP notebook cell {count} failed') from (result.error_before_exec or result.error_in_exec)
    cell.execution_count=count
    cell.outputs=[]
    if captured.stdout:
        cell.outputs.append(nbformat.v4.new_output('stream',name='stdout',text=captured.stdout))
    if captured.stderr:
        cell.outputs.append(nbformat.v4.new_output('stream',name='stderr',text=captured.stderr))
    for output in captured.outputs:
        cell.outputs.append(nbformat.v4.new_output('display_data',data=output.data,metadata=output.metadata))
nbformat.validate(nb)
nbformat.write(nb,path)
assert count==5
print(f'Executed all {count} GP notebook cells; saved tables, figures, and reconstruction checks.')
