"""Bounded owned-prefix public USD/Fabric census; no attribute values or prefetch."""
TYPES=('Xform','Scope','Mesh','Points','BasisCurves','Material','Shader')
DRAWABLE=('Mesh','Points','BasisCurves','Cube','Sphere','Cylinder','Cone','Capsule','Plane')
ATTRS=('points','faceVertexCounts','faceVertexIndices','curveVertexCounts','widths')


def owned(path,base):
    return (type(path) is str and len(path)<=2048 and (path==base or path.startswith(base+'/'))
        and all(part not in ('','.','..') for part in path.split('/')[1:]))


def no_prefetch_binding(get_prim,base,system_path):
    if not owned(system_path,base):raise ValueError('owned prefix')
    receipt={'GetPrimAtPath_false':'PASS','roots':{},'GetChildren_false':'SKIPPED_NOT_NEEDED_ABSENT_ROOT','fallback_used':False}
    for path in dict.fromkeys((base,system_path)):
        prim=get_prim(path);present=bool(prim);receipt['roots'][path]={'present':present}
        if present:
            if str(prim.GetPath())!=path:raise ValueError('owned identity')
            children=prim.GetChildren(False)
            children=None
            receipt['GetChildren_false']='PASS'
        prim=None
    return receipt


def census(get_prim,base,system_path,*,fabric=False,max_prims=128,max_depth=8):
    result={'complete':False,'backend':'fabric_no_prefetch' if fabric else 'usd','prefetch':False if fabric else None,
        'roots':{},'nodes':[],'type_counts':{k:0 for k in (*TYPES,'OTHER')},'error_name':None,'limit':None}
    if (type(base) is not str or not base.startswith('/LLMPDA_QA_RendererLifetime_') or '/' in base[1:]
        or not owned(system_path,base) or max_prims!=128 or max_depth!=8):
        result['error_name']='OwnedPrefixOrBoundsError';return result
    seen={};queue=[];queued=set()
    try:
        for path in dict.fromkeys((base,system_path)):
            prim=get_prim(path)
            present=bool(prim)
            result['roots'][path]={'present':present,'type':None,'drawable':False,'attributes':{},'descendant_count':0}
            if present:queue.append((prim,path,path.count('/')-base.count('/')));queued.add(path)
        while queue:
            prim,path,depth=queue.pop(0)
            actual=str(prim.GetPath())
            if actual!=path or not owned(actual,base):raise ValueError('owned path identity')
            if actual in seen:continue
            if depth>max_depth:result['limit']='depth8';return result
            if len(seen)>=max_prims:result['limit']='prim128';return result
            raw_kind=str(prim.GetTypeName());kind=raw_kind if raw_kind in TYPES else 'OTHER'
            attributes={name:bool(prim.HasAttribute(name)) for name in ATTRS}
            drawable=raw_kind in DRAWABLE or attributes['points']
            node={'path':actual,'type':kind,'untyped':raw_kind=='','drawable':drawable,'attributes':attributes,'depth':depth}
            seen[actual]=node;result['nodes'].append(node);result['type_counts'][kind]+=1
            children=prim.GetChildren(False) if fabric else prim.GetAllChildren()
            for child in children:
                child_path=str(child.GetPath())
                if not owned(child_path,base) or not child_path.startswith(actual+'/'):raise ValueError('child outside owned prefix')
                if child_path not in seen and child_path not in queued:
                    if len(queue)+len(seen)>=max_prims:result['limit']='prim128';return result
                    queue.append((child,child_path,depth+1));queued.add(child_path)
        for path,row in result['roots'].items():
            if row['present']:
                node=seen[path];row.update({k:node[k] for k in ('type','untyped','drawable','attributes')})
                row['descendant_count']=sum(p.startswith(path+'/') for p in seen)
        result['complete']=True
    except BaseException as error:
        result['error_name']=type(error).__name__
    return result


def no_drawables(result):
    return result['complete'] is True and not any(n['drawable'] for n in result['nodes'])


def empty_structural_roots(result):
    return no_drawables(result) and all(not r['present'] or (r['descendant_count']==0 and (r['type'] in ('Xform','Scope') or r.get('untyped') is True) and not any(r['attributes'].values())) for r in result['roots'].values())
