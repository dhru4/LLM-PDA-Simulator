"""Read-only independent sealed-artifact verification; never runs tests."""
import argparse, hashlib, json
from pathlib import Path
BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032')
parser=argparse.ArgumentParser()
parser.add_argument('--mode',choices=('pre','post'),required=True)
parser.add_argument('--expected-seal',required=True)
args=parser.parse_args()
directory=BASE/f'qa_cycle_17_native_audit_{args.mode}_v1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
seal=directory/'sealed_hashes.json'
assert sha(seal)==args.expected_seal
files=read(seal)
for p,h in files.items(): assert sha(directory/p)==h,p
exit=read(directory/'exit.json')
assert exit=={'code':0,'natural':True}
checks=read(directory/'native_checks.json')
assert all(x['passed'] for x in checks)
client=read(directory/'client_result.json')
assert client['pass'] and client['trials']==0
assert read(directory/'credentials_cleanup.json')['removed']
assert not read(directory/'listeners_after.json')
print(json.dumps({'mode':args.mode,'sealed_files_verified':len(files),'native_assertions':len(checks),'client_assertions':len(client['checks']),'natural_exit':0,'trials':0,'seal':sha(seal),'report_sha256':sha(directory/'report.md'),'verdict':read(directory/'verdict.json')}))
