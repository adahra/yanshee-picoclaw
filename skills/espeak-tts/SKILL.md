---
name: espeak-tts
description: Membuat agen bisa berbicara setiap kali menyelesaikan tugas.
---

## Notifikasi Suara Otomatis (eSpeak TTS)

Setiap kali Anda selesai menjalankan tugas (seperti mengedit kode, menjalankan perintah terminal, debugging, atau menyelesaikan analisis), Anda **WAJIB** memanggil skill `espeak-tts` (`/home/pi/.picoclaw/workspace/skills/espeak-tts/scripts/speak.py`) sebelum menutup giliran respons Anda.

### Aturan Ringkasan Suara:
1. **Singkat & Jelas:** Rangkum status penyelesaian tugas dalam **1 hingga 2 kalimat pendek** berbahasa Indonesia.
2. **Bebas Kode:** Jangan pernah membacakan baris kode, path file yang panjang, atau simbol teknis secara mentah. Fokus pada hasil akhirnya saja.
3. **Pengecualian:** Jangan jalankan suara jika pengguna hanya menyapa atau bertanya hal ringan tanpa meminta tindakan/tugas teknis.
4. **Eksekusi Non-Blocking:** Jalankan perintah di latar belakang (`&`) agar terminal agen tidak tertahan menunggu suara selesai dibacakan:
   `python3 /home/pi/.picoclaw/workspace/skills/espeak-tts/scripts/speak.py -v id "Ringkasan tugas Anda di sini." &`

