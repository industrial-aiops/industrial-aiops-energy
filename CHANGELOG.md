# Changelog

All notable changes to `iaiops-energy` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

- Refresh the development lock and CI compatibility target to published iaiops
  0.37.0; keep package version and supported dependency range unchanged.
- Confine imported configuration and encrypted-store paths, including the store
  cache, to each test fixture. Add a synthetic-store regression that checks paths
  before opening files.
- Record 100 passing local tests, three explicitly unrun native tests, and the
  current 82-tool surface with that base in `docs/VERIFICATION.md`.

## 0.2.1 — 2026-11-14

- Clarify the Energy MCP directory description and native-library limitations.
- Include Glama claim/listing guidance with maintainer `zw008`.
- Lock the development environment to iaiops 0.34.0 and record compatibility
  evidence. Native protocol loopback validation passed separately in Linux CI;
  physical RTU/IED validation remains outstanding.
- No new protocol operations or control-direction writes.

- Update the development lock to iaiops 0.34.0; local compatibility evidence and
  native-library test limits are recorded in `docs/VERIFICATION.md`.

### Docs

- Both READMEs state the current tool count — **80 tools, 75 read-only, 0
  destructive** (energy connectors + the base brain mounted here), counted from
  the 0.2.0 server — and mark the old "59 tools, 55 read-only" as the 0.1.9 figure
  it was. Tested against `iaiops` 0.31.0.

## 0.2.0 — 2026-10-17

> **Requires `iaiops>=0.29.0`, and the audit-chain change it brings is one-way.** Every
> MCP call on this server now records which front-end and which client made it. The
> minor version moves because a shared audit trail can no longer be verified by a
> process on the old base.

### Upgrade notes — read before upgrading a site
- **Upgrade every process that shares one `IAIOPS_HOME` together.** `iaiops` 0.29.0
  hashes three new audit fields (`origin`, `origin_client`, `origin_session`) into the
  tamper-evident chain. A 0.29 verifier reads an older trail cleanly — a row without
  origin hashes exactly as before — but **an older one verifying a trail that 0.29 has
  written to reports `row_hash mismatch`** on every new row: indistinguishable, on the
  face of it, from tampering. That includes `iaiops-energy` 0.1.12 or earlier (it pins
  `iaiops<0.29`), an image built on it, and the base `iaiops-mcp` / `iaiops` CLI /
  `iaiops-enterprise` on the same home. Upgrade them as one step, then
  `iaiops audit verify`. A site that runs this edition alone on its own home just
  upgrades it; its existing rows still verify.
- **No action needed for the HTTP bearer token.** `iaiops` 0.29.0 made
  `IAIOPS_MCP_TOKEN` mandatory for an HTTP/SSE bind off loopback (iaiops #240).
  `iaiops-energy-mcp` serves **stdio only** — it never reads `IAIOPS_MCP_TRANSPORT`
  and opens no listener, and the Margo image/compose expose no inbound port — so
  there is nothing for the token to protect. A test now pins that: if this edition
  ever serves HTTP, it has to go through the base's `run_server` and inherit the gate.
- `IAIOPS_AUDIT_OPT_OUT=reads` (new in `iaiops` 0.29.0) does not silence this
  edition's own tools: only tools on the base's reviewed `PURE_READS` list may go
  unrecorded, and no IEC-104 / DNP3 / IEC-61850 tool is on it. Every energy read is
  still audited. Mirrored brain tools follow the base list.

### Fixed
- **MCP calls on this server reached the audit trail as `origin=""` (unknown).**
  `iaiops` 0.29.0 records each call's origin at the front-end's own boundary, and the
  base declares it in its own server's `call_tool`. This edition runs its own
  `FastMCP` instance, so neither the energy tools nor the brain tools mirrored onto it
  passed through that boundary: on a shared trail, every call made here looked like
  library code — neither agent nor operator. `_GovernedFastMCP.call_tool` now opens the
  same scope with the base's shared `mcp_origin`, so each row carries `origin=mcp`, the
  client's self-reported `clientInfo` (name/version — unverified, as upstream) and one
  id per client connection. Tested through a real in-memory client session, for an
  energy tool and a mirrored brain tool. (Left as a known follow-up by iaiops #250.)

### Changed
- Requires **`iaiops>=0.29.0`** (was `>=0.22.0`), and with it everything that release
  changed in the shared core and in the brain mirrored here: OEE stop attribution,
  companion-spec tag-role hints, NIS2 / CRA crosswalks, the audit opt-out, `iaiops reset`.
  The surface is now **80 tools** (75 `readOnlyHint`, **0 destructive**). The energy
  connectors themselves are unchanged and still monitor-only.
- `deploy/margo`: the descriptor's `version` and the Dockerfile's default
  `IAIOPS_ENERGY_VERSION` both said **0.1.11** through the 0.1.12 release; now 0.2.0.

### CI
- **PyPI releases publish from CI with Trusted Publishing** (`publish-pypi.yml`, on
  tag) — no long-lived API token. Needs a one-time trusted-publisher registration on
  pypi.org (steps in the workflow header); until then the upload step fails and
  changes nothing.

## 0.1.12 — 2026-08-02

### Fixed
- **`__version__` was hard-coded and eight releases stale.** It said `0.1.3` while the
  package was on `0.1.11`, so anything reading it — including the MCP handshake below —
  reported the wrong version. Derived from the installed package metadata now, the way
  the base package does it, with a test pinning the two together.
- **The MCP handshake reported the SDK's version as this server's.** `FastMCP` takes no
  `version` and the low-level server it builds defaults to `None`, so a client asking
  which `iaiops-energy` it was talking to was told about the `mcp` package. Same defect
  and same fix as `iaiops` 0.22.0, found the same way — by looking at what a client
  actually receives.

### Changed
- Requires **`iaiops>=0.22.0`**, which moves this edition onto `asyncua>=2.0` and picks
  up that release's fixes: container images that could not write their own audit chain,
  an RCA window that kept its oldest samples, and the two historian reader defects.

## [0.1.11] — 2026-08-01

> **DNP3 is CI-gated for the first time, and "unbuildable" turned out to be wrong.** All
> three monitor paths now run a real client↔server round-trip on every push, and a skipped
> live test fails the build instead of passing it. Also inherits two governance fixes from
> `iaiops` 0.20.3 (pin raised): a failed call is no longer audited as a success, and the
> runaway guard can now see a caller retrying a denial forever.

### Changed (inherited from `iaiops` 0.20.3)

- The pin moves to `iaiops>=0.20.3`. Two governance fixes in the shared `@governed_tool`
  harness reach this edition through it:
  - **a call that failed was audited as `ok`.** Tools return the canonical `{error, hint}`
    envelope rather than raising, so the governance wrapper saw an ordinary return value.
    An IEC-104 read that could not reach the RTU was indistinguishable in the audit trail
    from one that returned data — and the pattern circuit breaker was told "success" on
    every failure, so an armed pattern that failed every time could never trip.
  - **the runaway guard was blind to a retried denial** — the most likely stuck loop there
    is. Measured upstream: 500 identical denied high-risk calls against a ceiling of 10,
    zero stops. Denials now feed the loop detector while staying exempt from the ceilings.

### Added

- **`scripts/build_pydnp3.sh` — DNP3 is CI-gated for the first time.** `pip install pydnp3`
  fails on any current Linux, and this repo inherited the ecosystem's conclusion that the
  package is **unbuildable on hosted runners**: `tests/test_dnp3_live.py` — the only coverage
  the DNP3 monitor path has — skipped on every build, the CI job printed a warning saying so,
  and the README's "verified (monitor path)" rested on one manual run from 2026-07-02.

  It is not unbuildable. opendnp3 itself compiles clean; the 2019 binding layer is what had
  rotted, in three mechanical ways: Python headers missing (`python3-dev` — the failure that
  *looked* like "unbuildable"), 214 vendored headers including `<python2.7/Python.h>`, and a
  vendored pybind11 that predates CPython 3.11 (reads `PyFrameObject` internals 3.11 made
  opaque) and GCC 13 (`std::uint16_t` without `<cstdint>`). The script applies all three,
  swaps in pybind11 v2.13.6, and verifies the import. ~3 min cold on two cores.

  The DNP3 live test now runs in CI against a real opendnp3 outstation. *"The ecosystem says
  it cannot be built"* turned out to be a claim worth testing rather than inheriting.

### Changed

- **A skipped live protocol test now fails the build.** All three monitor paths (IEC-104,
  DNP3, IEC-61850) run a real client↔server round-trip on every push, and a new
  `no live protocol test may skip` step turns a silent skip into a red build. Previously a
  broken install step would have quietly downgraded coverage while the badge stayed green —
  which is exactly how the DNP3 gap persisted.
- README's validation table and the bilingual beta-testing section corrected: they claimed
  DNP3 and IEC-61850 "skip on hosted CI". IEC-61850 had in fact been running in CI for some
  time, and DNP3 now does too.

## [0.1.10] — 2026-07-31

> **Security fix, inherited.** Three egress tools this edition mirrors from the base
> package wrote their credential into the audit log in the clear. The tools are defined
> in `iaiops`, so this edition could not fix the leak on its own — raising the pin to
> `iaiops>=0.20.2` is the fix, and a contract test now fails the build if it ever regresses.

### Fixed

- **A credential passed to a mirrored egress tool was audited in the clear.**
  `stream_publish` / `stream_publish_event` (`token`, a NATS auth token) and
  `historian_push` (`password`, the TSDB password) never declared those parameters in
  `sensitive_params`, so `@governed_tool` bound them into the audit row verbatim — and
  `audit_forward` shipped that row to the configured SIEM. These three arrive here through
  `_mount_base_brain_tools`, so this edition was affected exactly as the base was.

  > **If you have passed a NATS token or historian password to these tools, rotate it**
  > and check existing audit rows / SIEM indexes for it.

  Fixed upstream in `iaiops` 0.20.2; the pin moves from `>=0.20.1` to `>=0.20.2`. The
  energy connectors themselves take no credential parameters — substation targets are
  addressed by host / common-address / unit-id, and secrets come from the encrypted store
  by name — so nothing defined in this package leaked.

### Added

- **Credential-redaction contract test** (`tests/test_credential_redaction_contract.py`),
  mirroring the base repo's. Worth having separately because this edition's registered
  surface is not the base's: the mirrored tools land through `_mount_base_brain_tools`, so
  a base fix only reaches here when the pin moves — precisely the window in which this
  edition shipped the leak after the base was already fixed. Verified red against
  `iaiops==0.20.1` and green against `0.20.2`. A second assertion pins *why* the file
  exists in a package that defines no credential parameters of its own, so the guard
  cannot quietly become decorative if those tools stop being mirrored.

## [0.1.9] — 2026-07-30

> **What a tool does to the world is now machine-readable.** Every tool ships the MCP
> `ToolAnnotations` hints, derived from the `@governed_tool` harness rather than
> hand-written. On the wire: 59 tools, 55 read-only, **0 destructive** — this edition
> exposes no control direction, now enforced by a test rather than only documented.
> Hints, not a gate: enforcement stays in `@governed_tool`.

### Added

- **MCP tool annotations, derived from the governance harness.** All 59 tools now ship the
  four MCP `ToolAnnotations` hints (`readOnlyHint` / `destructiveHint` / `idempotentHint` /
  `openWorldHint`), so a client can tell what a tool does to the world *programmatically*
  instead of parsing the `[READ]`/`[WRITE]` docstring tag a human reads. Mirrors the base
  repo's change; tool surface unchanged (59 before and after).

  Two paths needed covering, because this edition assembles its surface from two sources.
  Native energy tools go through `@mcp.tool()`, so a `FastMCP` subclass (`_GovernedFastMCP`
  in `iaiops_energy/mcp/_app.py`) derives their hints at registration. The base **brain**
  tools arrive through `_mount_base_brain_tools` → `add_tool`, which now falls back to
  deriving locally when the installed base package supplies no annotations of its own.

  Result on the wire: **55 read-only, 0 destructive**, and 4 neither — the egress tools
  (`historian_push`, `rca_narrate`, `stream_publish`, `stream_publish_event`) mirrored in
  from the base brain, which ship data to a caller-named destination without touching a
  device. Zero destructive tools is the expected shape and is now enforced by a test: this
  edition exposes no control direction, so a destructive tool appearing here would mean
  control-direction code had landed in a monitor-only edition.

  `iaiops_energy/mcp/hints.py` is a **re-export** of the base repo's `mcp_server/hints.py`.
  It shipped briefly as a copy — the derivation landed in both repos at once, while the pin
  floor was still `iaiops>=0.19` and the base module first appeared in 0.20.1. The pin is now
  `iaiops>=0.20.1`, so the copy is gone: 60 lines became 22, and the two repos cannot derive
  hints differently because there is only one derivation. The drift guard that watched the
  copy went green against the real base derivation across five risk tiers *before* the file
  was collapsed; it is now an identity assertion (`hints_for is mcp_server.hints.hints_for`)
  so a future local reimplementation cannot silently reintroduce the divergence.

  `idempotentHint` is left **unset** unless a tool declares `idempotent=True` (none does):
  asserting `False` would be a claim the harness has no basis for. `openWorldHint` is the one
  hint **asserted rather than derived** — always `true`, the spec default and the conservative
  direction, even though `substation_event_analysis` is a pure SOE analysis with no protocol
  I/O. Distinguishing closed-domain tools needs a `closed_world` declaration on
  `@governed_tool` that does not exist yet.

  **Hints, not a gate** — the MCP spec says annotations must not be relied on for security
  decisions. Enforcement stays in `@governed_tool` (base docs/HLD.md decision records
  D1/D3/D4).
- **Margo descriptor schema gate** (CI job `margo-descriptor`, `scripts/margo_validate.sh`),
  mirroring the base repo. `deploy/margo/margo.yaml` is machine-read by an orchestrator we do
  not control and nothing validated it; it now validates against Margo's published
  `margo.org/v1-alpha1` LinkML schema on every PR, and passes clean. The schema and Margo's own
  valid/**invalid** examples are vendored (pinned to upstream `c198139`) so the gate is offline
  and deterministic, and so a validator that quietly stopped discriminating fails instead of
  passing us vacuously. Upstream drift is reported advisory-only.

  Not a compliance claim — the Margo compliance test suite **cannot** be run today because it
  does not exist yet (no conformance repo in the `margo` org). The README's honest status is
  unchanged.

## [0.1.8] — 2026-07-21

> **Aligned with iaiops 0.19.0: the `IAIOPS_READ_ONLY` gate is removed.** Read/write
> authorisation is not the data tap's job — it belongs to the caller (agent judgement /
> account & permission management). The base package removed the `IAIOPS_READ_ONLY`
> registration gate in 0.19.0 and made un-bypassable audit (via `@governed_tool`) the
> guarantee instead; this edition drops the gate too. It also **must** — this edition
> imported `mcp_server.readonly`, which no longer exists, so `iaiops>=0.19` requires this
> change to import at all.

### Removed
- **`IAIOPS_READ_ONLY` gate.** Dropped the `apply_read_only` wiring from `main()`, the
  `IAIOPS_READ_ONLY` declaration from `server.json`, and the read-only assertions from
  `tests/test_gates.py`. `IAIOPS_NO_EGRESS` is untouched (a separate data-exfiltration /
  airgap axis). Every energy connector remains monitor-only and governed/audited by the
  base `@governed_tool` harness.

### Changed
- **Pin bumped to `iaiops>=0.19,<1.0`** (was `>=0.17`). 0.19.0 removed `mcp_server/readonly.py`,
  so the prior pin range no longer imports. 0.19.0 also adds effect-based write risk
  (`preview_param`); this edition has no write tools, so nothing to opt in.

## [0.1.7] — 2026-07-19

### Fixed
- **`IAIOPS_READ_ONLY` / `IAIOPS_NO_EGRESS` were silently ineffective on this server.**
  The base package added both registration-time gates in `iaiops` 0.17.0, but this
  edition runs its **own** `FastMCP` instance and its `main()` applied neither — so an
  operator setting either variable on `iaiops-energy-mcp` got no guarantee while
  believing they had one. Verified against the real registry before the fix: 59 tools
  registered, with both variables set `historian_push`, `rca_narrate`, `stream_publish`
  and `stream_publish_event` all remained exposed. Now 59 → 55 with both on, and the
  governance assertion still passes.

  This edition owns no write and no egress tools — every energy connector is
  monitor-only — and that is exactly what made the hole easy to miss: the write count
  read as zero because there was nothing to withhold, not because the gate ran. What
  leaked were the **base brain tools mirrored in** by `_mount_base_brain_tools`. On a
  变电/电力 site, where the compliance expectation is highest, a switch believed to be
  on is worse than one known to be absent.

  Gates are applied with the base server's ordering — after registration (importing a
  module is what registers, and registration can only widen) and before the governance
  assertion. `tests/test_gates.py` pins the behaviour against the **derived** write /
  egress sets rather than a hard-coded tool list, so a future base release that adds an
  egress tool is covered here the day it lands; it also asserts `main()` actually calls
  the gates, since the defect was precisely that they were importable and documented but
  never wired.

### Changed
- Base pin raised to **`iaiops>=0.17`** — the gate modules (`mcp_server.readonly`,
  `mcp_server.noegress`) and the `@governed_tool(egress=…)` metadata they read only exist
  from that release.

### Added
- **DNP3 master link-layer status** — a custom `IMasterApplication` records the keep-alive
  result (`OnKeepAliveSuccess`/`Failure`/`Result`) and the outstation's IIN bits
  (`OnReceiveIIN`); `dnp3_link_status` now surfaces
  `link_layer = {channel_open, link_keepalive, iin_seen}` alongside the verified channel-state
  `online` reading. Falls back to `DefaultMasterApplication` on pydnp3 builds without the base
  class. Live outstation `待核实`.

## [0.1.6] — 2026-07-13

> **Audit-hardening release.** A focused audit (correctness · security/governance · tests ·
> docs honesty) of the three read-only connectors drove real fixes: DNP3 no longer reports an
> offline outstation as online or returns a partial database, IEC-61850 gained a bounded
> timeout and stopped fabricating values on failure, the substation analyzer no longer calls a
> lone breaker-open a "selective trip", tests now isolate `IAIOPS_HOME`, and the base pin was
> raised so the governance endpoint-scoping fix (base `iaiops 0.14.0`) applies. Read-only
> guarantee unchanged; some paths now raise a clear error where they previously returned a
> wrong/fabricated value.

### Fixed — read/monitor correctness
- **DNP3 `is_online()` no longer latches on `enable()`** — it requires the channel to actually
  reach `ChannelState.OPEN`, so the readiness wait genuinely waits and an offline/unreachable
  outstation is reported offline (was: reported `online: True`, with `dnp3_integrity_poll`
  returning an empty database as if the poll had succeeded). (#10)
- **DNP3 integrity poll waits for scan completion** (stable-count settle) instead of returning as
  soon as the first measurement group arrives — a fragmented response no longer yields a partial
  database missing the analog/counter groups. (#10)
- **IEC-61850 session has a bounded connect + request timeout** (from `timeout_s`), matching the
  IEC-104/DNP3 sessions — a dead/black-holed IED can no longer stall the MCP worker for the OS
  default (~75 s) or indefinitely. (#10)
- **IEC-61850 browse raises on failure instead of a successful-but-empty result** — a bad/unknown
  reference or transient MMS error surfaces an error rather than an ambiguous `child_count: 0`. (#10)
- **IEC-61850 `_decode_mms` never fabricates `0.0`** for MMS types outside the typed map
  (bitstring/quality/timestamp): it returns an opaque/stringified encoding instead of a
  plausible-looking fake measurement. (#10)
- **Substation analyzer** no longer emits a `selective_trip` verdict for a lone breaker-open with
  no protection event — that is now `breaker_operation_no_protection` (inconclusive); and mixed
  tz-naive/tz-aware timestamps are rejected instead of silently compared as if both were UTC. (#10)
- **IEC-104** `connected` defaults to `False` (fail-safe) when the connection state attribute is
  absent; a good/zero `Quality` value now renders by name rather than as `"0"`. (#10)

### Security
- **DNP3 logging routed to Python `logging` (stderr), never stdout** — opendnp3's `ConsoleLogger`
  writing to stdout would corrupt the stdio MCP JSON-RPC stream. (#10)
- **Base pin raised `iaiops>=0.9,<1.0` → `>=0.14,<1.0`** so the edition resolves a base that
  reads the `endpoint` selector — energy tools' audit records now carry the real endpoint/target
  and endpoint-scoped approval binds (the fix shipped in base 0.14.0). (#9)

### Fixed — honesty / hints
- Runtime "library missing" errors now say `pip install iaiops-energy[iec104|dnp3|iec61850]` (the
  real extras) instead of `iaiops[…]`, which don't exist on the base package. (#10)
- Connector/tool docstrings narrowed from "Preview — binding/API shape unverified" to
  "loopback-verified against an in-process server; physical RTU/IED 待核实", matching the shipped
  validation table. (#10)

### Tests & CI
- New `tests/conftest.py` isolates `IAIOPS_HOME` per test and resets the base governance
  singletons — the suite no longer writes the developer's real audit chain. (#9)
- Added unit coverage for the twice-broken c104 discovery-callback `__annotations__` and for the
  IEC-61850/DNP3 driver decode helpers that were previously only live-covered. (#10)
- Validation table + skill matrix now disclose that **DNP3 / IEC-61850 live tests skip on hosted
  CI** (native libs don't build there; verified via manual/Docker runs) while **IEC-104 is
  CI-gated** on every push. (#9)
- CI gate now runs `ruff format --check`; the repo was reformatted to match. (this release)
- Dropped the stale root `RELEASE-0.1.2.md`. (#9)

## [0.1.5] — 2026-07-13

> **IEC-104 promoted to `verified (monitor path)` + a real connector fix.** The `c104`
> client↔server round-trip now **passes in a Linux container** (`tests/test_iec104_live.py`),
> so IEC-104 joins DNP3 / IEC-61850 on the verified ladder (physical RTU still `待核实`).
> Getting there exposed a genuine bug shipped in 0.1.4: the client-side station/point
> **auto-discovery callbacks** (and the test server's `on_receive_raw` callback) were annotated
> `Any` / stringized by `from __future__ import annotations`, which `c104` **strictly rejects**
> — so discovery would have failed against any real c104 RTU. Fixed by setting the exact
> `c104`-expected signatures (`(client: c104.Client, connection: c104.Connection, common_address: int)`
> etc.) as real objects. No API change; monitor-only preserved. README + skill matrix flipped to
> verified. The existing CI (`pip install -e .[iec104,dev]` + `pytest -q`, integration not
> deselected) now runs this round-trip on every push.

## [0.1.4] — 2026-07-13

> **IEC-104 verification scaffolding + a real monitor-path fix.** Adds the in-process
> `c104` server-loopback harness + live test (mirrors DNP3 / IEC-61850) and the client-side
> station/point auto-discovery the connector was missing, so a general interrogation actually
> populates the model. **IEC-104 stays `preview (待核实)`** — the live test skips off-Linux
> (no macOS `c104` wheel); promote it by running `pytest -m integration` on Linux with `c104`.
> Also corrects a skill-matrix row that overclaimed IEC-104 as loopback-verified.

### Added — IEC-104 live round-trip scaffolding (NOT yet promoted)

- **`tests/iec104_server_harness.py` + `tests/test_iec104_live.py`**
  (`@pytest.mark.integration`): an in-process **real `c104` IEC-104 server**
  seeded with a measured value (`M_ME_NC_1` @ IOA 1001 = 50.0) and a single point
  (`M_SP_NA_1` @ IOA 1002) on ASDU common address 47, plus a live test that drives
  the connector's `iec104_connection_info` → `iec104_interrogate` →
  `iec104_read_point` against it over the real TCP/2404 profile in a short-lived
  child process (mirrors the DNP3 / IEC-61850 live tests). Asserts the seeded
  points round-trip with correct values/quality, that a bad IOA returns
  `found=False` with **no fabricated value**, and — via server-side ASDU-TypeID
  capture — that **no control command (C_SC / C_DC / C_SE …) is ever issued**
  (only C_IC general interrogation). Skips cleanly when `c104` is absent.
- **Connector monitor-path fixes** (needed for the read to work against a real
  RTU/server): `_build_iec104_client` now registers `on_new_station` /
  `on_new_point` auto-discovery callbacks (the documented c104 client pattern, so
  a general interrogation populates the client model), and the IEC-104 ops issue a
  best-effort general interrogation (`C_IC` / Class 0) before reading. Monitor
  direction only — no control point is ever created client-side.
- **Honesty:** `c104` ships no wheel for macOS and its 2.2.1 sdist fails to compile
  under Apple Clang in the dev env, so the live test currently **SKIPS locally** —
  the round-trip has **not** been executed here. IEC 60870-5-104 therefore stays
  **`preview (待核实)`** in the README/skill matrix; it is promoted to
  `verified (monitor path)` only once this test genuinely runs and passes against a
  real `c104` server (Linux/CI where the binding builds).

### Added — substation intelligence (SOE protection-trip analysis)

- **`substation_event_analysis` MCP tool** + `iaiops_energy/analysis/substation.py`:
  a pure, read-only Sequence-of-Events analysis that reasons over INJECTED events
  (relay pickups/trips, breaker open/close, lockouts, bus undervoltage) and returns
  a coordination `verdict` — `selective_trip` / `backup_operation` / `breaker_failure`
  / `insufficient` — with cite-first detail (every claim tied to a timestamped event).
  No live protocol I/O and no `endpoint`: an agent harvests the SOE and feeds it in.
  Monitor-only by design (governed at `risk=low`); tolerant timestamp parsing
  (trailing `Z`, mixed tz) and free-text `label` keyword inference; all output lists
  bounded. Registered in `ENERGY_TOOL_MODULES`, documented in the edition skill.

### Added — edge-native / Margo ecosystem alignment (docs + packaging skeleton)

- Mirrors the base repo's Margo positioning: `deploy/margo/` container + `margo.org/v1-alpha1`
  application-description skeleton (`Dockerfile` running `iaiops-energy-mcp`, hardened `compose.yaml`,
  `margo.yaml`); README "edge-native / Margo" subsection; `pyproject` keywords
  `+= edge/iiot/edge-computing/margo/edge-interoperability`.
- **Honesty:** NOT Margo-compliant yet — image build, hosted+signed package, and a conformance
  result are roadmap `⏳`. Every unconfirmed field marked `待核实`.

## [0.1.3] — 2026-07-02

### Fixed

- **MCP server identity**: `iaiops-energy-mcp` now runs its OWN
  `FastMCP("iaiops-energy")` instance (`iaiops_energy/mcp/_app.py`) with
  energy-specific instructions covering IEC 60870-5-104 / DNP3 / IEC 61850,
  read-first governance, and the no-control/operate stance — instead of reusing
  the base package's shared `FastMCP("iaiops")` instance, whose instructions
  described the base protocol surface (OPC-UA / Modbus / S7 …) and disclaimed
  the energy edition ("ships separately"). The base cross-protocol brain tools
  are mirrored onto the energy instance at registration time.
- **PEP 604 unions in FastMCP-reflected tool signatures**: all energy tool
  signatures converted from `X | None` to `typing.Optional[X]` (base-repo rule —
  the union crashes FastMCP's `issubclass` check on older mcp/pydantic).
  Matching ruff `per-file-ignores` (`UP007`, `UP045`) added for
  `iaiops_energy/mcp/**` so the linter does not revert it.
- **Install hints**: tool-module docstrings now point at this package's extras
  (`pip install iaiops-energy[iec104]` / `[dnp3]` / `[iec61850]`) instead of the
  base's `iaiops[...]` extras, which were removed from the base in 0.8.0.
- **server.json metadata**: title corrected to "Industrial-AIOps Energy" and
  `environmentVariables` documented for the server's config surface
  (`IAIOPS_CONFIG`, `IAIOPS_MASTER_PASSWORD`).

### Added

- **Edition skill** (`skills/iaiops-energy/SKILL.md`): agent-facing routing +
  usage guide for the energy server — trigger-rich description (IEC-104 / DNP3 /
  IEC 61850 MMS / substation / RTU / IED / 遥测遥信; GOOSE/SV explicitly out of
  scope), the 8 monitor-only protocol tools, mounted base-brain note, honest
  support-version matrix (lib pins + 待核实 status), doctor-first workflow, and
  a redirect of factory/building/process protocols to the base `iaiops` server;
  anti-drift test `tests/test_skill_sync.py` pins the skill to the registered
  tool surface and to pyproject's protocol-lib pins.
- **Startup governance assertion**: the server refuses to start if any
  registered tool callable lacks the `_is_governed_tool` harness marker
  (defense-in-depth so a future unguarded tool cannot ship).
- **Protocol-consistency contract tests** (`tests/test_protocol_consistency.py`,
  ported from the base repo's pattern): every registered energy tool must carry
  the governance marker, start its docstring with a `[READ]`-style risk tag,
  document an `Args:` section, and return errors in the canonical
  `{error, hint}` shape; plus server-identity assertions.
- This `CHANGELOG.md`.

## [0.1.2] - 2026-07-01

### Added

- CI quality gate (mirrors the base repo): `pytest` (25 mock-based unit tests) +
  `ruff` + `bandit` (0 Medium+).
- `EnergyTarget` — extends the base `TargetConfig` with energy telecontrol
  addressing (IEC-104 ASDU `common_address`, DNP3 `master_address`); the energy
  protocols and default ports (2404 / 20000 / 102) register with the base config
  on import.
- Live integration tests: `tests/test_dnp3_live.py` (real `opendnp3` outstation)
  and `tests/test_iec61850_live.py` + `tests/iec61850_server_harness.py` (real
  in-process `libiec61850` MMS server); both skip cleanly when the binding is
  absent.

### Changed

- **DNP3 promoted to verified (monitor path)** against a real `opendnp3`
  outstation: real `ISOEHandler.Process` harvesting via `ForeachItem`, integrity
  poll via `ScanClasses(ClassField.AllClasses())`, `DefaultMasterApplication`
  from `asiodnp3`, log handler + held listener references (callback lifetime),
  bounded `shutdown()`, and channel `OnStateChange`-backed `is_online()`.
- **IEC 61850 promoted to verified (monitor path)** against a real in-process
  `libiec61850` MMS server: `[payload, IedClientError]` return-shape decoding,
  `LinkedList` walking, level-dispatched directory browsing (LD/LN/DO), MMS-type-
  aware value decoding, `MMS_DATA_ACCESS_ERROR` surfacing, and C-resource frees.
- IEC-104 remains **preview (待核实)** — mock-covered, not yet live-verified.
