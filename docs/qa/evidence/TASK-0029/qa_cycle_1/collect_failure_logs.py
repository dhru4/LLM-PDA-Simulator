import hashlib,json,pathlib
OUT=pathlib.Path(__file__).resolve().parent
run=OUT/'feature_edcdf95fff594fe1a167ec7a309d21b6'
native=json.loads((run/'native.json').read_text())
record=next(x for x in native['checks'] if x['name']=='reset_runtime')['observed']
files=[]
for key in ('last_saved_csv','last_saved_events'):
 source=pathlib.Path(record['logger'][key]);data=source.read_bytes()
 target=run/('failed_reset_'+source.name);target.write_bytes(data)
 files.append({'source':str(source),'copy':target.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
(run/'actual_logger_preservation.json').write_text(json.dumps(files,indent=2))
print('Preserved two actual synthetic trial logger outputs.')
