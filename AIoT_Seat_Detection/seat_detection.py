# -*- coding: utf-8 -*-
# Mobius MQTT 알림을 이용한 좌석 상태 기반 Minecraft 제어

import time
import json
import requests
import paho.mqtt.client as mqtt
from mcpi.minecraft import Minecraft
from mcpi.connection import RequestError

# ========= Mobius / MQTT 설정 =========
MOBIUS_HOST = "192.168.10.101"
HTTP_PORT = 7579
CSE_BASE = "Mobius"
CSE_ID = "Mobius2"

MQTT_HOST = "192.168.10.101"
MQTT_PORT = 1883
AE_NAME = "AIDLab-Test"
AE_ID = f"S{AE_NAME}"
CLIENT_ID = "seat_detection"

CNT_NAME = "facial_recognition"
SUB_RN = "sub_seat_face"

# ========= Minecraft 연결 =========
mc = Minecraft.create()

# ========= 좌석 상태별 블록 설정 =========
EMOTION_BLOCKS = {
    "EMPTY": (35, 13),
    "OCCUPIED": (35, 11),
    "TEMP_ABSENCE": (35, 4),
    "LONG_ABSENCE": (35, 14),
}
DEFAULT_BLOCK = (35, 0)

DISTANCE_LIMIT = 10.7
ABSENCE_LIMIT = 1800

seat = {
    "face": None,
    "distance": None,
    "absence_start": None,
    "status": None
}

# ========= Minecraft 블록 변경 =========
def place_emotion_block(label: str):
    bid, data = EMOTION_BLOCKS.get(label, DEFAULT_BLOCK)
    X, Y, Z = -37, 10, 20
    try:
        mc.setBlock(X, Y, Z, bid, data)
        mc.postToChat(f"[Seat] {label}")
    except Exception as e:
        print(f"[MC-ERROR] {e}")

# ========= Mobius 구독 생성 =========
def ensure_subscription(cnt_name, sub_rn):
    url = f"http://{MOBIUS_HOST}:{HTTP_PORT}/{CSE_BASE}/{AE_NAME}/{cnt_name}"
    headers = {
        "Accept": "application/json",
        "X-M2M-RI": "ri-sub",
        "X-M2M-Origin": AE_ID,
        "Content-Type": "application/vnd.onem2m-res+json; ty=23",
    }
    payload = {
        "m2m:sub": {
            "rn": sub_rn,
            "enc": {"net": [3]},
            "nu": [f"mqtt://{MQTT_HOST}/{AE_ID}?ct=json"],
            "exc": 0,
        }
    }
    res = requests.post(url, headers=headers, json=payload, timeout=5)
    if res.status_code == 201:
        print("[SUB] created")
    elif res.status_code == 409:
        print("[SUB] already exists → OK")
    else:
        print(f"[SUB-ERROR] {res.status_code} {res.text}")

# ========= 좌석 상태 판단 =========
def judge_seat():
    print("Face:", seat["face"], "Distance:", seat["distance"])
    if seat["face"] is None or seat["distance"] is None:
        return

    if seat["face"] == "1":
        status = "OCCUPIED"
        seat["absence_start"] = None
    elif seat["distance"] >= DISTANCE_LIMIT:
        status = "EMPTY"
        seat["absence_start"] = None
    else:
        if seat["absence_start"] is None:
            seat["absence_start"] = time.time()

        elapsed = time.time() - seat["absence_start"]

        if elapsed >= ABSENCE_LIMIT:
            status = "LONG_ABSENCE"
        else:
            status = "TEMP_ABSENCE"

    if seat["status"] != status:
        place_emotion_block(status)
        seat["status"] = status
        print(f"[SEAT] {status}")

# ========= MQTT 데이터 수신 =========
def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        cin = payload["pc"]["m2m:sgn"]["nev"]["rep"]["m2m:cin"]
        label = str(cin["con"]).strip()

        if label == "0" or label == "1":
            seat["face"] = label
            print(f"[NOTI] Face = {label}")
        else:
            seat["distance"] = float(label)
            print(f"[NOTI] Distance = {label}")

        judge_seat()

    except Exception as e:
        print("[PARSE-ERROR]", e)

# ========= 프로그램 실행 =========
if __name__ == "__main__":
    ensure_subscription("facial_recognition", "sub_seat_face")
    ensure_subscription("sonic", "sub_seat_sonic")

    client = mqtt.Client(client_id=CLIENT_ID, clean_session=True)
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    topic = f"/oneM2M/req/{CSE_ID}/{AE_ID}/json"
    client.subscribe(topic, qos=0)
    print(f"[MQTT] Subscribed : {topic}")
    client.loop_forever()
