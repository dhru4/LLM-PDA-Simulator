"""QA-only bounded evidence sink. This module never imports Kit/native APIs."""
import asyncio
import json
import math
from pathlib import Path
import queue
import threading
import hashlib


def detached(value, budget=None, depth=0):
    budget = [8192, 512] if budget is None else budget
    budget[1] -= 1
    if budget[1] < 0 or depth > 8:
        raise ValueError('payload_bound')
    kind = type(value)
    if kind is dict:
        if len(value) > 64 or any(type(k) is not str for k in value):
            raise ValueError('payload_object')
        return {detached(k, budget, depth + 1): detached(v, budget, depth + 1) for k, v in value.items()}
    if kind in (list, tuple):
        if len(value) > 128:
            raise ValueError('payload_array')
        return [detached(v, budget, depth + 1) for v in value]
    if kind is str:
        budget[0] -= len(value) * 6 + 4  # Conservative JSON escaping bound.
    elif value is None or kind is bool:
        budget[0] -= 6
    elif kind in (int, float) and math.isfinite(value) and abs(value) <= 1e20:
        budget[0] -= 32
    else:
        raise ValueError('payload_type')
    if budget[0] < 0:
        raise ValueError('payload_bytes')
    return value


class EvidenceWriter:
    def __init__(self, directory, *, capacity=64, write_hook=None):
        self.directory = Path(directory)
        self.jobs = queue.Queue(maxsize=capacity)
        self.closing = threading.Event()
        self.error = None
        self.submitted = self.written = 0
        self.write_hook = write_hook
        self.thread = threading.Thread(target=self._run, name='task36-research-evidence', daemon=True)
        self.thread.start()

    def submit(self, stream, value):
        if stream not in ('events', 'samples', 'shutdown') or self.closing.is_set() or self.error:
            raise RuntimeError('writer_unavailable')
        row = detached(value)
        try:
            self.jobs.put_nowait((stream, row))
        except queue.Full:
            raise RuntimeError('writer_capacity') from None
        self.submitted += 1

    def _run(self):
        handles = {}
        try:
            while not self.closing.is_set() or not self.jobs.empty():
                try:
                    stream, row = self.jobs.get(timeout=.02)
                except queue.Empty:
                    continue
                if self.write_hook:
                    self.write_hook()
                if stream == 'archive':
                    source=Path(row['source']); target=self.directory/('archive-'+source.name)
                    digest=hashlib.sha256()
                    with source.open('rb') as src, target.open('xb') as dst:
                        while block:=src.read(65536):digest.update(block);dst.write(block)
                    row={'source':str(source),'copy':target.name,'sha256':digest.hexdigest()}
                    stream='archives'
                raw = (json.dumps(row, separators=(',', ':'), allow_nan=False) + '\n').encode()
                if len(raw) > 8192:
                    raise ValueError('encoded_bound')
                if stream not in handles:
                    handles[stream] = (self.directory / (stream + '.jsonl')).open('xb')
                handles[stream].write(raw)
                handles[stream].flush()
                self.written += 1
        except BaseException as error:
            self.error = type(error).__name__
        finally:
            for handle in handles.values():
                try:
                    handle.close()
                except BaseException as error:
                    self.error = type(error).__name__
            try:
                with (self.directory/'writer-result.json').open('x') as f:
                    json.dump({'error':self.error,'submitted':self.submitted,'written':self.written,'closed':self.closing.is_set()},f)
            except BaseException as error:self.error=type(error).__name__

    def close(self):
        self.closing.set()

    def archive(self, source):
        if self.closing.is_set() or self.error:raise RuntimeError('writer_unavailable')
        if type(source) is not str or len(source)>1024:raise ValueError('archive_path')
        if getattr(self,'archive_count',0)>=16:raise ValueError('archive_bound')
        row=detached({'source':source})
        try:self.jobs.put_nowait(('archive',row))
        except queue.Full:raise RuntimeError('writer_capacity') from None
        self.archive_count=getattr(self,'archive_count',0)+1;self.submitted+=1

    def settled(self):
        if self.thread.is_alive():
            return False
        self.thread.join(0)
        if self.error or self.written != self.submitted:
            raise RuntimeError('writer_failed')
        return True


async def settle_completion(snapshot, update, clock, *, seconds=3, updates=120):
    """Never infer stopped state from the first COMPLETE sample."""
    deadline = clock() + seconds
    for index in range(updates):
        if clock() >= deadline:
            break
        await asyncio.wait_for(update(), max(0, deadline - clock()))
        if clock() >= deadline:
            break
        row = snapshot()
        if row['trial_state'] != 'COMPLETE':
            raise AssertionError('completion_regressed')
        if not row['timeline'] and not row['logger_active'] and not row['warning_visible']:
            return row, index + 1
    raise AssertionError('completion_did_not_settle')
