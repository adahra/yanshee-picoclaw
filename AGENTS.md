# Repository Guidelines

## Project Overview

**Yanshee Robot Control System** — Three-component stack controlling UBTECH Yanshee robot via local REST API:

1. **MCP Server** (`yanshee_mcp.py`) — JSON-RPC 2.0 over stdio, exposes 13 robot tools to LLM agents
2. **Voice Bridge** (`oapi.py`) — Wake-word → STT (Google `id-ID`) → picoclaw agent → TTS (espeak-ng), with LED feedback and battery monitoring
3. **CLI Wrapper** (`yanshee_cli.py`) — Direct function calls to `yanshee_mcp` for manual/scripted use

All code is Python 3.10+, single-file modules, no build system, no tests, no CI.

---

## Architecture & Data Flow

```
┌─────────────┐     stdio      ┌──────────────────┐
│ LLM Agent   │◄──────────────►│ yanshee_mcp.py   │
│ (MCP client)│  JSON-RPC 2.0  │ (MCP Server)     │
└─────────────┘                └────────┬─────────┘
                                        │ imports
                                        ▼
                         ┌─────────────────────────────┐
                         │ YanAPI (UBTECH SDK)         │
                         │ REST → http://YANSHEE_IP    │
                         └─────────────────────────────┘

┌─────────────┐           ┌──────────────────┐
│ Microphone  │──────────►│ oapi.py          │
│ (portaudio) │  wake-word│ (Voice Bridge)   │
└─────────────┘           │  - listen loop   │
                          │  - STT (id-ID)   │
                          │  - picoclaw CLI  │
                          │  - TTS fallback  │
                          │  - LED state     │
                          └────────┬─────────┘
                                   │ imports ucapkan_gtts, AUDIO_LOCK_FILE
                                   ▼
                          ┌──────────────────┐
                          │ yanshee_mcp.py   │
                          │ (shared TTS lock)│
                          └──────────────────┘
```

**Import chain**: `oapi.py → yanshee_mcp`, `yanshee_cli.py → yanshee_mcp`

**Data flow**:
- MCP: LLM calls `tools/call` → server dispatches to `TOOLS_REGISTRY` → YanAPI → JSON string response
- Voice: wake word → STT → `picoclaw agent -m "<text>"` → clean output → token-based TTS fallback (if MCP didn't speak) → LED feedback
- CLI: `python3 yanshee_cli.py <tool> '<json>'` → direct function call → print JSON result

---

## Key Directories

| Path | Purpose |
|------|---------|
| `/` | Root: 3 entry points + docs + skills |
| `skills/` | 7 behavioral skills (`SKILL.md` each) loaded by picoclaw agent |
| `skills/espeak-tts/scripts/` | `speak.py` — eSpeak-NG wrapper for TTS notifications |
| `__pycache__/` | Bytecode artifacts (ignored) |

**No** `src/`, `tests/`, `scripts/`, `config/` directories — flat structure.

---

## Development Commands

| Action | Command |
|--------|---------|
| Run MCP Server | `python3 yanshee_mcp.py` |
| Run Voice Bridge | `python3 oapi.py` |
| CLI status | `python3 yanshee_cli.py status '{}'` |
| CLI volume | `python3 yanshee_cli.py volume '{"volume": 80}'` |
| CLI speak | `python3 yanshee_cli.py speak_id '{"text": "Halo"}'` |
| CLI walk | `python3 yanshee_cli.py walk '{"speed_v": 2, "steps": 4}'` |
| CLI vision | `python3 yanshee_cli.py vision '{"task": "face_quantity"}'` |
| List CLI tools | `python3 yanshee_cli.py` (no args) |

**No** build, test, lint, or format commands exist.

**Prerequisites** (install manually):
```bash
# System
apt install espeak-ng portaudio19-dev libportaudio2
# Python
pip install YanAPI gtts speechrecognition
# picoclaw CLI must be in PATH with API key configured
```

**Environment**:
```bash
export YANSHEE_IP=192.168.1.100  # default 127.0.0.1
# Optional .env file (not auto-loaded by code)
```

---

## Code Conventions & Common Patterns

### Language & Style
- **Indonesian**: All comments, docstrings, error messages, TTS output in Bahasa Indonesia
- **No type hints** — plain Python 3
- **Functions return JSON strings** via `json.dumps(..., ensure_ascii=False)`, never dicts
- **Validation at entry**: clamp inputs inside each function (see table below)
- **No classes** — module-level functions only

### Input Validation Clamps
| Function | Parameter | Clamp |
|----------|-----------|-------|
| `set_robot_volume` | `volume` | `max(0, min(100, int(volume)))` |
| `play_motion` | `repeat` | `max(1, min(10, int(repeat)))` |
| `walk_gait` | `speed_v`, `speed_h` | `max(-5, min(5, int(...)))` |
| `walk_gait` | `steps` | `max(1, min(30, int(steps)))` |
| `walk_gait` | `period` | `max(1, min(5, int(period)))` |
| `set_servo_angles` | `runtime_ms` | `max(200, min(4000, int(runtime_ms)))` |

### Error Handling
- Exceptions caught at top level (`run_stdio_server`, `yanshee_cli.main`, `oapi.main`)
- Errors returned as JSON: `{"error": "message"}` or JSON-RPC error `-32601`
- No custom exception types; bare `except Exception`

### Concurrency / Locking
- **TTS lock**: `fcntl.flock` on `/tmp/yanshee_tts.lock` (mode `r+`, create if missing)
  - `yanshee_mcp.ucapkan_gtts`: exclusive lock, increments token counter in file
  - `oapi.is_robot_speaking`: non-blocking `LOCK_EX | LOCK_NB` test
  - `oapi.tunggu_selesai_bicara`: busy-wait while locked + 0.4s echo gap
  - Token sequence coordinates who speaks (MCP increments, oapi reads before/after picoclaw)

### Async Patterns
- **None** — all code synchronous, blocking
- `yanshee_mcp` reads stdin line-by-line in loop
- `oapi` runs blocking `recognizer.listen()` in loop
- TTS subprocess blocks (`subprocess.run(check=True)`)

### Dependency Injection
- None. Global `ROBOT_IP` initialized at module load via `os.getenv`
- `YanAPI.yan_api_init(ROBOT_IP)` called at import time in both `yanshee_mcp` and `oapi`

### State Management
- No persistent state; each call stateless
- LED state machine in `oapi` main loop (cyan→blue→yellow→green→white)
- TTS token in lock file provides cross-process sequencing

---

## Important Files

| File | Role | Key Exports |
|------|------|-------------|
| `yanshee_mcp.py` | Core library + MCP server | 13 robot functions, `TOOLS_REGISTRY`, `run_stdio_server`, `ucapkan_gtts`, `AUDIO_LOCK_FILE` |
| `oapi.py` | Voice bridge | `main()` loop, `WAKE_WORDS`, `kirim_ke_picoclaw`, `periksa_baterai` |
| `yanshee_cli.py` | CLI entry | `main()`, `tool_map` (13 CLI names → mcp functions) |
| `skills/*/SKILL.md` | Agent behavior specs | 7 skills (see below) |
| `skills/espeak-tts/scripts/speak.py` | TTS notification | `clean_markdown()`, `subprocess.run(["espeak-ng", ...])` |
| `README.md` | User docs | Setup, run, tool reference |
| `AGENTS.md` | This file | AI assistant guidelines |
| `.gitignore` | Ignore rules | `__pycache__/`, `*.py[codz]`, `.env`, `.pytest_cache/`, etc. |

---

## Runtime / Tooling Preferences

| Aspect | Value |
|--------|-------|
| **Runtime** | Python 3.10+ (CPython) |
| **Package manager** | `pip` (no lockfile, no `pyproject.toml`, no `requirements.txt`) |
| **Robot SDK** | `YanAPI` (UBTECH proprietary, pre-installed on robot or separate) |
| **TTS engine** | `espeak-ng` binary (voice `id+f3`, speed 135, pitch 58) |
| **STT engine** | Google Speech Recognition via `speechrecognition` (lang `id-ID`) |
| **Audio I/O** | `portaudio` via `speechrecognition` + `pyaudio` |
| **Agent CLI** | `picoclaw` (must be in `PATH`, authenticated) |
| **Lock mechanism** | `fcntl.flock` on `/tmp/yanshee_tts.lock` (POSIX only) |
| **OS target** | Linux (tested Raspberry Pi / Ubuntu ARM64) |

**Constraints**:
- No virtualenv management in repo
- No type checker, linter, formatter configured
- No containerization
- Single-process, no threading/asyncio

---

## Testing & QA

| Item | Status |
|------|--------|
| Unit tests | ❌ None |
| Integration tests | ❌ None |
| Test framework | ❌ None (no `pytest`, `unittest` config) |
| CI/CD | ❌ None |
| Linting | ❌ None (no `ruff`, `black`, `flake8`, `mypy` config) |
| Pre-commit hooks | ❌ None |
| Coverage | ❌ N/A |

**Verification** is manual:
```bash
# Smoke test MCP server
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 yanshee_mcp.py

# Smoke test CLI
python3 yanshee_cli.py status '{}'

# Smoke test voice bridge (requires mic)
python3 oapi.py
```

---

## Skills (Behavioral Extensions)

Located in `skills/`, each with `SKILL.md`. Loaded by picoclaw agent per task.

| Skill | Trigger | Key Calls | Safety Note |
|-------|---------|-----------|-------------|
| `espeak-tts` | Post-task hook | `speak.py -v id "..." &` | Non-blocking `&`; 1-2 sentences; no code |
| `yanshee-active-vision` | "see/recognize/scan" | `analyze_vision(task=...)`, `set_servo_angles(NeckLR)` | LED blue blink during scan; return neck to 90° |
| `yanshee-embodied-assistant` | Direct user response | `play_motion(wait_complete=false)` → `speak_indonesian` | Parallel gesture+speech; max 2-3 sentences |
| `yanshee-guardian-patrol` | Cron / "guard mode" | `get_robot_status`, `read_all_sensors`, patrol scan | Silent if normal; battery <20% → red LED + speak |
| `yanshee-interactive-quiz` | Quiz/education mode | `analyze_vision(gesture/color)`, `play_motion` reactions | LED state machine; 3-5 rounds scoring |
| `yanshee-puppeteer` | Custom pose request | `get_servo_angles` → `set_servo_angles` → `play_motion(reset)` | **Only arm/neck servos**; runtime 600-1200ms; never <400ms |
| `yanshee-safety-guard` | **MANDATORY** before walk/extreme motion | `get_robot_status`, `read_all_sensors`, `stop_motion` | Charging → refuse; battery <20% → cancel; obstacle <25cm → stop; max 4-8 steps; fall → red LED + human assist |

**Composability**: Skills call each other (e.g., guardian-patrol uses active-vision + embodied-assistant + safety-guard). Agent loads only relevant skills per task.

---

## Safety Protocols (Enforced by Code & Skills)

1. **TTS coordination** — `AUDIO_LOCK_FILE` + token sequence prevents double-speaking
2. **Battery warning** — `periksa_baterai(15%)` in `oapi` loop; skills use 20% threshold
3. **Walk safety** — `yanshee-safety-guard` requires: not charging, battery ≥20%, obstacle ≥25cm, max 8 steps
4. **Reset after extreme motion** — `play_motion("reset")` after crouch/stretch/bend
5. **Fallen robot** — NEVER force `reset`; require human to upright first
6. **No speak during `[INPUT_SUARA_LANGSUNG]`** — `oapi` discards audio if robot speaking; `tunggu_selesai_bicara` blocks before listen

---

## Quick Reference: MCP Tool Names & CLI Aliases

| MCP Tool | CLI Alias | Params |
|----------|-----------|--------|
| `get_robot_status` | `status` | — |
| `set_robot_volume` | `volume` | `volume: 0-100` |
| `set_robot_led` | `led` | `led_type: button|camera`, `color`, `mode: on|off|blink|breath` |
| `speak_indonesian` | `speak_id` | `text` |
| `list_available_motions` | `motions` | — |
| `play_motion` | `play_motion` | `name`, `direction?`, `speed?`, `repeat?`, `wait_complete?` |
| `stop_motion` | `stop_motion` | — |
| `walk_gait` | `walk` | `speed_v?`, `speed_h?`, `steps?`, `period?`, `wave_arms?` |
| `set_servo_angles` | `set_servos` | `angles: {...}`, `runtime_ms?` |
| `get_servo_angles` | `get_servos` | `names?` |
| `read_all_sensors` | `sensors` | — |
| `analyze_vision` | `vision` | `task: face_quantity\|face_expression\|...` |

---

## MCP JSON-RPC Methods

| Method | Params | Returns |
|--------|--------|---------|
| `initialize` | — | `{protocolVersion, capabilities, serverInfo}` |
| `ping` | — | `{}` |
| `tools/list` | — | `{tools: [{name, description, inputSchema}]}` |
| `tools/call` | `{name, arguments}` | `{content: [{type: "text", text: <json_string>}], isError: bool}` |

Error code `-32601` for unknown method or tool.