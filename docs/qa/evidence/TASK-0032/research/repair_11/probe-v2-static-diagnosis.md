# Single approved probe v2 — bounded static diagnosis

The native receipt has7 completed scalar rows, each with expected exact Python type and equality true. It then reports `error_phase=read`, checked-owned prefix cleanup absent, and fresh render receipt true. No container row was appended. These are diagnostic results, not simulator acceptance or proof of the historical QA10 failed operand.

The exact v2 calls match installed public `_dictionary.pyi` signatures:

| Call in v2 | Installed declaration | Result |
|---|---|---|
| `get_array_length(item)` | line38: `get_array_length(self, arg0: Item) -> int` | matches |
| `get_item_child_count(item)` | line93: `get_item_child_count(self, arg0: Item) -> int` | matches |
| `is_accessible_as_array_of(ItemType.STRING,item)` | line125: `is_accessible_as_array_of(self, arg0: ItemType, arg1: Item) -> bool` | matches |

Public `_settings.pyi`:133 defines `get_settings_dictionary(path)` and explicitly allows the returned borrowed Item to be used with carb.dictionary functions. v2 tests `item is None` and releases the borrowed reference in finally; it does not use the false truthiness of an empty Item as an absence predicate. No concrete signature/order/borrowed-Item API usage error is established by these public declarations.

The v2 read phase spans generic `get`, Item acquisition/None guard, `get_item_type`, enum lookup, array length, child count and array accessibility. The receipt omits the partial row and caught exception. Thus it cannot identify which operation failed or show whether `get()` returned `{}` for plan8. Serializer execution would first change phase to `serialize`; the recorded read-phase failure precedes that transition. The isolated scalar results do not exclude different live XR-path interference in QA10.

Classification: diagnostic probe incomplete / TEST_ERROR with precise cause UNKNOWN; not an established Carb runtime defect or production repair diagnosis. The separately proven static generic empty-container/list-equality incompatibility candidate remains valid, but this incomplete probe adds no recorded container representation or typed-array comparison result.

Smallest further diagnostic construction, only if Root authorizes: retain the already computed bounded partial row before each inspection call; assign exact fixed subphase (`get`, `item`, `item_type`, `enum`, `array_length`, `child_count`, `array_access`, `serialize`) immediately before that call; record only allowlisted exception-name enum/Other, never text/stack/raw values. Keep the same prefix ownership/cleanup rules and one-process bounds. This is a proposal, not permission for a second probe. Preserve v2/result/supervisor failure evidence exactly. Supervisor list/object parsing failure is a separate supervisor TEST_ERROR and does not explain native read-phase failure.

Installed public declaration hashes are pinned in `observations.json`: dictionary stub48beee8767db841d411f84d2e4dcdecb94c6c8d66498cae37748d65eaa384b64; settings stubaed03def432c47dd782aef0d681acbf9df3542caa25b9c6d2db8e7ec43b8ade4. No native retry, production/probe edit or settings change was performed by Research.
