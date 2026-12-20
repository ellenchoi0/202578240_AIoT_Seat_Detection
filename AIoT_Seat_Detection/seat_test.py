# -*- coding: utf-8 -*-
"""
Mobius MQTT 알림 → 감정 기반 Minecraft 블록 제어 (플레이어 현재 위치 기준, 오프셋 제거판)
"""
import time
import json
import requests
import paho.mqtt.client as mqtt
from mcpi.minecraft import Minecraft
from mcpi.connection import RequestError

# ========= Mobius / MQTT 설정 =========
MOBIUS_HOST = "192.168.10.101"
HTTP_PORT   = 7579
CSE_BASE    = "Mobius"
CSE_ID      = "Mobius2"

MQTT_HOST   = "192.168.10.101"
MQTT_PORT   = 1883

AE_NAME     = "AIDLab-Test"
AE_ID       = f"S{AE_NAME}"
CLIENT_ID   = "seat_detection"

CNT_NAME    = "facial_recognition"
SUB_RN      = "sub_seat_face"

# ========= Minecraft 연결 =========
mc = Minecraft.create()  # 동일 PC면 기본값(=localhost,4711)

# ========= 감정 → 블록 매핑 =========
EMOTION_BLOCKS = {
    "EMPTY": (35, 13),
    "OCCUPIED": (35, 11),
    "TEMP_ABSENCE": (35, 4),
    "LONG_ABSENCE": (35, 14),
}

DEFAULT_BLOCK = (35, 0)

DISTANCE_LIMIT = 10.7
ABSENCE_LIMIT = 10

seat = {
    "face": None,
    "distance": None,
    "absence_start": None,
    "status": None
}

# ========= 플레이어 기준 상대 오프셋 (머리 위) =========
DX, DY, DZ = 0, +2, 0  # 필요시 슷자를 바꿔서 위치 조정 (기본: 머리 위)

def _get_player_pos():
    """플레이어 현재 좌표(기본 바인딩 → 없으면 첫 접속자)."""
    try:
        return mc.player.getTilePos()
    except Exception:
        pass
    ids_csv = mc.conn.sendReceive(b"world.getPlayerIds")  # b"id1,id2,...
    ids = [int(x) for x in ids_csv.split(b",") if x]
    if not ids:
        raise RequestError(b"no players online")
    return mc.entity.getTilePos(ids[0])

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
            "enc": {"net": [3]},  # CIN create 알림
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

# ========= MQTT 콜백 =========
def judge_seat():

    # 두 센서 데이터가 모두 수신되었는지 확인
    if seat["face"] is None or seat["distance"] is None:
        return

    # 얼굴이 검출된 경우
    if seat["face"] == "1":

        status = "OCCUPIED"
        seat["absence_start"] = None

    # 얼굴과 물체가 모두 없는 경우
    elif seat["distance"] >= DISTANCE_LIMIT:

        status = "EMPTY"
        seat["absence_start"] = None

    # 얼굴은 없지만 물체가 있는 경우
    else:

        # 자리 비움 시작 시간 저장
        if seat["absence_start"] is None:
            seat["absence_start"] = time.time()

        # 자리 비움 경과 시간 계산
        elapsed = time.time() - seat["absence_start"]

        if elapsed >= ABSENCE_LIMIT:
            status = "LONG_ABSENCE"
        else:
            status = "TEMP_ABSENCE"

    # 좌석 상태가 변경된 경우 블록 변경
    if seat["status"] != status:

        place_emotion_block(status)
        seat["status"] = status

        print(f"[SEAT] {status}")

def on_message(client, userdata, msg):

    try:

        payload = json.loads(msg.payload.decode())
        cin = payload["pc"]["m2m:sgn"]["nev"]["rep"]["m2m:cin"]

        label = str(cin["con"]).strip()

        # 얼굴 검출 결과 저장
        if label == "0" or label == "1":

            seat["face"] = label
            print(f"[NOTI] Face = {label}")

        # 초음파 거리 결과 저장
        else:

            seat["distance"] = float(label)
            print(f"[NOTI] Distance = {label}")

        # 좌석 상태 판단
        judge_seat()

    except Exception as e:

        print("[PARSE-ERROR]", e)

# ========= 실행 =========
if __name__ == "__main__":

    # 빈 좌석
    seat["face"] = "0"
    seat["distance"] = 12.7
    judge_seat()
    time.sleep(3)

    # 이용 중
    seat["face"] = "1"
    seat["distance"] = 8.7
    judge_seat()
    time.sleep(3)

    # 일시적 자리 비움
    seat["face"] = "0"
    seat["distance"] = 8.7
    judge_seat()
    time.sleep(11)

    # 장시간 자리 비움
    judge_seat()
    time.sleep(3)

    # 이용자 복귀
    seat["face"] = "1"
    judge_seat()
    time.sleep(3)

    # 빈 좌석
    seat["face"] = "0"
    seat["distance"] = 12.7
    judge_seat()