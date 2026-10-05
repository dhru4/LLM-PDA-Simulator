# Windows package-link metadata clarification

Root identified a receipt-tool limitation after reviewing final
`resolution_receipt.json` SHA256
`8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0`.
That receipt remains unchanged. Its `is_link` field uses Python
`Path.is_symlink()`, which does not classify Windows directory junctions as
symlinks. A false value is not evidence of no reparse point.

`windows_junction_sample.json` records native PowerShell metadata for the new
cache root and a resolved schema package. Package directories are expected
junctions into the official registry cache. Recorded resolved target paths and
member/config SHA256s retain their meaning. No nonlinked-package claim is made.

The cache root itself resolves exactly inside the NEW checkout and has native
Directory metadata without a reparse point. It was the sole configured cleanup
root; package junctions were created later by the official resolver. Future
phase B validation must compare resolved targets and inspect native junction/
reparse metadata, never infer path safety from `is_link:false`.
