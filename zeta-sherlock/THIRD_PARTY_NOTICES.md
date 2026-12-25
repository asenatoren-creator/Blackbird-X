# Third-party components

## osint-toolbox-mcp v1.1.1 — MIT License

Vendored in full into `osint_toolbox_mcp/` (all 11 modules, release v1.1.1)
from https://github.com/renkagod/osint-toolbox-mcp

- Copyright (c) 2026 renkagod
- Copyright (c) 2025 OSINT Tools MCP Server Contributors
- License text: `licenses/osint-toolbox-mcp-LICENSE.txt`

Integration notes: the package has zero dependencies (Python standard
library only). Its built-in network lookups (WHOIS/RDAP, DNS-over-HTTPS,
crt.sh certificate transparency, Wayback Machine) are wired into the
app's domain search via `zeta_graph/sources.py` wrappers
(`toolbox_dns`, `toolbox_whois`, `toolbox_crtsh`, `toolbox_wayback`).
The 12 external CLI tools (Sherlock, Holehe, SpiderFoot, GHunt, Maigret,
theHarvester, Blackbird, PhoneInfoga, ExifTool, Subfinder, dnstwist,
dnsrecon) and the MCP server/installer modules are included as code and
shown in the in-app catalogue; their binaries cannot run on Android.
