"""Root-requested narrow read-only/capture-order successor; no launch."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
B=Path(__file__).parent; O=B/'carry_reconnect_6'; N=B/'carry_reconnect_7';N.mkdir(exist_ok=False)
for p in O.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json') and '.prepared_' not in p.name:
        shutil.copyfile(p,N/p.name)
p=N/'meta_visible_probe.py';old=p.read_text(encoding='utf-8')
needle="            if core.is_xr_enabled():\n                row['native']=native(owner,core,xrs,openxr)"
replacement="""            if core.is_xr_enabled():
                # Shipped public XRCore python_api.md172 / wrapper846: USD prim
                # world transform read only; preserve alongside ordinary USD cache.
                matrix=plain(core.get_world_transform_matrix(carry.DRIVER))
                if len(matrix)!=4 or any(len(r)!=4 for r in matrix) or not all(math.isfinite(float(v)) for r in matrix for v in r):
                    raise ValueError('Invalid public XR driver world matrix')
                row['driver_xr_public_world']=matrix
                row['native']=native(owner,core,xrs,openxr)"""
assert old.count(needle)==1
current=old.replace(needle,replacement,1)
assertion="        check('actual_virtual_eye_travel',before_eye!=after_eye,{'before':before_eye,'after':after_eye,'actual_PhysX_before':xr_first['actual_physx'],'actual_PhysX_after':xr_last['actual_physx'],'interpretation':'Correspondence/image review required; changed values alone are not PASS'})\n"
assert current.count(assertion)==1
current=current.replace(assertion,'',1)
needle="        emit('xr_abort',await carry.ordinary_abort(binding,APP,emit))"
assert current.count(needle)==1
current=current.replace(needle,"        # Capture genuine rendered evidence before retaining the unchanged failure criterion.\n"+assertion+needle,1)
ast.parse(current)
p.write_text(current,encoding='utf-8')
(N/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),current.splitlines(True),fromfile='used_r6',tofile='r7_public_world_and_capture_first')),encoding='utf-8')
rows=[]
for p in N.glob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'))
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(N/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NO_EXECUTION','files':rows,
    'scope':'One public XRCore driver world matrix read per existing XR sample; existing carried-eye capture moved before unchanged actual_virtual_eye_travel assertion. Same controls/source/ownership/bounds; no setters or manual input.',
    'public_api':'Installed core109.1 config/python_api.md172 and xrcore_class_wrapper.py846-868',
    'prior_r6':'Natural assertion exit1, exact owned/endpoints absent6.984s, owner/profile retained. All first failed assertions and playing cleanup phase failures immutable.'},indent=2),encoding='utf-8')
print(json.dumps({'probe':hashlib.sha256((N/'meta_visible_probe.py').read_bytes()).hexdigest(),'wrapper':hashlib.sha256((N/'run_meta_visible.py').read_bytes()).hexdigest(),'syntax':'PASS'},indent=2))
