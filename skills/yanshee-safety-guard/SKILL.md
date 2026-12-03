---
name: yanshee-safety-guard
description: Protokol keamanan wajib untuk memeriksa baterai, status pengisian daya, keseimbangan, dan jarak rintangan sebelum menggerakkan fisik robot Yanshee.
---

# SOP Keamanan Fisik & Hardware Yanshee

Anda **WAJIB** menjalankan protokol ini sebelum mengeksekusi perintah jalan (`walk_gait`) atau gerakan ekstrem (`crouch`, `stretch`, `bend`, `turn around`).

## 1. Pemeriksaan Status & Baterai
Sebelum menggerakkan kaki robot, panggil `get_robot_status`:
- **Cek Charging:** Jika status baterai menunjukkan sedang diisi daya (*charging* / terhubung adaptor), **TOLAK** perintah berjalan atau bergerak ekstrem. Beri tahu pengguna melalui `speak_indonesian` bahwa kabel daya masih terpasang.
- **Cek Daya Lemah:** Jika persentase baterai di bawah `20%`, batalkan gerakan berat dan sarankan pengguna untuk mengisi daya robot.

## 2. Pemeriksaan Rintangan & Keseimbangan
Sebelum memanggil `walk_gait`:
- Panggil `read_all_sensors` untuk memeriksa sensor jarak (`ultrasonic` atau `infrared`).
- Jika terdeteksi objek berjarak kurang dari **25 cm** di depan robot saat diperintah maju (`speed_v > 0`), **HENTIKAN** niat berjalan dan laporkan adanya halangan di depan.
- Batasi langkah maksimal dalam satu kali perintah `walk_gait` hanya `4` hingga `8` langkah (`steps: 4..8`) agar mudah dikendalikan.

## 3. Penanganan Kondisi Darurat
- Jika sensor `gyro_imu` menunjukkan kemiringan ekstrem (robot terjatuh) atau pengguna berteriak *"berhenti"* / *"stop"*, segera panggil `stop_motion` dan atur `set_robot_led(led_type="camera", color="red", mode="blink")`.
- Jangan memaksa menjalankan `play_motion(name="reset")` jika robot sedang terjepit atau terjatuh dalam posisi tidak wajar; minta bantuan manusia untuk menegakkan robot terlebih dahulu.

