# V3 execution report correction

The initial live observation found empty logs; the sealed narrative accidentally
retained that provisional statement. At final sealing, stdout.log was15252bytes,
stderr.log0bytes and native/kit.log929489bytes. The final-verification receipt and
sealed file hashes retain the actual final log content. The raw stdout includes
ordinary app startup and app-ready messages. There is still no native result.json,
so no completed v3 settings observations are established.

The existing report and seal remain unchanged. This addendum supersedes only the
sentence claiming final Kit/stdout logs are empty. All34 retained root/child PIDs
were absent at final query; the separate exact-owned hub cleanup remains recorded.
