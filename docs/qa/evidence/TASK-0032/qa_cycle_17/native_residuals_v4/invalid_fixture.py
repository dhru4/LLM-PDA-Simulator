import copy

def invalid_bundle(approved):
    """Existing Task30 invalid-lane negative fixture; never an executable trial."""
    value=copy.deepcopy(approved)
    value.update(id='invalid',label='Invalid nonexecuting bundle')
    value['scenario']['ego']['target_lane']='PRIVATE_ERROR_CANARY'
    return value
