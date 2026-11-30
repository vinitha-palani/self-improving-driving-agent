from pathlib import Path
from copy import deepcopy
import json,hashlib
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path.cwd();D=ROOT/'datasets/pedestrian_v1_initial_audit';OUT=ROOT/'tmp/data_summary/preview';OUT.mkdir(exist_ok=True)
v=json.loads((D/'validation.json').read_text());s=json.loads((D/'eda/summary.json').read_text())
import csv
rows=list(csv.DictReader((D/'eda/episode_correlations.csv').open()))
corr={r['']:r for r in rows}
def r(a,b):return f"{float(corr[a][b]):.2f}"
ncoll=next(x['n'] for x in s['outcomes'] if x['policy']=='go' and x['pedestrian'] and x['outcome']=='collision')
nyield=sum(x['n'] for x in s['outcomes'] if x['policy']=='yield' and x['pedestrian'] and x['outcome']=='success')
paras=[
f"The dataset consists of {v['scenarios']} synthetic scenarios generated locally with MetaDrive, a simulator designed to support evaluation across procedurally generated driving environments (Li et al., 2022). Two scripted collection policies were run for each scenario, producing {v['episodes']} episodes and {v['frames']:,} camera observations. This achieves the Introduction’s proposed scenario count. The images are 320 by 240 pixels and were saved at the initial state, at one-second intervals, and at episode termination. Terminal observations may occur between regular sampling times. Episodes end at pedestrian contact, completion of a local distance goal, or a 30-second limit. Completion means traveling 12 metres beyond the initial pedestrian location; it does not represent completion of an entire driving route.",
"The scenario design contains 100 groups formed from five initial distances (10, 14, 18, 22 and 26 metres), four target vehicle speeds (10, 14, 18 and 22 kilometres per hour), and five pedestrian waiting times (0, 2, 4, 6 and 8 seconds). Each group includes a clear-road variant and a pedestrian-present variant. In the latter, the pedestrian starts in the lane and then walks sideways out of it. Walking speed varies between 0.8, 1.2 and 1.6 metres per second, with both travel directions represented. Lane width varies through the simulator seed. All scenes use a straight road with no surrounding vehicle traffic. These controlled variations support analysis of yielding and resuming motion, but do not cover pedestrians emerging from occlusion or entering from a sidewalk.",
"A fixed random seed assigns 60 groups to development, 20 to validation and 20 to testing. This produces 120, 40 and 40 scenarios, respectively. Both scene variants and both collection policies remain with their parent group. No individual frames are randomly allocated across splits. The test set is reserved for final evaluation of a frozen agent. The exploratory statistics below use only the development split; validation and test files receive structural integrity checks without using their outcome distributions to choose modeling changes.",
"The recorded variables have three roles. Potential agent inputs are the current camera image, elapsed simulated time and measured vehicle speed, together with permitted past observations. Scenario metadata describe initial pedestrian distance, intended vehicle speed, scheduled waiting time, walking speed and direction, lane width, random seed and split membership. These fields support controlled experiments and replay. Verification fields include signed forward distance to the pedestrian, the pedestrian’s lateral position relative to the lane, whether a geometric corridor is occupied, vehicle progress, pedestrian contact, episode duration and terminal outcome. Privileged pedestrian coordinates and future outcomes must remain unavailable to the visual agent during inference.",
"Each observation also records the collector’s intended next STOP or GO decision and an image checksum. The action recorded at a terminal frame is not executed. These decisions are behavior annotations rather than human-validated optimal-action labels. The continue-driving collector ignores pedestrians, while the yielding collector uses simulator coordinates to stop when the pedestrian occupies a conservative corridor. This provides contrasting trajectories for analysis and future verification. The yielding collector is not a vision-language model, and its behavior must not be presented as evidence that the proposed agent has learned.",
f"Quality checks were applied before and after collection. An initial pilot exposed uncleared pedestrian objects between resets; explicit cleanup corrected this issue. The first full collection then revealed four development yielding episodes in which the pedestrian did not move after its scheduled wait. Disabling physics-body deactivation and explicitly activating the pedestrian corrected those cases in an expanded 24-episode pilot. The full dataset was regenerated, while the earlier run was retained separately for audit. The corrected collection passed image decoding, checksum, identifier, finite-value, timestamp, split-isolation, scripted-movement and terminal-consistency checks. A repeated pilot episode matched outcome, duration, progress and frame count; pixel-identical animation was not asserted.",
f"There were no missing required values. Pedestrian distance and lateral position are intentionally absent in clear-road observations; {s['structural_null_gap']:,} development rows have these structural nulls. They were retained rather than replaced with zero, which would incorrectly imply a pedestrian at the vehicle. Of {v['frames']:,} images, {v['unique_image_hashes']:,} have unique byte hashes, with no exact hash shared across splits. The development set contains {s['duplicate_rows_by_image']:,} repeated image rows, largely reflecting paired policies and similar stationary observations. These were retained to preserve trajectories. Image-only training should deduplicate or weight repeated development frames, while evaluation should aggregate by scenario group. Similar-looking backgrounds remain a limitation even without exact cross-split duplicates.",
f"The development split contains {s['development_episodes']} episodes and {s['development_frames']:,} observations. Figure 2 summarizes collection outcomes. All 120 clear-road episodes completed the local goal. Among 60 pedestrian episodes under the continue-driving policy, {ncoll} ended in collision ({ncoll/60:.1%}); the yielding policy completed {nyield} of 60. These figures describe dataset coverage and scripted behavior, not learned-agent performance. Collision frequency for the continue-driving collector rises with longer pedestrian waits in the observed development sample. Waiting time therefore interacts with vehicle arrival time: pedestrian presence alone is insufficient to determine whether continuing will lead to contact.",
f"Figure 3 shows descriptive episode-level correlations. The fraction of sampled observations labeled STOP is positively correlated with duration (Pearson r = {r('stop_fraction','duration_s')}) and negatively correlated with mean sampled vehicle speed (r = {r('stop_fraction','mean_speed_kmh')}). Initial distance is correlated with terminal progress (r = {r('distance_m','final_progress_m')}), partly because the completion threshold is defined using that distance. In contrast, initial distance, target speed and waiting time have weak pairwise correlations in the development scenario design. These relationships indicate that temporal context and motion matter, while duration and final progress are outcome-dependent fields that would leak information if used to predict an episode’s result before it ends.",
"The correlations combine repeated, paired synthetic trajectories and are descriptive rather than independent-sample significance tests. Closely related speed, stopping and duration variables should not be interpreted as separate causal effects. No scaling, imputation or model regularization was applied to the raw collection. Any later numeric preprocessing must be fitted on development data only. A production pipeline would enforce the same schema and synchronization checks at ingestion, quarantine failed episodes, preserve versioned seeds and checksums, and monitor camera corruption and changes in scene coverage. Broader traffic, weather, occlusion and road-layout variation would be required before drawing conclusions about real urban driving."
]
template=Path('/Users/pactera/Downloads/AAI590 Capstone Project Template (2).docx')
d=Document(template);original=[deepcopy(p._p) for p in d.paragraphs]
def clone(index,text):
 from docx.text.paragraph import Paragraph
 el=deepcopy(original[index]);p=Paragraph(el,d._body);p.clear();p.add_run(text);return el
def append(el):d._body._body.insert(len(d._body._body)-1,el)
# Retain template styles, geometry and header/footer relationships.
for child in list(d._body._body):
 if child.tag.endswith('}sectPr'):continue
 d._body._body.remove(child)
title=clone(0,'A Self-Improving Vision Agent for\nSimulated Driving Decisions')
from docx.text.paragraph import Paragraph
pr=Paragraph(title,d._body)
pr.runs[0].bold=True;pr.runs[0].font.size=Pt(18)
append(title)
for i,t in [(4,'Vinitha Palani'),(5,'Master of Science in Applied Artificial Intelligence'),(6,'Shiley Marcos School of Engineering / University of San Diego\nvpalani@sandiego.edu')]:append(clone(i,t))
append(deepcopy(original[3]))
append(clone(32,'2\u2003Data Summary'))
def fig(path,caption):
 p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
 run=p.add_run();run.add_picture(str(path),width=Inches(3.25))
 p=d.add_paragraph(caption);p.paragraph_format.space_after=Pt(8)
 for run in p.runs:run.font.size=Pt(10)
for i,t in enumerate(paras):
 append(clone(33,t))
 if i==7:fig(D/'eda/outcomes.png','Figure 2. Development collection-policy outcomes. These are scripted reference runs, not results from a learned agent.')
 if i==8:fig(D/'eda/correlations.png','Figure 3. Pearson correlations across development episodes. Variables are related by the scenario design and collection policies.')
append(clone(108,'Works Cited'))
append(clone(111,'Li, Q., Peng, Z., Feng, L., Zhang, Q., Xue, Z., & Zhou, B. (2022). MetaDrive: Composing diverse driving scenarios for generalizable reinforcement learning. arXiv. https://doi.org/10.48550/arXiv.2109.12674'))
d.save(OUT/'Palani_Data_Summary_Draft.docx')
# Add the new section before Works Cited in the existing introduction document.
base=Document(ROOT/'deliverables/introduction/Palani_Introduction_Draft.docx')
anchor=next(p for p in base.paragraphs if p.text=='Works Cited')
start=next(i for i,p in enumerate(d.paragraphs) if p.text.startswith('2\u2003'))
end=next(i for i,p in enumerate(d.paragraphs) if p.text=='Works Cited')
# Recreate image paragraphs so image relationships belong to the destination.
for p in d.paragraphs[start:end]:
 if p._p.xpath('.//w:drawing'):
  new=anchor.insert_paragraph_before();new.alignment=WD_ALIGN_PARAGRAPH.CENTER;new.paragraph_format.keep_with_next=True
  # pictures occur in the same order as the numbered figure captions
  existing=len([x for x in base.paragraphs if x._p.xpath('.//w:drawing')])
  path=D/'eda'/('outcomes.png' if existing==1 else 'correlations.png')
  new.add_run().add_picture(str(path),width=Inches(3.25))
 else:anchor._p.addprevious(deepcopy(p._p))
base.save(OUT/'Palani_Report_Introduction_and_Data_Summary.docx')
Path('tmp/data_summary/artifact.md').write_text('Source: '+str(template)+'\nSHA256: '+hashlib.sha256(template.read_bytes()).hexdigest()+'\nTemplate byte-identical to previously rendered Template (1). Letter portrait, 0.75-inch side margins, 1500/1600 twips top/bottom. Title 18pt bold; body Times New Roman 12pt; two columns with 480-twip gap. Preserve style/header/footer parts. Replace instruction/sample slots with author, Data Summary, figures and citation. Full-width solo-author title block as in accepted Introduction. Figure numbers continue from Introduction Figure 1. No acknowledgments added.\n')
print('Data Summary words:',sum(len(t.split()) for t in paras))
