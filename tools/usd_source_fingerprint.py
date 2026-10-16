#!/usr/bin/env python3
"""Freeze local source closure, then compare the SAME files and rediscover additions."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re

SCHEMA='llmpda_usd_source_fingerprint_v1'
ROOT=Path(__file__).resolve().parents[1]
USD_SUFFIXES={'.usd','.usda','.usdc'}

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def local_dependency(base,token,root):
    if not token or '\\' in token or ':' in token or '[' in token or ']' in token or token.startswith('/'):
        raise ValueError(f'Unsupported nonlocal/package dependency: {token!r}')
    target=(base/token).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise ValueError(f'Unresolved/outside-root dependency: {token!r}')
    return target

def discover(root_scene, *, root=ROOT):
    root=Path(root).resolve(); start=Path(root_scene).resolve()
    if not start.is_relative_to(root) or not start.is_file(): raise ValueError('Root scene outside allowed source root or missing')
    found={}; pending=[start]
    while pending:
        path=pending.pop()
        key=path.relative_to(root).as_posix()
        if key in found: continue
        found[key]={'sha256':sha256(path),'size':path.stat().st_size}
        if path.suffix.lower() in USD_SUFFIXES:
            data=path.read_bytes()
            if not data.startswith(b'#usda'):
                # Do not invent complete closure for binary or unsupported layers.
                raise ValueError(f'Binary USD closure requires Kit UsdUtils evidence: {key}')
            text=data.decode('utf-8')
            if '@@@' in text or '\\@' in text: raise ValueError('Unsupported escaped asset literal')
            # Conservative lexical asset scan includes refs, payloads, sublayers,
            # textures and inactive variants. False positives fail closed.
            tokens=re.findall(r'@([^@]*)@',text)
            if text.count('@') != 2*len(tokens): raise ValueError('Unbalanced asset literal')
            for token in tokens:
                pending.append(local_dependency(path.parent,token,root))
    return {key:found[key] for key in sorted(found)}

def freeze(scene,manifest, *, root=ROOT):
    root=Path(root).resolve(); scene=Path(scene).resolve(); manifest=Path(manifest).resolve()
    files=discover(scene,root=root)
    if not manifest.is_relative_to(root) or not manifest.is_file(): raise ValueError('Invalid interface manifest path')
    key=manifest.relative_to(root).as_posix()
    files[key]={'sha256':sha256(manifest),'size':manifest.stat().st_size}
    return {'schema':SCHEMA,'root':str(root),'scene':scene.relative_to(root).as_posix(),'manifest':key,'provenance':'conservative local USDA asset-literal closure; runtime UsdUtils agreement required','files':{k:files[k] for k in sorted(files)}}

def compare(snapshot):
    if snapshot.get('schema')!=SCHEMA: raise ValueError('Unsupported fingerprint schema')
    root=Path(snapshot['root']).resolve(); frozen=snapshot['files']; changed=[]; deleted=[]
    for key,prior in frozen.items():
        path=(root/key).resolve()
        if not path.is_relative_to(root): raise ValueError('Invalid frozen path')
        if not path.is_file(): deleted.append(key)
        elif sha256(path)!=prior['sha256'] or path.stat().st_size!=prior['size']: changed.append(key)
    closure_error=None; added=[]; removed=[]
    try:
        current=freeze(root/snapshot['scene'],root/snapshot['manifest'],root=root)
        added=sorted(set(current['files'])-set(frozen)); removed=sorted(set(frozen)-set(current['files']))
    except (ValueError,OSError,UnicodeError) as exc: closure_error=str(exc)
    return {'ok':not(changed or deleted or added or removed or closure_error),'changed':changed,'deleted':deleted,'added':added,'removed':removed,'closure_error':closure_error}

def inspect_loaded_stage(snapshot,stage):
    """QA read-only corroboration in Kit. Anonymous/session layers are separate."""
    from pxr import UsdUtils
    root=Path(snapshot['root']).resolve(); expected={(root/key).resolve() for key in snapshot['files'] if key != snapshot['manifest']}
    if Path(stage.GetRootLayer().realPath).resolve()!=root/snapshot['scene']: raise ValueError('Loaded root differs from frozen root')
    layers,assets,unresolved=UsdUtils.ComputeAllDependencies(stage.GetRootLayer().identifier)
    if unresolved: raise ValueError(f'Unresolved runtime dependencies: {list(unresolved)}')
    discovered={Path(layer.realPath).resolve() for layer in layers if layer.realPath}
    discovered.update(Path(asset).resolve() for asset in assets)
    if discovered != expected: raise ValueError('UsdUtils dependency closure differs from frozen source paths')
    stack=[]; serialized={}; runtime=[]
    for layer in stage.GetLayerStack():
        if layer.anonymous or not layer.realPath:
            runtime.append({'identifier':layer.identifier,'dirty':layer.dirty})
        else:
            path=Path(layer.realPath).resolve()
            if path not in expected: raise ValueError('Loaded local layer outside frozen closure')
            key=path.relative_to(root).as_posix(); stack.append(key)
            serialized[key]={'dirty':layer.dirty,'serialized_sha256':hashlib.sha256(layer.ExportToString().encode('utf-8')).hexdigest()}
    return {'source_layers':serialized,'loaded_layer_stack':stack,'runtime_layers':runtime,'closure_agrees':True}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    before=sub.add_parser('freeze'); before.add_argument('--scene',type=Path,default=ROOT/'scenes/highway_v4_physics.usda'); before.add_argument('--manifest',type=Path,default=ROOT/'scenes/highway_v4_interface.json'); before.add_argument('--output',type=Path,required=True)
    after=sub.add_parser('compare'); after.add_argument('--snapshot',type=Path,required=True)
    args=parser.parse_args(argv)
    try:
        if args.action=='freeze':
            if args.output.exists(): raise ValueError('Refusing to overwrite a frozen baseline')
            result=freeze(args.scene,args.manifest)
            args.output.parent.mkdir(parents=True,exist_ok=True)
            with args.output.open('x',encoding='utf-8') as output: output.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
            print(json.dumps({'frozen':str(args.output),'files':len(result['files'])})); return 0
        result=compare(json.loads(args.snapshot.read_text(encoding='utf-8')))
        print(json.dumps(result,sort_keys=True,indent=2)); return 0 if result['ok'] else 1
    except (ValueError,OSError,UnicodeError) as exc: parser.exit(1,f'Fingerprint error: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
