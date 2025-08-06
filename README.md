# JARVIS Hand Control System 🖐️

아이언맨의 JARVIS처럼 손 제스처로 컴퓨터를 제어하는 시스템입니다.

## 주요 기능

- 실시간 손 제스처 인식
- 제스처를 통한 컴퓨터 제어
- 음성 피드백
- 커스터마이즈 가능한 제스처-명령 매핑
- 직관적인 웹 인터페이스

## 지원 제스처(업데이트중)

- ✊ 주먹: 정지 (음악/영상 정지)
- ✋ 손바닥: 실행 (다음 슬라이드)
- 👉 손가락 가리키기: 선택 (창 전환)
- 🤟 V자: 시작 (시스템 시작)
- 👋 흔들기: 종료 (창 닫기)

## 설치 방법

1. 필요한 패키지 설치:

```bash
pip install -r requirements.txt
```

2. YOLOv8 손 인식 모델 다운로드:

- [YOLOv8 GitHub](https://github.com/ultralytics/yolov8)에서 `yolov8n-hand.pt` 모델을 다운로드
- 다운로드한 모델을 `models` 폴더에 저장

## 실행 방법

```bash
streamlit run app.py
```

## 설정 커스터마이징 ⚙️

`config.yaml` 파일에서 다음 설정을 변경할 수 있습니다:

- 제스처별 명령 매핑
- 모델 설정 (경로, 신뢰도 임계값)
- 카메라 설정
- UI 설정

## 시스템 요구사항 📋

- Python 3.8 이상
- 웹캠
- Mac OS (음성 피드백 기능용, 선택사항)
