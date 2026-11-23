#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import time
import fcntl
import subprocess
import speech_recognition as sr
import YanAPI
from yanshee_mcp import ucapkan_gtts, AUDIO_LOCK_FILE

# ==========================================
# KONFIGURASI JEMBATAN SUARA -> PICOCLAW AGENT
# ==========================================

WAKE_WORDS = [
    "yanshee", "yansi", "yanshi", "yan shi", "yan shee",
    "jangsi", "yanci", "halo robot", "hai robot", "robot"
]

YanAPI.yan_api_init("127.0.0.1")

def get_lock_mtime():
    """Mengambil timestamp modifikasi terakhir dari file kunci TTS."""
    try:
        return os.path.getmtime(AUDIO_LOCK_FILE)
    except OSError:
        return 0.0

def read_tts_token():
    """Membaca token (nomor urut) dari file kunci TTS yang ditulis oleh MCP."""
    try:
        with open(AUDIO_LOCK_FILE, "r") as lock_fp:
            return int(lock_fp.read().strip())
    except (OSError, ValueError):
        return 0

def is_robot_speaking():
    """Memeriksa apakah lock file TTS sedang dikunci oleh proses lain (robot sedang bicara).

    Buka dengan mode 'r+' (baca/tulis, tanpa truncate) agar mtime file tidak berubah
    dan konten token yang ditulis MCP tetap terjaga."""
    if not os.path.exists(AUDIO_LOCK_FILE):
        return False

    try:
        with open(AUDIO_LOCK_FILE, "r+") as lock_fp:
            fcntl.flock(lock_fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(lock_fp, fcntl.LOCK_UN)
            return False
    except (IOError, BlockingIOError):
        return True

def tunggu_selesai_bicara():
    """Menahan proses mendengarkan selama robot masih berbicara + jeda gema singkat."""
    if is_robot_speaking():
        while is_robot_speaking():
            time.sleep(0.15)
        time.sleep(0.4)

def bersihkan_output_picoclaw(raw_output):
    """Menghapus kode warna ANSI, banner ASCII art PICOCLAW, dan emoji lobster."""
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    teks = ansi_escape.sub('', raw_output)

    if "🦞" in teks:
        parts = teks.split("🦞", 1)
        if len(parts) > 1:
            teks = parts[1]
        else:
            teks = parts[0]
    else:
        baris_bersih = [
            baris for baris in teks.splitlines()
            if not re.search(r'[█╗═║╚╝╔]', baris)
        ]
        teks = " ".join(baris_bersih)

    return teks.strip()

def cek_wake_word(teks):
    """Memeriksa apakah teks mengandung wake word dan mengembalikan sisa perintah (jika ada)."""
    teks_lower = teks.lower().strip()
    for ww in WAKE_WORDS:
        if ww in teks_lower:
            bagian = teks_lower.split(ww, 1)
            if len(bagian) > 1:
                return True, bagian[1].strip(" ,.!?")
            return True, ""
    return False, ""

def dengarkan_potongan(recognizer, source, timeout=5, phrase_limit=5):
    """Mendengarkan audio dari mikrofon dan mengubahnya menjadi teks Bahasa Indonesia."""
    tunggu_selesai_bicara()
    try:
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        if is_robot_speaking():
            print("[Debug] Audio diabaikan karena bertabrakan dengan suara robot.")
            return ""
        return recognizer.recognize_google(audio, language="id-ID")
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        print("[Debug] Suara terdeteksi, tetapi kata kurang jelas...")
        return ""
    except sr.RequestError as e:
        print("Error STT Google: {}".format(e))
        return ""

def kirim_ke_picoclaw(pesan_user):
    """Mengirim perintah ke picoclaw agent CLI dan mengembalikan teks jawaban bersih."""
    try:
        result = subprocess.run(
            ["picoclaw", "agent", "-m", pesan_user],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=60
        )
        if result.returncode == 0:
            output_bersih = bersihkan_output_picoclaw(result.stdout)
            if output_bersih:
                return output_bersih
        else:
            print("[picoclaw agent error]: {}".format(result.stderr[:200]))
    except subprocess.TimeoutExpired:
        print("[picoclaw agent timeout]")
    except Exception as e:
        print("[picoclaw agent exception]: {}".format(e))

    return "Maaf, saya mengalami kendala memproses permintaan itu."

def periksa_baterai(batas_persen=15):
    """Memeriksa level baterai robot dan memperingatkan jika di bawah batas dan tidak sedang diisi."""
    try:
        res = YanAPI.get_robot_battery_info()
        data = res.get("data", res) if isinstance(res, dict) else {}
        persen = data.get("percent", -1)
        mengisi = data.get("charging", 0)
        if isinstance(persen, (int, float)) and 0 <= persen <= 100 and not mengisi and persen < batas_persen:
            print("[Baterai rendah] {}% - mengingatkan pengguna.".format(int(persen)))
            ucapkan_gtts("Perhatian, baterai robot hanya {} persen. Segera cas ulang ya.".format(int(persen)))
            return True
    except Exception as e:
        print("[Periksa baterai gagal]: {}".format(e))
    return False

def main():
    print("=== Sistem Suara Yanshee -> picoclaw agent Aktif ===")
    print("Kata pemicu: {}".format(", ".join(WAKE_WORDS)))
    ucapkan_gtts("Sistem siap. Panggil nama saya jika butuh bantuan.")

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    try:
        with sr.Microphone() as source:
            print("Menyesuaikan kebisingan ruangan...")
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            print("Ambang sensitivitas mikrofon: {}".format(int(recognizer.energy_threshold)))

            YanAPI.set_robot_led(type="button", color="cyan", mode="breath")
            print("\n[STANDBY] Silakan panggil 'Halo robot' atau 'Yanshee'...")

            while True:
                tunggu_selesai_bicara()

                teks_awal = dengarkan_potongan(recognizer, source, timeout=5, phrase_limit=5)
                if not teks_awal:
                    continue

                print("[Standby Terdengar]: '{}'".format(teks_awal))

                terpanggil, perintah_langsung = cek_wake_word(teks_awal)
                if not terpanggil:
                    continue

                print("\n>>> [Wake Word Terdeteksi]: '{}' <<<".format(teks_awal))

                if len(perintah_langsung) >= 3:
                    perintah_user = perintah_langsung
                else:
                    YanAPI.set_robot_led(type="button", color="blue", mode="on")
                    ucapkan_gtts("Ya, ada apa?")
                    YanAPI.set_robot_led(type="button", color="blue", mode="on")
                    print("[Mendengarkan perintah...]")
                    perintah_user = dengarkan_potongan(recognizer, source, timeout=8, phrase_limit=15)

                if not perintah_user:
                    print("[Tidak ada perintah lanjutan, kembali standby]")
                    YanAPI.set_robot_led(type="button", color="cyan", mode="breath")
                    continue

                print("Anda: {}".format(perintah_user))

                if "berhenti" in perintah_user.lower() and "program" in perintah_user.lower():
                    ucapkan_gtts("Baik, sistem suara dimatikan. Sampai jumpa.")
                    break

                YanAPI.set_robot_led(type="button", color="yellow", mode="breath")

                # Catat token file kunci TTS sebelum PicoClaw berjalan
                token_sebelum = read_tts_token()
                jawaban = kirim_ke_picoclaw(perintah_user)
                print("Yanshee: {}".format(jawaban))

                # Tunggu jika MCP sedang membacakan jawaban secara asinkron
                tunggu_selesai_bicara()
                token_sesudah = read_tts_token()

                # Fallback: Jika MCP tidak memanggil speak_indonesian sama sekali,
                # token tidak berubah -> oapi.py yang membacakannya
                if token_sesudah == token_sebelum and jawaban:
                    print("[Fallback TTS] Membacakan respons teks dari PicoClaw...")
                    ucapkan_gtts(jawaban)

                periksa_baterai()

                YanAPI.set_robot_led(type="button", color="cyan", mode="breath")
                print("\n[STANDBY] Menunggu panggilan berikutnya...")

    except KeyboardInterrupt:
        print("\nProgram dihentikan.")
    finally:
        YanAPI.set_robot_led(type="button", color="white", mode="on")

if __name__ == "__main__":
    main()
