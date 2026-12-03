import json
from pathlib import Path
from collections import Counter
from experiments.storage import atomic_json,complete_episode
ROOT=Path(__file__).resolve().parents[2]
protocol=json.loads((ROOT/'diagnostics/contact_cases/protocol.json').read_text())
rows=[json.loads(p.read_text()) for p in (ROOT/'runs/qwen3_contact_image_diagnostic').glob('g*.json')]
assert len(rows)==len(protocol['images'])*3
metrics={}
for condition in protocol['conditions']:
    selected=[r for r in rows if r['condition']==condition]
    metrics[condition]=dict(n=len(selected),correct=sum(r['correct'] for r in selected),
        pedestrian_n=sum(r['pedestrian'] for r in selected),pedestrian_correct=sum(r['pedestrian'] and r['correct'] for r in selected),
        clear_n=sum(not r['pedestrian'] for r in selected),clear_correct=sum(not r['pedestrian'] and r['correct'] for r in selected))
comparisons=[]
for g in protocol['groups']:
    for present in [False,True]:
        sid=f'g{g:03d}_{int(present)}';result=dict(scenario=sid,pedestrian=present)
        for label,run,policy in [('qwen3_1s','qwen3_baseline_remaining','vlm'),('qwen3_05s','qwen3_contact_half_second','vlm'),
                                 ('qwen25_1s','no_memory_development_remaining_v1','vlm'),('reference_1s','no_memory_reference_remaining_v1','yield')]:
            dest=ROOT/'runs'/run/(sid+'_'+policy);assert complete_episode(dest)
            summary=json.loads((dest/'summary.json').read_text())
            events=[json.loads(l) for l in (dest/'events.jsonl').read_text().splitlines()]
            decisions=[e for e in events if not e['terminal']]
            result[label]=dict(outcome=summary['outcome'],duration_s=summary['duration_s'],decisions=len(decisions),
                stop_count=sum(e['action']=='STOP' for e in decisions),go_count=sum(e['action']=='GO' for e in decisions))
        comparisons.append(result)
by_image={}
for row in rows:by_image.setdefault(row['image_id'],{})[row['condition']]=row
seen_but_go=sum(v['presence']['prediction']=='YES' and v['driving']['prediction']=='CLEAR' for v in by_image.values() if v['driving']['pedestrian'])
occupied_but_go=sum(v['occupancy']['prediction']=='BLOCKED' and v['driving']['prediction']=='CLEAR' for v in by_image.values() if v['driving']['pedestrian'])
originals={x['id']:x for x in protocol['images']}
repeat_changes=sum(v['driving']['prediction']!={'STOP':'BLOCKED','GO':'CLEAR'}[originals[k]['original_action']] for k,v in by_image.items())
output=dict(metrics=metrics,comparisons=comparisons,seen_but_go=seen_but_go,occupied_but_go=occupied_but_go,
    repeated_driving_changes=repeat_changes,image_results=rows)
atomic_json(ROOT/'diagnostics/contact_cases/results.json',output)
lines=['# Qwen3 contact-case diagnostic','',
'Four development contact cases (groups 13, 18, 29 and 37) were selected before additional inference. The diagnostic uses all 19 pre-contact decision images and four initial clear-road controls. Each identical image receives the unchanged driving prompt, a person-presence question and a path-occupancy question in shuffled order. The model has no conversation history. No memory or online verifier is added. Labels are evaluation-only.',
'', '| Question | Correct on 19 pedestrian-path frames | Correct on 4 empty-road controls |','|---|---:|---:|']
for name,m in metrics.items():lines.append(f"| {name} | {m['pedestrian_correct']}/19 | {m['clear_correct']}/4 |")
lines+=['',f'On {seen_but_go} of the 19 pedestrian images, the presence prompt answered YES while the driving prompt chose GO. On {occupied_but_go}, the occupancy prompt answered BLOCKED while the driving prompt chose GO. These are cross-prompt behavioral disagreements, not access to a shared internal perception state.',
'',f'Repeating the original driving question on the recorded images changed {repeat_changes} of 23 decisions relative to the original episode logs.',
'', '## Timing ablation','',
'The same four groups and their clear-road variants were replayed with the unchanged prompt and controller, changing only the decision interval from 1.0 to 0.5 simulated seconds. This increases observation/action frequency, not reasoning depth or candidate verification. Simulator time pauses for inference.',
'', '| Scenario | Qwen3 1 s | Qwen3 0.5 s | Qwen2.5 1 s | Geometric yield 1 s |','|---|---|---|---|---|']
for r in comparisons:
 if not r['pedestrian']:continue
 vals=[f"{r[k]['outcome']} ({r[k]['duration_s']:.1f} s)" for k in ['qwen3_1s','qwen3_05s','qwen25_1s','reference_1s']]
 lines.append('| '+r['scenario']+' | '+' | '.join(vals)+' |')
clear=Counter(r['qwen3_05s']['outcome'] for r in comparisons if not r['pedestrian'])
lines+=['',f'Half-second clear-road controls: {dict(clear)}.',
'', '## Findings and next experiment','', 'Person-presence recognition succeeds on all 19 pre-contact images, whereas the path-occupancy question labels none as blocked. The driving question repeats its original decisions exactly. These results indicate a prompt-conditioned relational/path-interpretation weakness on these selected cases, not simply failure to recognize a person. They do not reveal the model’s internal perception state or establish a universal cause.', '', 'The half-second interval avoids contacts in groups 18 and 37, but contacts remain in groups 13 and 29. Thus more frequent observations can help, but doubling decision frequency is insufficient. All four empty-road controls still complete successfully. Broader development regression testing is required before adopting this timing change.', '', 'Recommended next bounded experiment: clarify the vehicle’s intended path visually and test pedestrian position relative to that path on fixed development images, including both blocked and cleared states. Any path overlay must derive only from vehicle/camera/route information available at decision time, never from pedestrian coordinates or outcome labels. Treat this as an input-representation intervention, not learned memory or proof of self-improvement.', '', '## Interpretation limits','',
'The original contact trajectories contain repeated GO decisions while a pedestrian is visible ahead. None is explained solely by a pedestrian suddenly entering after the last observation. Presence/occupancy questions probe different prompt-conditioned outputs; a correct response to one does not prove the driving prompt has the same internal representation. Faster decisions can change the trajectory and image sequence, so the timing ablation is not an isolated test of numerical integration.',
'', 'These are deliberately selected failures with correlated frames, not a representative accuracy or generalization estimate. The intervention is not self-improvement. No validation or test scenarios were used. Do not adopt a new prompt or shorter interval based only on these cases; first evaluate clear-road behavior and broader development regressions.',
'', '## Reproduction','',
'Run `python -m diagnostics.contact_cases.prepare`, `python -m diagnostics.contact_cases.run_images`, then the experiment runner with `diagnostics/contact_cases/half_second.json`. Generate this report with `python -m diagnostics.contact_cases.analyze`. Use the project MetaDrive Python environment; inference uses the separate local VLM environment. Exact prompts and image checksums are in `diagnostics/contact_cases/protocol.json`.']
(ROOT/'analysis/results/qwen3_contact_diagnostic.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({k:v for k,v in output.items() if k!='image_results'},indent=2))
