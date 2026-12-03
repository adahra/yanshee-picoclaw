---
name: yanshee-guardian-patrol
description: Menjalankan rutinitas patroli kesehatan sistem, peringatan baterai mandiri, serta deteksi keberadaan orang di sekitar robot secara berkala.
---

# SOP Patroli Mandiri & Penjaga (Guardian Mode)

Gunakan panduan ini saat sistem menjalankan tugas terjadwal (*cron*) atau ketika pengguna meminta Yanshee berjaga / memeriksa kondisi ruangan dan tubuhnya sendiri.

## 1. Audit Kesehatan Hardware (Silent Check)
- Panggil `get_robot_status` dan `read_all_sensors`.
- **Mode Hemat Suara:** Jangan berbicara jika semua kondisi normal (baterai di atas `25%` dan tidak ada anomali), cukup perbarui indikator lampu mata ke putih redup/normal (`set_robot_led(led_type="camera", color="white", mode="on")`).
- **Peringatan Baterai Kritis:** Jika baterai di bawah `20%` dan tidak sedang diisi daya, jalankan `set_robot_led(led_type="camera", color="red", mode="blink")` lalu ucapkan peringatan via `speak_indonesian`: *"Perhatian, daya baterai saya tersisa di bawah dua puluh persen. Mohon hubungkan pengisi daya."*

## 2. Patroli Visual & Sapaan Ruangan
Jika dijalankan dalam mode **Patroli Ruangan**:
1. Tengok ke kiri (`set_servo_angles(angles={"NeckLR": 60}, runtime_ms=700)`), lalu panggil `analyze_vision(task="face_quantity")`.
2. Tengok ke kanan (`set_servo_angles(angles={"NeckLR": 120}, runtime_ms=900)`), lalu panggil `analyze_vision(task="face_quantity")`.
3. Kembalikan kepala ke tengah (`set_servo_angles(angles={"NeckLR": 90}, runtime_ms=700)`).
4. Jika mendeteksi wajah baru (`quantity > 0`), sapa dengan ramah menggunakan `play_motion(name="wave", wait_complete=false)` dan `speak_indonesian`.
5. Lakukan peregangan ringan (`play_motion(name="stretch")`) jika robot sudah diam lebih dari 1 jam dan baterai di atas `50%`, lalu kembalikan ke posisi `reset`.

