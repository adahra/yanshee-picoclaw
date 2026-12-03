#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import yanshee_mcp as ym

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Gunakan: python3 yanshee_cli.py <tool_name> '<json_args>'"}))
        sys.exit(1)

    tool_name = sys.argv[1]
    raw_args = sys.argv[2] if len(sys.argv) > 2 else "{}"

    try:
        kwargs = json.loads(raw_args)
    except Exception as e:
        print(json.dumps({"error": "Format JSON argumen salah: {}".format(e)}))
        sys.exit(1)

    tool_map = {
        "status": ym.get_robot_status,
        "volume": ym.set_robot_volume,
        "led": ym.set_robot_led,
        "speak_id": ym.speak_indonesian,
        "motions": ym.list_available_motions,
        "play_motion": ym.play_motion,
        "stop_motion": ym.stop_motion,
        "walk": ym.walk_gait,
        "set_servos": ym.set_servo_angles,
        "get_servos": ym.get_servo_angles,
        "sensors": ym.read_all_sensors,
        "vision": ym.analyze_vision,
    }

    if tool_name not in tool_map:
        print(json.dumps({"error": "Tool '{}' tidak ditemukan.".format(tool_name), "available": list(tool_map.keys())}))
        sys.exit(1)

    try:
        result = tool_map[tool_name](**kwargs)
        print(result)
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

if __name__ == "__main__":
    main()
