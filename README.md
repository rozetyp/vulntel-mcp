<img src="logo.svg" alt="vulntel logo" width="64" align="left">

# vulntel: Free CVE, Exploit & Bug-Bounty Intelligence MCP Server

[![try it: no key needed](https://img.shields.io/badge/try_it-no_key_needed-2ea44f)](#30-second-quickstart) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![MCP Registry](https://img.shields.io/badge/MCP_Registry-com.vulntel%2Fmcp-5865F2)](https://registry.modelcontextprotocol.io/v0/servers?search=com.vulntel) [![Glama Connector](https://img.shields.io/badge/Glama-com.vulntel%2Fmcp-1f6feb)](https://glama.ai/mcp/connectors/com.vulntel/mcp) [![corpus: 450k CVEs](https://img.shields.io/badge/corpus-450k_CVEs,_daily-0f172a)](https://vulntel.com/tools)

**Free hosted vulnerability intelligence MCP server for security teams and bug-bounty hunters, built for AI agents (Claude Code, Cursor, Cline).** Your agent can ask whether an exact server build is really patched (distros backport fixes without changing the version), whether a CVE is exploited today, and, on a bounty program, which bug types have landed there and how similar bugs were found in **14k+ publicly disclosed HackerOne reports**. Underneath: **450k+ CVEs** (NVD, CISA KEV, FIRST EPSS, OSV/GHSA, CISA SSVC, Metasploit), **670k+ Debian, Ubuntu, and Alpine distro backport fix verdicts**, and **900+ active bug-bounty programs**, refreshed daily (`corpus_stats` returns today's exact counts).

- **Web tools (no MCP client needed):** [Server Banner & CVE Hallucination Checker](https://vulntel.com/check) · [Live Weaponized & KEV-Silent CVEs](https://vulntel.com/exploited) · [Weekly New in Bug Bounty Scope](https://vulntel.com/scope) · [924 Active Bug Bounty Programs](https://vulntel.com/scope/programs)
- **Full docs & empirical studies:** [vulntel.com](https://vulntel.com) · [TOOLS.md](TOOLS.md) · [API & MCP comparison](https://vulntel.com/vulnerability-intelligence-api-comparison)

---

## 30-Second Quickstart

**1. Claude Code (no API key required to try 9 tools, 200 calls/day per IP):**

```bash
claude mcp add --transport http vulntel https://mcp.vulntel.com/mcp
```

**2. Claude.ai:** **[Add to Claude](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=vulntel&connectorUrl=https%3A%2F%2Fmcp.vulntel.com%2Fmcp)** opens the connector dialog prefilled.

**3. Cursor / Cline / Windsurf / Claude Desktop (`mcpServers` JSON):**

```json
{
  "mcpServers": {
    "vulntel": {
      "type": "http",
      "url": "https://mcp.vulntel.com/mcp",
      "headers": { "Authorization": "Bearer YOUR_KEY" }
    }
  }
}
```
*(Omit `headers` to start keyless on 9 tools. Get a free personal key for all 13 tools at 60 calls/min at **[mcp.vulntel.com/signup](https://mcp.vulntel.com/signup)**.)*

**4. Local stdio / Docker bridge (for stdio-only MCP clients):**

```bash
python3 bridge.py                          # optional: VULNTEL_API_KEY=...
# or: docker build -t vulntel-mcp . && docker run -i --rm vulntel-mcp
```

---

## Why this, and not another NVD wrapper

| Capability | vulntel | Raw NVD/OSV wrapper MCPs | Vulners MCP | VulnCheck MCP | h1-brain |
|---|---|---|---|---|---|
| Hosting & trial | Hosted, 9 tools keyless | Local, or hosted keyless (e.g. cve.now) | Hosted ($0 tier = 100/mo) | Local (token required) | Local + H1 token |
| Exploit priority | KEV + EPSS + SSVC + Metasploit | Raw CVSS only | CVSS + Pro exploit | First-party KEV + exploits | N/A (reports only) |
| Hallucinated CVE check | `verify_cve_claim` per assertion | No | No | No | No |
| Banner distro backports | Debian, Ubuntu, Alpine (680k rows), hosted | Mostly upstream CPE; a few local tools add distro data | Linux pkg lists only | Upstream + advisories | N/A |
| Disclosed bounty mechanics | 14k+ H1 reports + `tried=` loop | No | No | No | 3,600+ + your private H1 |

## Catch Hallucinated CVEs (`verify_cve_claim`)

AI agents invent CVE IDs and misstate versions, severity, and exploitation status. `verify_cve_claim` checks every claim against NVD, OSV, GHSA, CISA KEV, and distro trackers (live output, trimmed):

```text
verify_cve_claim("CVE-2025-99999")
  -> exists: false    "No record in NVD / OSV / GHSA. Likely hallucinated or not-yet-published."

verify_cve_claim("CVE-2021-44228", product="Apache Struts", severity="medium", exploited=false)
  refuted  "not exploited"          ->  in CISA KEV (added 2021-12-10)
  refuted  "severity medium"        ->  actual CVSS 10.0, P1
  refuted  "affects Apache Struts"  ->  no product matching "Apache Struts"
```

## Debian, Ubuntu & Alpine Backport Verdicts from Server Banners

Distros backport security fixes without bumping the upstream version, so raw NVD lookups call patched Linux servers vulnerable. Paste a banner verbatim into `check_technology` or [vulntel.com/check](https://vulntel.com/check):

```text
check_technology("OpenSSH_9.2p1 Debian-2+deb12u3")
  -> distro_fix (Debian 12): CVE-2024-6387 (regreSSHion) FIXED in 1:9.2p1-2+deb12u3 (DSA-5724-1)
  -> still_affected:         CVE-2025-26465              fixed only in 1:9.2p1-2+deb12u5
```

## Exploitation-First CVE Priority (SSVC, CISA KEV & EPSS)

`check_technology`, `hunt_plan`, and `enrich_cve` fuse NVD, CISA KEV, FIRST EPSS, CISA SSVC, and Metasploit modules into P1 to P4 priority, and resolve ~2,100 vendor-qualified product aliases cleanly without silent false zeros:

```text
hunt_plan(["craftcms 4.4", "nginx", "keycloak"])
  #1  craftcms 4.4    97 CVEs, 12 high-risk (CWE-94 code injection x7, 2 exploited)
      dig here: P1 KEV EPSS 99.8  CVE-2025-32432  unauthenticated RCE (CVSS 10)  4.4 AFFECTED, fixed in 4.14.15
  #2  nginx           HTTP/2 Rapid Reset CVE-2023-44487 (KEV)
  #3  keycloak        recurring_loci CWE-287 auth x12

enrich_cve("CVE-2024-3400")   PAN-OS GlobalProtect
  P1  KEV  CVSS 10.0  EPSS 99.95    SSVC exploitation=active, automatable=yes, technical_impact=total
  Metasploit: exploit/linux/http/panos_telemetry_cmd_exec  |  Public PoC: 44 repos
```

## 14k+ Disclosed Bug-Bounty Attack Mechanics

From 14k+ disclosed HackerOne reports (10k+ distilled into product-agnostic `source -> sink -> trigger -> preconditions` cards), vulntel transfers attack mechanics across products:

- `find_attack_approaches(query, tried=...)`: pass the bug classes you already tested in `tried=` so the loop ranks non-obvious techniques instead of repeating IDOR/XSS.
- `find_continuations(position)`: matches your mid-hunt attacker position to concrete `UNVERIFIED` next steps with a `decisive_check`.
- `program_outcome_prior("hackerone:gitlab")`: empirical bug-class distribution and lift over the global HackerOne baseline.
- `assist_submission(finding)`: grounded precedent brief with `citations_grounded` guard.
- `search_vulns(cve_id=...)` / `search_vulns(query=...)` / `search_vulns(days=7)`: semantic mechanism-siblings across products (Log4Shell JNDI -> Apache Karaf, Flume) or newly exploited CVEs.

## Fresh Bug-Bounty Scope Without Re-Add Noise

`new_in_scope` (also published weekly at [vulntel.com/scope](https://vulntel.com/scope) and per program at [vulntel.com/scope/programs](https://vulntel.com/scope/programs)) tracks 924 active programs across HackerOne, Bugcrowd, Intigriti, and YesWeHack, filtering re-added and renamed assets against scope history back to 2018 and joining cached stacks (`observe`) plus repository advisories.

## Pair with Burp MCP, Caido, Strix or Shannon

Use an execution MCP (PortSwigger Burp MCP, Caido) or autonomous pentest harness (Strix, Shannon, PentAGI) to touch targets, and connect **vulntel** as the intelligence and fact-check layer so the agent prioritizes real exploitability, avoids distro-backport false positives, and never submits hallucinated CVEs.

### Force your agent to reach for it: it won't on its own

Left alone, an agent answers from training data. Paste this operating loop into your `CLAUDE.md`, Cursor rules, or system prompt:

```text
You have the vulntel MCP. Your own CVE knowledge is a guess to be verified: prefer the corpus.
Operating loop, in order:
1. Choosing / scoping a bounty program -> new_in_scope and program_outcome_prior.
2. Live host -> observe (poll until status="ready"). Mine endpoints[], recurring_loci, and affected[].
3. Product + version or server banner -> check_technology / hunt_plan (checks Debian/Ubuntu/Alpine backports).
4. Before asserting ANY CVE / "affects X" / "severity Y" / "exploited" -> verify_cve_claim. Never cite from memory.
5. Feasibility of one CVE -> enrich_cve; find copied vulnerable code -> search_public_code.
6. Hunting a class -> find_attack_approaches with a growing tried=[] list; run on target.
7. Stuck mid-hunt -> find_continuations(position) for next steps + decisive_check.
8. Submitting -> assist_submission; before trusting "nothing found" -> corpus_stats.
```

## Prompts (slash commands) and all 13 tools

Four built-in MCP prompts sequence the tools (`/vulntel:hunt`, `/vulntel:check-banner`, `/vulntel:triage-cve`, `/vulntel:new-scope`). Speaks MCP protocol `2025-11-25` over Streamable HTTP.

| Tool | Auth | Returns |
|---|---|---|
| `check_technology` | Keyless | Ranked CVEs (NVD + OSV) + Debian/Ubuntu/Alpine banner backport verdicts |
| `hunt_plan` | Keyless | Stack dig-order + recurring CWE loci |
| `enrich_cve` | Keyless | CVSS, KEV, EPSS, SSVC, Metasploit + live PoC repos |
| `verify_cve_claim` | Keyless | Per-assertion `supported` / `refuted` / `unverifiable` + evidence |
| `search_vulns` | Keyless | Semantic + keyword search, mechanism-siblings, or recent KEV/high-EPSS window |
| `corpus_stats` | Keyless | Live corpus counts and freshness age |
| `find_attack_approaches` | Keyless | Transferable H1 attack mechanics with `tried=` novelty loop |
| `find_continuations` | Keyless | Next moves from your attacker position + `decisive_check` |
| `program_outcome_prior` | Keyless | Empirical disclosed bug-class distribution + lift per H1 program |
| `observe` | Free key | Live JS-bundle backend recovery + endpoints + corpus join |
| `new_in_scope` | Free key | Fresh scope additions (re-adds/renames filtered) + stacks + repo advisories |
| `search_public_code` | Free key | Exact code string search across public repositories |
| `assist_submission` | Free key | Grounded submission brief + `citations_grounded` check |

Full argument reference and live examples: **[TOOLS.md](TOOLS.md)**. Companion MIT-licensed **[bug-bounty-hunting skill & playbook](bug-bounty-hunting/)**.

---

## Get a free key & terms

- **Free key (60 calls/min, all 13 tools):** **[mcp.vulntel.com/signup](https://mcp.vulntel.com/signup)** or email [support@vulntel.com](mailto:support@vulntel.com?subject=vulntel%20key).
- **Authorized defensive research and bug-bounty testing only.** MIT licensed ([LICENSE](LICENSE)); hosted service governed by [vulntel.com/terms](https://vulntel.com/terms) and [vulntel.com/data-handling](https://vulntel.com/data-handling).
