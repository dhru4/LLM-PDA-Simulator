"""Bounded owner-thread timing only; never retain frames, arguments or results."""
import sys
import threading
import time


class Timing:
    def __init__(self, targets, clock=time.monotonic):
        self.targets = dict(targets)
        self.clock = clock
        self.thread = threading.get_ident()
        self.rows = []
        self.stack = []
        self.last = {}
        self.failed = False
        self.cost = 0.0
        self.started = None
        self.active = False

    @staticmethod
    def bounded(value):
        return round(min(60000.0, max(0.0, value * 1000)), 6), value > 60

    def __enter__(self):
        if sys.getprofile() is not None:
            raise RuntimeError('profiler_present')
        self.started = self.clock()
        self.active = True
        sys.setprofile(self.profile)
        return self

    def __exit__(self, *_):
        sys.setprofile(None)
        self.active = False
        if self.stack:
            self.failed = True
            self.stack.clear()

    def profile(self, frame, event, _unused):
        began = self.clock()
        try:
            if threading.get_ident() != self.thread or event not in ('call', 'return'):
                return
            label = self.targets.get((frame.f_code.co_filename, frame.f_code.co_qualname))
            if label is None or self.failed:
                return
            if event == 'call':
                if len(self.stack) >= 8:
                    self.failed = True
                    self.stack.clear()
                    return
                gap = 0.0 if label not in self.last else began - self.last[label]
                self.last[label] = began
                self.stack.append((label, began, gap))
            else:
                if not self.stack or self.stack[-1][0] != label:
                    self.failed = True
                    self.stack.clear()
                    return
                label, start, gap = self.stack.pop()
                if len(self.rows) < 128:
                    start_ms, a = self.bounded(start - self.started)
                    duration_ms, b = self.bounded(began - start)
                    gap_ms, c = self.bounded(gap)
                    self.rows.append(dict(label=label, start_ms=start_ms, gap_ms=gap_ms,
                                          duration_ms=duration_ms, overbound=a or b or c))
        except BaseException:
            self.failed = True
            self.stack.clear()
        finally:
            self.cost = min(60.001, self.cost + max(0.0, self.clock() - began))

    def snapshot(self):
        cost, overbound = self.bounded(self.cost)
        return dict(records=[dict(row) for row in self.rows], failed=self.failed,
                    restored=sys.getprofile() is None and not self.active,
                    instrumentation_ms=cost, instrumentation_overbound=overbound)
