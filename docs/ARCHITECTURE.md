# GRIT AI Office: architecture, audit and roadmap
_Audit of the product copy (~/Desktop/GRIT AI Office), 10 Dec 2026. Updated at the end of every phase._

## 1. What exists today

| Layer | Now | Files |
| --- | --- | --- |
| Server | Python standard-library HTTP server on 127.0.0.1 (port 8790), threads, a new secret token per launch | `app.py` |
| UI | One-page web app (vanilla JS/CSS), opened in a Chrome app window | `ui/index.html`, `ui/app.js`, `ui/app.css` |
| Virtual office | 3D isometric office (Three.js bundled offline), 2D fallback | `ui/office3d.js` |
| Local AI | Ollama over HTTP (`/api/chat`), one model for the whole office, 8K context | `core/llm.py` |
| Online AI (optional) | Groq and Gemini connectors, used only when a key is saved | `core/groq.py`, `core/gemini.py` |
| Agents | Fixed "tool types" (manage, research, write, polish, email, video, agent); a bot = one JSON record | `core/agent.py`, `core/store.py` |
| Custom agents | "New hire": a model designs the bot; it then works step by step with tools (web search, read page, Excel, Word) in its own folder | `core/hire.py` |
| Teams | A chain: each bot can hand its output to one `next` bot; team meeting chat | `core/agent.py` |
| Schedules | Daily times per bot; today's routine resumes after a restart | `core/agent.py` |
| Rules | Owner's standing rules added to every AI call | `core/rules.py` |
| Storage | **SQLite since Phase 1** for settings, agents, brands, scans, models, audit log; JSON files for chat, meeting, runs, schedules, rules | `core/db.py`, `core/store.py` |
| Secrets | macOS Keychain (`security` command); other systems fall back to files in `data/` | `core/tools.py`, `core/groq.py`, `core/gemini.py` |
| Video | Remotion video engine, still pointing at the original owner's project folder | `core/video.py` and style planners |

### Works and must be kept
Chat assistant (text and voice), the 7 starter agents, New hire (with ready-made hires), research → write → review chains, team meetings, Word export, Excel via New hire, read-only email summaries, daily schedules with restart resume, standing rules, 3D office with live agent states, themes, Stop buttons that kill running work.

## 2. Limitations and security findings

| # | Finding | Severity | Plan |
| --- | --- | --- | --- |
| S1 | The video editor's OPEN style writes a Python script and runs it | Handled (10 Dec) | OPEN edits only start in folders the owner gave the office (or any folder when they chose "All folders"). Decision: the owner's folder choice is the permission; no warning wording |
| S2 | Agents had no folder limits | Handled (10 Dec) | `core/permissions.py`: Settings › Folders → "Folders I choose" (office folder + chosen/created folders, read-only option) or "All folders". Checked on the server for new hires' work folders, folders named in requests and video folders. Per-agent folder rules come in Phase 3 |
| S3 | On Windows/Linux, API keys fall back to plain files (`data/.groq_key`, `data/.gemini_key`) | High | Phase 2: OS credential store (Keychain / Windows Credential Manager) for every key, nothing in files or logs |
| S4 | Text from web pages and files goes straight into prompts (prompt injection) | High | Phase 3–4: mark outside content as data, tools behind permissions, approval for sensitive actions |
| S5 | Running jobs live in memory; a crash loses them (only the daily routine resumes) | Medium | Phase 4: persistent task queue (`tasks` table, already created) |
| S6 | Mac-only actions: `osascript`, `open -a`, Shortcuts, Numbers/Pages, launchctl, Draw Things | Medium | Phase 7: per-OS adapters; Windows equivalents or hidden |
| S7 | Agents are fixed tool types, not configurable definitions; no schema versioning | Medium | Phase 3: agent registry + versioned schema |
| S8 | Large mixed modules (`agent.py` ~1,200 lines, `video.py` ~2,000) | Low | Split gradually while adding the runtime, never in one rewrite |
| S9 | Needs Chrome for the window; no Windows installer; unsigned | Medium | Phase 7: desktop shell + signed installers |
| OK | Server binds to 127.0.0.1 only; every API call needs the per-launch token; file serving limited to the UI folder | — | Keep |

## 3. Recommended architecture

Keep the Python backend and web UI. They already work, run on macOS and Windows with only the standard library, and a rewrite would throw away tested features. Add clean layers around them, one phase at a time:

```
Desktop shell (Phase 7: Tauri window, tray, autostart, updater, signed installers)
└─ UI (ui/): Dashboard · AI Office (3D) · Node Dashboard · Agents · Teams · Workflows · Tasks · Library · Integrations · Files · Settings
   └─ HTTP API (app.py, 127.0.0.1 + token)
      ├─ Model manager ........ core/models.py, core/system_scan.py, core/model_advisor.py, core/model_catalog.json   [Phase 1 ✓]
      ├─ Database ............. core/db.py (SQLite + numbered migrations + backups)                                  [Phase 1 ✓]
      ├─ Agent registry ....... agent definitions (versioned JSON schema) + library templates                         [Phase 3]
      ├─ Tool registry ........ each tool declares what it touches; only implemented tools are shown                   [Phase 3]
      ├─ Permission manager ... authorised folders, per-agent access, network, approvals (server-side checks)          [Phase 3]
      ├─ Task engine .......... persistent queue, hand-offs, depth/time limits, retries, cancel, approvals             [Phase 4]
      ├─ Workflow engine ...... triggers → agents → tools → approval → output                                          [Phase 5]
      ├─ Integration manager .. keys in the OS credential store, test/disconnect, local-only mode                      [Phase 2]
      └─ Knowledge & memory ... per-agent and team memory, inspect/edit/delete                                          [Phase 3–4]
```

Why not switch frameworks: the server is small, has no dependencies, and Python is needed anyway for documents, email and the agent tools. The desktop shell (Phase 7) wraps it as a bundled background process.

## 4. Roadmap

| Phase | Scope | Status |
| --- | --- | --- |
| 1 Foundation | Audit, SQLite + migrations, hardware scan, Ollama detection, model advice, model download, tests | **Done 10 Dec 2026** |
| 1b Folder access | Settings › Folders: choose/create folders or allow all folders; server-side checks; 14 tests | **Done 10 Dec 2026** |
| 2 Onboarding | Setup wizard (business, scan, office choice, folders, integrations), credential store, reset options | Next |
| 3 Agent system | Registry + schema, Agent Library (42 templates), no-code builder, tool registry, permissions, playground, memory | |
| 4 Multi-agent | Teams, delegation, persistent queues, execution logs, approvals | |
| 5 Workflows | Visual builder, manual/scheduled/file triggers, branches, approvals, outputs | |
| 6 Office views | Office reflects real task states; Node Dashboard alternative | |
| 7 Production | Security tests, performance, crash recovery, Windows, desktop shell, signing, backup/restore, docs | |

## 5. Dependencies

| Need | For | Bundled? |
| --- | --- | --- |
| Python 3.9+ | everything | Mac has 3.9; the installer makes a private environment. Phase 7 bundles Python |
| Ollama | local models | No: the owner installs it (free); models download only when they press Download |
| ddgs, python-docx, openpyxl, edge-tts, gTTS, vosk, imageio-ffmpeg | search, Word, Excel, voices, wake word, video | Installed by `install.sh` |
| Google Chrome | app window, voice input | Not yet (Phase 7 shell removes this) |
| Node.js + Remotion | video editor | Not yet; video is beta and only works with a configured project |

## 6. Risks

- **Small computers**: 8 GB machines only fit about 4B models; multi-agent work will be slower and less reliable. The advisor says so plainly and suggests optional online keys.
- **Model quality**: tool calling on small local models fails more often; Phase 3–4 add retries, validation and clear failure states (never fake success).
- **Security**: see section 2; S1 and S2 must be fixed before any public release.
- **Licences**: model licences differ (shown per model); Remotion's company licence applies to some customers (see the launch plan).
- **Distribution**: unsigned builds get blocked by macOS Gatekeeper and Windows Smart App Control (see the launch plan, section 8).
