from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
S=getSampleStyleSheet()
S.add(ParagraphStyle(name='TitleX',fontName='Helvetica-Bold',fontSize=20,leading=24,spaceAfter=12))
S.add(ParagraphStyle(name='BodyX',fontSize=10,leading=14,spaceAfter=8))
S.add(ParagraphStyle(name='CellX',fontSize=8.5,leading=11))
S.add(ParagraphStyle(name='HeadX',fontName='Helvetica-Bold',fontSize=12,leading=16,spaceBefore=10,spaceAfter=7))
S.add(ParagraphStyle(name='White',fontName='Helvetica-Bold',fontSize=8.5,leading=11,textColor=colors.white))
def p(t,style='BodyX'):return Paragraph(t,S[style])
story=[]
def table(rows,widths):
 data=[[p(str(v),'White' if i==0 else 'CellX') for v in row] for i,row in enumerate(rows)]
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#243e50')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f0f4f6')]),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#c7d1d8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
 story.append(t)
story += [p('Capstone Project Management Plan','TitleX'),p('<b>A Self-Improving Vision Agent for Simulated Driving Decisions</b>'),p('Vinitha Palani | vpalani@sandiego.edu<br/>AAI-590 | Solo project | Planning period: November 27-December 8, 2026')]
story += [p('Planning approach and scope','HeadX'),p('This plan applies the six iterative CRISP-DM phases described by Stepanov (2019): business understanding, data understanding, data preparation, modeling, evaluation, and deployment. Dated tasks and review checkpoints make the remaining work manageable. The schedule starts on November 27; it does not backdate work to missed deadlines. Tasks 1-4 are treated as completed at the start of this plan, as a planning assumption supplied by the student. Their actual historical start and finish dates are not specified.')]
story += [p('The core study compares a frozen vision agent with an agent using verified experience memory in MetaDrive pedestrian-crossing scenarios. Both agents use the same controller and evaluation scenarios. The scope includes data collection, exploration, implementation, testing, evaluation, the report, GitHub repository, and a recorded presentation. Dense city traffic, animal simulation, real-world deployment, and foundation-model retraining are excluded from this completion window.')]
story += [p('Responsibility and capacity','HeadX'),p('<b>VP = Vinitha Palani.</b> VP owns every task and performs every scheduled code or writing review. Reviews occur in separate sessions after the initial work; they are self-reviews, not independent peer reviews. Faculty feedback is incorporated when available but is not a schedule dependency. Team peer evaluation is not applicable to this solo project unless the instructor requires it.')]
story += [p('Remaining effort is approximately 29 hours, including scheduled reviews and the discussion allocation. Reserve approximately 3 focused hours per day through December 7, with longer sessions around milestones and unattended simulation runs where feasible. This provides roughly 4 hours of contingency, plus the December 8 submission window. If time is tighter, reduce experimental breadth before cutting evaluation, review, or recording.')]
table([['Milestone','Planned completion','Course deadline shown'],
['Optimization discussion (6.1)','Nov 28, 11:00','Nov 28, 13:29'],
['Results and Conclusion draft (6.1)','Dec 1, 11:00','Dec 1, 13:29'],
['Final report, GitHub repository and recording','Dec 7, 18:00','Dec 8, 13:29'],
['Submission verification and contingency','Dec 8, 09:00-11:00','Dec 8, 13:29']],[225,130,156])
story += [Spacer(1,8),p('Deadline times are reproduced from the supplied course schedule. Working dates use Asia/Kolkata; confirm the Canvas account time zone before upload. Internal deadlines retain a buffer.','CellX'),PageBreak()]
story += [p('Work schedule and review assignments','TitleX'),p('All dates are in 2026. Effort includes the review allocation in the final column. VP is the owner and reviewer for every row. Tasks overlap across days, not as simultaneous work sessions.','BodyX')]
rows=[['ID / CRISP-DM phase and task','Start / end','Owner','Review window / reviewer / completion check'],
['1 · Business understanding\nScope, hypothesis and management plan: completed baseline.','Completed by Nov 27*','VP','VP · Included in the completed baseline assumption. Final consistency review: Dec 6 (Task 9).'],
['2 · Business understanding\nIntroduction and Literature Review/Background: completed baseline.','Completed by Nov 27*','VP','VP · Included in the completed baseline assumption. Final citation/writing review: Dec 6 (Task 9).'],
['3 · Data understanding\nSimulator data audit and variable inventory: completed baseline.','Completed by Nov 27*','VP','VP · Included in the completed baseline assumption. Final evidence audit: Dec 4 (Task 8).'],
['4 · Data preparation\nScenario generation, split locking, EDA and Data Summary: completed baseline.','Completed by Nov 27*','VP','VP · Included in the completed baseline assumption. Final evidence/writing checks: Dec 4 and 6.'],
['5 · Modeling\nImplement/review frozen baseline, memory updates and simulator-based verification; draft Methods (7 h).','Nov 27 / Nov 29','VP','Nov 29 · VP · 1.5 h\nTest action parsing, memory persistence, verifier behavior and reproducible seeds.'],
['6 · Evaluation\nRun development/validation comparisons; draft Results and Conclusion (4 h).','Nov 29 / Dec 1','VP','Dec 1, before 11:00 · VP · 1 h\nReconcile claims with run logs; label preliminary evidence and remaining work.']
]
rows=[[v.replace('\n','<br/>') for v in r] for r in rows]
table(rows,[217,73,45,176])
story += [p('Dependencies and the first checkpoint','HeadX'),p('*Completed by Nov 27 denotes the planning baseline, not an asserted historical completion date. No remaining effort is allocated to Tasks 1-4. Task 5 starts from their completed scope, data and locked splits; Task 6 follows the reviewed implementation and uses only development/validation evidence. Submit the Results/Conclusion draft by December 1 even if final evaluation remains pending, explicitly identifying unfinished analyses.')]
story += [p('Near-term course activity','HeadX'),p('Reserve 0.5 hour on November 28 to prepare and self-review the Model Optimization discussion before the 11:00 internal deadline. Do not count this discussion as experimental evidence.'),PageBreak()]
story += [p('Final evaluation and delivery','TitleX')]
rows=[['ID / CRISP-DM phase and task','Start / end','Owner','Review window / reviewer / completion check'],
['7 · Modeling and evaluation\nRefine from validation failures; freeze agent, memory, prompts and evaluation configuration (3 h).','Dec 1 / Dec 2','VP','Dec 2 · VP · 0.5 h\nConfirm no test outcomes informed tuning; tag the frozen version.'],
['8 · Evaluation\nRun held-out comparisons and ablations; analyze failures, uncertainty and latency (5 h).','Dec 3 / Dec 4','VP','Dec 4 · VP · 1 h\nAudit metric calculations, identical scenarios, run failures and plots.'],
['9 · Deployment/documentation\nAssemble final report: abstract, all revised sections, references and limitations (4 h).','Dec 4 / Dec 6','VP','Dec 6 · VP · 1 h\nCheck rubric, numerical consistency, citations, formatting and rendered PDF.'],
['10 · Deployment\nPackage GitHub code, dependencies, README, configurations, results and example replay (2 h).','Dec 4 / Dec 6','VP','Dec 6 · VP · 0.5 h\nRun documented setup/smoke test; inspect repository for secrets and missing files.'],
['11 · Deployment/acceptance\nBuild slides and script; rehearse, record narration/demo and export presentation (3 h).','Dec 5 / Dec 7','VP','Dec 6 rehearsal; Dec 7 playback · VP · 0.75 h\nCheck timing against course instructions, audio, legibility and full playback.'],
['12 · Acceptance\nFinal cross-deliverable review; upload and verify submission receipts (0.5 h).','Dec 7 / Dec 8','VP','Dec 7 and Dec 8 before 11:00 · VP · 0.25 h\nCheck report, repository access, video playback and correct uploaded versions.']
]
table([[v.replace('\n','<br/>') for v in r] for r in rows],[217,73,45,176])
story += [p('Decision rules and contingency','HeadX'),p('<b>November 29:</b> Confirm a runnable baseline and an end-to-end memory update using the completed dataset and locked splits. Measure evaluation runtime. If runs exceed available capacity, document a smaller, balanced evaluation subset before final testing; preserve split isolation and report the actual scenario count.')]
story += [p('<b>December 2:</b> Stop feature additions and tuning. If memory does not improve performance, preserve the negative result and analyze it. After the freeze, test failures may trigger documented bug fixes and reruns of all affected comparisons, not selective test-driven tuning.')]
story += [p('<b>December 4-8:</b> Prioritize complete, traceable results and submission artifacts. Use a saved replay if live rendering fails during recording. Reserve December 7 for corrections and December 8 for upload recovery. A task is done only when its output, review notes and reproducibility information are saved.')]
story += [p('Sources','HeadX'),p('Stepanov, A. (2019, May 24). <i>What project management tools to use for data science projects.</i> Towards Data Science. Assigned article PDF, pp. 2-7.<br/>University of San Diego. (2026). <i>AAI-590 course schedule, Assignment 2.1 rubric, and CRISP-DM planning template.</i> Course materials supplied by the student.','CellX')]
def foot(c,d):
 c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#56616a'));c.drawString(42,24,'Vinitha Palani | AAI-590 | Remaining-work plan');c.drawRightString(A4[0]-42,24,str(d.page))
SimpleDocTemplate('output/pdf/Palani_Project_Management_Plan.pdf',pagesize=A4,rightMargin=42,leftMargin=42,topMargin=36,bottomMargin=38).build(story,onFirstPage=foot,onLaterPages=foot)
