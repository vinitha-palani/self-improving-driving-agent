from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
root=Path.cwd()
d=Document(root/'deliverables/data_summary/Palani_Report_Introduction_and_Data_Summary.docx')
t=Document('/Users/pactera/Downloads/AAI590 Capstone Project Template (2).docx')
anchor=next(p for p in d.paragraphs if p.text=='Works Cited')
paragraphs=[
('3\u2003Literature Review',True),
('Research on autonomous driving connects visual perception with decisions that must remain effective when road conditions change. Relevant approaches include learning control from demonstrations, reinforcement learning in simulation, and language-based reasoning supported by memory. These approaches provide different forms of evidence: reproducing demonstrated actions, improving behavior through interaction, or adapting decisions using recorded experience. Their reported achievements must be interpreted within the environments and tasks used for evaluation.',False),
('Bojarski et al. (2016) demonstrated an end-to-end alternative to separately engineered perception, planning, and control modules. Their convolutional neural network learned to map front-facing camera images to steering commands using human driving data. This approach showed that useful visual representations could emerge from a driving-related training signal without explicit road-feature labels. However, predicting steering from demonstrations addresses a different learning problem from revising decisions after a failed encounter. Its results do not establish that a model can independently identify errors, retain corrective experience, or improve through repeated feedback.',False),
('Simulation provides a complementary setting for learning through interaction and studying generalization. Li et al. (2022) introduced MetaDrive, which composes driving environments through procedural generation and supports reinforcement learning benchmarks for unseen scenes, safety, and multi-agent traffic. Their experiments found that increasing training-set size and diversity improved generalization in the evaluated settings. This evidence supports testing across varied scenarios instead of repeatedly measuring performance on familiar scenes. Nevertheless, successful transfer between simulated scenarios is distinct from transfer to physical roads, where camera appearance, behavior, and vehicle dynamics may differ.',False),
('Vision-language models extend visual recognition by connecting images with language-based descriptions and reasoning. Bai et al. (2025) developed Qwen2.5-VL with a native dynamic-resolution vision transformer, window attention, and temporal encoding for video. The model family supports object localization, visual understanding, and interactive tasks. These capabilities make visual-language reasoning relevant to interpreting a driving scene, but general visual benchmarks do not establish driving competence. In particular, results for the largest model cannot be assumed to hold for a smaller, quantized model, whose perception quality and decision latency require separate evaluation.',False),
('DriveLM provides a driving-specific example of this connection. Sima et al. (2024) organized visual questions and answers into a graph linking perception, prediction, and planning. Their datasets draw on nuScenes and CARLA, and their DriveLM-Agent combines graph-based visual reasoning with end-to-end driving. The reported experiments include benefits under unseen objects or sensor configurations. This work demonstrates how identifying relevant objects can be connected to anticipating interactions and selecting actions. Its evidence concerns a driving-adapted system and does not imply that an unadapted general-purpose vision-language model has equivalent abilities.',False),
('Feedback-based adaptation can also occur without changing model weights. Shinn et al. (2023) introduced Reflexion, in which a language agent converts task feedback into verbal reflections and stores them in episodic memory for subsequent attempts. The authors reported improvements in sequential decision-making, coding, and reasoning tasks. The principal benefit is a mechanism for reusing experience without repeated parameter optimization. This form of learning operates through the information supplied to the model at inference time. The reported tasks establish the value of feedback and memory in those settings, rather than directly validating visual driving decisions.',False),
('DiLu brings a related approach to autonomous driving. Wen et al. (2024) combined an interactive environment, a language-based driver, memory, reasoning, and reflection. The system accumulates experience and uses it to inform later decisions. The authors reported generalization advantages over reinforcement learning comparators within their experimental setup. DiLu therefore provides a direct precedent for studying memory-supported adaptation in driving, while Reflexion provides a broader account of learning through linguistic feedback. Neither result establishes that experience from a limited set of road situations will transfer to every unfamiliar scenario.',False),
('The reliability of feedback is an important qualification. Huang et al. (2024) examined intrinsic self-correction, where language models revise reasoning without external feedback. They found that correction was unreliable and could reduce performance. Their findings distinguish a plausible explanation of an error from evidence that a correction is effective. Read alongside Reflexion and DiLu, this work motivates treating self-improvement as an empirical claim that requires measured outcomes. The literature supports investigation of visual reasoning, memory, and feedback as complementary mechanisms, while leaving open how reliably a compact vision agent can combine them in unfamiliar simulated driving situations.',False)
]
from docx.text.paragraph import Paragraph
for text,heading in paragraphs:
 el=deepcopy(t.paragraphs[38 if heading else 39]._p)
 p=Paragraph(el,d._body);p.clear();p.add_run(text)
 if not heading:
  p.paragraph_format.keep_with_next=False
 anchor._p.addprevious(el)
# Replace only the bibliography, preserving all preceding report content and figures.
start=next(i for i,p in enumerate(d.paragraphs) if p.text=='Works Cited')
for p in d.paragraphs[start+1:]:p._element.getparent().remove(p._element)
refs=[
('Bai, S., Chen, K., Liu, X., Wang, J., Ge, W., Song, S., Dang, K., Wang, P., Wang, S., Tang, J., Zhong, H., Zhu, Y., Yang, M., Li, Z., Wan, J., Wang, P., Ding, W., Fu, Z., Xu, Y., … Lin, J. (2025). ', 'Qwen2.5-VL technical report', '. arXiv. https://doi.org/10.48550/arXiv.2502.13923'),
('Bojarski, M., Del Testa, D., Dworakowski, D., Firner, B., Flepp, B., Goyal, P., Jackel, L. D., Monfort, M., Muller, U., Zhang, J., Zhang, X., Zhao, J., & Zieba, K. (2016). ', 'End to end learning for self-driving cars', '. arXiv. https://doi.org/10.48550/arXiv.1604.07316'),
('Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., & Zhou, D. (2024). ', 'Large language models cannot self-correct reasoning yet', '. arXiv. https://doi.org/10.48550/arXiv.2310.01798'),
('Li, Q., Peng, Z., Feng, L., Zhang, Q., Xue, Z., & Zhou, B. (2022). ', 'MetaDrive: Composing diverse driving scenarios for generalizable reinforcement learning', '. arXiv. https://doi.org/10.48550/arXiv.2109.12674'),
('MetaDrive Contributors. (n.d.). ', 'MetaDrive', ' [Computer software]. GitHub. https://github.com/metadriverse/metadrive'),
('Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language agents with verbal reinforcement learning. ', 'Advances in Neural Information Processing Systems, 36', '. https://doi.org/10.52202/075280-0377'),
('Sima, C., Renz, K., Chitta, K., Chen, L., Zhang, H., Xie, C., Beißwenger, J., Luo, P., Geiger, A., & Li, H. (2024). ', 'DriveLM: Driving with graph visual question answering', '. arXiv. https://arxiv.org/abs/2312.14150v2'),
('Wen, L., Fu, D., Li, X., Cai, X., Ma, T., Cai, P., Dou, M., Shi, B., He, L., & Qiao, Y. (2024). ', 'DiLu: A knowledge-driven approach to autonomous driving with large language models', '. arXiv. https://doi.org/10.48550/arXiv.2309.16292')]
for a,b,c in refs:
 el=deepcopy(t.paragraphs[111]._p);p=Paragraph(el,d._body);p.clear()
 p.add_run(a);p.add_run(b).italic=True;p.add_run(c)
 p.paragraph_format.keep_together=True;p.paragraph_format.keep_with_next=False
 for run in p.runs:
  run.font.name='Times New Roman';run.font.size=Pt(12)
  fonts=run._element.get_or_add_rPr().rFonts
  for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
   fonts.attrib.pop(qn('w:'+key),None)
 d._body._body.insert(len(d._body._body)-1,el)
out=root/'deliverables/background/Palani_Report_v3_Background.docx'
d.save(out)
print(out)
print('Literature review words:',sum(len(x.split()) for x,h in paragraphs if not h))
