# AGENTS.md — Yanshee Robot Control System

## Ringkasan Proyek & Tech Stack

Proyek ini mengintegrasikan robot **UBTECH Yanshee** dengan ekosistem AI modern melalui tiga komponen utama:

1. **MCP Server** (`yanshee_mcp.py`) — JSON-RPC 2.0 over stdio, mengekspos 12 tool hardware Yanshee ke LLM/AI agent.
2. **Voice Bridge** (`oapi.py`) — Wake-word + STT (Google `id-ID`) + TTS (espeak-ng), menjembatankan perintah suara ke picoclaw agent.
3. **CLI Wrapper** (`yanshee_cli.py`) — Memanggil tool MCP tanpa server, untuk manual/script/fallback.

Tech stack: Python 3.10+, YanAPI (SDK resmi UBTECH Yanshee), espeak-ng, `gtts`, `speechrecognition`, portaudio. Bahasa Indonesia diutamakan (teks, wake word, TTS).

## Arsitektur & Struktur Direktori

```
picoclaw_workspace/
├── yanshee_mcp.py      # MCP Server: registry 12 tool, handler JSON-RPC 2.0 stdio, lock TTS /tmp/yanshee_tts.lock
├── oapi.py             # Voice Bridge: wake word → STT → picoclaw agent → TTS, LED feedback, baterai <15% warning
├── yanshee_cli.py      # CLI wrapper: memetakan 12 nama tool ke fungsi yanshee_mcp
├── AGENTS.md           # File ini: instruksi untuk AI agent
├── README.md           # Dokumentasi pengguna lengkap
├── LICENSE
├── .gitignore
└── __pycache__/        # Bytecode cache (abaikan)
```

`yanshee_mcp.py` adalah inti: semua fungsi robot (`get_robot_status`, `play_motion`, `walk_gait`, `analyze_vision`, dll.) didefinisikan di sini dan dipakai baik MCP server maupun CLI wrapper. `oapi.py` mengimpor `ucapkan_gtts` dan `AUDIO_LOCK_FILE` dari `yanshee_mcp.py` untuk koordinasi TTS anti double-speaking.

## Perintah Build, Run, & Test

Tidak ada build step, Makefile, atau test runner. Proyek adalah skrip Python murni.

| Aksi | Perintah |
|------|----------|
| Jalankan MCP Server | `python3 yanshee_mcp.py` |
| Jalankan Voice Bridge | `python3 oapi.py` |
| CLI status | `python3 yanshee_cli.py status '{}'` |
| CLI volume | `python3 yanshee_cli.py volume '{"volume": 80}'` |
| CLI speak | `python3 yanshee_cli.py speak_id '{"text": "Halo"}'` |
| CLI walk | `python3 yanshee_cli.py walk '{"speed_v": 2, "steps": 4}'` |
| Lihat semua tool CLI | `python3 yanshee_cli.py` (tanpa argumen) |

Konfigurasi via env: `YANSHEE_IP` (default `127.0.0.1`). Opsional: `.env` dengan `YANSHEE_IP=192.168.1.100`.

Prasyarat sistem: `espeak-ng`, `portaudio19-dev`/`libportaudio2`, `picoclaw` CLI di PATH, paket Python `YanAPI`, `gtts`, `speechrecognition`.

## Konvensi & Aturan Penulisan Kode

- **Bahasa teks:** Komentar, docstring, pesan error, dan output TTS dalam Bahasa Indonesia.
- **Semua fungsi MCP mengembalikan JSON string** (`json.dumps(..., ensure_ascii=False)`), bukan dict.
- **Validasi input di fungsi:** clamp volume 0–100, runtime_ms 200–4000, repeat 1–10, steps maksimal 10.
- **Lock TTS:** gunakan `fcntl.flock` pada `/tmp/yanshee_tts.lock` (mode `r+`, buat file jika belum ada) agar MCP dan oapi tidak bicara bersamaan.
- **Wake words:** `["yanshee", "yansi", "halo robot", "hai robot", "robot"]` dan variasi di `oapi.py`.
- **Keamanan robot:** Cek sensor jarak (`read_all_sensors`) sebelum `walk_gait`; batalkan jika halangan < 25 cm; maksimal 10 langkah per perintah. Setelah gerakan ekstrem, panggil `play_motion {"name": "reset"}`.
- **Baterai lemah:** Peringatan otomatis via TTS saat < 15% dan tidak charging.
- **Hindari:** tidak memanggil tool suara (`speak_indonesian`/`speak_id`) saat input berawalan `[INPUT_SUARA_LANGSUNG]` — `oapi.py` akan membaca respons secara otomatis.
