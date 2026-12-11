"""Export matching slide PDF and verify the paper's nine-page main text.

Run with Python containing pypdfium2, pypdf and reportlab after compiling
paper/main.tex and running presentation/build_presentation.mjs.
"""
from pathlib import Path
import hashlib
import json
import shutil
import pypdfium2 as pdfium
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
paper=ROOT/'paper/CPTS570_GP_Temperature_Forecasting.pdf'
shutil.copyfile(ROOT/'paper/main.pdf',paper)
doc=pdfium.PdfDocument(paper)
texts=[doc[i].get_textpage().get_text_range() for i in range(len(doc))]
assert len(doc)==10
assert 'References' in texts[9] and all('References' not in t for t in texts[:9])
assert texts[0].index('Laman Mirzayeva')<texts[0].index('Jiayu Tian')
slides=ROOT/'presentation/CPTS570_GP_Temperature_Forecasting.pdf'
canvas=Canvas(str(slides),pagesize=(960,540))
canvas.setTitle('Daily Temperature Forecasting with Composite Gaussian Processes')
canvas.setAuthor('Laman Mirzayeva and Jiayu Tian')
for i in range(1,13):
    canvas.drawImage(ImageReader(str(ROOT/f'tmp/final_slides/slide-{i}.png')),0,0,width=960,height=540)
    canvas.showPage()
canvas.save()
for source,folder in [(paper,'output/pdf'),(slides,'output/presentation'),(slides.with_suffix('.pptx'),'output/presentation')]:
    target=ROOT/folder/source.name
    target.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(source,target)
receipt={'main_text_pages':9,'references_start_page':10,'total_paper_pages':10,'presentation_slides':12,'authors':['Laman Mirzayeva','Jiayu Tian'],'sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'paper/main.tex',paper,slides,slides.with_suffix('.pptx')]}}
(ROOT/'reports/final/document_verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Verified nine main-text pages plus references; exported matching presentation PDF and copies.')
