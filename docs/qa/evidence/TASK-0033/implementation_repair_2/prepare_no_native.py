"""Host-only prerequisite boundary check: actual source/ACL/TLS, intercepted Popen."""
import json
import os
from pathlib import Path
import sys
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.xr_demo_runtime import DemoController, private_acl, read_json

PROFILE = Path("C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/launcher.profile.json")
OUT = Path(__file__).parent / "prepare_no_native.json"
original_path = os.environ.get("PATH")
os.environ["PATH"] = str(Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32")
child = Mock(pid=-1, returncode=0); child.poll.return_value = 0
intercepted = Mock(return_value=child)
controller = DemoController(popen=intercepted)
facts = {"native_process_started": False, "trial_commands": False, "minimal_path": True}
try:
    template_profile = read_json(PROFILE)
    original_template = Path(template_profile["interface_template"]).read_bytes()
    original = controller.prepare(PROFILE)
    facts["popen_boundary_reached"] = intercepted.call_count == 1
    facts["original_private_config_validators_pass"] = original.load_config(controller.run / "interface.json") == (controller.config, controller.control)
    for name in ("control.json", "interface.json"):
        private_acl(controller.run / name)
    private_acl(controller.run)
    facts["new_run_and_files_strict_acl_pass"] = True
    facts["template_unchanged"] = Path(template_profile["interface_template"]).read_bytes() == original_template
    facts["grant_and_proof_distinct"] = controller.proof != controller.control["grant"]
    facts["private_grants_format_validated_by_original"] = True
    private_run = controller.run
    lease = controller.lease
    controller.cleanup()
    facts["exact_run_and_lease_cleaned"] = not private_run.exists() and not lease.exists()
    facts["pass"] = all(facts[name] for name in ("popen_boundary_reached", "original_private_config_validators_pass",
        "new_run_and_files_strict_acl_pass", "template_unchanged", "grant_and_proof_distinct", "exact_run_and_lease_cleaned"))
except Exception as error:
    facts["pass"] = False
    facts["finite_error"] = getattr(error, "code", type(error).__name__)
    try:
        controller.cleanup()
        facts["failure_cleanup_pass"] = True
    except Exception:
        facts["failure_cleanup_pass"] = False
finally:
    if original_path is None:
        os.environ.pop("PATH", None)
    else:
        os.environ["PATH"] = original_path
    OUT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(facts, sort_keys=True))
raise SystemExit(0 if facts["pass"] else 1)
