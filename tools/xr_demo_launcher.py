"""Small operator GUI for the existing pinned Task7 demo stack."""
import argparse
import json
import os
from pathlib import Path
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, ttk

from xr_demo_runtime import DemoController, ERRORS, physical_path, replace_snapshot, finite_status_diagnostic

STOP_REASONS = frozenset(('operator_stop', 'operator_close', 'qa_timer', 'child_exit_zero',
    'child_exit_nonzero', 'credential_expired', 'status_invalid', 'status_failed', 'startup_error', 'runtime_error'))

LABELS = {"checking": "Validating prerequisites…", "kit_started": "Omniverse started; waiting for scene and native services…",
          "native_ready": "Scene, existing gateway and native media ready; starting HTTPS…",
          "waiting": "HTTPS ready. Waiting for participant connection.", "waiting_connection": "Waiting for authenticated participant connection.",
          "connected": "Authenticated control connection present. Enter XR in the participant browser.",
          "expired": "Enrollment lease expired; stopping. Start a fresh launch to enroll again.",
          "stopping": "Stopping owned resources…", "stopped": "Owned resources stopped."}


def connection_note(facts):
    if facts["desktop_only"]:
        return "Desktop-only localhost URL. Quest needs a trusted same-network LAN profile."
    if facts.get("network_mode") == "windows_mobile_hotspot":
        return "Connect the participant browser to this PC's Windows Mobile Hotspot; enter the local enrollment proof."
    return "Open this URL in Quest Browser on the same network; enter the local enrollment proof."


def discover_profile():
    adjacent = Path(sys.executable).parent / "LLMPDA-XR-Demo.profile.json" if getattr(sys, "frozen", False) else None
    if adjacent is not None and adjacent.is_file():
        return adjacent
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "LLMPDA/XR-Task8/launcher.profile.json"


class DemoWindow:
    def __init__(self, root, profile, *, diagnostic_output=None, qa_stop_after=None):
        self.root = root; self.profile = Path(profile)
        self.events = queue.Queue(maxsize=256)
        self.controller = self.worker = None; self.closing = False; self.expiry = None
        self.diagnostic_output = diagnostic_output; self.history = []
        self.qa_stop_after = qa_stop_after; self.qa_timer = None
        self.generation = 0; self.terminal_pending = False
        root.title("LLM-PDA XR Demo"); root.geometry("670x360"); root.minsize(570, 340)
        box = ttk.Frame(root, padding=18); box.pack(fill="both", expand=True)
        self.status = tk.StringVar(value="Choose the external operator profile to start.")
        ttk.Label(box, text="LLM-PDA XR Demo", font=("Segoe UI", 17)).pack(anchor="w")
        ttk.Label(box, textvariable=self.status, wraplength=615).pack(anchor="w", pady=(12, 8))
        self.url = tk.StringVar(); self.proof = tk.StringVar(); self.note = tk.StringVar(); self.countdown = tk.StringVar()
        ttk.Entry(box, textvariable=self.url, state="readonly").pack(fill="x", pady=5)
        ttk.Label(box, textvariable=self.note, wraplength=615).pack(anchor="w")
        ttk.Label(box, textvariable=self.countdown).pack(anchor="w", pady=5)
        buttons = ttk.Frame(box); buttons.pack(fill="x", pady=10)
        self.start_button = ttk.Button(buttons, text="Start demo", command=self.start); self.start_button.pack(side="left")
        self.choose_button = ttk.Button(buttons, text="Choose profile", command=self.choose); self.choose_button.pack(side="left", padx=8)
        self.stop_button = ttk.Button(buttons, text="Stop", command=self.stop, state="disabled"); self.stop_button.pack(side="left")
        self.reveal_button = ttk.Button(buttons, text="Reveal enrollment proof", command=self.reveal, state="disabled"); self.reveal_button.pack(side="right")
        ttk.Entry(box, textvariable=self.proof, state="readonly").pack(fill="x")
        ttk.Label(box, text="Launcher opens the approved scene. Trial selection and START remain explicit existing participant actions.", wraplength=615).pack(anchor="w", pady=10)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(100, self.poll)
        if self.profile.is_file():
            root.after(250, self.start)
        else:
            self.status.set(ERRORS["profile"])
            self.record("error", {"code": "profile", "message": ERRORS["profile"]})

    def record(self, state, facts, generation=None):
        if self.diagnostic_output is None:
            return
        # Only bounded scalar controller states; no profile, proof, grant or exception data.
        allowed = {"pid", "url", "desktop_only", "expires_at", "code", "message", "network_mode", "selected_ip", "selected_prefix"}
        entry = {"state": state, "observed_at": time.time(), "facts": {k: v for k, v in facts.items() if k in allowed}}
        generation = getattr(self, 'generation', 0) if generation is None else generation
        if type(generation) is int and 0 <= generation <= 0x7fffffffffffffff:
            entry['generation'] = generation
        reason = facts.get('reason')
        if type(reason) is str and reason in STOP_REASONS: entry['facts']['reason'] = reason
        entry['facts'].update(finite_status_diagnostic(facts))
        self.history.append(entry); self.history = self.history[-256:]
        temporary = self.diagnostic_output.with_suffix(".tmp")
        with temporary.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps({"gui": True, "events": self.history}, sort_keys=True))
        replace_snapshot(temporary, self.diagnostic_output)

    def cancel_qa_timer(self):
        timer, self.qa_timer = self.qa_timer, None
        if timer is not None:
            try: self.root.after_cancel(timer)
            except tk.TclError: pass  # It may already be queued; callback also checks identity.

    def choose(self):
        selected = filedialog.askopenfilename(title="External launcher profile", filetypes=[("JSON profile", "*.json")])
        if selected:
            self.profile = Path(selected); self.start()

    def start(self):
        if self.closing:
            return
        if self.worker is not None and self.worker.is_alive():
            return
        if self.controller is not None and self.controller.lease is not None:
            self.status.set(ERRORS["cleanup"]); return
        self.cancel_qa_timer()
        self.generation += 1
        generation = self.generation
        self.terminal_pending = False
        self.url.set(""); self.proof.set(""); self.note.set(""); self.expiry = None
        self.controller = DemoController(lambda state, facts: self.events.put_nowait((generation, state, facts)))
        self.worker = threading.Thread(target=self.controller.run_demo, args=(self.profile,), name="xr-demo-owner", daemon=True)
        self.start_button.config(state="disabled"); self.choose_button.config(state="disabled"); self.stop_button.config(state="normal")
        self.worker.start()
        if self.qa_stop_after is not None:
            controller = self.controller
            def timed_stop():
                if generation == self.generation and controller is self.controller and not self.terminal_pending:
                    self.stop('qa_timer')
            self.qa_timer = self.root.after(self.qa_stop_after * 1000, timed_stop)

    def stop(self, reason='operator_stop'):
        self.cancel_qa_timer()
        self.proof.set(""); self.reveal_button.config(state="disabled")
        if self.controller is not None:
            self.controller.stop(reason)
            if (self.worker is None or not self.worker.is_alive()) and getattr(self.controller, 'cleanup_retry_available', False) is True:
                controller, generation = self.controller, self.generation
                self.terminal_pending = False
                self.status.set(LABELS['stopping'])
                self.start_button.config(state='disabled'); self.choose_button.config(state='disabled'); self.stop_button.config(state='disabled')
                def reconcile():
                    if controller is self.controller and generation == self.generation:
                        controller.reconcile_cleanup()
                self.worker = threading.Thread(target=reconcile, name='xr-demo-cleanup', daemon=True)
                self.worker.start()

    def reveal(self):
        if self.controller is not None and self.expiry and time.time() < self.expiry:
            self.proof.set(self.controller.proof)

    def close(self):
        self.closing = True; self.stop('operator_close')
        if self.worker is None or not self.worker.is_alive():
            if self.controller is None or self.controller.lease is None:
                self.root.destroy()
            else:
                self.closing = False

    def poll(self):
        try:
            while True:
                generation, state, facts = self.events.get_nowait()
                if generation != self.generation:
                    continue
                self.record(state, facts, generation)
                self.status.set(facts.get("message", LABELS.get(state, state)))
                if state == "waiting":
                    self.url.set(facts["url"]); self.expiry = facts["expires_at"]
                    self.note.set(connection_note(facts))
                    self.reveal_button.config(state="normal")
                if state in {"error", "stopped", "expired", "stopping"}:
                    self.proof.set(""); self.reveal_button.config(state="disabled")
                if state in {"stopped", "error"}:
                    self.terminal_pending = True; self.cancel_qa_timer()
                    self.expiry = None; self.countdown.set("")
                    self.start_button.config(state="disabled"); self.choose_button.config(state="disabled"); self.stop_button.config(state="disabled")
        except queue.Empty:
            pass
        if self.expiry:
            self.countdown.set("Enrollment lease: " + str(max(0, int(self.expiry - time.time()))) + " seconds remaining")
        if self.terminal_pending and (self.worker is None or not self.worker.is_alive()):
            if self.controller is None or self.controller.lease is None:
                self.start_button.config(state='normal'); self.choose_button.config(state='normal')
            elif getattr(self.controller, 'cleanup_retry_available', False) is True:
                self.stop_button.config(state='normal')
        if self.closing and (self.worker is None or not self.worker.is_alive()):
            if self.controller is not None and self.controller.lease is not None:
                self.closing = False  # retain the explicit cleanup error and ownership
            else:
                self.root.destroy(); return
        self.root.after(100, self.poll)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--diagnostic-output", type=Path, help="Optional external private secret-free GUI status receipt")
    parser.add_argument("--qa-stop-after-seconds", type=int, help="Bounded launcher stop timer; never starts a trial")
    args = parser.parse_args(argv)
    if args.qa_stop_after_seconds is not None and not 5 <= args.qa_stop_after_seconds <= 600:
        parser.error("QA stop timer must be 5..600 seconds")
    if args.diagnostic_output is not None:
        from xr_demo_runtime import private_acl
        physical_path(args.diagnostic_output.parent, directory=True); private_acl(args.diagnostic_output.parent)
        if args.diagnostic_output.exists():
            parser.error("Diagnostic output must be new")
    root = tk.Tk()
    DemoWindow(root, args.profile or discover_profile(), diagnostic_output=args.diagnostic_output, qa_stop_after=args.qa_stop_after_seconds)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
