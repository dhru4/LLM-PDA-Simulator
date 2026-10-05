The first read-only evidence preflight asserted the printed `kit_path` already
contained `release`. Official `--print-resolved-config` retains `$config` until
`precache_exts.resolve_tokens` applies `string.Template` at execution. The
assertion failed before native execution or cleanup. The collector now uses that
same documented token substitution for both `$config` and `${config}`. External
configuration and tooling were not changed to satisfy the assertion. This is an
evidence collector error, not a production failure or QA cycle.
