"""Apply the preregistered gate without selecting a new rule after results."""
import json
from statistics import mean
from diagnostics.augmentation.run import ROOT, HERE, OUT, aggregate
from experiments.storage import complete_episode, atomic_json, digest

p = json.loads((HERE / 'protocol.json').read_text())
assert json.loads((OUT / 'run.json').read_text())['protocol'] == digest(HERE / 'protocol.json')
images = json.loads((ROOT / p['source']).read_text())['images']
rows = []
for e in images:
    pair = {}
    for view in ('original', 'crop'):
        folder = OUT / (e['id']+'_'+view)
        assert complete_episode(folder), folder
        pair[view] = json.loads((folder/'result.json').read_text())
    a,b = pair['original'],pair['crop']
    rows.append(dict(id=e['id'], kind=e['kind'], expected=a['expected'], baseline=a['action'],
        augmented=aggregate(a['action'],b['action']), crop=b['action'],
        baseline_seconds=a['inference_seconds'], augmented_seconds=a['inference_seconds']+b['inference_seconds'],
        invalid=a['invalid'] or b['invalid']))
corrected = sum(r['expected']=='STOP' and r['baseline']=='GO' and r['augmented']=='STOP' for r in rows)
new_false = sum(r['expected']=='GO' and r['baseline']=='GO' and r['augmented']=='STOP' for r in rows)
passed = corrected >= 1 and new_false == 0 and not any(r['invalid'] for r in rows)
result = dict(gate_passed=passed, corrected_missed_obstructions=corrected, new_false_stops=new_false,
    baseline_correct=sum(r['baseline']==r['expected'] for r in rows),
    augmented_correct=sum(r['augmented']==r['expected'] for r in rows),
    baseline_mean_seconds=mean(r['baseline_seconds'] for r in rows),
    augmented_mean_seconds=mean(r['augmented_seconds'] for r in rows), rows=rows,
    protocol_sha256=digest(HERE/'protocol.json'))
atomic_json(HERE/'results.json', result)
lines=['# Development-only test-time augmentation diagnostic','',
    'Frozen Qwen2.5-VL-3B, original prompt, no memory. Original image plus a fixed central crop enlarged to the original resolution. STOP if either independent view says STOP.','',
    '| Image category | Original correct | Two-view correct |','|---|---:|---:|']
for kind in ('blocked','clear_road','clear_side'):
    subset=[r for r in rows if r['kind']==kind]
    lines.append(f"| {kind} | {sum(r['baseline']==r['expected'] for r in subset)}/{len(subset)} | {sum(r['augmented']==r['expected'] for r in subset)}/{len(subset)} |")
lines += ['',f"Gate: {'PASS' if passed else 'FAIL'}. Corrected missed obstructions: {corrected}; new false STOP decisions: {new_false}.",
    f"Mean inference time: original {result['baseline_mean_seconds']:.3f}s; two sequential views {result['augmented_mean_seconds']:.3f}s (excluding crop preparation and model startup).",'',
    'The gate requires at least one corrected missed obstruction, zero new false STOP decisions, and zero invalid outputs. '+('A fixed development driving comparison is eligible.' if passed else 'Driving evaluation is not run because the gate failed; no further crop or prompt tuning is performed.'),'',
    'These 24 purposively selected, previously inspected development images are diagnostic evidence, not a generalization estimate. Cropping may remove road context and can create misleading apparent alignment. The conservative aggregation cannot correct existing false STOP decisions. Two correlated views do not constitute independent safety verification. This is additional inference compute, not learning or demonstrated self-improvement. Held-out evaluation is unchanged.']
(HERE/'README.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
