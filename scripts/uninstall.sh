#!/usr/bin/env bash
# scripts/uninstall.sh — remove a2a-cli
set -euo pipefail

VENV_PATH="${HOME}/.a2a-orchestrator/venv"
LOCAL_BIN="${HOME}/.local/bin"

echo "Removing a2a-orchestrator..."

# Remove venv
if [[ -d "$VENV_PATH" ]]; then
  rm -rf "$VENV_PATH"
  echo "Removed venv: $VENV_PATH"
fi

# Remove launcher
if [[ -f "$LOCAL_BIN/a2a-cli" ]]; then
  rm -f "$LOCAL_BIN/a2a-cli"
  echo "Removed launcher: $LOCAL_BIN/a2a-cli"
fi

# Remove from user MCP configs: the supported Copilot contour first
# (local home + vscode-box home), then the legacy VS Code user-level
# mcp.json (records written by installers <= 1.1.0). A2A_VBOX_HOME
# overrides the hardcoded vscode-box default (sandboxed testing).
VBOX_HOME="${A2A_VBOX_HOME:-/var/home/abyss/.distrobox/vscode-box/home}"
for MCP_FILE in "$HOME/.copilot/mcp-config.json" \
                "$VBOX_HOME/.copilot/mcp-config.json" \
                "$HOME/.config/Code/User/mcp.json"; do
  if [[ -f "$MCP_FILE" ]] && grep -q '"a2a-orchestrator"' "$MCP_FILE"; then
    python3 -c "
import json
p = '$MCP_FILE'
d = json.load(open(p))
root = 'mcpServers' if 'mcpServers' in d else 'servers'
d.get(root, {}).pop('a2a-orchestrator', None)
json.dump(d, open(p,'w'), indent=2); open(p,'a').write('\n')
print(f'Removed a2a-cli from {p}')
"
  fi
done

echo "✅ a2a-cli uninstalled!"
