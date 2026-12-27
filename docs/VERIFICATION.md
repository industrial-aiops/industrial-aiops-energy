# Compatibility verification

## 2026-12-27 — published iaiops 0.37.0

Energy source version 0.2.1, Python 3.12.5, macOS arm64. A new temporary
environment installed this checkout and the published PyPI iaiops 0.37.0 wheel.
The base import resolves inside that environment, not a sibling source checkout;
its installed metadata has no direct-URL source override. `uv sync --locked
--extra dev` then reproduced the updated development lock. Only the iaiops
package version/artifact entries changed in that lock (0.34.0 → 0.37.0).

- Locked-environment `pytest -q -rs`: **100 passed, 3 skipped**.
- Ruff check / format check: passed (41 files); Bandit Medium+: zero findings.
- Same checkout against the existing 0.34.1 environment: 100 passed, 3 skipped;
  that original environment was not upgraded.
- MCP registration with 0.37.0: **82 tools, 77 read-only, 0 destructive**. Counts
  depend on the mounted base; the historical 0.31.0 count below is not current.

The new fixture regression first failed before file access because the imported
configuration root still pointed outside the temporary home. The fixture now
redirects configuration paths, encrypted-store paths and cache as well as the
governance home. A synthetic store set/reopen round trip passes. No operator
configuration, production secret or customer endpoint is used. Runtime connector
code, package version and dependency floor are unchanged.

The skipped local tests need pydnp3, c104 and pyiec61850. Linux CI pins the same
published base and retains its no-skip check for all three library loopbacks;
its outcome is recorded on the maintenance PR. Local/API compatibility is not
physical RTU/IED validation, certification or a new package release.

Reproduce local/API checks (native extras are intentionally separate):

```sh
uv sync --locked --extra dev
uv run --no-sync pytest -q -rs
uv run --no-sync ruff check iaiops_energy tests
uv run --no-sync ruff format --check iaiops_energy tests
uv run --no-sync bandit -q -r iaiops_energy --severity-level medium
```

## 2026-11-14 — iaiops 0.34.0

Energy package 0.2.0 on macOS, Python 3.12, against the published iaiops 0.34.0:

- `pytest -q -rs`: 99 passed, 3 skipped.
- Ruff check and format check: passed (40 files formatted).
- Bandit Medium+: zero findings.
- Development lock updated from iaiops 0.33.0 to 0.34.0.

The skipped tests require pydnp3, c104 and pyiec61850; native protocol libraries
were not installed in this Mac environment. This run verifies unit/API contracts,
not native-library interoperability or physical RTU/IED behavior. The existing
Linux CI performs the three library loopback tests separately. No real hardware
validation or new Energy release is claimed.
