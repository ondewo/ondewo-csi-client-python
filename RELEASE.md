# Release History

*****************

## Release ONDEWO CSI Python Client 5.10.0

### Improvements

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Generated from ondewo-csi-api 5.10.0, which vendors ondewo-nlu-api 7.8.0, ondewo-s2t-api 7.8.0 and ondewo-t2s-api 6.8.0. No message of `ondewo/csi` changed, so the generated code is unchanged.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Widens the dependency ranges to the next major: `ondewo-nlu-client>=7.4,<8`, `ondewo-s2t-client>=7.6.0,<8` and `ondewo-t2s-client>=6.7.0,<7`. The generated code uses five messages of these APIs by name, and every release of their current majors has all five, so a minor release of one of them no longer needs a release of this client. Tested with ondewo-nlu-client 7.8.0, ondewo-s2t-client 7.8.0 and ondewo-t2s-client 6.8.0.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) The audio libraries of the examples (`pyaudio`, `pysoundio`, `SoundFile`) move from the `dev` extra to a new `examples` extra (`pip install ondewo-csi-client[examples]`), so the release and the tests no longer need the PortAudio headers.

*****************

## Release ONDEWO CSI Python Client 5.9.3

### Improvements

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Widens the dependency ranges to `ondewo-nlu-client>=7.4,<7.8` (7.7.0: typed `SessionStep.interruption`, aligned heard-text precisions) and `ondewo-t2s-client>=6.7.0,<6.9.0` (6.8.0: streaming text spans and word timings). No generated code changed.

*****************

## Release ONDEWO CSI Python Client 5.9.2

### New Features

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Offline-token start-up, as ondewo-nlu-client has it: `ClientConfig.refresh_token` (appended as the last field) hands the client a Keycloak *offline* refresh token instead of a password, and the client then never sends a password grant. `KeycloakTokenProvider(refresh_token=...)` (appended as the last parameter) starts with a `grant_type=refresh_token` exchange and auto-refreshes exactly as on the password path. Keycloak's brute-force detection counts failed LOGINS, so N processes booting at once with one technical user are a burst the realm penalises, while N refresh grants of one offline token are not (measured: 3/10 password grants accepted at 0 ms spacing, 10/10 refresh grants).
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) A Keycloak config needs `password` OR `refresh_token`; when both are set the token wins, and a refused token is never answered with a password login. The token is redacted from the config's repr like the password, takes part (hashed) in the shared-provider registry key, so two token-only configs of different tenants never share a provider, and the `token_expiration_in_s` window is armed on both paths.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Tests: `test_client_config_refresh_token.py` and the offline-token classes of `test_keycloak_refresh_resilience.py`, both shared verbatim by every python SDK.

*****************

## Release ONDEWO CSI Python Client 5.9.1

### Bug Fixes

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Keycloak token refresh: a failed refresh no longer ends the background refresh thread. Any exception from the token endpoint (a 502 from a proxy, a DNS failure, a restarting Keycloak, a dead offline session) escaped the thread target and killed it, and nothing re-armed it, so the access token lapsed for the life of the process. The thread now survives every failure and retries with backoff.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Keycloak token refresh: the per-call (lazy) refresh in `KeycloakTokenProvider.authorization_metadata()` honours the same failure backoff as the background thread, so a Keycloak outage no longer turns every gRPC call into a token request sent while the provider lock is held.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) A token that is still valid keeps being served when its refresh fails inside the 30 s expiry leeway; only an EXPIRED token raises. It raises `KeycloakAuthenticationError` whatever failed underneath: network errors (`requests.ConnectionError`, `Timeout`, `OSError`), a non-2xx status, a body that is not JSON or not a JSON object, a missing `access_token` and a non-numeric `expires_in` are all mapped to it with the original exception chained. A malformed response no longer changes any provider state.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) `KeycloakTokenProvider.stop()` (and so `__del__`) skips the thread join once the interpreter is finalizing, so process exit on CPython >= 3.13 no longer prints "Exception ignored while calling deallocator". A token response without an `access_token` is reported by its field names only, never its values (a token response is credential material).

### Improvements

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) One Keycloak refresh implementation, byte-identical across the ondewo python SDKs (nlu, csi, s2t, sip, survey, t2s, vtsi): failed refreshes back off with full jitter from 5 s doubling up to 300 s, the background thread and the per-call path share that backoff, and a success resets it. Each failure logs one WARNING with the attempt number, the retry delay and how long the current token stays valid; the first success afterwards logs one INFO. No credential appears in either line.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) The token-endpoint HTTP timeout is 10 s (was 30 s): a refresh runs under the provider lock that every call reads its bearer token through, so this bounds how long a hung Keycloak can stall the client. Quoted Keycloak error bodies are cut at 500 characters.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) `KeycloakTokenProvider` accepts `random_fn` (the jitter source, appended as the last parameter); the backoff is measured from the moment a failure is recorded, so an attempt that hung for the whole timeout does not schedule a retry that is already due.
* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) New `test_keycloak_refresh_resilience.py`, shared verbatim by every python SDK: every failure kind, the backoff ladder and its bounds, the shared lazy and background backoff, the still-valid-token path, 16 threads during an outage (one token request), a real daemon thread recovering after three different failures, malformed responses, credential-free logs, `stop()` during interpreter finalization and the credential-keyed provider registry.

*****************

## Release ONDEWO CSI Python Client 5.9.0

### New Features

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Built against ondewo-csi-api 5.9.0: the unary `Conversations.DeliverWarmTransferOutcomeNotice` RPC (`WarmTransferOutcomeNotice` / `WarmTransferOutcomeNoticeResponse`) and the top-level enums `WarmTransferOutcome` and `WarmTransferOutcomeNoticeStatus`, through which ondewo-sip hands the bot the outcome of a warm transfer that did not connect. `Conversations.deliver_warm_transfer_outcome_notice` is added to the sync and the async services.

### Improvements

* Tracking API Version [5.9.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.9.0) ( [Documentation](https://ondewo.github.io/ondewo-csi-api/) )
* `ondewo-nlu-client` moves to `>=7.4,<7.7` (was `>=7.4,<7.6`), so the client installs next to nlu-client 7.6.x, which carries the warm-transfer intro RPCs. The generated `ondewo/csi` code still imports only nlu-api 7.4.0 messages.
* Purely additive against 5.8.0: `CallMediaControlLevel` and `SetCallMediaControlResponse` are unchanged, and no generated message, field, enum value or RPC was renumbered or removed.

### Breaking Changes

* Generated with ondewo-proto-compiler 5.17.0 (was 5.16.0): `conversation_pb2.py` carries `# Protobuf Python Version: 7.35.1` and `conversation_pb2_grpc.py` `GRPC_GENERATED_VERSION = '1.85.1'`, and both refuse an older runtime at import. The new runtime floors are `protobuf>=7.35.1,<8` and `grpcio>=1.85.1` (Python >= 3.10); the `.pyi` stubs come from mypy-protobuf 5.1.0.
* `grpcio-tools` and `grpcio-reflection` are no longer runtime dependencies: they are build tools of the compiler image, and nothing in this package imports them.
* `ondewo-s2t-client` moves to `>=7.6.0,<7.7.0` (was `>=7.5.0,<7.6.0`), in lockstep with ondewo-s2t-api 7.6.0 that csi-api 5.9.0 vendors.

*****************

## Release ONDEWO CSI Python Client 5.8.0

### New Features

* [[OND236-120]](https://ondewo.atlassian.net/browse/OND236-120) Built against ondewo-csi-api 5.8.0: `ControlStatus.PLAYBACK_CUT = 9`, the `PlaybackCut` message carried in `SetControlStatusRequest.playback_cut`, `ControlStreamResponse.playback_cut_request_id`, `S2sStreamResponse.response_sequence` and the `PLAYBACK_DONE` fields `SetControlStatusRequest.utterance_id` / `response_sequence`. It also adds the `Conversations.SetCallerDtmf` RPC (`CallerDtmfRequest` / `CallerDtmfResponse`), through which ondewo-sip reports each DTMF key a caller presses; `Conversations.set_caller_dtmf` is added to the sync and the async services.

### Improvements

* Tracking API Version [5.8.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.8.0) ( [Documentation](https://ondewo.github.io/ondewo-csi-api/) )
* `ondewo-nlu-client` moves to `>=7.4,<7.6` (was `>=7.4.0,<7.5.0`), so the client installs next to nlu-client 7.5.x, which carries the barge-in turn control. The generated `ondewo/csi` code still imports only nlu-api 7.4.0 messages.
* Purely additive against 5.7.0: no generated message, field, enum value or RPC was renumbered or removed.

*****************

## Release ONDEWO CSI Python Client 5.7.0

### Improvements

* Tracking API Version [5.7.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.7.0) ( [Documentation](https://ondewo.github.io/ondewo-csi-api/) )
* `ondewo-nlu-client` moves to `>=7.4.0,<7.5.0` (was `>=7.1.1,<7.2.0`), in lockstep with ondewo-nlu-api 7.4.0 that csi-api 5.7.0 tracks. The old cap held every consumer on nlu-client 7.1.x.

*****************

## Release ONDEWO CSI Python Client 5.6.2

### Improvements

* Tracking API Version [5.6.2](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.6.2) ( [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 5.6.0

### New Features

* [[OND233-367]](https://ondewo.atlassian.net/browse/OND233-367) Built against ondewo-csi-api 5.6.0: the new `Conversations.SetCallMediaControl` RPC (`CallMediaControlLevel` / `SetCallMediaControlResponse`) and `ControlStreamResponse.media_control`. `Conversations.set_call_media_control` is added to the sync and the async services.

### Improvements

* Purely additive against 5.5.0: no generated message, field or RPC was renumbered or removed.
* Built with ondewo-proto-compiler 5.15.3, whose generated-stub check no longer fails on the hyphenated s2t / t2s protos (`speech-to-text.proto` -> `speech_to_text_pb2.py`); 5.15.2 stopped the build at proto generation. The generated code is unchanged.

*****************

## Release ONDEWO CSI Python Client 5.5.0

### Improvements

* Built against [ondewo-csi-api 5.5.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.5.0), which tracks ondewo-nlu-api 7.1.0 and ondewo-s2t-api 7.5.0. `ondewo/csi/conversation.proto` is unchanged, so the generated `ondewo/csi` code is identical and this release is wire-compatible with 5.4.5.

### Bug fixes

* **The `ondewo-nlu-client` cap is lifted from `<7.1.0` to `>=7.1.1,<7.2.0`.** That cap is what kept consumers on 7.0.5 and unable to take the keycloak fix in 7.1.1, where a single failed background token refresh no longer kills the refresh thread for the life of the process. The floor is 7.1.1 rather than 7.1.0 deliberately: 7.1.0 was released from a master that had never seen 7.0.5's offline-token hand-off and is therefore a regression against its own predecessor, with no `refresh_token` on `KeycloakTokenProvider` and no such field on `ClientConfig`.
* **`ondewo-s2t-client` moves to `>=7.5.0,<7.6.0`, in lockstep with the protos this package is generated against.** `conversation.proto` imports `ondewo/s2t/speech-to-text.proto`, so the generated `ondewo/csi/conversation_pb2.py` carries a reference to the s2t descriptor; pairing code generated against s2t-api 7.5.0 with a 7.4.x s2t-client is the descriptor skew that fails at import rather than at call time.
* `examples/streamer.py` built `TranscribeStreamRequest` with `s2t_pipeline_id`, `spelling_correction` and `ctc_decoding`, none of which that message has taken for some time — the per-request settings live in `TranscribeRequestConfig` now, and `CTCDecoding` was replaced by the `Decoding` enum with the same members. The example was failing the repo's own mypy gate before this release and is migrated with its behaviour preserved.

*****************

## Release ONDEWO CSI Python Client 5.4.5

### Improvements

* **Depends on the newest released ONDEWO client libraries.** The `ondewo-nlu-client` floor moves from
  `>=7.0.4` to `>=7.0.5,<7.1.0`; `ondewo-s2t-client>=7.4.2,<7.5.0`, `ondewo-t2s-client>=6.6.3,<6.7.0` and
  `ondewo-client-utils>=3.2.0` were already at the newest published releases and are unchanged. nlu-client
  7.0.5 is 7.0.4 plus purely additive optional surface — `ClientConfig.refresh_token`, appended LAST so no
  positional call site shifts, and a matching optional trailing parameter on
  `KeycloakTokenProvider.__init__` — so nothing in this client's own Keycloak implementation changes with
  it. This client has always carried its own offline-token support in
  `ondewo/csi/client/utils/keycloak.py` and does not read the nlu-client field; the floor is raised so a
  consumer resolving this package gets the current nlu-client rather than a superseded one.

### Bug Fixes

* **`make build` no longer silently DOWNGRADES the proto compiler.** `ONDEWO_PROTO_COMPILER_GIT_BRANCH`
  still read `tags/5.12.0` while the committed submodule gitlink had already moved to `205429a5` —
  `tags/5.13.0` — in "Update proto compiler dependency to version 5.13.0". The two disagreed, so
  `checkout_defined_submodule_versions` would check the submodule back out to 5.12.0 and the next commit
  would record that downgrade with nothing failing anywhere. The Makefile pin and the gitlink are now the
  same commit again, and both are the newest release: **`tags/5.14.0`** (`b71f8ed`).
* Guarded the `python-dotenv` import in `examples/keycloak_auth_example.py`. It was imported at module
  scope but declared only in `requirements-dev.txt`, so the example could not run against a plain
  `pip install ondewo-csi-client`. Every value it reads already had an `os.getenv` fallback, so an absent
  `python-dotenv` now only means the variables must be exported by the caller.

### Notes

* The proto compiler bump changes **no generated Python code**, and that is measured rather than assumed:
  `git diff --name-only tags/5.12.0 tags/5.14.0 -- python/` reports **zero files**. The whole 5.13.0 →
  5.14.0 delta is the Angular/TypeScript/JS proto3-optional-presence work (`fix-proto3-optional-presence.ts`
  and its fixtures), plus documentation and tests. A Python client takes the bump for pin correctness and
  currency, not for a behaviour change.

*****************

## Release ONDEWO CSI Python Client 5.4.4

### Breaking Changes

* **Dropped Python 3.9; added 3.13 and 3.14.** `requires-python` is now `>=3.10` and the classifiers cover 3.10 through
  3.14. Consumers still on 3.9 must stay on `5.4.3`. Dropping 3.9 also removes every dual-version fork from `uv.lock` -
  `requests`, `setuptools`, `regex`, `urllib3` and others no longer resolve to a second, older release behind a
  `python_full_version < '3.10'` marker, which is most of a 2,600-line reduction in the lockfile. `[tool.ruff]
  target-version` moved to `py310` to match. `[tool.mypy] python_version` stays at `3.12`, which is what lets mypy parse
  the numpy 2.x PEP 695 stubs; it was never the runtime floor.

### Improvements

* Updated every ONDEWO dependency to its latest release: `ondewo-nlu-client` `7.0.3` -> `7.0.4`, `ondewo-s2t-client`
  `7.4.0` -> `7.4.2`, `ondewo-t2s-client` `6.4.2` -> `6.6.3` (`ondewo-client-utils` was already at `3.2.0`). Moving the
  nlu pin was verified rather than assumed: the extracted `7.0.3` and `7.0.4` wheels are **byte-identical under
  `ondewo/`** and declare identical requirements, i.e. `7.0.4` is the same nlu-api `7.0.0` generation and the proto
  alignment the pin exists to protect is unchanged. The new `ondewo-s2t-client` and `ondewo-t2s-client` wheels ship only
  `ondewo/s2t` and `ondewo/t2s` - no vendored `ondewo/nlu` - so the duplicate-file-in-descriptor-pool crash this layout
  avoids is still avoided; that is asserted at runtime by a test importing the csi, nlu, s2t and t2s protos into one
  descriptor pool.
* **The three sibling-client pins are ranges now, not exact pins:** `ondewo-nlu-client>=7.0.4,<7.1.0`,
  `ondewo-s2t-client>=7.4.2,<7.5.0`, `ondewo-t2s-client>=6.6.3,<6.7.0`. An exact pin propagates to every consumer: this
  package is the only edge in ondewo-vtsi's locked graph that requires nlu-client, so 5.4.1 pinning `7.0.2` made
  `ondewo-nlu-client==7.0.3` unsatisfiable there outright, and vtsi still carries a `[tool.uv] override-dependencies` to
  cross that edge - an override that silences the resolver, so a genuinely incompatible wheel would install without
  complaint and fail at import instead. A range lets a consumer take a sibling patch release without waiting on a
  csi-client release, while still refusing the next minor, which is where a new proto generation would plausibly land.
  The tradeoff is real: a resolver may now select a sibling patch this client has never been tested against. Before
  widening any bound, extract both wheels and `diff -rq` under `ondewo/` to confirm the api generation is unchanged.
* **100% line coverage on the hand-written surface.** Coverage previously gated only the Keycloak helpers and
  `ClientConfig`; `Client`, `AsyncClient`, both service containers and all eighteen `Conversations` RPC wrappers were
  never executed by a test at all (84% overall, with `async_client.py` at 0%). Every hand-written module under
  `ondewo/csi/client` is now covered and the CI gate is `--cov=ondewo.csi.client --cov-fail-under=100`, so an untested
  new RPC wrapper or client fails the build instead of silently landing. The generated `*_pb2*` stubs remain excluded.

*****************

## Release ONDEWO CSI Python Client 5.4.3

### Bug Fixes

* [[OND221-2830]](https://ondewo.atlassian.net/browse/OND221-2830) Regenerated with
  [ondewo-proto-compiler 5.13.0](https://github.com/ondewo/ondewo-proto-compiler/releases/tag/5.13.0).
* [[OND221-2830]](https://ondewo.atlassian.net/browse/OND221-2830) Tooling: `conventional-pre-commit` now runs before
  `giticket` at the commit-msg stage - with giticket first, its `[OND221-2830] fix: ...` rewrite was no longer valid
  Conventional Commits and every commit on a ticket branch failed. `README.md` is prettier-ignored where `.prettierrc`
  sets `useTabs` and markdownlint's MD010 de-tabs the same blocks, and the codegen `docker run` invocations no longer
  pass `-it`, which fails outside a TTY.

*****************

## Release ONDEWO CSI Python Client 5.4.2

### Bug Fixes

* **5.4.1 made `ondewo-nlu-client==7.0.3` unresolvable for every downstream project.** This package ships `ondewo/csi`
  only and consumes the `ondewo/nlu` protos from the nlu-client wheel, so it pins that wheel **exactly** — and an exact
  pin propagates. 5.4.1 shipped pinning `ondewo-nlu-client==7.0.2` on the same day nlu-client 7.0.3 was released, so any
  project depending on both got `requirements are unsatisfiable` from its resolver rather than a usable resolution. The
  pin is now `ondewo-nlu-client==7.0.3`. 7.0.3 is the same nlu-api 7.0.0 generation as 7.0.2 — no `_pb2.py` or
  `_pb2_grpc.py` differs between the two wheels — so the vendored proto alignment the exact pin exists to protect is
  unchanged. No code in this package changed.

*****************

## Release ONDEWO CSI Python Client 5.4.1

### Bug Fixes

* [[OND211-2418]](https://ondewo.atlassian.net/browse/OND211-2418) **A client could silently authenticate as a different
  user.** `get_keycloak_token_provider` keyed its shared-provider registry on `id(config)` — the memory address of the
  `ClientConfig`. The service interfaces keep only the grpc channel, so the config passed to the usual
  `Client(config=ClientConfig(...))` becomes unreachable the moment the client is built; CPython then reuses that
  address for the next `ClientConfig`, and the `WeakValueDictionary` handed the new client the previous user's
  still-alive token provider. The second client authenticated as the first user — including when its own credentials
  were wrong or belonged to nobody at all. Any process that builds more than one client with different identities was
  affected, and the failure is silent: calls succeed, they are simply made as the wrong principal. The registry is now
  keyed by a SHA-256 of the credential set (`keycloak_url`, `realm`, `client_id`, username, `password`,
  `token_expiration_in_s`, `keycloak_verify_ssl`), so two configs share a provider exactly when a shared provider would
  behave identically for both, and never otherwise. The digest is hashed rather than stored as a plain tuple so the
  password does not end up in a module-level dict or in that frame's locals, where a traceback renderer printing locals
  would expose it. This is the same fix released as `ondewo-nlu-client` 7.0.2.
* [[OND211-2418]](https://ondewo.atlassian.net/browse/OND211-2418) **`ClientConfig` printed its credentials in clear
  text.** `@dataclass` generates a `__repr__` that renders every field, so `log.debug(f"...{config}")` — or any
  traceback carrying locals — wrote the Keycloak `password` and the gRPC certificate to the logs. That is not
  hypothetical: a repository-wide sweep in ondewo-vtsi found this class among its leaking dataclasses, and the real
  staging password was observed on a developer console this way. `repr()` and `str()` now render `password` and
  `grpc_cert` as `***REDACTED***`. An unset or empty secret still renders as `None` / `''` rather than as the marker:
  `***REDACTED***` reads as "this is set and sensitive", which is actively misleading when the real fault is that nobody
  set it — usually the very thing being debugged.
* **Behaviour change** for anyone who parsed the repr: read the attribute (`config.password`, `config.grpc_cert`)
  instead. Only the rendered text changed — the fields themselves, equality and `dataclasses.asdict()` are untouched.

### Improvements

* The `commit-msg` hooks now run in the right order: `conventional-pre-commit` validates the subject the author typed
  **before** `giticket` prepends `[<TICKET>]`. With `giticket` first the validator was handed the prefix the other hook
  had just added and rejected it, so no conforming commit message existed at all — which is why this repo's recent
  history is full of subjects committed with `--no-verify`.

*****************

## Release ONDEWO CSI Python Client 5.4.0

### Improvements

* Tracking API Version [5.4.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.4.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 5.2.0

### Improvements

* Tracking API Version [5.2.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.2.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 5.1.0

### Improvements

* Tracking API Version [5.1.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.1.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 5.0.0

### Improvements

* Tracking API Version [5.0.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/5.0.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 4.0.1

### Improvements

* Added functionality to pass grpc options to grpc clients based on
  [ONDEWO CLIENT UTILS PYTHON 2.0.0](https://github.com/ondewo/ondewo-client-utils-python/releases/tag/2.0.0)

*****************

## Release ONDEWO CSI Python Client 4.0.0

### Improvements

* Tracking API Version [4.0.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/4.0.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 3.2.0

### Improvements

* Tracking API Version [3.2.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/3.2.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 3.1.1

### Bug Fixes

* Spelling mistakes fixed synthesize_response
* Examples updated for ondewo-csi-api version 3.1.0

*****************

## Release ONDEWO CSI Python Client 3.1.0

### Improvements

* Tracking API Version [3.1.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/3.1.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 3.0.1

### Improvements

* Moved library dependencies to SoundFile, pyaudio, pysoundio to requirements-dev.txt

*****************

## Release ONDEWO CSI Python Client 3.0.0

### Improvements

* Tracking API Version [3.0.0](https://github.com/ondewo/ondewo-csi-api/releases/tag/3.0.0) (
  [Documentation](https://ondewo.github.io/ondewo-csi-api/) )

*****************

## Release ONDEWO CSI Python Client 2.11.1

### New Features

* Upgraded pyaudio>=0.2.12, pysoundio>=2.0.0 and grpc.*>=1.47.0

*****************

## Release ONDEWO CSI Python Client 2.11.0

### New Features

* Upgraded to CSI API Version 2.3.1

*****************

## Release ONDEWO CSI Python Client 2.10.0

### New Features

* Upgraded to CSI API Version 2.3.0

*****************

## Release ONDEWO CSI Python Client 2.9.0

### Improvements

* [[OND211-2039]](https://ondewo.atlassian.net/browse/OND211-2039) - Added pre-commit hooks and adjusted files to them
* Upgraded to CSI API Version 2.0.0

### New Features

* [[OND211-2039]](https://ondewo.atlassian.net/browse/OND211-2039) - Release Automation

*****************

## Release ONDEWO CSI Python Client 2.8.0

### New Features

* Grpc library upgrades
* Ondewo client updates
* Automate proto generation and pypi package creation

*****************

## Release ONDEWO CSI Python Client 2.7.0

### New Features

* Upgrade toondewo-s2t-client 3.1.0
* Added stop_all_control_messages option

*****************

## Release ONDEWO CSI Python Client 2.6.0

### New Features

* Upgrade to ondewo-nlu-client 2.4.2
* Upgrade toondewo-s2t-client 3.0.0
* Upgrade toondewo-t2s-client 3.0.1
* Upgrade toondewo-sip-client 3.2.0

*****************

## Release ONDEWO CSI Python Client 2.5.1

### New Features

* Upgrade to ondewo-nlu-client 2.4.1

*****************

## Release ONDEWO CSI Python Client 2.5.0

### New Features

* Upgrade to ondewo-csi-api 1.4.0 with extended sip control messages

*****************

## Release ONDEWO CSI Python Client 2.4.1

### New Features

* Upgrade to Ondewo Logging 3.1.0

*****************

## Release ONDEWO CSI Python Client 2.4.0

### New Features

* Sip control messages addition and update sip client to 3.2.0

*****************

## Release ONDEWO CSI Python Client 2.3.1

### New Features

* Update ondewo logging to 3.1.0 and nlu client to 2.4.2
* Added control message protos

*****************

## Release ONDEWO CSI Python Client 2.3.0

### New Features

* Upgrade to ondewo-nlu-client 2.4.0

*****************

## Release ONDEWO CSI Python Client 2.2.0

### New Features

* Control messages integration

*****************

## Release ONDEWO CSI Python Client 2.0.0

### New Features

* New client adaptation to new s2t,t2s, and nlu

*****************

## Release ONDEWO CSI Python Client 1.0.0

### New Features

* Updated ondewo-logging version to 2.0.3
* Updated ondewo-s2t-client version to 1.5.0
* Updated ondewo-nlu-client version to 2.0.0
* Add endpoint for control stream

*****************

## Release ONDEWO CSI Python Client 0.2.3

### New Features

* Updated ondewo-sip-client version to 2.2.1

*****************

## Release ONDEWO CSI Python Client 0.2.2

### New Features

* [OND233-201] add endpoint for checking health of upstream S2T, NLU and T2S servers
* [OND233-213] add possibility to trigger a specific intent in NLU system in the beginning of the conversation
* [OND233-216] add hangup functionality

*****************

## Release ONDEWO CSI Python Client 0.2.1

### New Features

* Double check licenses

*****************

## Release ONDEWO CSI Python Client 0.2.0

### New Features

* New client!

*****************
