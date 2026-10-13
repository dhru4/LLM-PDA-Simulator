"""Root-owned scoped wrapper derivation; original frozen118 gate retained."""
from pathlib import Path
import hashlib
E=Path(__file__).resolve().parent.parent
base=E/'orchestrator/run_pre_qa_deleted_program.py'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='280991fc5274215782d3271230396fddce992ae0f4c0bffd38d0321a22a10cc0'
source=base.read_text(encoding='utf-8')
changes={
 '"""Same-cycle Root readiness for approved program restoration; frozen anchors unchanged."""':'"""Cycle18 Root readiness for developer-pose initialization; frozen anchors unchanged."""',
 "ALLOWED={'clients/xr_participant/panel.js','clients/xr_participant/tests/media.test.mjs','tests/test_xr_interface_composition.py'}":"ALLOWED={'clients/xr_participant/interaction.js','clients/xr_participant/tests/input.test.mjs','tests/test_xr_interface_composition.py'}",
 "prior_path=E/'implementation/repair_17/sdk_factory_diagnostic/checkpoint-after.json'":"prior_path=E/'implementation/repair_17/deleted_program_restore/checkpoint-after.json'",
 "assert sha(prior_path)=='b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8'":"assert sha(prior_path)=='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'",
 "approval=E/'orchestrator/deleted_program_hash_expectation_approval_20261011.json'":"approval=E/'orchestrator/post_abort_confirm_hash_expectation_approval_20261011.json'",
 "assert sha(approval)=='b8797a5907b254dce9c2d83ca5b50ec0f676eb7ee26f1716164ad627bc243f76'":"assert sha(approval)==sys.argv[4]  # Explicit Root-supplied approval pin, never candidate default",
 "'TASK32_DELETED_PROGRAM_JS'":"'TASK32_POST_ABORT_CONFIRM_JS'",
 "Frozen118 readiness plus exact approved public program restoration cases, not runtime correctness or full Task7 PASS":"Frozen118 readiness plus preserved renderer regressions and four approved simulated-pose/input cases, not runtime correctness or full Task7 PASS"
}
for old,new in changes.items():
 assert source.count(old)==1,old
 source=source.replace(old,new)
extra="NEW_CASES|={'developer_controls_initialize_retained_pose_before_new_anchor','post_abort_reentry_confirm_targets_current_neutral_anchor_and_pinches_once','developer_pose_click_and_keyboard_share_actions_and_dispose_ownership','reentry_confirm_invalid_or_lost_input_never_activates'}\n"
source=source.replace("NODE=Path(",extra+"NODE=Path(",1)
dest=E/'orchestrator/run_pre_qa_post_abort_confirm.py'
assert not dest.exists()
dest.write_text(source,encoding='utf-8')
print(hashlib.sha256(dest.read_bytes()).hexdigest())
