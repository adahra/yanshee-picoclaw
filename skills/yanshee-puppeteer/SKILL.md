---
name: yanshee-puppeteer
description: Mengatur kontrol sudut 17 servo Yanshee secara presisi untuk membuat pose kustom, menunjuk arah, atau koreografi di luar gerakan bawaan.
---

# SOP Kontrol Servo & Pose Kustom Yanshee

Gunakan skill ini hanya jika pengguna meminta pose spesifik yang tidak tersedia di `list_available_motions` (misalnya: *"angkat tangan kanan"*, *"menunjuk ke kiri"*, *"pose hormat"*, atau *"tengok ke kanan"*).

## Daftar Nama Servo Yanshee (17 DOF)
- **Kepala:** `NeckLR` (Tengok Kiri/Kanan; tengah = `90`)
- **Lengan Kanan:** `RightShoulderRoll`, `RightShoulderFlex`, `RightElbowFlex`
- **Lengan Kiri:** `LeftShoulderRoll`, `LeftShoulderFlex`, `LeftElbowFlex`
- **Kaki Kanan:** `RightHipLR`, `RightHipFB`, `RightKneeFlex`, `RightAnkleFB`, `RightAnkleUD`
- **Kaki Kiri:** `LeftHipLR`, `LeftHipFB`, `LeftKneeFlex`, `LeftAnkleFB`, `LeftAnkleUD`

## Aturan Keselamatan Servo
1. **Baca Posisi Awal:** Selalu panggil `get_servo_angles` terlebih dahulu sebelum mengubah sudut untuk mengetahui posisi terkini robot.
2. **Kecepatan Aman (`runtime_ms`):** Gunakan `runtime_ms` antara `600` hingga `1200` ms. Jangan pernah mengatur di bawah `400` ms untuk gerakan besar karena dapat membuat robot kehilangan keseimbangan.
3. **Hindari Mengubah Servo Kaki Secara Acak:** Hanya ubah sudut servo lengan (`Shoulder`/`Elbow`) dan leher (`NeckLR`) untuk pose kustom saat berdiri. Mengubah servo `Hip`, `Knee`, atau `Ankle` secara sembarangan akan membuat robot terjatuh.
4. **Reset Setelah Pose:** Setelah mempertahankan pose kustom selama beberapa detik, panggil `play_motion(name="reset")` agar servo kembali ke posisi istirahat dan motor tidak cepat panas (*overheat*).

