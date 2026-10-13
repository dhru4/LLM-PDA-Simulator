"""Stage1 only: verified acquisition and static inspection; never loads binaries."""
from pathlib import Path, PurePosixPath
import hashlib,json,os,re,stat,struct,subprocess,sys,time,urllib.request,urllib.parse,zipfile,winreg
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
PRIVATE=ROOT/'logs/xr-task7-runtime-diagnostic'
URL='https://github.com/KhronosGroup/OpenXR-SDK/releases/download/release-1.1.63/OpenXR.Loader.1.1.63.nupkg'
SIZE=1916162
SHA='4e5a50a8807ef66f25180ff224e7d8150b594aa8ee4b07590f9ade55a8e98703'
PACKAGE=PRIVATE/'OpenXR.Loader.1.1.63.nupkg'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for part in iter(lambda:stream.read(1024*1024),b''):h.update(part)
    return h.hexdigest()
def save(name,value): (OUT/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def safe_directory(path):
    for ancestor in [path,*path.parents]:
        if ancestor.exists():
            info=ancestor.lstat()
            assert not ancestor.is_symlink() and not info.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT,str(ancestor)
def runtime():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Khronos\OpenXR\1',0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as key:
        manifest_value=winreg.QueryValueEx(key,'ActiveRuntime')[0]
    manifest=Path(manifest_value);data=json.loads(manifest.read_text(encoding='utf-8-sig'))
    dll=Path(data['runtime']['library_path'])
    if not dll.is_absolute():dll=manifest.parent/dll
    dll=dll.resolve()
    return dict(active_runtime=manifest_value,manifest_sha256=digest(manifest),dll=str(dll),dll_sha256=digest(dll))
def download():
    class HTTPSOnly(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            target=urllib.parse.urlparse(newurl)
            assert target.scheme=='https' and target.hostname in {'github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'}
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    opener=urllib.request.build_opener(HTTPSOnly())
    with opener.open(URL,timeout=15) as response:
        assert response.status==200
        data=response.read(SIZE+1)
        assert len(data)==SIZE and hashlib.sha256(data).hexdigest()==SHA
        with PACKAGE.open('xb') as target:target.write(data)
        print(json.dumps(dict(status=response.status,final_https_host=urllib.parse.urlparse(response.url).hostname,bytes=len(data),sha256=SHA)))
def main():
    prior=OUT.parent/'repair_05/checkpoint-after.json';raw=prior.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1'
    cp=json.loads(raw);assert all(digest(ROOT/p)==v['sha256'] for p,v in cp['files'].items())
    (OUT/'source-before.json').write_bytes(raw)
    safe_directory(PRIVATE);assert not PRIVATE.exists();PRIVATE.mkdir()
    before=runtime();save('runtime-before.json',before)
    begun=time.monotonic()
    result=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--download'],capture_output=True,text=True,timeout=30)
    (OUT/'download.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    assert result.returncode==0,'download failed; see download.log'
    assert PACKAGE.stat().st_size==SIZE and digest(PACKAGE)==SHA
    save('download.json',dict(url=URL,bytes=SIZE,sha256=SHA,seconds=round(time.monotonic()-begun,3),directory=str(PRIVATE),verified_https=True,timeout_seconds=30))
    archive_rows=[];names=set();total=0
    with zipfile.ZipFile(PACKAGE) as archive:
        entries=archive.infolist();assert len(entries)<=512
        for entry in entries:
            name=entry.filename;parts=PurePosixPath(name).parts
            assert name and not name.startswith('/') and '\\' not in name and ':' not in name and '\x00' not in name
            assert all(part not in {'.','..'} and part==part.rstrip(' .') for part in parts)
            assert all(not re.match(r'(?i)^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)',part) for part in parts)
            assert name.casefold() not in names;names.add(name.casefold())
            mode=entry.external_attr>>16;assert stat.S_IFMT(mode) in {0,stat.S_IFREG,stat.S_IFDIR}
            assert not entry.flag_bits&1
            total+=entry.file_size;assert total<=32*1024*1024
            assert entry.compress_type in {zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED}
            archive_rows.append(dict(name=name,bytes=entry.file_size,compressed_bytes=entry.compress_size))
        save('archive-inventory.json',dict(entries=archive_rows,entry_count=len(entries),declared_total_bytes=total))
        required=['include/openxr/openxr.h','include/openxr/openxr_platform_defines.h','native/x64/release/bin/openxr_loader.dll','native/x64/release/lib/openxr_loader.lib','OpenXR.Loader.nuspec']
        assert all(name in archive.namelist() for name in required)
        optional=['LICENSE','LICENSE.txt','LICENSES/Apache-2.0.txt','LICENSES/MIT.txt']
        chosen=required+[name for name in optional if name in archive.namelist()]
        extracted=[]
        for name in chosen:
            entry=archive.getinfo(name);assert not entry.is_dir() and entry.file_size<=4*1024*1024
            target=PRIVATE/'extracted'/name
            assert target.resolve().is_relative_to(PRIVATE.resolve());safe_directory(target.parent)
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.open(entry) as source:data=source.read(4*1024*1024+1)
            assert len(data)==entry.file_size and len(data)<=4*1024*1024
            with target.open('xb') as output:output.write(data)
            extracted.append(dict(archive_name=name,path=str(target),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    by_name={r['archive_name']:r for r in extracted}
    assert by_name['include/openxr/openxr.h']['sha256']=='17e8e334a7ad0c6933b31143330d4771010e393df5d5d9d08566eb15bb171a15'
    assert by_name['include/openxr/openxr_platform_defines.h']['sha256']=='a458ba5777415f2de518fdcdcc87fcf8651ba0468c9f69a101378672aad80946'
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
    save('package-inspection.json',dict(files=extracted,pe=dict(machine=hex(machine),format='PE32+',dll=True),import_library=dict(format='COFF archive',member_count=len(members),import_machines=[hex(x) for x in sorted(import_machines)],public_enumeration_symbol_present=True),headers_match_exact_tag=True,loader_executed=False,package_scripts_executed=False))
    after=runtime();save('runtime-after.json',after);assert after==before
    assert all(digest(ROOT/p)==v['sha256'] for p,v in cp['files'].items())
    (OUT/'source-after.json').write_bytes(raw)
    save('comparison.json',dict(source_files=51,unchanged=True,source_checkpoint_sha256=hashlib.sha256(raw).hexdigest(),runtime_manifest_and_dll_unchanged=True,build_or_loader_execution=False))
    print(json.dumps(dict(package_verified=True,extracted_files=len(extracted),architecture='AMD64',source51_unchanged=True)))
if __name__=='__main__':
    if sys.argv[1:]==['--download']:download()
    else:main()
