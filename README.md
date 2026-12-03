# Yanshee Robot Control System

Sistem kendali lengkap untuk robot **UBTECH Yanshee** yang menyediakan MCP Server (Model Context Protocol), jembatan suara (voice bridge), dan CLI untuk mengontrol hardware robot secara langsung.

## Deskripsi

Proyek ini mengintegrasikan robot Yanshee dengan ekosistem AI modern melalui tiga komponen utama:

1. **MCP Server** (`yanshee_mcp.py`) — Server JSON-RPC 2.0 over stdio yang mengekspos 12 tool hardware Yanshee ke LLM/AI agent.
2. **Voice Bridge** (`oapi.py`) — Sistem wake-word + STT (Google) + TTS (espeak-ng) yang menjembatankan perintah suara ke *picoclaw agent*.
3. **CLI Wrapper** (`yanshee_cli.py`) — Antarmuka baris perintah untuk memanggil tool MCP tanpa server.

## Fitur Utama

### MCP Tools (12 tool)
| Tool | Fungsi |
|------|--------|
| `get_robot_status` | Baterai (%), status charger, volume, mode robot |
| `set_robot_volume` | Atur volume speaker 0–100 |
| `set_robot_led` | Kontrol LED button/kamera: warna & mode (on/off/blink/breath) |
| `speak_indonesian` | TTS Bahasa Indonesia via espeak-ng (dengan file locking anti-double-speak) |
| `list_available_motions` | Daftar gerakan bawaan & kustom |
| `play_motion` | Mainkan gestur: wave, bow, reset, raise, crouch, stretch, dll |
| `stop_motion` | Hentikan gerakan berjalan |
| `walk_gait` | Berjalan maju/mundur/samping dengan parameter kecepatan & langkah |
| `set_servo_angles` | Gerakkan servo spesifik (17 servo) dengan runtime ms |
| `get_servo_angles` | Baca sudut aktual 17 servo |
| `read_all_sensors` | IMU/gyro, ultrasonik (jarak), IR, sentuh, tekanan, suhu/kelembapan |
| `analyze_vision` | Deteksi wajah, ekspresi, pengenalan, umur/gender, gestur, warna, objek, QR code |

### Voice Bridge (`oapi.py`)
- **Wake words**: "yanshee", "yansi", "halo robot", "hai robot", "robot", dan variasi
- **STT**: Google Speech Recognition (Bahasa Indonesia `id-ID`)
- **TTS**: espeak-ng voice `id+f3` (natural, kecepatan 135, pitch 58)
- **Koordinasi TTS**: File lock `/tmp/yanshee_tts.lock` + token sequence mencegah double-speaking antara MCP dan oapi.py
- **Fallback TTS**: Jika MCP tidak memanggil `speak_indonesian`, oapi.py membacakan jawaban picoclaw
- **Battery monitor**: Peringatan otomatis saat baterai < 15% dan tidak charging
- **LED feedback**: Visual status (cyan=standby, blue=listen, yellow=processing, green=speaking)

## Prasyarat

- **Hardware**: Robot UBTECH Yanshee terhubung jaringan (REST API lokal aktif)
- **OS**: Linux (tested on Raspberry Pi / Ubuntu ARM64)
- **Python**: 3.10+
- **System dependencies**:
  - `espeak-ng` (binary untuk TTS)
  - `portaudio19-dev` / `libportaudio2` (untuk `speech_recognition` mikrofon)
  - `picoclaw` CLI terinstall dan tersedia di `PATH`
- **Python packages** (install via pip):
  ```bash
  pip install YanAPI gtts speechrecognition
  ```
  > `YanAPI` adalah SDK resmi UBTECH Yanshee (biasanya terinstall bersama firmware robot atau tersedia sebagai paket terpisah).

## Konfigurasi

| Environment Variable | Default | Deskripsi |
|---------------------|---------|-----------|
| `YANSHEE_IP` | `127.0.0.1` | IP address REST API lokal Yanshee |

Buat file `.env` (opsional):
```bash
YANSHEE_IP=192.168.1.100
```

## Cara Menjalankan

### 1. MCP Server (untuk AI agent / LLM)
```bash
python3 yanshee_mcp.py
```
Server berjalan di stdio, siap menerima request JSON-RPC 2.0. Konfigurasi client MCP (mis. Claude Desktop, Cursor) arahkan ke script ini.

### 2. Voice Bridge (standalone, always-on)
```bash
python3 oapi.py
```
- Menyesuaikan kebisingan ruangan ~0.8 detik
- LED cyan breath = siap mendengar wake word
- Tekan `Ctrl+C` untuk keluar (LED kembali putih)

### 3. CLI Wrapper (manual / script / fallback)
```bash
# Contoh penggunaan
python3 yanshee_cli.py status '{}'
python3 yanshee_cli.py volume '{"volume": 80}'
python3 yanshee_cli.py speak_id '{"text": "Halo, saya Yanshee"}'
python3 yanshee_cli.py walk '{"speed_v": 2, "steps": 4}'
python3 yanshee_cli.py vision '{"task": "face_quantity"}'
```

**Daftar tool CLI lengkap**: `status`, `volume`, `led`, `speak_id`, `motions`, `play_motion`, `stop_motion`, `walk`, `set_servos`, `get_servos`, `sensors`, `vision`.

## Struktur Direktori

```
picoclaw_workspace/
├── yanshee_mcp.py      # MCP Server (JSON-RPC 2.0 stdio)
├── oapi.py             # Voice Bridge: wake-word → STT → picoclaw → TTS
├── yanshee_cli.py      # CLI wrapper untuk tool MCP
├── AGENT.md            # Instruksi sistem untuk AI agent (tool calling, safety)
└── __pycache__/        # Bytecode cache (abaikan)
```

## Protokol Keamanan (lihat `AGENT.md`)

1. **Berjalan aman**: Cek sensor jarak (`read_all_sensors`) sebelum `walk_gait`. Batalkan jika halangan < 25 cm. Maksimal 10 langkah per perintah.
2. **Pemulihan postur**: Setelah gerakan ekstrem (crouch, bend), panggil `play_motion {"name": "reset"}`.
3. **Baterai lemah**: Otomatis diperingatkan via TTS saat < 15% dan tidak charging.

## Integrasi picoclaw Agent

`oapi.py` memanggil `picoclaw agent -m "<pesan>"` untuk memproses perintah alami. Pastikan:
- `picoclaw` terinstall dan autentikasi API key sudah disetel
- Agent picoclaw memiliki akses ke tool MCP Yanshee (via config MCP client)

## Lisensi

Proyek internal untuk pengembangan robot UBTECH Yanshee. Tidak untuk distribusi komersial tanpa izin UBTECH.