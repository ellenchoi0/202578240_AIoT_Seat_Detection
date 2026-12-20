
# AIoT 기반 그린나래 라운지 자리 비움 감지 시스템

## 1. 프로젝트 개요

얼굴 검출과 초음파 센서를 활용하여 교내 그린나래 라운지의 좌석 이용 상태를 판단하고, Minecraft 가상 공간에 실시간으로 반영하는 AIoT 시스템을 구현하였다.

## 2. 개발 환경

- Raspberry Pi 5
- 초음파 센서 HC-SR04
- 웹캠
- Python
- MediaPipe
- OpenCV
- nCube
- Mobius
- Resource Browser
- MQTT
- Minecraft

## 3. 시스템 구성

AIoT 디바이스에서 수집한 얼굴 검출 결과와 초음파 거리 측정값을 nCube를 통해 Mobius IoT 서버에 전송한다.

리소스 브라우저에서 수집된 데이터를 확인하고, MQTT를 통해 전달받은 데이터를 기반으로 Minecraft의 좌석 상태를 변경한다.

## 4. 좌석 상태 판단 기준

| 색상 | 좌석 상태 | 판단 조건 |
|---|---|---|
| 초록색 | 빈 좌석 | 얼굴 미검출, 거리 10.7cm 이상 |
| 파란색 | 좌석 이용 중 | 얼굴 검출 |
| 노란색 | 일시적인 자리 비움 | 얼굴 미검출, 거리 10.7cm 미만, 기준 시간 미경과 |
| 빨간색 | 장시간 자리 비움 | 얼굴 미검출, 거리 10.7cm 미만, 기준 시간 경과 |

장시간 자리 비움의 기준은 30분으로 설정하였으며, 데모 영상에서는 동작 확인을 위해 10초로 단축하였다.

## 5. 소스코드 구성

| 파일명 | 설명 |
|---|---|
| conf.js | nCube 및 Mobius 연결 설정 |
| sonic.py | 초음파 센서 거리 측정 |
| facial_recognition_mp.py | MediaPipe 기반 얼굴 검출 |
| seat_detection.py | 최종 좌석 상태 판단 및 Minecraft 제어 |
| seat_demo.py | 10초 기준 통합 실험 및 시연 |
| seat_test.py | 테스트 데이터를 이용한 좌석 상태 검증 |

## 6. AI 모델

MediaPipe BlazeFace Short Range 모델을 사용하였다.

모델 다운로드:
https://huggingface.co/litert-community/MediaPipe-FaceDetector-BlazeFace-Short-Range/resolve/main/blaze_face_short_range.tflite

## 7. 개발 과정

강의자료 Section 3의 nCube 디바이스 실습 코드와
Section 5의 Minecraft 디지털 트윈 구현 코드를 기반으로 개발하였다.

ChatGPT를 활용하여 기존 표정인식 코드를 MediaPipe 기반 얼굴 검출 방식으로 수정하고, 초음파 센서의 거리 측정값과 얼굴 검출 결과를 함께 사용하는 좌석 상태 판단 기능을 구현하였다.

## 8. 데모 영상

유튜브 링크: https://youtu.be/gew5cafBr9s](https://youtu.be/K-oKip6Qd10
