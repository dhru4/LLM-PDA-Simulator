from acquire_inspect import *
prior=OUT.parent/'repair_05/checkpoint-after.json';raw=prior.read_bytes();cp=json.loads(raw)
assert hashlib.sha256(raw).hexdigest()=='2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1'
assert PACKAGE.stat().st_size==SIZE and digest(PACKAGE)==SHA
before=json.loads((OUT/'runtime-before.json').read_text(encoding='utf-8'))
extracted=[]
for name in ['include/openxr/openxr.h','include/openxr/openxr_platform_defines.h','native/x64/release/bin/openxr_loader.dll','native/x64/release/lib/openxr_loader.lib','OpenXR.Loader.nuspec']:
    path=PRIVATE/'extracted'/name
    extracted.append(dict(archive_name=name,path=str(path),bytes=path.stat().st_size,sha256=digest(path)))
by_name={r['archive_name']:r for r in extracted}
dll=Path(by_name['native/x64/release/bin/openxr_loader.dll']['path']).read_bytes()
assert dll[:2]==b'MZ';pe=struct.unpack_from('<I',dll,0x3c)[0]
assert 64<=pe<len(dll)-256 and dll[pe:pe+4]==b'PE\0\0'
machine=struct.unpack_from('<H',dll,pe+4)[0];characteristics=struct.unpack_from('<H',dll,pe+22)[0]
magic=struct.unpack_from('<H',dll,pe+24)[0]
assert machine==0x8664 and magic==0x20b and characteristics&0x2000
lib=Path(by_name['native/x64/release/lib/openxr_loader.lib']['path']).read_bytes()
assert lib.startswith(b'!<arch>\n');position=8;members=[];import_machines=set()
while position<len(lib):
    assert len(members)<512 and position+60<=len(lib)
    header=lib[position:position+60];assert header[58:60]==b'`\n'
    length=int(header[48:58]);start=position+60;assert length>=0 and start+length<=len(lib)
    payload=lib[start:start+length]
    if len(payload)>=20 and payload[:4]==b'\0\0\xff\xff':import_machines.add(struct.unpack_from('<H',payload,6)[0])
    members.append(dict(name=header[:16].decode('ascii').strip(),bytes=length))
    position=start+length+(length%2)
assert position==len(lib) and import_machines=={0x8664}
assert b'xrEnumerateInstanceExtensionProperties\0' in lib
header_text=Path(by_name['include/openxr/openxr.h']['path']).read_text(encoding='utf-8')
assert '#define XR_CURRENT_API_VERSION XR_MAKE_VERSION(1, 1, 63)' in header_text
assert 'XRAPI_ATTR XrResult XRAPI_CALL xrEnumerateInstanceExtensionProperties(' in header_text
save('package-inspection.json',dict(files=extracted,pe=dict(machine=hex(machine),format='PE32+',dll=True),import_library=dict(format='COFF archive',member_count=len(members),import_machines=[hex(x) for x in sorted(import_machines)],public_enumeration_symbol_present=True),core_header_matches_exact_tag=True,platform_header_raw_match=False,loader_executed=False,package_scripts_executed=False))
after=runtime();save('runtime-after.json',after);assert after==before
assert all(digest(ROOT/p)==v['sha256'] for p,v in cp['files'].items())
(OUT/'source-after.json').write_bytes(raw)
save('comparison.json',dict(source_files=51,unchanged=True,source_checkpoint_sha256=hashlib.sha256(raw).hexdigest(),runtime_manifest_and_dll_unchanged=True,build_or_loader_execution=False))
print(json.dumps(dict(package_verified=True,extracted_files=len(extracted),architecture='AMD64',source51_unchanged=True)))
