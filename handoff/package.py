"""Create a self-contained artifact/evidence snapshot, excluding installed dependencies."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Project_Handoff_2026-12-04'
parser=argparse.ArgumentParser()
parser.add_argument('--refresh',action='store_true',help='Refresh the existing snapshot while preserving historical reports')
args=parser.parse_args()
if OUT.exists() and not args.refresh:
    raise SystemExit(f'Refusing to overwrite existing handoff: {OUT}; use --refresh intentionally')
OUT.mkdir(exist_ok=True)
project=OUT/'project'
project.mkdir(exist_ok=True)
tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
for rel in filter(None,tracked):
    src=ROOT/rel
    if src.is_file():
        target=project/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
# Actual evidence and all deliverable versions, in their expected relative locations.
ignore=shutil.ignore_patterns('__pycache__','.DS_Store','*.lock')
for rel in ['deliverables','output','datasets','runs','benchmarks','feasibility','vlm-tests']:
    shutil.copytree(ROOT/rel,project/rel,dirs_exist_ok=True,ignore=ignore)
# Preserve historical manuscript drafts, not transient renderer images/caches.
for src in (ROOT/'tmp').rglob('*'):
    if src.is_file() and src.suffix.lower() in {'.pdf','.docx','.md'}:
        target=OUT/'historical_drafts'/src.relative_to(ROOT/'tmp')
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
latest=OUT/'latest_report';latest.mkdir(exist_ok=True)
# Previous latest reports remain preserved under project/deliverables.
for old in latest.glob('Palani_Report_v6_Results_Conclusion.*'):
    preserved=project/'deliverables/results'/old.name
    if preserved.is_file() and old.read_bytes()==preserved.read_bytes():old.unlink()
for ext in ['pdf','docx']:
    shutil.copy2(ROOT/f'deliverables/review/Palani_Report_v7_Reviewed.{ext}',latest)
shutil.copy2(ROOT/'handoff/PROJECT_SUMMARY.md',OUT/'START_HERE.md')
# Bundled Git history supports restoring code without copying private local Git config.
subprocess.run(['git','bundle','create',str(OUT/'project_history.bundle'),'--all'],cwd=ROOT,check=True)
revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
meta=subprocess.check_output(['git','-C',str(ROOT/'metadrive-src'),'rev-parse','HEAD'],text=True).strip()
(OUT/'SNAPSHOT.json').write_text(json.dumps(dict(date='2026-12-07',project_commit=revision,metadrive_commit=meta,
 exclusions=['virtual environments','downloaded model weights','third-party MetaDrive checkout','temporary render images and caches','local environment-variable dump'],
 note='Restore runtime dependencies before running code; see project READMEs and requirements-installed files.'),indent=2)+'\n')
records=[]
for p in sorted(OUT.rglob('*')):
    if not p.is_file() or p.name=='FILE_MANIFEST.json':continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    records.append(dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=h.hexdigest()))
(OUT/'FILE_MANIFEST.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(dict(folder=str(OUT),files=len(records),bytes=sum(r['bytes'] for r in records)),indent=2))
