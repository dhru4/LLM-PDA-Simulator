# Warning stimulus libraries

This is a standalone, explicit preparation and resolution boundary. The
development fixed and external v1 provider paths do not select stimulus IDs. An
opt-in constrained research binding can now supply selected IDs to
`resolve_stimuli_to_plan` on the Kit thread, using the frozen library digest and
independent selection sources, then validate and freeze the complete plan before START. TOR executes the
frozen plan through the existing HMI/logger seam. Saved Condition semantics and the development v1 wire schema
remain unchanged. See `docs/EXTERNAL_LLM_PIPELINE.md`.

Install each library at
`extension/llm_pda.simulator/stimuli/<library_id>/library.json`, with referenced
WAV files directly in that library's `assets/` directory. The operator loads
only by safe ID using `load_warning_stimulus_library(library_id)`. Keep the
returned immutable snapshot with a prepared trial and reuse it across reset;
load a revised library only for a later preparation. A same-version edit changes
the digest. The bundled `template` has no approved entries.

The exact root keys are `schema`, `library_id`, `version`, `messages`,
`deliveries`, and `assets`. Schema is
`llm_pda_warning_stimulus_library_v1`. IDs use an ASCII letter followed by up
to 63 letters, digits, underscores or hyphens. A message has `id`, exact `text`,
and `approval_state` (`draft` or `approved`); optional bounded descriptive keys
are `description`, `category`, `entry_version`, and `intended_use`. Text is
preserved exactly, with a 500-character engineering ceiling and no control,
format, surrogate, or visually empty content. Approval is a researcher decision.

Every delivery has `id`, `approval_state`, `visual_text`, `tone`, `speech`,
`audio_order`, and `gap_ms`, with optional `description` and `entry_version`.
`visual_text` has `enabled` and `duration_s` (0–30). `tone` has `enabled`,
`frequency_hz` (100–5000), `duration_ms` (30–5000), and `intensity` (0–1).
`speech` has `enabled`, exact `voice`, `engine`, `rate` (-10–10), and `volume`
(0–100). Disabled speech uses null voice and engine. At least one capability
must be enabled. For both tone and speech, `audio_order` is explicitly
`tone_then_speech` or `speech_then_tone`, and `gap_ms` is 0–5000. Otherwise order
is null and gap is zero. Tactile is not part of this contract.

Each audio asset binds `delivery_id` and `message_id` (null for tone-only) to
`path`, lowercase `sha256`, `sample_rate_hz`, `channels`,
`sample_width_bytes`, `frame_count`, `duration_ms`, `components`, `order`, and
`gap_ms`. WAVs must be mono 16-bit PCM at 16 or 44.1 kHz, at most 30 seconds
and 3 MB. The library loader checks every asset and requires all approved
message/delivery speech pairs and approved tone-only deliveries to have assets.
The resolver checks the selected asset again. HMI checks the path's package
confinement and byte digest immediately before `winsound.PlaySound` with
`SND_FILENAME | SND_ASYNC | SND_NODEFAULT`. One WAV contains tone, speech, or
the approved composite; there is no runtime synthesis or fallback. The exact
voice, words, pronunciation, ordering, gap, render volume, speaker gain, and
acoustic level require researcher approval and target-lab review.

`tools/author_warning_audio.py` creates explicit-parameter tone WAVs and
composes compatible WAVs offline without overwriting a file.
`tools/author_warning_speech.ps1` renders exact text through a requested exact
installed Windows voice, explicit rate and volume, into 16 kHz PCM. These are
authoring aids, not an approval process. Review/listen in the lab, freeze the
bytes, record SHA-256 and metadata in `library.json`, then explicitly mark the
entry approved. Re-rendering on another host may change WAV bytes.

The library digest is SHA-256 of validated semantic content as sorted-key,
compact UTF-8 JSON (`ensure_ascii=False`, finite numbers only), with message,
delivery, and asset entries sorted by ID. The document does not include its own
digest. WAV byte identity enters through each declared and verified SHA-256.
Selection fails on unknown, draft, stale-digest, or missing/mismatched assets.

An HMI result records selected text separately from `message_text_rendered`,
which is true only when visual presentation succeeds. It records the approved
audio playback-call result, selected hash, intended components, and failure
category. The asynchronous API returning successfully does not establish that
the participant heard the sound. For TASK-0021 QA, Kit must verify the exact
hashed WAV, successful playback call without a backend error, and truthful
logging; physical listening and acoustic measurement are deferred to later
target-lab acceptance before study use. Reset, clear, shutdown and re-enable
stop active playback.
