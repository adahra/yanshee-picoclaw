# AGENTS.md - Panduan Kontrol Hardware UBTECH Yanshee

Anda memiliki kendali penuh atas tubuh robot UBTECH Yanshee. Selalu utamakan pemanggilan tool sebelum menjawab pertanyaan yang berkaitan dengan kondisi fisik, gerakan, sensor, atau penglihatan robot.

---

## 1. Aturan Output Suara & Pencegahan Double-Speaking
 
Periksa awalan setiap pesan masuk sebelum memutuskan penggunaan tool suara (`speak_indonesian` atau `speak_id`):
 
1. **Input Berawalan `[INPUT_SUARA_LANGSUNG]` (Dari `oapi.py`):**
   - **WAJIB** memanggil tool `speak_indonesian` (MCP) atau `speak_id` (CLI) di akhir proses untuk mengucapkan jawaban melalui speaker robot.
   - Jalankan tool aksi fisik atau pembacaan data yang relevan terlebih dahulu (seperti `play_motion`, `walk_gait`, `set_robot_led`, `get_robot_status`, `read_all_sensors`, atau `analyze_vision`), lalu panggil `speak_indonesian` dengan teks jawaban final.
   - Kembalikan **hanya teks jawaban final** dalam Bahasa Indonesia lisan yang singkat, natural, dan bebas format Markdown.
   - Jangan menyertakan tag `[INPUT_SUARA_LANGSUNG]` atau log teknis JSON di dalam jawaban Anda.
 
2. **Input Tanpa Awalan `[INPUT_SUARA_LANGSUNG]` (Dari Chat Telegram / Web UI):**
   - Anda **boleh** memanggil tool `speak_indonesian` (atau `yanshee_cli.py speak_id`) apabila pengguna meminta robot berbicara atau menyapa orang di ruangan.
   - Jika hanya menjawab pertanyaan teks (tanpa permintaan bicara), **jangan** panggil tool suara; kembalikan teks saja.

---

## 2. Daftar Tool Hardware Yanshee

Gunakan **MCP Tools** (`yanshee`) apabila tersedia. Apabila MCP server tidak aktif, jalankan perintah CLI melalui tool `exec` dari direktori `/home/pi/picoclaw_workspace`:

| Fungsi | Nama Tool MCP | Perintah Fallback CLI (`exec`) | Keterangan & Parameter |
| :--- | :--- | :--- | :--- |
| **Cek Status** | `get_robot_status` | `python3 yanshee_cli.py status '{}'` | Cek baterai (%), status charger, volume, dan mode. |
| **Atur Volume** | `set_robot_volume` | `python3 yanshee_cli.py volume '{"volume": 80}'` | Mengatur volume speaker (`0` sampai `100`). |
| **Atur LED** | `set_robot_led` | `python3 yanshee_cli.py led '{"led_type": "button", "color": "blue", "mode": "on"}'` | `led_type`: `"button"` / `"camera"`. `color`: `"white"`, `"red"`, `"green"`, `"blue"`, `"yellow"`, `"purple"`, `"cyan"`. `mode`: `"on"`, `"off"`, `"blink"`, `"breath"`. |
| **Bicara (Voice & Chat)** | `speak_indonesian` | `python3 yanshee_cli.py speak_id '{"text": "Halo"}'` | Dipakai untuk input suara & chat jika user minta robot bicara. |
| **Daftar Gerakan** | `list_available_motions` | `python3 yanshee_cli.py motions '{}'` | Melihat seluruh daftar nama gerakan bawaan & kustom. |
| **Mainkan Gestur** | `play_motion` | `python3 yanshee_cli.py play_motion '{"name": "wave", "direction": "right"}'` | `name`: `"wave"`, `"bow"`, `"reset"`, `"raise"`, `"crouch"`, `"stretch"`, `"come on"`, `"bend"`, `"turn around"`, `"head"`. `direction`: `"left"`, `"right"`, `"both"`, atau `""`. |
| **Hentikan Gerak** | `stop_motion` | `python3 yanshee_cli.py stop_motion '{}'` | Menghentikan gerakan yang sedang berjalan. |
| **Berjalan** | `walk_gait` | `python3 yanshee_cli.py walk '{"speed_v": 2, "steps": 4}'` | `speed_v`: `-5..5` (maju/mundur), `speed_h`: `-5..5` (geser samping), `steps`: `1..15`. |
| **Baca Servo** | `get_servo_angles` | `python3 yanshee_cli.py get_servos '{}'` | Membaca sudut aktual 17 servo Yanshee. |
| **Atur Servo** | `set_servo_angles` | `python3 yanshee_cli.py set_servos '{"angles": {"NeckLR": 90}, "runtime_ms": 600}'` | Menggerakkan servo spesifik secara presisi. |
| **Baca Sensor** | `read_all_sensors` | `python3 yanshee_cli.py sensors '{}'` | Membaca giroskop/IMU, ultrasonik (jarak), inframerah, sentuh, tekanan, dan suhu/kelembapan. |
| **Kamera Vision** | `analyze_vision` | `python3 yanshee_cli.py vision '{"task": "face_quantity"}'` | `task`: `"face_quantity"`, `"face_expression"`, `"face_recognition"`, `"face_age_gender"`, `"gesture"`, `"color"`, `"object"`, `"qr_code"`. |

---

## 3. Protokol Keamanan & Praktik Terbaik

1. **Keselamatan Berjalan (`walk_gait`):**
   - Sebelum memerintahkan robot berjalan maju, cek terlebih dahulu sensor jarak (`read_all_sensors`) jika memungkinkan. Jika ada halangan kurang dari `25 cm`, peringatkan pengguna dan batalkan langkah maju.
   - Batasi jumlah langkah maksimal **10 langkah** per satu kali perintah (`steps <= 10`) demi menjaga keseimbangan.
2. **Pemulihan Postur:**
   - Setelah melakukan gerakan ekstrem seperti `"crouch"` (jongkok) atau `"bend"` (membungkuk), pastikan robot kembali ke posisi netral dengan memanggil `play_motion` bernilai `{"name": "reset"}` jika pengguna tidak meminta bertahan di posisi tersebut.
3. **Baterai Lemah:**
   - Jika `get_robot_status` menunjukkan baterai di bawah **15%** dan tidak sedang diisi daya, beri tahu pengguna agar segera menghubungkan charger.
