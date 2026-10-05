"""Prepare approved wrapper and public complete graph observer. No native run."""
from pathlib import Path
import ast,difflib,json,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'desktop_smoke_probe_r2.py').read_text()
collector='''def complete_enabled_graph(manager,provenance):
    # Public installed NVIDIA omni.kit.test/exttests.py:599 uses name and id.
    installed=list(manager.get_extensions())
    if len(installed)>4096:raise RuntimeError('QA_TEST_ERROR: public installed graph exceeds4096 cap')
    expected={p['id'].split('-',1)[0]:p for p in provenance['resolved_packages']}
    rows=[];seen=set()
    for entry in installed:
        name,entry_id=entry['name'],entry['id']
        if not isinstance(name,str) or not isinstance(entry_id,str):
            raise TypeError('QA_TEST_ERROR: public extension name/id not strings')
        enabled_id=manager.get_enabled_extension_id(name)
        if not enabled_id or enabled_id!=entry_id:continue
        if enabled_id in seen:raise RuntimeError('QA_TEST_ERROR: duplicate enabled public extension ID')
        seen.add(enabled_id)
        native=manager.get_extension_dict(enabled_id);path=manager.get_extension_path(enabled_id)
        if not isinstance(path,str) or not path:raise RuntimeError('QA_TEST_ERROR: enabled extension path missing')
        package_id=native['package/packageId'] if native else None
        target=Path(path).resolve();row={'name':name,'enabled_id':enabled_id,'package_id':package_id,
            'logical_path':path,'canonical_path':str(target)}
        hashes={}
        for relative in ('config/extension.toml','extension.toml','config/extension.gen.toml','extension.gen.toml'):
            file=target/relative
            if file.is_file():
                hashes[relative]=hashlib.sha256(file.read_bytes()).hexdigest()
        row['config_hashes']=hashes
        if name in expected:
            package=expected[name];row['scope']='frozen214_receipt'
            row['matches']=package_id==package['id'] and target==Path(package['target']).resolve()
        else:
            row['scope']='outside214_receipt';row['matches']=None
            row['archive_path_observed']=None
            gen=next((target/p for p in ('config/extension.gen.toml','extension.gen.toml') if (target/p).is_file()),None)
            if gen:
                import tomllib
                row['archive_path_observed']=tomllib.loads(gen.read_text()).get('package',{}).get('archivePath')
            row['full_prior_payload_or_archive_hash']='NOT_CAPTURED unless separate frozen byte authority provides it'
        rows.append(row)
    return {'installed_count':len(installed),'enabled_count':len(rows),'enumeration':'actual public get_extensions; entry name to get_enabled_extension_id compared with actual entry id',
        'rows':rows,'receipt_subset_matches':all(r['matches'] is True for r in rows if r['scope']=='frozen214_receipt'),
        'outside_receipt_count':sum(r['scope']=='outside214_receipt' for r in rows),
        'complete_graph_provenance_verdict':'PENDING independent origin/byte review of outside-receipt rows'}

'''
new=old.replace('async def main():',collector+'async def main():',1)
start=new.index('        graph=[]\n');end=new.index('        peer_rows=[]',start)
new=new[:start]+'''        graph=complete_enabled_graph(manager,provenance)
        STATE['complete_enabled_graph']=graph;write('complete_enabled_graph.json',graph)
        check('actual_enabled_receipt_subset_identity',graph['receipt_subset_matches'],graph)
        # Outside-receipt provenance remains explicit pending independent review.

'''+new[end:]
ast.parse(new)
assert not any(isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.UAdd) and isinstance(n.operand,ast.Constant) and isinstance(n.operand.value,str) for n in ast.walk(ast.parse(new)))
(HERE/'desktop_smoke_probe_qa1_r3.py').write_text(new,encoding='utf-8')
(HERE/'desktop_smoke_probe_qa1_r3.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/desktop_smoke_probe_r2.py',tofile='desktop_smoke_probe_qa1_r3.py')))
wrapper=(HERE/'proposed_run_desktop_smoke.py').read_text().replace("HERE/'desktop_smoke_probe_r2.py'","HERE/'desktop_smoke_probe_qa1_r3.py'")
ast.parse(wrapper)
(HERE/'run_desktop_smoke_qa1_r3.py').write_text(wrapper)
(HERE/'qa1_helper_preparation.json').write_text(json.dumps({'status':'PREPARED_NOT_EXECUTED','syntax_ast':2,'str_unary_plus_guard':True,'source_probe_sha256':hashlib.sha256(new.encode()).hexdigest(),'wrapper_sha256':hashlib.sha256(wrapper.encode()).hexdigest(),'public_enumeration_basis':'installed _extensions.pyi:get_extensions/get_enabled_extension_id/get_extension_dict/get_extension_path; installed omni.kit.test/exttests.py599–603:name/id','bounded_installed_entries':4096,'prior_errors_preserved':True,'fresh_136_gate_dispatch':'REQUIRED_BEFORE_LAUNCH','stage_close_timeout':'UNWAIVED first-attempt evidence, no inferred exit-code PASS','metadata_raw_matches_separate':True,'graph_provenance':'Actual enabled extras retained explicitly, no equality claim from214 receipt subset'},indent=2))
