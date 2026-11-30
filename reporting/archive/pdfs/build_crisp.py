from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A3,landscape
W,H=landscape(A3)
c=canvas.Canvas('output/pdf/Palani_Project_Management_Plan.pdf',pagesize=(W,H))
c.setTitle('CRISP-DM Capstone Project Plan - Vinitha Palani')
def text(x,y,w,t,size=11,bold=False):
 st=ParagraphStyle('x',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.3)
 p=Paragraph(t,st);_,h=p.wrap(w,500);p.drawOn(c,x,y-h);return h
def box(col,y,h,t,fill):
 x=90+col*211+13
 c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor('#70818b'));c.roundRect(x,y-h,185,h,7,fill=1,stroke=1)
 text(x+9,y-9,167,t,10)
def arrow(x,y1,y2):
 c.setStrokeColor(HexColor('#60717c'));c.setFillColor(HexColor('#60717c'));c.line(x,y1,x,y2+5)
 p=c.beginPath();p.moveTo(x-3,y2+5);p.lineTo(x+3,y2+5);p.lineTo(x,y2);p.close();c.drawPath(p,fill=1,stroke=0)
text(32,H-25,W-64,'CRISP-DM Capstone Project Plan',23,True)
text(32,H-60,W-64,'A Self-Improving Vision Agent for Simulated Driving Decisions',13,True)
text(32,H-84,W-64,'Vinitha Palani | vpalani@sandiego.edu | Solo project | November 27-December 8, 2026',11)
cols=['Business<br/>Understanding','Data Ingest &amp;<br/>Understanding','Modeling','Deployment','Acceptance']
top=H-120;bottom=130
for i,t in enumerate(cols):
 x=90+i*211
 c.setFillColor(HexColor('#edf1f3' if i%2==0 else '#ffffff'));c.setStrokeColor(HexColor('#9ba7ae'))
 c.rect(x,bottom,211,top-bottom,fill=1)
 c.setFillColor(HexColor('#dae3e9'));c.rect(x,top-48,211,48,fill=1)
 text(x+12,top-10,187,t,13,True)
for y in [top-48,445,295]:
 c.line(28,y,1145,y)
c.rect(28,bottom,62,top-48-bottom,fill=0)
for y,label in [(top-65,'WORK<br/><br/>VP'),(430,'REVIEW<br/><br/>VP'),(280,'OUTPUTS<br/><br/>VP')]:
 text(35,y,48,label,10,True)
work=[
'<b>Tasks 1-2 | COMPLETE*</b><br/>Scope, hypothesis and management plan.<br/><br/>Introduction and Literature Review / Background.<br/><br/>Completed baseline at Nov 27; no remaining work allocation.',
'<b>Tasks 3-4 | COMPLETE*</b><br/>Simulator data audit, variable inventory, scenario generation, locked splits and EDA.<br/><br/>Data Summary completed.<br/><br/>Completed baseline at Nov 27.',
'<b>T5 | Nov 27-Nov 29 | 7 h</b><br/>Baseline, memory updates, verifier and Methods.<br/><b>T6 | Nov 29-Dec 1 | 4 h</b><br/>Validation runs; Results/Conclusion draft.<br/><b>T7 | Dec 1-Dec 2 | 3 h</b><br/>Refine and freeze agent.<br/><b>T8 | Dec 3-Dec 4 | 5 h</b><br/>Held-out tests and ablations.',
'<b>T9 | Dec 4-Dec 6 | 4 h</b><br/>Assemble and revise full report.<br/><b>T10 | Dec 4-Dec 6 | 2 h</b><br/>Package GitHub repository and reproduce example run.<br/><b>T11 | Dec 5-Dec 7 | 3 h</b><br/>Slides, script, rehearsal, recording and export.',
'<b>T12 | Dec 7-Dec 8 | 0.5 h</b><br/>Check final report, repository access and video playback.<br/><br/>Upload and verify receipts.<br/><br/><b>Dec 8, 09:00-11:00</b><br/>Submission recovery window.'
]
reviews=[
'<b>VP | Dec 6 | within T9</b><br/>Recheck scope, hypothesis, citations and writing against final results.<br/><br/>Completed baseline reviews are assumed; this is final integration review.',
'<b>VP | Dec 4 | within T8</b><br/>Check labels, split isolation and evidence.<br/><b>VP | Dec 6 | within T9</b><br/>Check Data Summary, counts and figure captions.',
'<b>VP | Nov 29 | 1.5 h</b> Code/Methods tests.<br/><b>VP | Dec 1 | 1 h</b> Draft claims/logs.<br/><b>VP | Dec 2 | 0.5 h</b> Freeze audit.<br/><b>VP | Dec 4 | 1 h</b> Metrics, failures and plots.',
'<b>VP | Dec 6 | 1 h</b> Report/PDF.<br/><b>VP | Dec 6 | 0.5 h</b> Clean setup, README and repository.<br/><b>VP | Dec 6-Dec 7 | 0.75 h</b> Rehearsal and complete recording playback.',
'<b>VP | Dec 7-Dec 8 | 0.25 h</b><br/>Cross-check versions, links, upload completeness and receipts.<br/><br/>Finish review before Dec 8, 11:00.'
]
outputs=[
'<b>Completed baseline*</b><br/>Project scope and plan<br/>Introduction<br/>Literature Review / Background',
'<b>Completed baseline*</b><br/>Scenario dataset and splits<br/>EDA and Data Summary',
'<b>Dec 1, 11:00</b> Results/Conclusion draft<br/><b>Dec 2</b> Frozen agent/memory<br/><b>Dec 4</b> Final evaluation evidence',
'<b>Dec 6</b> Report and GitHub package<br/><b>Dec 7</b> Recorded presentation<br/><b>Dec 7, 18:00</b> All artifacts ready',
'<b>Dec 8, by 11:00</b><br/>Verified submissions<br/><br/><b>Course deadline:</b><br/>Dec 8, 13:29<br/>Report, repository, presentation'
]
for i in range(5):
 box(i,top-60,207,work[i],'#d9ecf6')
 box(i,433,126,reviews[i],'#fff0cf')
 box(i,283,140,outputs[i],'#deeed4')
 arrow(90+i*211+105,top-267,433)
 arrow(90+i*211+105,307,283)
text(32,116,W-64,'<b>Workflow:</b> Business understanding → data understanding/preparation → modeling/evaluation → delivery → acceptance. Validation failures feed back to modeling through Dec 2; final test results do not drive tuning. The phase columns follow the supplied course template.',10)
text(32,82,W-64,'<b>VP = Vinitha Palani:</b> owner and reviewer for all tasks, with separate self-review sessions. Hours include reviews. Remaining effort: 29 h including 0.5 h for the Nov 28 optimization discussion (review and submit by 11:00). Reserve about 3 h/day plus contingency. *Tasks 1-4 are assumed complete at planning start; actual historical dates were not supplied.',9)
text(32,40,W-64,'Dates: 2026, Asia/Kolkata; verify Canvas time zone. Results/Conclusion due Dec 1 at 13:29. Sources: Stepanov (2019), assigned project-management article, pp. 2-7; USD AAI-590 CRISP-DM Template and course schedule (2026). Solo project: no team peer evaluation unless required by instructor.',8)
c.save()
