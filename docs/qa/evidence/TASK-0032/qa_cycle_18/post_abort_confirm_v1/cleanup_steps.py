"""Independent finalization; identity failure never authorizes process termination."""
def require_same_identity(expected, observed):
    fields = ('ProcessId', 'CreationUtc', 'ExecutablePath', 'ParentProcessId')
    if not all(expected.get(k) is not None and expected.get(k) != '' and expected[k] == observed.get(k) for k in fields):
        raise AssertionError('owned_helper_identity_mismatch')

def run_steps(steps):
    errors = []
    for name, operation in steps:
        try:
            operation()
        except Exception as error:
            errors.append({'step': name, 'error_name': type(error).__name__})
    return errors
