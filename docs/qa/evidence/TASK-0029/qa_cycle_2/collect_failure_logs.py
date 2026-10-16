import hashlib,json,pathlib
OUT=pathlib.Path(__file__).resolve().parent
run=OUT/'feature_f712eb510caf4f5abbc7cd4141211c82'
native=json.loads((run/'native.json').read_text())
record=next(x for x in native['checks'] if x['name']=='baseline_completed')['observed']
csv=pathlib.Path(record['logger']['csv_path']);events=csv.with_name(csv.stem+'_events.json')
files=[]
for source in (csv,events):
 data=source.read_bytes();target=run/('failed_baseline_'+source.name);target.write_bytes(data)
 files.append({'source':str(source),'copy':target.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
(run/'actual_logger_preservation.json').write_text(json.dumps(files,indent=2))
print('Preserved final actual synthetic trial CSV/events.')
