<!-- markdownlint-disable MD041 MD033 -->
<p align="center">
  <img src="docs/assets/a2a-banner.svg" alt="a2a-cli" width="100%">
</p>

<h1 align="center">a2a-orchestrator</h1>

<p align="center">
  <strong>Agent-to-Agent routing MCP server</strong><br>
  <em>Route tasks between AI agents with loop, budget, and signature controls</em>
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11+-blue.svg" alt="Python"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.1.1-blue.svg" alt="Version"></a>
  <a href="tests/"><img src="https://img.shields.io/badge/tests-278%20passing-brightgreen.svg" alt="Tests"></a>
  <a href="https://docs.astral.sh/ruff/"><img src="https://img.shields.io/badge/code%20style-ruff-000000.svg" alt="Code style: ruff"></a>
</p>

<p align="center">
  <strong>🇬🇧 English</strong> · <a href="README.ru.md">🇷🇺 Русский</a>
</p>

<p align="center">
  <a href="docs/en/getting-started.md">Quick Start</a> ·
  <a href="docs/en/tools-reference.md">Tools</a> ·
  <a href="docs/en/architecture.md">Architecture</a> ·
  <a href="docs/en/configuration.md">Configuration</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

---

## Why?

In a typical multi-agent setup, when Agent A delegates to Agent B it
forwards the entire conversation transcript — costing **30–45×** the
tokens of a structured message. `a2a-cli` replaces transcript
forwarding with a structured handoff message and enforces security
boundaries (whitelist, loop prevention, depth/budget caps, signature
verification, destructive-action consent).

## Key features

| Feature | Detail |
| --- | --- |
| **11 MCP tools** | `send_a2a`, `create_saga`, `load_context`, `get_chain_status`, `get_metrics`, `get_saga_status`, `search_messages`, registration, `list_tenants` |
| **6 routing rules (R1–R6)** | Whitelist, loop, depth, budget, signature, destructive consent |
| **Saga pattern** | Multi-chain dialog state, per-saga budget of 6 calls |
| **Signed messages** | Ed25519 signatures, canonical JSON, R6 verification |
| **WebSocket streaming** | Real-time event broadcast on port 8788 |
| **REST API** | FastAPI wrapper on port 8789, 12 endpoints |
| **Multi-tenant** | Per-tenant isolation, `TenantManager` |
| **External agents** | Challenge-response registration with Ed25519 |
| **Search** | TF-style scoring with Mnemos→JSONL fallback |
| **241 tests** | Unit + e2e, all passing |

## Quick start

**One-liner install** (creates a venv, installs from GitHub, optionally
registers in the supported Copilot MCP contour
`~/.copilot/mcp-config.json`):

```bash
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/install.sh | bash
```

**Manual install** (development checkout):

```bash
git clone https://github.com/Korrnals/a2a-orchestrator.git
cd a2a-cli
pip install -e .
# Add to the Copilot MCP contour (~/.copilot/mcp-config.json)
# — see docs/en/getting-started.md
python3 -m a2a_orchestrator
```

<details>
<summary>Install options</summary>

```bash
# Specific version
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/install.sh | bash -s -- --version 1.0.0

# Auto-setup MCP integration (no prompt)
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/install.sh | bash -s -- --mcp

# No venv (install into system Python)
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/install.sh | bash -s -- --no-venv

# Custom venv path + use uv
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/install.sh | bash -s -- --venv ~/.my-venv --uv
```

The install script:

- Creates a venv at `~/.a2a-orchestrator/venv`
- Installs the package from GitHub
- Creates a launcher in `~/.local/bin/a2a-cli`
- Optionally registers in `~/.copilot/mcp-config.json` (skipped when a VS Code agent-plugin carrier already ships the server)

</details>

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/Korrnals/a2a-orchestrator/main/scripts/uninstall.sh | bash
```

Removes the venv, the launcher, and the MCP entries (`~/.copilot/mcp-config.json`
contour + the legacy user-level `mcp.json`).

## Documentation

- [Getting Started](docs/en/getting-started.md)
- [Tools Reference](docs/en/tools-reference.md)
- [Architecture](docs/en/architecture.md)
- [Routing Rules (R1–R6)](docs/en/routing-rules.md)
- [Configuration](docs/en/configuration.md)
- [CLI Reference](docs/en/cli-reference.md)
- [REST API](docs/en/rest-api.md)
- [Security](docs/en/security.md)
- [Testing](docs/en/testing.md)

Full documentation index: [docs/](docs/README.md)

## License

[MIT](LICENSE) — © 2026 a2a-cli contributors.

---

## 🛠 CI / Релизы — кластерный конвейер `release-pipeline`

Этот проект подключён к общему кластерному конвейеру релизов
([Korrnals/release-pipeline](https://github.com/Korrnals/release-pipeline),
K3s `abyss-ai-agent`, namespace `release-pipeline`). GitHub Actions не
используется (биллинг аккаунта заблокирован) — конвейер и есть штатный путь
релизов. Релизный артефакт подписывается трёхслойно: SHA256 → SBOM → cosign → GPG.

**Релиз новой версии:**
1. `VERSION` → релизный коммит (конвенция репо) → тег `vX.Y.Z` → push.
2. Обновить версию проекта в `projects[]` файла `~/.cache/release-pipeline-values.yaml` и применить:
   ```bash
   helm upgrade --install release-pipeline \
     ~/LABs/Projects/Project-Umbra/release-pipeline/chart/release-pipeline \
     --kube-context abyss-ai-agent -n release-pipeline \
     -f ~/.cache/release-pipeline-values.yaml
   ```
3. Наблюдение: `kubectl --context abyss-ai-agent -n release-pipeline get jobs`,
   логи: `kubectl ... logs -f job/release-<proj>-<ver>`.

Подробности (типы проектов, kaniko-контейнеры, teardown): README конвейера.
