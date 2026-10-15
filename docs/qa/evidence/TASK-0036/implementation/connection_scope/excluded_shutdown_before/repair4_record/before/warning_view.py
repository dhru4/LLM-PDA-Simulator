"""Owned native XR text reflecting executed HMI state, with no warning clock."""
import math
from types import SimpleNamespace
from uuid import uuid4

_claims = {}


def bindings(viewport):
    import omni.ui as ui
    import omni.ui.scene as sc
    from omni.kit.scene_view.xr import XRSceneView, XRPrimPathTransformBasis
    from pxr import Usd
    from usdrt import Usd as RtUsd, Sdf as RtSdf
    fabric = RtUsd.Stage.Attach(viewport.usd_context.get_stage_id())
    return SimpleNamespace(ui=ui, sc=sc, Usd=Usd, View=XRSceneView,
                           Basis=XRPrimPathTransformBasis,
                           fabric_exists=lambda path: bool(fabric.GetPrimAtPath(RtSdf.Path(path))))


class WarningView:
    def __init__(self, service, stage, window, camera, meters_per_unit, *, api=None):
        self.service, self.stage, self.window = service, stage, window
        self.viewport = window.viewport_api
        self.frame = self.view = self.widget = self.label = None
        self.closed = self.failed = self.visible = False
        self.cleanup_complete = False
        self.release_clean = False
        self.registered = False
        self.namespace = '/LLMPDA_XRWarning_' + uuid4().hex
        self.api = None
        self.claimed = False
        try:
            if (not math.isfinite(meters_per_unit) or meters_per_unit <= 0 or
                    self.viewport.usd_context.get_stage() is not stage or
                    not stage.GetPrimAtPath(camera)):
                raise ValueError('unavailable')
            self.api = api if api is not None else bindings(self.viewport)
            if self.namespace in _claims or self._exists():
                raise ValueError('unavailable')
            _claims[self.namespace] = self
            self.claimed = True
            snapshot = self._snapshot()
            root_before = stage.GetRootLayer().ExportToString()
            self.frame = window.get_frame(self.namespace[1:])
            ui, sc = self.api.ui, self.api.sc
            with self.api.Usd.EditContext(stage, stage.GetSessionLayer()):
                with self.frame:
                    self.view = self.api.View(custom_base_path=self.namespace)
                path = self.view.system_path
                if type(path) is not str or not (path == self.namespace or path.startswith(self.namespace + '/')):
                    raise ValueError('unavailable')
                with self.view.scene:
                    with sc.Transform(basis=self.api.Basis(camera)):
                        with sc.Transform(transform=sc.Matrix44.get_translation_matrix(0, -.10 / meters_per_unit, -1 / meters_per_unit)):
                            scale = .70 / (800 * meters_per_unit)
                            with sc.Transform(transform=sc.Matrix44.get_scale_matrix(scale, scale, scale)):
                                self.widget = sc.Widget(800, 160, visible=False, update_policy=sc.Widget.UpdatePolicy.ALWAYS)
                                with self.widget.frame:
                                    self.label = ui.Label('', alignment=ui.Alignment.CENTER, word_wrap=True,
                                                          style={'color': 0xff00ffff, 'font_size': 64})
                self.registered = True  # Retain cleanup duty even if registration raises.
                self.viewport.add_scene_view(self.view)
            if stage.GetRootLayer().ExportToString() != root_before:
                raise ValueError('unavailable')
            self._apply(snapshot)
        except Exception:
            self.failed = True
            self.close()

    def _exists(self):
        return bool(self.stage.GetPrimAtPath(self.namespace)) or self.api.fabric_exists(self.namespace)

    def _snapshot(self):
        value = self.service.visual_presentation()
        if type(value) is not dict or set(value) != {'visible', 'text'}:
            raise ValueError('unavailable')
        if type(value['visible']) is not bool or type(value['text']) is not str:
            raise ValueError('unavailable')
        if len(value['text']) > 512 or len(value['text'].encode('utf-8')) > 2048:
            raise ValueError('unavailable')
        return value

    def _apply(self, value):
        if self.label.text != value['text']:
            self.label.text = value['text']
        self.widget.visible = value['visible']
        self.visible = value['visible']

    def update(self, service, stage, window, *, available):
        if self.closed:
            return
        try:
            if (service is not self.service or stage is not self.stage or
                    window is not self.window or window.viewport_api is not self.viewport or
                    self.viewport.usd_context.get_stage() is not self.stage):
                self.close()
                return
            if not available:
                self.widget.visible = False
                self.visible = False
                return
            self._apply(self._snapshot())
        except Exception:
            self.failed = True
            self.close()

    def close(self):
        if self.closed:
            return self.release_clean
        self.closed = True
        clean = True
        # Attempt every owned release even when another operation fails.
        operations = []
        if self.widget is not None:
            operations.append(lambda: setattr(self.widget, 'visible', False))
        if self.view is not None:
            operations.extend((self.view.scene.clear, self.view.destroy))
        if self.frame is not None:
            operations.append(self.frame.clear)
        if self.registered:
            operations.append(lambda: self.viewport.remove_scene_view(self.view))
        for operation in operations:
            try:
                operation()
            except BaseException:
                clean = False
        self.visible = False
        self.release_clean = clean
        if not clean:
            self.failed = True
            return False
        self.finish_close(final=False)
        return self.release_clean

    def finish_close(self, *, final=True):
        """Verify removal after the owner's existing render-completion barrier."""
        if self.cleanup_complete:
            return True
        clean = self.closed and self.release_clean
        if self.claimed:
            try:
                clean = not self._exists() and _claims.get(self.namespace) is self and clean
            except BaseException:
                clean = False
        if clean:
            if self.claimed:
                del _claims[self.namespace]
            self.frame = self.view = self.widget = self.label = None
            self.service = self.stage = self.window = self.viewport = self.api = None
        elif final:
            self.failed = True
        self.cleanup_complete = clean
        return clean

    def status(self):
        return {'owned': self.view is not None, 'visible': self.visible, 'failed': self.failed}
