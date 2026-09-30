import traceback
from pathlib import Path

import omni.ext
import omni.ui as ui

from .paths import (
    ensure_data_directories,
    install_example_scenarios,
    install_example_conditions,
)
from .scenario_editor import ScenarioEditor


class LlmPdaSimulatorExtension(omni.ext.IExt):
    WINDOW_TITLE = "LLM-PDA Driving Simulator"

    def __init__(self):
        super().__init__()
        self._window = None
        self._scenario_editor = None
        self._extension_root = None

    def on_startup(self, ext_id):
        print(f"[LLM-PDA M8] on_startup called: {ext_id}")
        try:
            ensure_data_directories()
            self._extension_root = self._get_extension_root(ext_id)
            if self._extension_root is not None:
                try:
                    install_example_scenarios(self._extension_root)
                    install_example_conditions(self._extension_root)
                except Exception as exc:
                    print(f"[LLM-PDA M8] Example scenario install warning: {exc}")

            self._window = ui.Window(
                self.WINDOW_TITLE,
                width=760,
                height=900,
                visible=True,
            )
            self._window.visible = True

            with self._window.frame:
                with ui.ScrollingFrame():
                    self._scenario_editor = ScenarioEditor()
                    self._scenario_editor.build_ui()

            print("[LLM-PDA M8] Startup completed successfully.")
        except Exception:
            print("[LLM-PDA M8] STARTUP ERROR")
            print(traceback.format_exc())

    def on_shutdown(self):
        print("[LLM-PDA M8] on_shutdown called.")
        if self._scenario_editor is not None:
            try:
                self._scenario_editor.shutdown()
            except Exception:
                print(traceback.format_exc())
        self._scenario_editor = None

        if self._window is not None:
            try:
                self._window.visible = False
            except Exception:
                pass
        self._window = None
        self._extension_root = None

    @staticmethod
    def _get_extension_root(ext_id):
        try:
            import omni.kit.app
            manager = omni.kit.app.get_app().get_extension_manager()
            path = manager.get_extension_path(ext_id)
            if path:
                return Path(path)
        except Exception as exc:
            print(f"[LLM-PDA M8] Could not determine extension path: {exc}")
        return None
