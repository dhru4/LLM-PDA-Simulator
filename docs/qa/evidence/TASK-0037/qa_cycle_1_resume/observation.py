"""Read-only local ownership facts; returned values contain no native objects."""
def owner_facts(record, active):
    if record is None:
        return {'record_alive': False, 'active_present': active is not None}
    row = {'record_alive': True, 'active_present': active is not None, 'active_match': active is record}
    for key in ('stop_started', 'completed', 'gateway_clean', 'quarantined'):
        row[key] = getattr(record, key) is True
    row['failure'] = record.failure_code is not None
    task = record.stop_task
    row.update(task_present=task is not None, task_done=bool(task and task.done()), task_cancelled=bool(task and task.cancelled()))
    row['task_result'] = 'pending'
    if task is not None and task.done():
        try:
            row['task_result'] = 'cancelled' if task.cancelled() else 'true' if task.result() is True else 'false'
        except BaseException:
            row['task_result'] = 'exception'
    warning = record.warning
    row['warning_present'] = warning is not None
    if warning is not None:
        row['warning'] = {key: getattr(warning, key) is True for key in
                          ('closed', 'failed', 'release_clean', 'cleanup_complete', 'claimed', 'registered')}
        row['warning'].update({key + '_present': getattr(warning, key) is not None for key in ('frame', 'view', 'widget', 'label')})
    return row


def census(get_prim, base, system_path, *, fabric=False):
    """No prefetch, attribute values, scene writes, or retained vendor references."""
    row = {'complete': False, 'base_present': False, 'system_present': False,
           'nodes': 0, 'drawable_nodes': 0, 'typed_nodes': 0, 'attributes': 0, 'error': False}
    if not isinstance(base, str) or not base.startswith('/LLMPDA_XRWarning_') or '/' in base[1:]:
        row['error'] = True
        return row
    if not isinstance(system_path, str) or not (system_path == base or system_path.startswith(base + '/')):
        row['error'] = True
        return row
    try:
        first = get_prim(base)
        row['base_present'] = bool(first)
        row['system_present'] = bool(get_prim(system_path))
        pending = [(first, 0)] if first else []
        while pending:
            prim, depth = pending.pop()
            path = str(prim.GetPath())
            if not (path == base or path.startswith(base + '/')) or depth > 8 or row['nodes'] >= 128:
                return row
            kind = str(prim.GetTypeName())
            attrs = any(prim.HasAttribute(k) for k in ('points', 'faceVertexCounts', 'faceVertexIndices', 'curveVertexCounts', 'widths'))
            row['nodes'] += 1
            row['typed_nodes'] += bool(kind)
            row['attributes'] += attrs
            row['drawable_nodes'] += attrs or kind in ('Mesh', 'Points', 'BasisCurves', 'Cube', 'Sphere', 'Cylinder', 'Cone', 'Capsule', 'Plane')
            children = prim.GetChildren(False) if fabric else prim.GetAllChildren()
            if len(children) + len(pending) + row['nodes'] > 128:
                return row
            pending.extend((child, depth + 1) for child in children)
        row['complete'] = True
    except BaseException:
        row['error'] = True
    return row
