"""Build the final source/data/memo ZIP from tracked files and verified raw caches.

Requires no network or credentials. An extracted submission can be repackaged
using its PACKAGE_MANIFEST.json when Git metadata is absent.
"""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def package(v3_cache,scouting_cache,output):
    manifest_path=ROOT/'PACKAGE_MANIFEST.json'
    if (ROOT/'.git').exists():
        files=[p for p in subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0') if p]
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    elif manifest_path.exists():
        prior=json.loads(manifest_path.read_text());files=list(prior['files']);commit=prior['commit']
    else:raise ValueError('Use the Git repository or an extracted submission with its manifest')
    snapshots=[('data/intelligence.json',v3_cache,'data-refresh-cache'),('data/scouting.json',scouting_cache,'scouting-refresh-cache')]
    manifest=dict(product='Courtside Optimizer V4 final',commit=commit,files={},source_caches={})
    output.parent.mkdir(parents=True,exist_ok=True);temp=output.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in files:
            if not (ROOT/name).is_file():raise ValueError('Missing submission file '+name)
            if any(token in Path(name).parts for token in ['.git','node_modules','.venv']) or name.endswith('.lic') or ' 2.' in name:raise ValueError('Unexpected submission file '+name)
            raw=(ROOT/name).read_bytes();manifest['files'][name]=hashlib.sha256(raw).hexdigest();z.writestr('Courtside_Optimizer/'+name,raw)
        written=set()
        for snapshot_path,cache,folder in snapshots:
            data=json.loads((ROOT/snapshot_path).read_text());manifest['source_caches'][folder]=len(data['sources'])
            for source in data['sources']:
                raw=cache/(source['sha256']+'.raw');meta=cache/(hashlib.sha256(source['url'].encode()).hexdigest()+'.json')
                if hashlib.sha256(raw.read_bytes()).hexdigest()!=source['sha256'] or json.loads(meta.read_text())!=source:raise ValueError('Raw source cache integrity failure '+source['url'])
                for p in [raw,meta]:
                    arc='Courtside_Optimizer/'+folder+'/'+p.name
                    if arc not in written:z.write(p,arc);written.add(arc)
        z.writestr('Courtside_Optimizer/PACKAGE_MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
        z.writestr('Courtside_Optimizer/REPLAY_DATA.txt','''COURTSIDE OPTIMIZER V4 - FINAL REPRODUCIBLE SUBMISSION

Live app: https://courtside-optimizer.streamlit.app/
GitHub: https://github.com/jaxon-rileycombs/courtside-optimizer

From this extracted Courtside_Optimizer folder, install requirements-data.txt.
Replay both accepted snapshots without network or API credentials:

python tools/refresh_intelligence.py --cache-dir data-refresh-cache --as-of 2026-12-07 --offline --output replayed-intelligence.json
python tools/refresh_scouting.py --cache-dir scouting-refresh-cache --offline --output replayed-scouting.json

Compare each output SHA-256 with the corresponding data/*.json entry in PACKAGE_MANIFEST.json.
The raw caches include disputed sources for audit; disputed values remain excluded.

Run python -m unittest discover -v and python v4_verify.py.
Run node --test frontend/src/domain.test.js frontend/src/scouting.test.js.
Launch with python -m streamlit run app.py using compatible Gurobi access.
The compiled React build is included; Node is not required to launch the app.
Linked portraits/logos require network access and have text fallbacks.

Read docs/V4_REPORT.md and docs/V4_DATA_AUDIT.md before presenting.
The final five-page memo names Jaxon Riley Combs, James McKenzie and Bashar Alallawi.
Review the memo and AI use,
record the required 10-15-minute demonstration and submit on Canvas.
''')
    with zipfile.ZipFile(temp) as z:
        if z.testzip() is not None:raise ValueError('Archive integrity failure')
    temp.replace(output)
    print(output,output.stat().st_size,'bytes',hashlib.sha256(output.read_bytes()).hexdigest())
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--v3-cache',type=Path,required=True);p.add_argument('--scouting-cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.v3_cache,a.scouting_cache,a.output)
