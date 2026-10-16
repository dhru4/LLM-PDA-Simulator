"""UNEXECUTED preparation; Root revised admission uses only public project fields.

No extension/private attribute traversal, native imports, module-load controls,
private calls, editor assignment, factory injection or fallback. Zero ALL exact
service/runtime/manager objects before one public factory; stale objects fail too.
"""
import gc
import hashlib
import inspect
import threading
import traceback
import time
from pathlib import Path

CAP = 1000000
ROLES = ('editor', 'service', 'runtime', 'manager')
PARTICIPANT = 'QA_TASK0028_MIGRATION'
CONTROLS = frozenset(('prepare_trial', 'prepare_warning', 'run', 'reset_trial', 'abort_trial', 'complete_trial'))
READS = frozenset(('status', 'trial_status', 'preparation_status', 'prepared_warning',
                   'events', 'configured_output_location', 'warning_preparation_sources'))

class AdmissionUnavailable(RuntimeError):
    pass

def detached(value):
    """Do not iterate awaitables/native objects while recording cleanup."""
    if value is None or type(value) in (str, bool, int, float):
        return value
    if type(value) is dict:
        if any(type(key) is not str for key in value):
            raise TypeError('Detached evidence keys must be strings')
        return {key: detached(item) for key, item in value.items()}
    if type(value) in (tuple, list):
        return [detached(item) for item in value]
    raise TypeError('Non-detached cleanup evidence: ' + type(value).__name__)

class PublicExclusiveBinding:
    def __init__(self, types, sources, get_stage, authority, emit):
        self.types, self.sources, self.get_stage = types, sources, get_stage
        self.authority, self.emit = authority, emit
        self.thread = threading.get_ident()
        self.stage = self.editor = self.service = None
        self.owned_ids = None
        self.factory_attempted = False
        self.session = None
        self.cleanup_records = []

    def thread_guard(self):
        if threading.get_ident() != self.thread:
            raise AdmissionUnavailable('Not the admitted main update thread')

    def provenance(self):
        for role in ROLES:
            cls, expected = self.types[role], self.sources[role]
            path = Path(inspect.getfile(cls)).resolve()
            if (cls.__module__ != expected['module'] or cls.__name__ != expected['class']
                    or path != Path(expected['path']).resolve()
                    or hashlib.sha256(path.read_bytes()).hexdigest() != expected['sha256']):
                raise AdmissionUnavailable('Exact protected class/source mismatch: ' + role)

    def inventory(self, phase):
        self.thread_guard()
        self.provenance()
        collection_begin = time.monotonic()
        objects = gc.get_objects()  # no collect/referrers; capped whole snapshot
        rows = {r: [] for r in ROLES}
        ids = {r: [] for r in ROLES}
        editors = []
        obj = None
        try:
            self.emit('inventory_resource_budget', {'phase':phase,'actual_count':len(objects),'cap':CAP,'collection_seconds':time.monotonic()-collection_begin,'complete_snapshot':True,'truncated':False})
            if len(objects) > CAP:
                raise AdmissionUnavailable('Inventory exceeds cap; no truncated admission')
            for obj in objects:
                role = next((r for r in ROLES if type(obj) is self.types[r]), None)
                if role is None:
                    continue
                row = {'id': id(obj)}
                ids[role].append(id(obj))
                if role in ('service', 'runtime'):
                    # Public status is evidence only: closed/stale objects still count.
                    row['status'] = obj.status().to_dict()
                elif role == 'manager':
                    row.update(stage_id=id(obj.stage), closed='UNKNOWN: no public closed getter')
                elif role == 'editor':
                    row.update(manager_id=id(obj.manager) if obj.manager is not None else None,
                               manager_stage_id=id(obj.manager_stage) if obj.manager_stage is not None else None)
                    editors.append(obj)
                rows[role].append(row)
            for values in ids.values():
                values.sort()
            self.emit('owner_inventory', {'phase': phase, 'count': len(objects), 'cap': CAP,
                                          'rows': rows, 'ids': ids, 'stage_id': id(self.stage)})
            if len(editors) != 1:
                raise AdmissionUnavailable('Exactly one public ScenarioEditor required, including stale objects')
            return editors[0], ids
        finally:
            self.emit('inventory_scan_timing', {'phase':phase,'actual_count':len(objects),'cap':CAP,'elapsed_seconds':time.monotonic()-collection_begin,'truncated':False})
            obj = None
            objects.clear()
            editors.clear()

    def admit(self):
        self.thread_guard()
        if self.factory_attempted:
            raise AdmissionUnavailable('Factory cannot be attempted twice')
        for key in ('execution_dispatched', 'fresh_supplemental_gate_verified', 'phaseB_identity_verified',
                    'exclusive_no_ui_actions_approved', 'legacy_absence_verified', 'logging_subtree_approved'):
            if self.authority.get(key) is not True:
                raise AdmissionUnavailable('Missing independently verified authority: ' + key)
        self.stage = self.get_stage()
        if self.stage is None:
            raise AdmissionUnavailable('No current public USD stage')
        self.editor, ids = self.inventory('before_factory')
        if self.editor.manager is not None or self.editor.manager_stage is not None or any(ids[r] for r in ('service', 'runtime', 'manager')):
            raise AdmissionUnavailable('Zero-owner admission not established; no fallback')
        root = Path(self.authority['approved_configured_log_root']).resolve()
        run_id = self.authority['run_id']
        if type(run_id) is not str or not run_id or Path(run_id).name != run_id or run_id in ('.', '..'):
            raise AdmissionUnavailable('Session is not a unique single path component')
        self.session = root / PARTICIPANT / run_id
        if self.session.exists():
            raise AdmissionUnavailable('Refuse existing QA participant/session path')
        # No mkdir/logger patch: unchanged logger owns normal reservation/creation.
        self.factory_attempted = True
        self.service = self.types['service'].for_stage(self.stage)  # default exactly once
        if Path(self.service.configured_output_location()).resolve() != root:
            raise AdmissionUnavailable('Actual log root mismatch; outer finally must clean QA service')
        editor, ids = self.inventory('after_factory')
        if editor is not self.editor or any(len(ids[r]) != 1 for r in ('service', 'runtime', 'manager')) or ids['service'] != [id(self.service)]:
            raise AdmissionUnavailable('Exactly one QA owner chain not established')
        self.owned_ids = ids
        self.update_guard()
        return self

    def update_guard(self):
        self.thread_guard()
        if (self.get_stage() is not self.stage or self.editor.manager is not None
                or self.editor.manager_stage is not None):
            raise AdmissionUnavailable('Exclusive interval/stage violated; ordinary QA cleanup required')
        if self.service is None or self.service.status().closed:
            raise AdmissionUnavailable('QA service unavailable/closed')

    def control(self, name, *args, **kwargs):
        if name not in CONTROLS:
            raise AdmissionUnavailable('Unapproved control: ' + name)
        self.update_guard()
        editor, ids = self.inventory('before_control_' + name)
        if editor is not self.editor or ids != self.owned_ids:
            raise AdmissionUnavailable('Owner identities/counts changed before control')
        return getattr(self.service, name)(*args, **kwargs)

    def read(self, name, *args, **kwargs):
        if name not in READS:
            raise AdmissionUnavailable('Unapproved public observation: ' + name)
        self.update_guard()
        return getattr(self.service, name)(*args, **kwargs)

    def teardown(self, checks):
        """Outer finally even after admission/source/ownership failure; no short circuit.

        Checks require separately approved readers; injection grants no access.
        Closed status/empty inventory does not prove callbacks/workers released.
        Owner/UI control cannot resume until outer final ownership proof completes.
        """
        self.thread_guard()
        result = self.cleanup_records
        def collect(name, action, predicate):
            try:
                value = action()
                passed = predicate(value)
                observed = detached(value)
                result.append({'name': name, 'status': 'PASS' if passed else 'FAIL', 'value': observed})
            except Exception as exc:
                result.append({'name': name, 'status': 'ERROR', 'type': type(exc).__name__,
                               'message': str(exc), 'traceback': traceback.format_exc()})
        if self.service is not None:
            # Detected foreign ownership must not prevent stopping ONLY QA's service.
            collect('ordinary_qa_abort', self.service.abort_trial, lambda value: True)
            collect('public_trial_status_after_abort', self.service.trial_status, lambda v: v['logger']['active'] is False)
            collect('public_qa_shutdown', self.service.shutdown, lambda value: True)
            collect('closed_manager_detached', lambda: self.service.status().to_dict(), lambda v: v['closed'] is True and v['manager_attached'] is False)
        else:
            result.append({'name': 'qa_service', 'status': 'NOT_CREATED'})
        for name in ('project_callbacks_workers_logger_released', 'source_after_shutdown',
                     'disk_closure_after_shutdown', 'owner_meta_preserved'):
            if name not in checks:
                result.append({'name': name, 'status': 'NOT_CAPTURED', 'reason': 'Reviewed reader missing'})
            else:
                action, predicate = checks[name]
                collect(name, action, predicate)
        # Retained closed service/runtime refs are honestly recorded, not a zero-owner
        # claim. Drop them below; outer entry observes after next updates/stage close.
        collect('pre_release_inventory', lambda: self.inventory('after_shutdown_before_ref_release')[1], lambda value: True)
        try:
            self.emit('qa_service_cleanup', result)
        finally:
            self.service = self.editor = self.stage = None
        return result

if __name__ == '__main__':
    raise SystemExit('PREPARATION ONLY: no tests/gate/native execution authorized')
