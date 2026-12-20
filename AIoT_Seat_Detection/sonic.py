import RPi.GPIO as GPIO
import time

GPIO.cleanup()  # GPIO 초기화 (재실행시 오류 방지)
GPIO.setmode(GPIO.BCM)  # GPIO 번호로 핀을 지정
GPIO.setwarnings(False)  # 경고 메시지 무시 (여러번 실행시 발생)

TRIG = 23  # GPIO 23 = 16번 핀
ECHO = 24  # GPIO 24 = 18번 핀

print("초음파 거리 측정기")  # 초기화 전 시작 메시지 출력

GPIO.setup(TRIG, GPIO.OUT)  # TRIG핀을 출력으로 설정
GPIO.setup(ECHO, GPIO.IN)  # ECHO핀을 입력으로 설정

GPIO.output(TRIG, False)  # TRIG핀을 LOW로 설정

print("초음파 출력 초기화됨")  # 초기화 후 메시지 출력
time.sleep(2)  # 센서 안정화를 위한 딜레이 (2초)

try:
    while True:
        GPIO.output(TRIG, True)  # TRIG핀을 HIGH로 설정 (펄스 발생)
        time.sleep(0.00001)  # 10uS(마이크로세컨드)의 펄스 발생을 위한 딜레이
        GPIO.output(TRIG, False)  # TRIG핀을 LOW로 설정 (펄스 종료)

        while GPIO.input(ECHO) == 0:  # Echo핀의 입력이 LOW인 동안
            start = time.time()  # Echo핀 상승 시간값 저장

        while GPIO.input(ECHO) == 1:  # Echo핀의 입력이 HIGH인 동안
            stop = time.time()  # Echo핀 하강 시간값 저장

        check_time = stop - start  # 펄스가 진행된 시간 계산
        distance = check_time * 34300 / 2  # 거리 계산 (cm 단위)

        sendCIN("sonic", str(distance))  # &Cube로 거리값 전송
        print("Distance : %.1f cm" % distance)  # 터미널에 거리값 출력

        time.sleep(0.4)  # 0.4초 대기 (센서 안정화)

except KeyboardInterrupt:
    print("거리 측정 완료 ")  # Ctrl+C 입력시 종료 메시지
    GPIO.cleanup()  # GPIO 초기화