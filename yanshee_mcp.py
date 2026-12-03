#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import re
import time
import json
import fcntl
import tempfile
import subprocess
from gtts import gTTS
import YanAPI

# Inisialisasi koneksi ke REST API lokal Yanshee
ROBOT_IP = os.getenv("YANSHEE_IP", "127.0.0.1")
YanAPI.yan_api_init(ROBOT_IP)

AUDIO_LOCK_FILE = "/tmp/yanshee_tts.lock"

# ==============================================================================
# 1. UTILITAS AUDIO & PEMBERSIH TEKS
# ==============================================================================

def format_teks_natural(teks):
    """Membersihkan simbol markdown dan memberi jeda napas alami untuk espeak-ng."""
    if not isinstance(teks, str):
        teks = str(teks)
    teks = teks.replace("*", "").replace("#", "").replace("`", "").replace("_", " ")
    teks = teks.replace(",", ", ").replace(".", ". ").replace("?", "? ").replace("!", "! ")
    teks = re.sub(r'\s+', ' ', teks).strip()
    return teks

def ucapkan_gtts(teks):
    """Mengucapkan kalimat Bahasa Indonesia secara instan & natural via espeak-ng."""
    teks_bersih = format_teks_natural(teks)
    if not teks_bersih:
        return False
    # Pastikan file kunci ada (r+ membutuhkannya)
    if not os.path.exists(AUDIO_LOCK_FILE):
        open(AUDIO_LOCK_FILE, "w").close()
    lock_fp = open(AUDIO_LOCK_FILE, "r+")
    try:
        fcntl.flock(lock_fp, fcntl.LOCK_EX)
        # Baca token lalu increment (sequence number) untuk koordinasi dengan oapi.py.
        # oapi.py membaca token ini; jika tidak berubah setelah panggilan PicoClaw,
        # berarti MCP tidak menyalahtugaskan TTS -> oapi.py jadi fallback.
        lock_fp.seek(0)
        existing = lock_fp.read().strip()
        try:
            token = int(existing) + 1
        except ValueError:
            token = 1
        lock_fp.seek(0)
        lock_fp.truncate()
        lock_fp.write(str(token))
        lock_fp.flush()

        YanAPI.set_robot_led(type="button", color="green", mode="on")

        subprocess.run(
            [
                "espeak-ng",
                "-v", "id+f3",
                "-s", "135",
                "-p", "58",
                "-a", "180",
                "-g", "6",
                "-k", "5",
                teks_bersih
            ],
            check=False
        )

        YanAPI.set_robot_led(type="button", color="white", mode="on")
        return True
    finally:
        fcntl.flock(lock_fp, fcntl.LOCK_UN)
        lock_fp.close()

# ==============================================================================
# 2. DEFINISI FUNGSI AKSI ROBOT (YANSHEE)
# ==============================================================================

def get_robot_status():
    battery = YanAPI.get_robot_battery_info()
    volume = YanAPI.get_robot_volume_value()
    mode = YanAPI.get_robot_mode()
    fall_mgmt = YanAPI.get_robot_fall_management_state()
    return json.dumps({
        "battery": battery.get("data", battery),
        "volume": volume,
        "mode": mode.get("data", mode),
        "fall_management": fall_mgmt.get("data", fall_mgmt)
    }, ensure_ascii=False)

def set_robot_volume(volume):
    vol = max(0, min(100, int(volume)))
    success = YanAPI.set_robot_volume_value(vol)
    return json.dumps({"success": success, "volume": vol})

def set_robot_led(led_type, color, mode):
    res = YanAPI.set_robot_led(type=led_type, color=color, mode=mode)
    return json.dumps(res, ensure_ascii=False)

def speak_indonesian(text):
    ok = ucapkan_gtts(text)
    return json.dumps({"success": ok, "spoken": text}, ensure_ascii=False)

def list_available_motions():
    motions = YanAPI.get_motion_list_value()
    builtin = ["reset", "raise", "crouch", "stretch", "come on", "wave", "bend", "walk", "turn around", "head", "bow"]
    return json.dumps({
        "builtin_primitives": builtin,
        "installed_motions": motions
    }, ensure_ascii=False)

def play_motion(name="reset", direction="", speed="normal", repeat=1, wait_complete=True):
    safe_repeat = max(1, min(10, int(repeat)))
    if wait_complete:
        success = YanAPI.sync_play_motion(name=name, direction=direction, speed=speed, repeat=safe_repeat)
        return json.dumps({"success": success, "motion": name, "direction": direction})
    else:
        res = YanAPI.start_play_motion(name=name, direction=direction, speed=speed, repeat=safe_repeat)
        return json.dumps(res, ensure_ascii=False)

def stop_motion():
    res = YanAPI.stop_play_motion()
    return json.dumps(res, ensure_ascii=False)

def walk_gait(speed_v=0, speed_h=0, steps=4, period=2, wave_arms=True):
    if int(period) == 0:
        res = YanAPI.exit_motion_gait()
        return json.dumps(res, ensure_ascii=False)
    
    safe_steps = max(1, min(30, int(steps)))
    success = YanAPI.sync_do_motion_gait(
        speed_v=max(-5, min(5, int(speed_v))),
        speed_h=max(-5, min(5, int(speed_h))),
        steps=safe_steps,
        period=max(1, min(5, int(period))),
        wave=bool(wave_arms)
    )
    return json.dumps({"success": success, "steps": safe_steps})

def set_servo_angles(angles, runtime_ms=500):
    safe_runtime = max(200, min(4000, int(runtime_ms)))
    res = YanAPI.sync_set_servo_rotate(angles=angles, runtime=safe_runtime)
    return json.dumps(res, ensure_ascii=False)

def get_servo_angles(names=None):
    if not names:
        names = [
            "RightShoulderRoll", "RightShoulderFlex", "RightElbowFlex",
            "LeftShoulderRoll", "LeftShoulderFlex", "LeftElbowFlex",
            "RightHipLR", "RightHipFB", "RightKneeFlex", "RightAnkleFB", "RightAnkleUD",
            "LeftHipLR", "LeftHipFB", "LeftKneeFlex", "LeftAnkleFB", "LeftAnkleUD",
            "NeckLR"
        ]
    res = YanAPI.get_servos_angles(names)
    return json.dumps(res, ensure_ascii=False)

def read_all_sensors():
    connected = YanAPI.get_sensors_list_value()
    data = {
        "connected_sensors": connected,
        "gyro_imu": YanAPI.get_sensors_gyro().get("data", {}),
        "ultrasonic": YanAPI.get_sensors_ultrasonic_value(),
        "infrared": YanAPI.get_sensors_infrared_value(),
        "touch": YanAPI.get_sensors_touch_value(),
        "pressure": YanAPI.get_sensors_pressure_value(),
        "environment": YanAPI.get_sensors_environment_value()
    }
    return json.dumps(data, ensure_ascii=False)

def analyze_vision(task="face_quantity"):
    if task == "face_quantity":
        res = YanAPI.sync_do_face_recognition("quantity")
    elif task == "face_expression":
        res = YanAPI.sync_do_face_recognition("expression")
    elif task == "face_recognition":
        res = YanAPI.sync_do_face_recognition("recognition")
    elif task == "face_age_gender":
        res = YanAPI.sync_do_face_recognition("gender")
    elif task == "gesture":
        res = YanAPI.sync_do_gesture_recognition()
    elif task == "color":
        res = YanAPI.sync_do_color_recognition()
    elif task == "object":
        res = YanAPI.sync_do_object_recognition()
    elif task == "qr_code":
        res = YanAPI.sync_do_QR_code_recognition(timeOut=8)
    else:
        return json.dumps({"error": "Task '{}' tidak dikenali.".format(task)})
    return json.dumps(res, ensure_ascii=False)

# ==============================================================================
# 3. REGISTRY SCHEMA & HANDLER MCP (JSON-RPC 2.0 OVER STDIO)
# ==============================================================================

TOOLS_REGISTRY = {
    "get_robot_status": {
        "func": get_robot_status,
        "description": "Memeriksa status kesehatan robot: persentase baterai, pengisian daya, volume, dan mode.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    "set_robot_volume": {
        "func": set_robot_volume,
        "description": "Mengatur volume speaker robot (0-100).",
        "inputSchema": {
            "type": "object",
            "properties": {"volume": {"type": "integer"}},
            "required": ["volume"]
        }
    },
    "set_robot_led": {
        "func": set_robot_led,
        "description": "Mengatur warna dan pola lampu LED tombol dada ('button') atau mata ('camera').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "led_type": {"type": "string", "enum": ["button", "camera"]},
                "color": {"type": "string"},
                "mode": {"type": "string", "enum": ["on", "off", "blink", "breath"]}
            },
            "required": ["led_type", "color", "mode"]
        }
    },
    "speak_indonesian": {
        "func": speak_indonesian,
        "description": "Mengucapkan kalimat dalam Bahasa Indonesia menggunakan gTTS dan speaker robot.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"]
        }
    },
    "list_available_motions": {
        "func": list_available_motions,
        "description": "Mendapatkan daftar seluruh nama gerakan (motions) yang tersedia di robot.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    "play_motion": {
        "func": play_motion,
        "description": "Menjalankan gestur/gerakan robot (wave, bow, reset, raise, crouch, stretch, come on, bend, turn around, head).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "default": "reset"},
                "direction": {"type": "string", "default": ""},
                "speed": {"type": "string", "default": "normal"},
                "repeat": {"type": "integer", "default": 1},
                "wait_complete": {"type": "boolean", "default": True}
            },
            "required": ["name"]
        }
    },
    "stop_motion": {
        "func": stop_motion,
        "description": "Menghentikan semua gerakan yang sedang berjalan.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    "walk_gait": {
        "func": walk_gait,
        "description": "Menggerakkan robot berjalan dinamis (speed_v: -5..5, speed_h: -5..5, steps: 1..30).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "speed_v": {"type": "integer", "default": 0},
                "speed_h": {"type": "integer", "default": 0},
                "steps": {"type": "integer", "default": 4},
                "period": {"type": "integer", "default": 2},
                "wave_arms": {"type": "boolean", "default": True}
            }
        }
    },
    "set_servo_angles": {
        "func": set_servo_angles,
        "description": "Mengatur sudut spesifik dari 17 servo Yanshee secara langsung.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "angles": {"type": "object"},
                "runtime_ms": {"type": "integer", "default": 500}
            },
            "required": ["angles"]
        }
    },
    "get_servo_angles": {
        "func": get_servo_angles,
        "description": "Membaca sudut posisi saat ini dari daftar servo.",
        "inputSchema": {
            "type": "object",
            "properties": {"names": {"type": "array", "items": {"type": "string"}}}
        }
    },
    "read_all_sensors": {
        "func": read_all_sensors,
        "description": "Membaca nilai giroskop/IMU, ultrasonik, inframerah, sentuh, tekanan, dan lingkungan.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    "analyze_vision": {
        "func": analyze_vision,
        "description": "Menjalankan analisis kamera 8MP (face_quantity, face_expression, face_recognition, face_age_gender, gesture, color, object, qr_code).",
        "inputSchema": {
            "type": "object",
            "properties": {"task": {"type": "string", "default": "face_quantity"}},
            "required": ["task"]
        }
    }
}

def send_response(msg_id, result=None, error=None):
    response = {"jsonrpc": "2.0", "id": msg_id}
    if error is not None:
        response["error"] = error
    else:
        response["result"] = result
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    sys.stdout.flush()

def run_stdio_server():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue

        msg_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params", {})

        if msg_id is None:
            continue

        if method == "initialize":
            send_response(msg_id, {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "YansheeRoboticsMCP", "version": "1.0.0"}
            })
        elif method == "ping":
            send_response(msg_id, {})
        elif method == "tools/list":
            tools_list = [
                {
                    "name": name,
                    "description": info["description"],
                    "inputSchema": info["inputSchema"]
                }
                for name, info in TOOLS_REGISTRY.items()
            ]
            send_response(msg_id, {"tools": tools_list})
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            if tool_name not in TOOLS_REGISTRY:
                send_response(msg_id, error={"code": -32601, "message": "Tool tidak ditemukan: {}".format(tool_name)})
                continue
            try:
                output = TOOLS_REGISTRY[tool_name]["func"](**tool_args)
                send_response(msg_id, {
                    "content": [{"type": "text", "text": str(output)}],
                    "isError": False
                })
            except Exception as e:
                send_response(msg_id, {
                    "content": [{"type": "text", "text": json.dumps({"error": str(e)})}],
                    "isError": True
                })
        else:
            send_response(msg_id, error={"code": -32601, "message": "Method tidak didukung: {}".format(method)})

if __name__ == "__main__":
    run_stdio_server()
