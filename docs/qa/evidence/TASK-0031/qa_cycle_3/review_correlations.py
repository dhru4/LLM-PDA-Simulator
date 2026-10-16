"""Independently correlate retained native journal bytes with actual wire receipts."""
import json,pathlib
HERE=pathlib.Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
feature=HERE/'feature_29098bbd2cbd42d9b66573c209ed9225';security=HERE/'adversarial_3fe423b787b64167bbcbf33e77a78c33'
def journal_rows(folder):return [json.loads(line) for p in folder.glob('*command_journal.ndjson') for line in p.read_text().splitlines()[1:]]
records=journal_rows(feature);wire=read(feature/'client.json')['wire'];receipts=[x for x in wire if 'command' in x['payload']];correlated=[]
for msg in receipts:
 matches=[r for r in records if r['phase']=='outcome' and r['request_id']==msg['request_id'] and r['xr_session_id']==msg['session_id']];assert len(matches)==1
 row=matches[0];assert all(row[k]==msg['payload'][k] for k in ['command','accepted','resulting_state','reason']);assert msg['payload']['audit']=='durable';assert int(row['server_receive_monotonic_ns'])>0 and int(row['server_receive_utc_ns'])>1700000000000000000
 intent=[r for r in records if r['phase']=='intent' and r['journal_id']==row['journal_id'] and r['audit_sequence']==row['audit_sequence']]
 if row['accepted']:assert len(intent)==1
 if intent:assert all(intent[0][k]==row[k] for k in ['xr_session_id','command','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns'])
 correlated.append({'request_id':row['request_id'],'command':row['command'],'accepted':row['accepted'],'state':row['resulting_state'],'audit_sequence':row['audit_sequence']})
assert len(receipts)==16 and len(wire)==64
srows=journal_rows(security);observations={x['name']:x['value'] for x in read(security/'client.json')['rows']}
clock=observations['receive_clock_delayed_owner'];row=next(r for r in srows if r['request_id']==clock['request_id'] and r['phase']=='outcome');received=int(row['server_receive_monotonic_ns']);begin=int(clock['blocked_begin_monotonic_ns']);end=int(clock['blocked_end_monotonic_ns']);assert begin<=received<end and end-received>2000000000 and row['reason']=='expired' and not row['accepted'];assert received!=999999 and int(row['server_receive_utc_ns'])>1700000000000000000
replay=observations['lifecycle_replay_request'];replayed=[r for r in srows if r['phase']=='outcome' and r['request_id']==replay['request_id']];assert len(replayed)==2 and {r['reason'] for r in replayed}=={'not_ready','replay'} and all(r['xr_session_id']==replay['session_id'] and not r['accepted'] for r in replayed)
wrong=observations['wrong_session_provenance'];denial=next(r for r in srows if r['phase']=='outcome' and r['request_id']==wrong['request_id']);assert denial['xr_session_id']==wrong['trusted_session'] and not denial['accepted']
exact={'schema','journal_id','audit_sequence','phase','xr_session_id','command','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns','accepted','resulting_state','reason'}
assert all(set(r)==exact for r in records+srows)
result={'result':'PASS','feature_wire_replies':len(wire),'correlated_durable_receipts':correlated,'receive_delay':{'monotonic_ns':str(received),'utc_unix_ns':row['server_receive_utc_ns'],'owner_delay_seconds':(end-received)/1e9,'browser_timestamp_ignored':True},'authenticated_replay_retained_twice':True,'wrong_session_uses_trusted_provenance':True,'journal_exact_redacted_fields':sorted(exact)}
p=HERE/'receipt_clock_correlation_review.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'result':'PASS','correlated':len(correlated),'delay_s':(end-received)/1e9}))
