from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
W,H=1200,760
c=canvas.Canvas('output/pdf/Palani_Project_Management_Plan.pdf',pagesize=(W,H))
c.setTitle('CRISP-DM Project Plan - Vinitha Palani')
def txt(x,y,w,t,size=10):
 p=Paragraph(t,ParagraphStyle('a',fontName='Helvetica',fontSize=size,leading=size*1.25))
 _,h=p.wrap(w,400);p.drawOn(c,x,y-h)
def arrow(x1,y1,x2,y2):
 c.setStrokeColor(HexColor('#777777'));c.setFillColor(HexColor('#777777'))
 c.line(x1,y1,x2,y2)
 p=c.beginPath()
 if y1==y2:p.moveTo(x2,y2);p.lineTo(x2-5,y2+3);p.lineTo(x2-5,y2-3)
 else:p.moveTo(x2,y2);p.lineTo(x2-3,y2+5);p.lineTo(x2+3,y2+5)
 p.close();c.drawPath(p,fill=1,stroke=0)
def box(x,y,w,h,t,green=False):
 c.setFillColor(HexColor('#d9ead3' if green else '#a7d6eb'));c.setStrokeColor(HexColor('#777777'))
 if green:
  p=c.beginPath();p.moveTo(x,y);p.lineTo(x+w,y);p.lineTo(x+w,y-h+8);p.lineTo(x+w/2,y-h);p.lineTo(x,y-h+8);p.close();c.drawPath(p,fill=1,stroke=1)
 else:c.roundRect(x,y-h,w,h,4,fill=1,stroke=1)
 txt(x+8,y-8,w-16,t)
txt(30,735,1140,'<b>A Self-Improving Vision Agent for Simulated Driving Decisions</b>',18)
txt(30,707,1140,'Vinitha Palani | CRISP-DM Project Plan | October 21-December 8, 2026',11)
left=100;cw=214;top=675;bot=73
heads=['Business<br/>Understanding','Data Ingest &amp;<br/>Understanding','Modeling','Deployment','Acceptance']
for i,h in enumerate(heads):
 x=left+i*cw
 c.setFillColor(HexColor('#e6e6e6' if i%2==0 else '#ffffff'));c.setStrokeColor(HexColor('#777777'));c.rect(x,bot,cw,top-bot,fill=1)
 c.setFillColor(HexColor('#e6e6e6'));c.rect(x,top-42,cw,42,fill=1)
 txt(x+25,top-9,cw-40,'<b>'+h+'</b>',12)
for y in [633,430,250]:
 c.line(30,y,1170,y)
c.rect(30,bot,70,560,fill=0)
for y,label in [(625,'Project Lead'),(422,'Data Scientist'),(242,'Reviewer')]:
 c.saveState();c.setFillColor(HexColor('#000000'));c.translate(54,y-170);c.rotate(90);c.setFont('Helvetica',11);c.drawString(0,0,label+' - Vinitha Palani');c.restoreState()
# project lead milestones
box(117,613,180,95,'<b>Define project scope</b><br/>Start: Oct 21<br/>End: Oct 27<br/>Milestone met: Oct 27')
box(117,500,180,55,'Scope and success criteria<br/>Delivery: Oct 27',True)
box(331,613,180,95,'<b>Design data pipeline</b><br/>Start: Oct 28<br/>End: Nov 3<br/>Milestone met: Nov 3')
box(973,613,180,95,'<b>System acceptance</b><br/>Start: Dec 5<br/>End: Dec 6<br/>Confirm reproducibility and outputs')
box(973,500,180,55,'Completed project<br/>Delivery: Dec 6',True)
# technical work milestones
box(331,410,180,100,'<b>Prepare and audit dataset</b><br/>Start: Nov 4<br/>End: Nov 10<br/>Milestone met: Nov 10')
box(331,291,180,33,'Validated dataset | Nov 10',True)
box(545,613,180,95,'<b>Select model and architecture</b><br/>Start: Nov 11<br/>End: Nov 17<br/>Milestone met: Nov 17')
box(545,500,180,55,'<b>Implement baseline</b><br/>Nov 18-Nov 24 | Met Nov 24')
box(545,410,180,100,'<b>Adapt and evaluate agent</b><br/>Start: Nov 25<br/>End: Dec 4<br/>Verified memory; held-out comparisons')
box(545,291,180,33,'Evaluated agent | Dec 4',True)
box(759,410,180,100,'<b>Package simulation system</b><br/>Start: Dec 4<br/>End: Dec 5<br/>Code, configurations, run guide and saved results')
box(759,291,180,33,'Reproducible package | Dec 5',True)
# review lane
box(117,230,180,118,'<b>Scope review</b><br/>Start/end: Oct 27<br/><br/>Check hypothesis, task boundaries and acceptance criteria.')
box(331,230,180,118,'<b>Data reviews</b><br/>Pipeline: Nov 3-Nov 3<br/>Dataset: Nov 10-Nov 10<br/><br/>Check labels, splits, coverage and data documentation.')
box(545,230,180,118,'<b>Model reviews</b><br/>Design: Nov 17-Nov 17<br/>Baseline: Nov 24-Nov 24<br/>Agent/tests: Dec 3-Dec 4<br/>Check code, verifier, metrics and failure cases.')
box(759,230,180,118,'<b>Package review</b><br/>Start/end: Dec 5<br/><br/>Run installation and replay checks; review run instructions and result traceability.')
box(973,230,180,118,'<b>Acceptance review</b><br/>Start/end: Dec 6<br/><br/>Check reproducible execution and consistency of outputs with project objectives.')
# connector paths in gaps
arrow(297,565,331,565);arrow(511,565,545,565)
arrow(421,518,421,410);arrow(635,445,635,410)
arrow(725,360,759,360);arrow(939,360,956,360)
c.line(956,360,956,565);arrow(956,565,973,565)
for x in [207,421,635,849,1063]:arrow(x,250,x,230)
txt(32,51,1135,'<b>Completion: December 6</b> &nbsp;&nbsp; | &nbsp;&nbsp; <b>Buffer: December 7-8</b> &nbsp;&nbsp; | &nbsp;&nbsp; All work and reviews: Vinitha Palani (solo project)',11)
txt(32,28,1135,'Completed milestones are shown at weekly planning dates through November 24; adaptation and evaluation are in progress as of November 27.',9)
c.save()
