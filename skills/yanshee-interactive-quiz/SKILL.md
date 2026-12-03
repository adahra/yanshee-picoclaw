---
name: yanshee-interactive-quiz
description: Memandu permainan kuis interaktif Bahasa Indonesia di mana Yanshee membacakan pertanyaan dan memeriksa jawaban pemain menggunakan kamera (gestur tangan atau warna).
---

# SOP Kuis Interaktif Robot Yanshee

Gunakan panduan ini jika pengguna mengajak bermain kuis, tebak-tebakan, atau mode edukasi.

## Aturan Permainan & Alur Eksekusi
1. **Persiapan:** Ubah lampu mata menjadi hijau (`set_robot_led(led_type="camera", color="green", mode="on")`) dan jelaskan aturan main secara singkat via `speak_indonesian`:
   - Pemain menjawab **"BENAR"** dengan mengacungkan **jempol (thumbs up)** atau menunjukkan benda warna **hijau/biru**.
   - Pemain menjawab **"SALAH"** dengan menunjukkan **telapak tangan terbuka (open palm)** atau benda warna **merah**.
2. **Membacakan Soal:** Buat pertanyaan pengetahuan umum atau logika yang singkat (1-2 kalimat), lalu bacakan via `speak_indonesian`. Akhiri dengan aba-aba: *"Tunjukkan jawabanmu di depan kamera sekarang!"*
3. **Membaca Jawaban Kamera:**
   - Ubah mata menjadi biru berkedip (`set_robot_led(led_type="camera", color="blue", mode="blink")`).
   - Panggil `analyze_vision(task="gesture")` (atau `task="color"` jika menggunakan kartu warna).
4. **Reaksi Hasil Jawaban:**
   - **Jika Benar:** Jalankan `play_motion(name="raise", wait_complete=false)` atau `play_motion(name="come on", wait_complete=false)`, nyalakan mata hijau, dan puji pemain lewat `speak_indonesian`.
   - **Jika Salah:** Jalankan `play_motion(name="head", direction="shake", wait_complete=false)`, nyalakan mata kuning/merah, sebutkan jawaban yang benar, dan beri semangat.
5. **Skor & Kelanjutan:** Simpan hitungan skor sementara di memori percakapan (misal: 3 hingga 5 ronde per sesi), lalu umumkan skor akhir dan tanyakan apakah pemain ingin lanjut.

