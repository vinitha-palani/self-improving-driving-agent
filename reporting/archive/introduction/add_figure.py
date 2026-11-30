from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import shutil
folder=Path('deliverables/introduction')
shutil.copy2('feasibility/images/development_12_0_1.png',folder/'MetaDrive_Pedestrian_Scenario.png')
p=folder/'Palani_Introduction_Draft.docx'
d=Document(p)
# Place the illustration after the introduction and before acknowledgments.
anchor=next(p for p in d.paragraphs if p.text=='ACKNOWLEDGMENTS')
fig=anchor.insert_paragraph_before()
fig.alignment=WD_ALIGN_PARAGRAPH.CENTER
fig.paragraph_format.space_before=Pt(6)
fig.paragraph_format.space_after=Pt(3)
fig.paragraph_format.keep_with_next=True
r=fig.add_run()
r.add_picture(str(folder/'MetaDrive_Pedestrian_Scenario.png'),width=Inches(3.15))
r._r.xpath('.//wp:docPr')[0].set('descr','Simulator camera view showing a pedestrian standing ahead of the vehicle on a straight road.')
cap=anchor.insert_paragraph_before()
cap.alignment=WD_ALIGN_PARAGRAPH.LEFT
cap.paragraph_format.space_after=Pt(6)
run=cap.add_run('Figure 1. Camera observation from the local MetaDrive prototype, showing a pedestrian ahead. This illustrates the proposed input, not evidence of learned improvement.')
run.font.size=Pt(10)
d.save(p)
