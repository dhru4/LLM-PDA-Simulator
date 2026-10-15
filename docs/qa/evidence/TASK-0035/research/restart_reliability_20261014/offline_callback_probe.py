"""Execute unchanged GUI methods on finite fakes; no Tk root or demo runtime."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / 'tools'))
import xr_demo_launcher as gui


class Field:
    def __init__(self): self.value = None
    def set(self, value): self.value = value
    def config(self, **kwargs): pass


class Root:
    def __init__(self): self.callbacks = {}
    def after(self, delay, callback):
        number = len(self.callbacks) + 1
        self.callbacks[number] = callback
        return number


class Controller:
    def __init__(self, notify): self.notify, self.lease, self.stops = notify, None, 0
    def run_demo(self, profile): pass
    def stop(self): self.stops += 1


class Thread:
    def __init__(self, **kwargs): pass
    def is_alive(self): return False
    def start(self): pass


def scenario(timer):
    window = object.__new__(gui.DemoWindow)
    window.root = Root()
    window.worker = window.controller = None
    window.events = SimpleNamespace(put_nowait=lambda item: None)
    window.profile = Path('unused-offline.json')
    window.qa_stop_after, window.qa_timer = timer, None
    for name in ('url', 'proof', 'note', 'status', 'start_button', 'choose_button', 'stop_button', 'reveal_button'):
        setattr(window, name, Field())
    with patch.object(gui, 'DemoController', Controller), patch.object(gui.threading, 'Thread', Thread):
        window.start()
        first = window.controller
        window.stop()
        window.start()
        second = window.controller
        initial_second_stops = second.stops
        if timer is not None:
            window.root.callbacks[1]()
        return dict(timer_supplied=timer is not None, fresh_controller=first is not second,
                    first_stops=first.stops, second_stops_before_old_callback=initial_second_stops,
                    second_stops_after_old_callback=second.stops,
                    scheduled_callbacks=len(window.root.callbacks))


result = dict(no_runtime_or_Tk_created=True, with_timer=scenario(60), without_timer=scenario(None))
assert result['with_timer']['second_stops_after_old_callback'] == 1
assert result['without_timer']['second_stops_after_old_callback'] == 0
assert result['without_timer']['scheduled_callbacks'] == 0
target = Path(__file__).with_suffix('.json')
target.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result))
