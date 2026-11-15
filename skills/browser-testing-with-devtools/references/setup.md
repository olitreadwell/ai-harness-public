# Chrome DevTools MCP setup

## Codex

Do not add a Chrome server to the global `~/.codex/config.toml`. Use the
one-server browser profile instead: `codex --profile browser`. The configurator
is `~/.agents/scripts/configure-codex-browser-mcp.py`.

## Installation

Add the following to your project's `.mcp.json` or Claude Code settings:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest", "--isolated"]
    }
  }
}
```

For a session that has to reach the user's signed-in browser, point the entry at
the launcher instead, so the CDP rung is tried before the remote debugging one:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "/bin/sh",
      "args": ["-c", "exec $HOME/.codex/bin/chrome-devtools-mcp-ladder.sh"]
    }
  }
}
```

`-y` skips the npx install confirmation. By default the server launches Chrome
with its own dedicated profile (under `~/.cache/chrome-devtools-mcp/`), separate
from your personal browser. `--isolated` goes one step further and uses a
temporary profile that is wiped when the browser closes. This is the right setup
for most testing.

There is also `--autoConnect` (Chrome 144+, requires enabling remote debugging
via `chrome://inspect/#remote-debugging`), which attaches the agent to your
**running** Chrome instead. Only use it when the test genuinely needs your
logged-in state. See Profile Isolation under Security Boundaries first.

## Available tools

Chrome DevTools MCP provides these capabilities:

| Tool | What It Does | When to Use |
|------|-------------|-------------|
| **Screenshot** | Captures the current page state | Visual verification, before/after comparisons |
| **DOM Inspection** | Reads the live DOM tree | Verify component rendering, check structure |
| **Console Logs** | Retrieves console output (log, warn, error) | Diagnose errors, verify logging |
| **Network Monitor** | Captures network requests and responses | Verify API calls, check payloads |
| **Performance Trace** | Records performance timing data | Profile load time, identify bottlenecks |
| **Element Styles** | Reads computed styles for elements | Debug CSS issues, verify styling |
| **Accessibility Tree** | Reads the accessibility tree | Verify screen reader experience |
| **JavaScript Execution** | Runs JavaScript in the page context | Read-only state inspection and debugging (see Security Boundaries) |
