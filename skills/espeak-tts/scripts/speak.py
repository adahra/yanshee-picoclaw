#!/usr/bin/env python3
import argparse
import re
import shutil
import subprocess
import sys

def clean_markdown(text: str) -> str:
    text = re.sub(r"```[\s\(\S\)]*?```", " blok kode ", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"[#*_>\[\]]", "", text)
    return " ".join(text.split())

def main():
    parser = argparse.ArgumentParser(description="eSpeak NG wrapper untuk Oh My Pi")
    parser.add_argument("text", help="Teks yang akan dibacakan")
    parser.add_argument("-v", "--voice", default="id", help="Kode bahasa (default: id)")
    parser.add_argument("-s", "--speed", type=int, default=160, help="Kecepatan kata per menit")
    parser.add_argument("-w", "--wav", help="Simpan ke file WAV alih-alih diputar langsung")
    args = parser.parse_args()

    if not shutil.which("espeak-ng"):
        print("Error: espeak-ng belum terpasang di sistem.", file=sys.stderr)
        sys.exit(1)

    cleaned = clean_markdown(args.text)
    cmd = ["espeak-ng", "-v", args.voice, "-s", str(args.speed)]
    
    if args.wav:
        cmd.extend(["-w", args.wav])
    cmd.append(cleaned)

    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    main()

