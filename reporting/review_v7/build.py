"""Revise report from independently checked review feedback without policy changes."""
from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path.cwd()
d=Document(ROOT/'deliverables/results/Palani_Report_v6_Results_Conclusion.docx')
heading=deepcopy(next(p for p in d.paragraphs if p.text.startswith('4\u2003'))._p)
body=deepcopy(next(p for p in d.paragraphs if p.text.startswith('The implemented pipeline'))._p)
def replace(p,text):
    # Keep paragraph and the first run's typography, including title formatting.
    rpr=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    p.clear();r=p.add_run(text)
    if rpr is not None:r._r.insert(0,rpr)
    return p
def insert(anchor,text,isheading=False):
    el=deepcopy(heading if isheading else body);p=Paragraph(el,d._body);p.clear();p.add_run(text)
    if not isheading:p.paragraph_format.keep_with_next=False
    anchor._p.addprevious(el);return p
def locate(prefix):return next(p for p in d.paragraphs if p.text.startswith(prefix))
replace(d.paragraphs[0],'Testing Verified Memory for a Compact Vision Agent in Simulated Pedestrian Yielding')
intro=locate('1\u2003Introduction')
insert(intro,'Abstract',True)
insert(intro,'This study tested whether verified verbal memory could improve a compact vision agent’s pedestrian-yielding decisions in simulation. A MetaDrive dataset contained 200 scenarios and 400 scripted episodes with 4,889 camera observations. Scenario groups were partitioned into development, validation, and test sets. A frozen, four-bit Qwen2.5-VL-3B model selected STOP or GO from a single camera frame, while a fixed controller executed motion. Two human-guided memory candidates were screened using matched development replays. Model replacement, shorter decision intervals, and two-view inference were examined separately. Neither memory candidate qualified for adoption. The retained no-memory policy completed 37/40 validation and 33/40 test scenarios, with one test pedestrian contact. Qwen3 increased development completion but introduced contacts; two-view augmentation did not improve completion. Verification prevented adoption of harmful updates, but self-improvement was not demonstrated. Findings are restricted to controlled synthetic scenes and do not establish real-time or real-world driving safety.')
insert(intro,'Keywords',True)
insert(intro,'Vision-language models; simulated driving; pedestrian yielding; verified memory; feedback-based adaptation; MetaDrive.')
# Replace only introduction prose; retain its figure and caption.
old=[p for p in d.paragraphs if p.text.startswith('This project will investigate')][0]
new=[
'This project investigated whether a compact vision agent could improve pedestrian-yielding decisions by applying verified verbal lessons from development experience to unfamiliar simulated scenarios. The research question was whether accepted experience memory could increase collision-free completion relative to the same agent with no memory. A useful policy must both yield to an obstructing pedestrian and resume motion after clearance; always stopping avoids progress, while indiscriminate movement risks contact.',
'The intended users are autonomous-driving researchers and simulation test engineers who need reproducible comparisons of visual decision policies and proposed updates. MetaDrive supports procedural scenario generation and controlled evaluation (Li et al., 2022). The local task was deliberately limited to longitudinal STOP/GO decisions on straight roads. It did not include route planning, intersections, dense urban traffic, or physical-vehicle deployment.',
'The implemented agent used a pretrained vision-language model to interpret only the current camera frame at each decision. A separate fixed controller executed braking or acceleration. Two candidate lessons were generated using manually selected development evidence and explicitly framed feedback, then screened on paired development replays. This was a human-guided memory experiment, not an autonomous reflection loop after every episode. Memory adaptation was investigated without changing model weights, drawing on the memory-and-reflection approach described by Wen et al. (2024). Figure 1 illustrates the actual camera input.',
'The dataset was generated locally in MetaDrive and contained 200 scenario configurations, 400 scripted collection episodes, and 4,889 camera observations. Each parameter group included a clear-road and a pedestrian-present variant. Grouped partitioning allocated 120 scenarios to development, 40 to validation, and 40 to test. Records included images, timestamps, actions, speed, progress, pedestrian contact, and terminal outcomes. Simulator geometry provided independent evaluation labels and was unavailable to the visual policy. Synthetic scenes avoided collection of identifiable street video. In a future physical system, inputs would come from vehicle cameras, while audited motion logs and human review would be needed to establish trustworthy feedback. MetaDrive’s source-code license permits educational use (MetaDrive Contributors, n.d.).',
'The hypothesis was that accepted verbal experience would improve held-out completion without additional pedestrian contacts. Evaluation used contact, completion, timeout, paired completion time, and inference latency; a post hoc clearance-to-GO analysis characterized delayed resumption. The final product is a local simulation prototype with an inspectable experiment record, rejected-candidate evidence, reproducible scenario replays, and a frozen held-out evaluation. No memory candidate qualified for adoption, so the results characterize the retained no-memory policy rather than a successfully self-improving system. The study combines computer vision, experimental design, data engineering, and feedback verification while restricting conclusions to the simulated task.'
]
# six original introduction paragraphs
current=[];active=False
for p in d.paragraphs:
 if p._p is old._p:active=True
 if active:
  if p.text.startswith('Figure 1.') or p._p.xpath('.//w:drawing'):break
  if p.text:current.append(p)
for i,p in enumerate(current):
 if i<len(new):replace(p,new[i])
 else:p._p.getparent().remove(p._p)
# Remove obsolete data-summary status while keeping original EDA scope.
p=locate('The dataset consists of 200');replace(p,p.text.replace('This achieves the Introduction’s proposed scenario count. ','') )
p=locate('A fixed random seed assigns');replace(p,p.text.replace('The test set is reserved for final evaluation of a frozen agent.','The test set was reserved for final evaluation of a frozen agent.').replace('validation and test files receive structural integrity checks without using their outcome distributions to choose modeling changes.','validation and test files received structural integrity checks before frozen-policy evaluation, without using their outcome distributions to select the final configuration.'))
p=locate('The recorded variables have three roles.');replace(p,p.text.replace('Potential agent inputs are the current camera image, elapsed simulated time and measured vehicle speed, together with permitted past observations.','The visual agent input is the current camera image. Elapsed simulated time and measured vehicle speed are logged for analysis and controller operation, but are not supplied to the visual policy.'))
p=locate('No gradient training');replace(p,p.text.replace('The previously proposed sweep over multiple retained lessons was not implemented as a training schedule. ',''))
# Add post-hoc method definitions before Results.
results=locate('5\u2003Results')
insert(results,'After the frozen evaluation, a descriptive audit compared nonterminal STOP/GO decisions with the logged geometric corridor label. STOP recall uses occupied-corridor decisions as its denominator; false STOP frequency uses clear-corridor decisions. These are on-policy agreement measures: frames are correlated and different policies visit different states. They are not independent classification-test accuracies or optimal-action labels. A separate timing measure starts at the first sampled frame with absolute pedestrian lateral offset at least 2.2 metres and ends at the first subsequent GO command. No subsequent GO is treated as right-censored at episode end; reported medians condition on observing a GO. This one-second-resolution measure concerns commands, not actual movement or total unnecessary waiting.')
insert(results,'Exploratory 95% percentile intervals were computed with 20,000 bootstrap replicates using seed 590, resampling the 20 scenario groups within each held-out split. Each group’s clear-road and pedestrian outcomes remained paired. Validation and test groups were resampled independently for the test-minus-validation completion difference. These post hoc intervals characterize variation within the small observed scenario design; they do not quantify uncertainty from model selection, repeated rollouts, or deployment.')
# One compact outcome table placed after the results opening paragraph.
anchor=locate('On all 120 development scenarios')
cap=insert(anchor,'Table 1. Episode outcomes. C = completed; P = pedestrian contact; T = timeout. Each row is a separate evaluation set.')
cap.paragraph_format.keep_with_next=True
rows=[['Policy / split','N','C','P','T'],['Qwen2.5 dev','120','106','0','14'],['Qwen3 dev','120','116','4','0'],['Qwen2.5 val','40','37','0','3'],['Qwen2.5 test','40','33','1','6'],['Yield val','40','40','0','0'],['Yield test','40','40','0','0']]
t=d.add_table(rows=1,cols=5);t.autofit=False
widths=[1.63,.38,.43,.36,.40]
for c,w in zip(t.columns,widths):c.width=Inches(w)
for i,row in enumerate(rows):
 cells=t.rows[0].cells if i==0 else t.add_row().cells
 for j,(cell,txt) in enumerate(zip(cells,row)):
  cell.width=Inches(widths[j]);p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3)
  p.paragraph_format.keep_with_next=i<len(rows)-1
  r=p.add_run(txt);r.font.name='Times New Roman';r.font.size=Pt(10);r.bold=i==0
  if j:p.alignment=1
  tcpr=cell._tc.get_or_add_tcPr()
  borders=OxmlElement('w:tcBorders')
  for side in ['top','left','bottom','right']:
   e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
  tcpr.append(borders)
  shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'D9E5F0' if i==0 else ('F5F7FA' if i%2==0 else 'FFFFFF'));tcpr.append(shade)
  cell.vertical_alignment=1
anchor._p.addprevious(t._tbl)
# Add audit evidence after paired timing and before augmentation.
anchor=locate('A separate post-evaluation development experiment')
insert(anchor,'Across all logged development decisions, Qwen2.5 selected STOP on 362/397 occupied-corridor frames (91.2%) and on 484/1,629 clear-corridor frames (29.7%). The corresponding held-out rates were 267/303 (88.1%) and 318/1,056 (30.1%). Qwen3’s development rates were 239/380 (62.9%) and 43/1,155 (3.7%). This descriptive contrast is consistent with the observed caution–progress trade-off: Qwen2.5 stopped more often, including after clearance, while Qwen3 proceeded more often and incurred contacts. Because trajectories differ between policies, these rates do not isolate a model effect on identical images.')
insert(anchor,'In the 14 Qwen2.5 development timeouts, 212 of 302 decisions after observed lateral clearance were STOP (70.2%). Median clearance-to-first-GO delay was 4.0 simulated seconds among 59 development episodes with an observed GO; one additional cleared episode was censored without GO. Validation had a 7.0-second median across 20 episodes. Test had a 5.5-second median across 18 episodes, one cleared episode without GO, and one contact episode ending before observed clearance. These conditional medians omit censored cases and do not capture later re-stopping. They characterize a specific delay rather than a complete unnecessary-waiting metric.')
insert(anchor,'Timeouts were not uniformly motionless. In validation scenario g048_1, progress reached 20.94 metres, beyond the initial 18-metre pedestrian location, but remained 9.06 metres short of the 30-metre goal. Test scenario g060_1 reached 18.64 metres of its 34-metre goal, leaving 15.36 metres. In the contact scenario g019_1, the model issued four consecutive GO commands at seconds 6–9 while the corridor remained occupied. Longitudinal gap decreased from 7.15 to 2.79 metres; lateral offset was zero at seconds 6–8 and 0.96 metres at second 9. The person is visible in the recorded frames. This is a failure of the image-to-action policy; the logs do not distinguish missed perception from incorrect spatial interpretation or establish that temporal smoothing would have prevented contact.')
insert(anchor,'The grouped-bootstrap completion interval was 85.0–100.0% for validation and 72.5–92.5% for test. The test-minus-validation difference was −10 percentage points, with an exploratory 95% interval from −22.5 to +2.5 points. This interval includes zero, so the sample does not establish a reliable split difference. It does not prove that sampling variation caused the difference. The estimates remain conditional on 20 observed groups per split and a single rollout per policy.')
p=locate('No training loss or accuracy curve exists');replace(p,p.text.replace('The study reports descriptive counts rather than statistical superiority or a safety guarantee.','The study reports descriptive counts and exploratory grouped intervals rather than statistical superiority or a safety guarantee.'))
anchor=locate('The prototype supplies inspectable camera frames')
insert(anchor,'Recorded camera views show a largely uniform light road surface with no painted lane boundaries. Figure 1 illustrates this lack of lane cues. It can make the phrase “road directly ahead” and lateral clearance visually ambiguous, although the visible pedestrian in the contact sequence cannot be dismissed as absent. The environment disables terrain display; whether this setting caused the missing road texture was not experimentally established. Rendering quality and spatial grounding are therefore limitations, not proven explanations for the decision failures. Correcting rendering would create a new input condition requiring separate evaluation; the recorded images and frozen experiment remain unchanged.')
p=locate('The most consequential finding was');replace(p,p.text.replace('Future work should test visually grounded path representations, condition-specific memory, and independently verified action proposals on broader scenarios.','Future work should validate road and lane rendering, test visually grounded path representations, and compare condition-specific visual memory and independent action verification. A lesson-only ablation without repeated format instructions would isolate the current prompt confound. A non-privileged visual baseline trained only on development groups, calibrated action thresholds, and temporal inputs are additional candidates, rather than established fixes.'))
# The revised title does not assert successful learning; preserve this scope throughout.
out=ROOT/'deliverables/review/Palani_Report_v7_Reviewed.docx';d.save(out);print(out)
