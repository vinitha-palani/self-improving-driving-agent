from lxml import etree as E
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from pathlib import Path
import hashlib
src=Path('/Users/pactera/Downloads/AAI590 Capstone Project Template (1).docx')
out=Path('deliverables/introduction/Palani_Introduction_Draft.docx')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
w=lambda s:'{'+ns['w']+'}'+s
z=ZipFile(src);root=E.fromstring(z.read('word/document.xml'));body=root.find('w:body',ns);ps=body.findall('w:p',ns)
def para(i,text):
 p=deepcopy(ps[i]);rp=p.find('.//w:rPr',ns);rp=deepcopy(rp) if rp is not None else None
 for c in list(p):
  if c.tag!=w('pPr'):p.remove(c)
 r=E.SubElement(p,w('r'))
 if rp is not None:r.append(rp)
 for j,line in enumerate(text.split('\n')):
  if j:E.SubElement(r,w('br'))
  E.SubElement(r,w('t')).text=line
 return p
intro=[
"This project will investigate whether a vision agent can improve its driving decisions by learning from verified simulation feedback and applying that experience to unfamiliar situations. The initial task is to approach a pedestrian crossing, decide when to yield, and resume driving when the path is clear. The central research question is whether an agent with a validated memory of prior experiences can complete more unseen scenarios without collisions than the same agent operating without that memory.",
"The practical motivation is to make simulated driving evaluation more informative and reproducible. Detecting a pedestrian alone does not determine when to brake or when to move again; these decisions depend on how a scene changes over time. An agent that always stops may avoid collisions but fail to complete its task. Conversely, an agent that prioritizes progress may proceed unsafely. MetaDrive supports procedural generation of driving scenarios and evaluation in unseen environments, making it suitable for studying this trade-off under controlled conditions (Li et al., 2022). The intended users are autonomous-driving researchers and simulation test engineers who need to examine decision failures and assess whether proposed improvements generalize.",
"The proposed agent will interpret successive camera observations using a pretrained vision-language model and select high-level driving actions, while a controller executes vehicle motion. After each development episode, the agent will examine recorded outcomes and propose reusable lessons. Simulator-based checks will assess proposed updates before they enter the agent’s memory. Here, self-improvement means persistent adaptation of experience memory or decision instructions across episodes; it does not require retraining the underlying model. DiLu provides a relevant precedent for combining driving decisions with reasoning, reflection, and memory (Wen et al., 2024). This project will test whether a compact visual implementation benefits from a similar approach.",
"The dataset will be generated locally in MetaDrive using procedural roads and scripted pedestrian events. The initial collection target is 200 distinct scenario configurations: 120 for experience development, 40 for validation, and 40 reserved for final testing. Scenarios will include clear roads and crossings with varied pedestrian starting positions, crossing times, and vehicle speeds. Episodes lasting up to 30 simulated seconds will provide up to approximately 6,000 camera observations at one observation per second for one pass through the collection. Additional policy runs will reuse the configurations for paired comparisons. This is a collection target, not an already completed dataset.",
"Each episode will record images, timestamps, vehicle speed, chosen actions, progress, collisions, and completion or timeout status. Simulator state will provide evaluation labels independently of the agent’s explanations. Configurations will be partitioned before learning, with held-out parameter combinations and related trajectories kept together to reduce leakage. Frames from one episode will not be treated as independent test examples. MetaDrive’s Apache 2.0 source-code license permits educational use (MetaDrive Contributors, n.d.); applicable asset notices will be retained. The study will use synthetic scenes without collecting identifiable street video. In a future physical system, observations would instead come from vehicle cameras and motion sensors, while feedback would require audited driving logs and human review.",
"The hypothesis is that verified experience will improve collision-free completion on held-out scenarios relative to a frozen agent, under comparable inference and action budgets. Evaluation will also report collision frequency, unnecessary waiting, completion time, and inference latency so that caution alone cannot masquerade as improvement. Memory will be frozen before final testing. The final product will be a reproducible simulation prototype with an inspectable experience store, scenario replays, and comparative evaluation. This scope combines computer vision, agent design, data engineering, and experimental evaluation within a seven-week project. Findings will concern generalization within simulation; transfer to real urban traffic will remain outside the study."
]
items=[para(0,'A Self-Improving Vision Agent for\nSimulated Driving Decisions'),para(4,'Vinitha Palani'),para(5,'Master of Science in Applied Artificial Intelligence'),para(6,'Shiley Marcos School of Engineering / University of San Diego\nvpalani@sandiego.edu')]
# retain full-width title/author section, then original two-column body
br=deepcopy(ps[3]);items.append(br)
items.append(para(25,'1\u2003Introduction'))
items.extend(para(26,t) for t in intro)
items.append(para(108,'ACKNOWLEDGMENTS'))
items.append(para(26,'OpenAI Codex assisted with project scoping, source discovery, software prototyping, and drafting this introduction.'))
items.append(para(108,'Works Cited'))
refs=[
('Li, Q., Peng, Z., Feng, L., Zhang, Q., Xue, Z., & Zhou, B. (2022). ', 'MetaDrive: Composing diverse driving scenarios for generalizable reinforcement learning', '. arXiv. https://doi.org/10.48550/arXiv.2109.12674'),
('MetaDrive Contributors. (n.d.). ', 'MetaDrive', ' [Computer software]. GitHub. https://github.com/metadriverse/metadrive'),
('Wen, L., Fu, D., Li, X., Cai, X., Ma, T., Cai, P., Dou, M., Shi, B., He, L., & Qiao, Y. (2024). ', 'DiLu: A knowledge-driven approach to autonomous driving with large language models', '. arXiv. https://doi.org/10.48550/arXiv.2309.16292')
]
for a,b,c in refs:
 p=para(111,a)
 for txt,italic in [(b,True),(c,False)]:
  r=E.SubElement(p,w('r'))
  if italic:E.SubElement(E.SubElement(r,w('rPr')),w('i'))
  E.SubElement(r,w('t')).text=txt
 for t in p.findall('.//w:t',ns):t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 items.append(p)
sect=deepcopy(body.find('w:sectPr',ns))
for c in list(body):body.remove(c)
for p in items:body.append(p)
body.append(sect)
with ZipFile(out,'w',ZIP_DEFLATED) as dst:
 for n in z.namelist():dst.writestr(n,E.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if n=='word/document.xml' else z.read(n))
Path('tmp/introduction/artifact.md').write_text(f"""# Template specification
Source: {src}
SHA256: {hashlib.sha256(src.read_bytes()).hexdigest()}
Letter portrait; margins 0.75 inches horizontal, 1500/1600 twips top/bottom.
Times New Roman 12pt body; 18pt bold centered title; Heading1 14pt.
Full-width title and single-author affiliation; original body two columns, 480 twip gap.
Preserve styles, theme, headers, footers, numbering, relationships and all ZIP parts except document.xml.
Intentional changes: remove instruction/sample content, optional subtitle and unused authors; solo author block full width; retain introduction, acknowledgments and APA references.
Target: two pages including references. No empirical results claimed. Dataset counts are proposed.
""")
print('Introduction words',sum(len(t.split()) for t in intro))
