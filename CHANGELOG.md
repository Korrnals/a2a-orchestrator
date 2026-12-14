# Changelog

All notable changes to a2a-cli are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/),
adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.2.0] - 2026-12-14

### Changed
- Migrated the MCP layer from mcp SDK 1.x to 2.x: dependency pin
  `mcp>=1.0,<2` → `mcp>=2.0,<3`; the server now runs on the 2.x
  `MCPServer` high-level API (`mcp.server.mcpserver`) — the 1.x
  `FastMCP` module (`mcp.server.fastmcp`) was removed in 2.x, which
  broke the server at import time on 2.x environments. Behavior is
  preserved: 11 tools, sync tool handlers, stdio transport, error
  semantics unchanged.
- `serverInfo.version` now tracks the installed package metadata
  (1.x `FastMCP` reported the SDK's own version; 2.x reports an empty
  string for unversioned servers) with an honest cold-clone fallback.

### Added
- `tests/test_mcp_compat.py` — SDK drift guard (8 tests): installed SDK
  resolves to major 2, `mcp.server.fastmcp` stays gone, `MCPServer`
  import path alive, clean module import, all 11 tools registered,
  `call_tool` returns `CallToolResult`, serverInfo name/version track
  the package (port of the jira-tempo-mcp 0.9.0 compat-guard pattern).

### Fixed
- fix(build): remove duplicate schemas force-include (blocked wheel builds)
- Per-tenant JSONL persistence: non-default tenants store messages in `~/.a2a/<tenant_id>-messages.jsonl` (default tenant keeps the shared path), so A2A messages survive an MCP server restart instead of being lost

## [1.1.1] - 2026-12-08

### Fixed
- `scripts/install.sh`: the MCP record goes to the supported user-level contour — `~/.copilot/mcp-config.json` (`{"mcpServers": {...}}`; VS Code 1.107 marks the legacy user-level `~/.config/Code/User/mcp.json` partially supported / unsupported). The file is created when absent, foreign servers are merged, the entry shape is unchanged (`type: stdio`, command, args). vscode-box fallback kept in the original spirit: when the local contour file is absent and the vscode-box home has `.copilot`, the record lands there (where VS Code actually reads it); the new `-d` guard also stops the old fallback from creating the hardcoded distrobox path on foreign machines. The legacy `mcp.json` is neither read nor migrated — existing records stay untouched (migration is a separate machine task)
- `scripts/install.sh`: skip-if-plugin-carrier — a VS Code agent-plugin carrier (`~/.vscode/agent-plugins/*/*/plugins/a2a-orchestrator/` with at least one version subdirectory, checked in both the local and the vscode-box home) ships its own MCP wiring, so the user-level record is skipped with `[i] MCP-носитель уже несётся плагином (<owner>/<repo>) — user-запись пропущена`
- `scripts/uninstall.sh`: removes the record from the Copilot contour (local + vscode-box homes) and still cleans the legacy user-level `mcp.json`; also fixed the pre-existing key mismatch — the grep looked for `"a2a-cli"` while the written key is `"a2a-orchestrator"`, so the removal branch could never fire
- `pyproject.toml`: `mcp` pinned to `>=1.0,<2` — the code uses the v1 API (`mcp.server.fastmcp`), and with mcp 2.x the package fails at import time (FastMCP renamed to MCPServer in 2.x; a fresh venv resolved 2.3.0 and the suite produced 91 import errors, 278 passed with a 1.x resolution — verified mcp 1.30.0 installs from the updated declaration)
- README (EN + RU): launcher name corrected to `~/.local/bin/a2a-cli` (matches `install.sh` and the `a2a-cli` console script), MCP contour lines updated, version badge 0.9.0 → 1.1.1, stale tests badge 241 → 278 (verified: `pytest -q`, 278 passed)

## [1.0.0] - 2026-06-24

### Changed
- Project restructured: `a2a_orchestrator/` → `src/a2a_orchestrator/` (standard Python src layout)
- README rewritten: 900 lines → 84 lines (EN) + 85 lines (RU), content moved to `docs/`
- Created `docs/` directory: 30 files (14 EN + 14 RU + index + SVG banner)
- Created SVG banner: `docs/assets/a2a-banner.svg`

### Fixed (Security)
- H1: Path traversal via tenant_id — regex validation before path operations
- H2: Non-constant-time API key comparison — `secrets.compare_digest()`
- H3: Non-constant-time WS auth token — `secrets.compare_digest()`
- H4: Cross-tenant Mnemos access — tenant-prefixed session_id in Mnemos calls
- M1: WebSocket tenant isolation — composite key `tenant_id:session_id`
- M2: JSONL file permissions — `0o600` on creation
- M3: Challenge replay window — consumed immediately after signature verification
- L1: Security headers — X-Content-Type-Options, X-Frame-Options, Referrer-Policy
- L2: JSONL log rotation — 50 MiB default, configurable
- L3: Challenge rate limiting — per-agent, 2 per 5s

### Added
- 37 new security tests (278 total)
- Language switcher in README (EN ↔ RU)
- Professional SVG banner



## [0.9.0] - 2026-06-24

### Added
- `create_saga` MCP tool — create sagas for long-lived dialog state (was internal only)
- 11 new tests for loop detection, registration race, target depth cap, metrics codes

### Fixed
- Schema: allow directory prefix in `agent_file` pattern (e.g. `agents/foo.agent.md`)
- M1: `_registration_services` cache race condition — added thread-safe double-checked locking
- M2: `check_depth` now enforces target's `max_chain_depth`, not just sender's
- M3: Missing rejection codes (`R6_SIGNATURE_INVALID`, `SAGA_NOT_FOUND`, `SAGA_BUDGET_EXHAUSTED`) in metrics initial dict
- L1: Documented that `A2A_SCHEMA_VERSION` (0.7.0) ≠ package version (intentional)
- L2: Removed dead code `R5_DESTRUCTIVE_PENDING` constant
- L3: `load_context` turn_id fallback no longer returns wrong message — returns `{ok: False}` instead
- L4: `conftest.py` agent_file pattern aligned with embedded schema (directory prefix)

### Changed
- 241 tests (was 230), ruff clean, mypy clean (20 files)
- Code review: 0 critical, 0 high, 3 medium, 4 low — all fixed



### Added
- Project renamed from `gcw-orchestrator` to `a2a-cli`
- MIT License
- `.gitignore`, `CONTRIBUTING.md`, `CHANGELOG.md`

### Changed
- Package name: `gcw_orchestrator` → `a2a_orchestrator` (pending)

## [0.1.0] - 2026-06-24

### Added
- MCP server with `send_a2a` tool
- 5 routing checks (R1 whitelist, R2 loop, R3 depth, R4 budget, R5 destructive)
- Agent Card registry (loads `a2a/agents/*.json`)
- Per-session chain/depth/budget state (LRU, thread-safe)
- Mnemos REST client (5 endpoints, retry/backoff)
- JSONL file fallback (Mnemos unavailable → local persistence)
- JSON-schema validation for Agent Cards and A2A messages
- 80 unit + e2e tests
- `pyproject.toml` (hatchling build backend)
