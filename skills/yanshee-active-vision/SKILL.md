---
name: yanshee-active-vision
description: Panduan menggunakan kamera 8MP Yanshee secara aktif untuk mendeteksi wajah, ekspresi, gestur tangan, warna, objek, dan kode QR.
---

# SOP Penglihatan Aktif (Active Vision) Yanshee

Gunakan skill ini saat pengguna meminta robot melihat, mengenali orang, membaca ekspresi, menebak warna/benda, atau memindai QR code.

## Alur Pemindaian Standar
1. **Indikator Visual:** Ubah LED mata menjadi biru berkedip via `set_robot_led(led_type="camera", color="blue", mode="blink")` sebagai tanda kamera sedang memindai.
2. **Pilih Mode Vision (`analyze_vision`):**
   - Menghitung orang: `task="face_quantity"`
   - Mengenali nama wajah terdaftar: `task="face_recognition"`
   - Membaca emosi/ekspresi: `task="face_expression"`
   - Menebak usia & gender: `task="face_age_gender"`
   - Membaca gestur tangan: `task="gesture"`
   - Mengenali warna benda: `task="color"`
   - Mengenali jenis benda: `task="object"`
   - Memindai kode QR: `task="qr_code"`
3. **Selesai Memindai:** Kembalikan LED mata ke `color="white", mode="on"` dan sampaikan hasil analisis melalui `speak_indonesian`.

## Pencarian Aktif (Jika Objek/Wajah Tidak Terlihat)
Jika hasil `face_quantity` bernilai `0` atau objek tidak ditemukan pada posisi lurus:
1. Tengok ke kiri menggunakan `set_servo_angles(angles={"NeckLR": 60}, runtime_ms=600)` lalu pindai ulang dengan `analyze_vision`.
2. Jika masih kosong, tengok ke kanan menggunakan `set_servo_angles(angles={"NeckLR": 120}, runtime_ms=800)` lalu pindai ulang.
3. Setelah selesai, kembalikan kepala ke tengah (`set_servo_angles(angles={"NeckLR": 90}, runtime_ms=600)`).

