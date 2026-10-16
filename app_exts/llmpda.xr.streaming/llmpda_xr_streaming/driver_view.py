"""Pure validation and native-view calibration ownership; never writes the world."""
from __future__ import annotations
import math
from pathlib import Path

def rigid_matrix(matrix, *, row_vectors=True):
    values = tuple(tuple(float(matrix[i][j]) for j in range(4)) for i in range(4))
    if not all(math.isfinite(v) for row in values for v in row):
        raise ValueError('Nonfinite driver/head transform')
    affine = [values[i][3] if row_vectors else values[3][i] for i in range(3)]
    if any(abs(v) > 1e-6 for v in affine) or abs(values[3][3] - 1) > 1e-6:
        raise ValueError('Non-affine transform')
    for i in range(3):
        for j in range(3):
            if abs(sum(values[i][k]*values[j][k] for k in range(3)) - (1 if i==j else 0)) > 1e-5:
                raise ValueError('Nonrigid or degenerate transform')
    a,b,c = values[:3]
    determinant = a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
    if abs(determinant - 1) > 1e-5:
        raise ValueError('Reflected transform')
    return values

def multiply(a,b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)) for i in range(4))

def inverse_rigid(matrix, *, row_vectors=True):
    m = rigid_matrix(matrix,row_vectors=row_vectors)
    result = [[float(i==j) for j in range(4)] for i in range(4)]
    for i in range(3):
        for j in range(3): result[i][j]=m[j][i]
    if row_vectors:
        for j in range(3): result[3][j] = -sum(m[3][k]*result[k][j] for k in range(3))
    else:
        for i in range(3): result[i][3] = -sum(result[i][k]*m[k][3] for k in range(3))
    return tuple(tuple(r) for r in result)

def compose_view(driver, initial_head, head, eye, meters_per_unit, *, row_vectors=True):
    """Reference math only. Native XR owns rendering and stage-unit conversion."""
    if not math.isfinite(meters_per_unit) or meters_per_unit <= 0:
        raise ValueError('Invalid stage units')
    def physical(m):
        result = [list(r) for r in rigid_matrix(m,row_vectors=row_vectors)]
        for i in range(3):
            if row_vectors: result[3][i] /= meters_per_unit
            else: result[i][3] /= meters_per_unit
        return result
    d=rigid_matrix(driver,row_vectors=row_vectors); h0=physical(initial_head); h=physical(head); e=physical(eye)
    ordered = (e,h,inverse_rigid(h0,row_vectors=True),d) if row_vectors else (d,inverse_rigid(h0,row_vectors=False),h,e)
    value=ordered[0]
    for matrix in ordered[1:]: value=multiply(value,matrix)
    return value

def resolve_driver_role(contract, root_identifier, stage_units, camera_lookup, world_matrix, *, manifest_directory):
    roles = [r for r in contract.roles if r.role_id == 'ego.camera']
    if len(roles) != 1 or roles[0].actor_kind != 'camera' or not roles[0].path or not roles[0].path.startswith('/'):
        raise ValueError('Exactly one mapped ego.camera Camera role is required')
    expected = (Path(manifest_directory) / contract.root_layer).resolve()
    if Path(root_identifier).resolve() != expected:
        raise ValueError('Loaded root does not match declared scene identity')
    if not math.isfinite(stage_units) or stage_units <= 0 or not math.isclose(stage_units,contract.meters_per_unit,rel_tol=0,abs_tol=1e-10):
        raise ValueError('Loaded stage units do not match scene interface')
    path=roles[0].path
    if not camera_lookup(path):
        raise ValueError('ego.camera prim missing, inactive, undefined or not Camera')
    matrix=world_matrix(path); rigid_matrix(matrix)
    return path,matrix

class Calibration:
    def __init__(self):
        self.connection = None
        self.calibrated = False
        self.count = 0

    def observe(self, connection, valid_pose, path, matrix, teleport):
        if connection != self.connection:
            self.connection=connection; self.calibrated=False
        if connection is not None and valid_pose and not self.calibrated:
            rigid_matrix(matrix)
            teleport(path,matrix)
            self.calibrated=True; self.count+=1
            return True
        return False

    def clear(self):
        self.connection=None; self.calibrated=False
