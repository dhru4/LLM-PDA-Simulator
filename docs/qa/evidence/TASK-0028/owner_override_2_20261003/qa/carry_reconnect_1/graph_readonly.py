import hashlib,tomllib
from pathlib import Path
def complete_enabled_graph(manager,provenance):
    # Public installed NVIDIA omni.kit.test/exttests.py:599 uses name and id.
    installed=list(manager.get_extensions())
    if len(installed)>4096:raise RuntimeError('QA_TEST_ERROR: public installed graph exceeds4096 cap')
    expected_by_id={p['id']:p for p in provenance['resolved_packages']}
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
        if package_id in expected_by_id:
            package=expected_by_id[package_id];row['scope']='frozen214_receipt'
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
