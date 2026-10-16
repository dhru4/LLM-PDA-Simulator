"""Finite public renderer ownership diagnostic. No simulator/scientific commands."""
import weakref


class OwnedControl:
    def __init__(self):
        self.frame = self.view = self.widget = self.label = None
        self.viewport = None
        self.registered = False
        self.release_attempted = False
        self.operations = []
        self.weak_view = None

    def track(self):
        self.weak_view = weakref.ref(self.view)

    def _attempt(self, name, action):
        try:
            action()
            self.operations.append({'operation': name, 'success': True, 'error_name': None})
        except BaseException as error:
            self.operations.append({'operation': name, 'success': False, 'error_name': type(error).__name__})

    def release_once(self):
        if self.release_attempted:
            return
        self.release_attempted = True
        # No persistent operation array/bound method aliases across DROPPED.
        if self.view is not None:
            self._attempt('scene.clear', lambda: self.view.scene.clear())
            self._attempt('view.destroy', lambda: self.view.destroy())
        if self.frame is not None:
            self._attempt('frame.clear', lambda: self.frame.clear())
        if self.registered:
            self._attempt('viewport.remove_scene_view', lambda: self.viewport.remove_scene_view(self.view))

    def drop(self):
        if not self.release_attempted:
            raise RuntimeError('public release must precede dropping QA-owned references')
        self.label = self.widget = self.frame = self.view = None

    def alive(self):
        return self.weak_view is not None and self.weak_view() is not None


def query_bool(query):
    try:
        return {'present': bool(query()), 'error_name': None}
    except BaseException as error:
        return {'present': None, 'error_name': type(error).__name__}


def absent(row):
    return (row['usd'] == {'present': False, 'error_name': None}
            and row['fabric'] == {'present': False, 'error_name': None}
            and row['weak_view_alive'] is False)


class Budget:
    def __init__(self, clock, seconds=30, updates=300):
        self.clock = clock
        self.deadline = clock() + seconds
        self.maximum = updates
        self.updates = 0

    def remaining(self):
        return max(0.0, self.deadline - self.clock())

    def admit_update(self):
        if self.remaining() <= 0 or self.updates >= self.maximum:
            raise TimeoutError('shared HELD/DROPPED 30s/300-update budget exhausted')
        self.updates += 1
        return self.remaining()
