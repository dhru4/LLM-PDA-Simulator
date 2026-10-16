# Current109.1 direct public pre-sync binding — diagnostic r3

Same owner additional3; no new cycle, production edit or Research launch. Supersedes ONLY the subscription expression/order in r2 SHA256 `60f6de5d11f7b69afc3950ed65cb885a756f3050f55961ed036055bde5c8f24b`. All eligibility, paused source/ISO/head-offset check, failed-XR-carry-only reuse, scientific controls/bounds, zero arguments, genuine output observations and independent cleanup in r2 remain unchanged.

Actual diagnostic1 `20261004T043854428024Z-8d45c61d5966421d9e0a30a3669922c4`: initial genuine both-eye output, public literal subscription order0, three ordinary updates, zero deliveries/attempts/calls, no callback loss/error; stopped before trial. The zero-navigation effect is NOT_EXECUTED/inconclusive. It does not establish failure of the navigation method. Final cleanup is QA's independent record.

## Exact installed supported binding

Base path:
`D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/`

- `test_utils/xr_test.py:175-194` public `wait_pre_sync_async` subscribes with **direct `XRCoreEventType.pre_sync_update`**, `order=-1`; its callback counts events, then releases subscription after awaiting.
- `test_utils/golden_image/golden_image_test.py:248-264` uses the same expression and order.
- `recorder/scripts/xcr_player.py:123-135` uses direct public member/order-1 for replay frame updates and retains the subscription for stop.
- `config/python_api.md:24-42` declares the member as int. `xr_component_base.py:405-451` separately implements name-based hash conversion; it does not demonstrate equivalence of the docs literal to the installed direct member.

Use exactly:

```python
from omni.kit.xr.core import XRCoreEventType
subscription = core.get_message_bus().create_subscription_to_pop_by_type(
    XRCoreEventType.pre_sync_update,
    callback,
    name="TASK0028.zero_navigation_diagnostic",
    order=-1,
)
```

No int/str/hash conversion, private mapping/parser/cache, historical event, guessed decimal ID, event dispatch, alias or automatic fallback. Evaluate the member after the existing current singleton/session setup. Record its actual public Python type/value if it is the declared int; fail closed if unsupported. Retain subscription and release BEFORE candidate disable as in r2.

For phase attribution, read the already declared current public pre-sync and other timing members once (pre-sync/post-sync/post-layer/post-device); record actual values. Do not demand all timing IDs be distinct: prior post-sync/device collision is known and unrelated unless the chosen pre-sync member itself aliases another phase. If pre-sync aliases another timing member, report phase attribution unavailable and stop before navigation calls rather than merging counts. This is a binding-safety guard, not a new task acceptance criterion. Callback receipt records actual `event.type`, deliveries and attempted/completed all-zero calls. No heavy IO/GC in callback.

Use the same bounded paused observation from r2. No delivery means this binding/phase test is inconclusive; no trial or alternative phase should run. Delivered valid pre-sync callbacks permit the already approved zero-navigation hypothesis test, with paused source/offset safety BEFORE ordinary driving. Current installed direct binding is stronger version-specific evidence than the web literal; scheduling refresh effect and source safety still require actual observation. No production approval follows merely from receiving events.

## Alternative not selected

The adapter already uses public `app.get_update_event_stream().create_subscription_to_pop` at extension.py124-125. An ordinary app-update zero-navigation call would be a different supported scheduling hypothesis, not equivalent pre-sync behavior. Do not add it as fallback in this diagnostic. Root must separately approve such a variant if the precise current public binding remains inconclusive.

## Installed source SHA256 receipt

Hashes read before Root freeze; base path above resolves each exact installed source:

| Source | SHA256 |
| --- | --- |
| test_utils/xr_test.py | db85ad1780f3ddcca3ded82e9a470b833d4679dee46f1525dfef852877002f6a |
| test_utils/golden_image/golden_image_test.py | 341102bce192a8ab18006596e4606051721a6d313cc06e7a65714584f96c8476 |
| recorder/scripts/xcr_player.py | 35bebba95b276647692275a2e2a678e1d3f7680c0d80f7a0529aaf4925e58ba6 |

Exact source subscription expression at xr_test.py191: `.create_subscription_to_pop_by_type(XRCoreEventType.pre_sync_update, on_pre_sync, name="Pre Sync", order=-1)`. Its callback at182-186 counts actual delivered events; release at195 uses `sub_pre_Sync = None`. No event integer conversion appears in that path.
