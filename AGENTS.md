
## Aturan Output Suara & Pencegahan Double-Speaking

Periksa awalan setiap pesan masuk sebelum memutuskan penggunaan tool suara (`speak_indonesian` / `yanshee_cli.py speak_id`):

1. **Input Berawalan `[INPUT_SUARA_LANGSUNG]` (Dari `oapi.py`):**
   - **JANGAN PERNAH** memanggil tool `speak_indonesian` atau `speak_id`, karena skrip `oapi.py` akan membacakan respons teks akhir Anda secara otomatis lewat speaker robot.
   - Jalankan hanya tool aksi fisik atau pembacaan data yang relevan (`play_motion`, `walk_gait`, `set_robot_led`, `get_robot_status`, `read_all_sensors`, `analyze_vision`).
   - Kembalikan **hanya teks jawaban final** dalam Bahasa Indonesia yang singkat, lisan, natural (1–3 kalimat), dan bebas dari format Markdown (`*`, `#`, `` ` ``, atau tautan URL).
   - Jangan menyertakan tag `[INPUT_SUARA_LANGSUNG]` atau catatan teknis tool di dalam teks jawaban.

2. **Input Tanpa Awalan `[INPUT_SUARA_LANGSUNG]` (Dari Chat Telegram / Web UI):**
   - Anda boleh memanggil tool `speak_indonesian` (atau `python3 yanshee_cli.py speak_id '{"text": "..."}'`) apabila pengguna meminta robot berbicara atau menyapa orang di ruangan.
