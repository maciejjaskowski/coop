# Feature review 1: make-old-marked-del-fallback-keep-single-tilde

Verdict: APPROVED

1. The evidence line allows "or the loader pins marked so the fallback is not needed". Pinning `marked@15.0.12` and removing the string-signature `del` branch is a valid option. With one marked version, the old signature cannot occur.
2. `~x~` stays `~x~` and `~~x~~` stays `~~x~~`: the token path picks the delimiter from `token.raw`. UI test `test_single_and_double_tildes_keep_their_own_delimiter` passes; it fails (2 runs) when the delimiter is forced to double.
3. Pin test `test_marked_is_pinned_to_one_version_...` passes and fails (2 runs) when the URL is unpinned. Full file: 12 passed.
4. Non-blocking: "15.0.12 is what the unpinned URL served" cannot be verified from the repo; the task claims it. The pin makes marked upgrades deliberate (stated in Limits).
5. Non-blocking: `mdRenderer.code` still supports both signatures; see code review 1.
