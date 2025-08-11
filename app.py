import cv2
import numpy as np
import streamlit as st
import yaml
import pyautogui
import os
import mediapipe as mp
from pathlib import Path
import subprocess
import time

class JarvisHandControl:
    def __init__(self, config_path="config.yaml"):
        # 설정 로드
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
         
        # MediaPipe Hands 초기화
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # 웹캠 설정
        self.camera = cv2.VideoCapture(self.config["camera"]["device"])
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.config["camera"]["width"])
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config["camera"]["height"])
        
        # 제스처 명령 매핑
        self.gestures = self.config["gestures"]
        
        # 앱 경로
        self.apps = self.config["apps"]
        # 앱 표시 이름 (설치 경로나 표시명이 다른 경우 대비)
        self.app_display_names = {
            "vscode": "Visual Studio Code",
            "browser": "Google Chrome",
            "terminal": "Terminal",
            "keynote": "Keynote",
            "music": "Music",
        }
        
        # UI 초기화
        self.setup_ui()
    
    def setup_ui(self):
        """Streamlit UI 설정"""
        st.set_page_config(
            page_title=self.config["ui"]["title"],
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        st.title(self.config["ui"]["title"])
        
        # 사이드바에 제스처 목록 표시
        st.sidebar.title("인식 가능한 제스처")
        for gesture, info in self.gestures.items():
            st.sidebar.write(f"• {info['name']} ({gesture}): {info['command']}")
    
    def launch_app(self, app_name):
        """앱 실행"""
        try:
            if app_name in self.apps:
                subprocess.run(["open", self.apps[app_name]], check=True)
                return True
            # 설정에 경로가 없으면 표시 이름으로 시도
            if app_name in self.app_display_names:
                subprocess.run(["open", "-a", self.app_display_names[app_name]], check=True)
                return True
        except subprocess.CalledProcessError:
            st.error(f"{app_name} 실행 중 오류가 발생했습니다.")
            return False
        return False
    
    def execute_command(self, gesture):
        """제스처에 매핑된 명령 실행"""
        if gesture not in self.gestures:
            return
        
        command_info = self.gestures[gesture]
        actions = command_info["actions"]
        
        for action in actions:
            # 단축키 시퀀스
            if isinstance(action, list):
                pyautogui.hotkey(*action)
                continue

            # 대기 (예: "wait_1500" -> 1.5초 대기)
            if isinstance(action, str) and action.startswith("wait_"):
                try:
                    delay_ms = int(action.split("_", 1)[1])
                    time.sleep(max(delay_ms, 0) / 1000.0)
                except Exception:
                    pass
                continue

            # URL 열기 (기본 브라우저 또는 설정된 브라우저)
            if isinstance(action, str) and action.startswith("open_url:"):
                url = action.split(":", 1)[1].strip()
                try:
                    if "browser" in self.apps:
                        subprocess.run(["open", "-a", self.apps["browser"], url], check=True)
                    else:
                        subprocess.run(["open", url], check=True)
                except subprocess.CalledProcessError:
                    st.error(f"URL 열기 실패: {url}")
                continue

            # 앱 실행들
            if action == "launch_vscode":
                self.launch_app("vscode")
                continue
            if action == "launch_browser":
                self.launch_app("browser")
                continue
            if action == "launch_terminal":
                self.launch_app("terminal")
                continue
            if action == "launch_keynote":
                self.launch_app("keynote")
                continue
            if action == "launch_music":
                self.launch_app("music")
                continue

            # 키노트 프레젠테이션 제어
            if action == "start_slideshow":
                os.system('osascript -e "tell application \"Keynote\" to activate"')
                os.system('osascript -e "tell application \"System Events\" to keystroke \"p\" using {command down, option down}"')
                continue

            # 음악 제어 (Apple Music)
            if action == "music_play_pause":
                os.system('osascript -e "tell application \"Music\" to playpause"')
                continue
            if action == "music_next":
                os.system('osascript -e "tell application \"Music\" to next track"')
                continue
            if action == "music_prev":
                os.system('osascript -e "tell application \"Music\" to previous track"')
                continue
            if action == "music_pause":
                os.system('osascript -e "tell application \"Music\" to pause"')
                continue

            # 시스템 제어
            if action == "volume_up":
                os.system('osascript -e "set volS to output volume of (get volume settings)" -e "set volume output volume (min of {(volS + 10), 100})"')
                continue
            if action == "volume_down":
                os.system('osascript -e "set volS to output volume of (get volume settings)" -e "set volume output volume (max of {(volS - 10), 0})"')
                continue
            if action == "volume_mute":
                os.system('osascript -e "set volume with output muted"')
                continue
            if action == "mission_control":
                pyautogui.hotkey("ctrl", "up")
                continue
            if action == "screenshot":
                pyautogui.hotkey("shift", "command", "4")
                continue

            if action == "system_start":
                st.success("시스템이 시작되었습니다!")
                continue

            # 단일 키 입력 기본값
            pyautogui.press(action)
        
        # 음성 피드백 (Mac OS)
        if "voice_feedback" in command_info:
            os.system(f'say "{command_info["voice_feedback"]}"')
    
    def detect_gesture(self, frame):
        """MediaPipe를 사용하여 손 제스처 감지"""
        # BGR을 RGB로 변환
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # MediaPipe 처리
        results = self.hands.process(rgb_frame)
        
        gesture = None
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 손 랜드마크 그리기
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # 제스처 분석
                landmarks = []
                for lm in hand_landmarks.landmark:
                    landmarks.append([lm.x, lm.y, lm.z])
                
                # 제스처 판단 로직
                thumb_tip = landmarks[4]
                index_tip = landmarks[8]
                middle_tip = landmarks[12]
                ring_tip = landmarks[16]
                pinky_tip = landmarks[20]
                
                # 주먹 (모든 손가락이 접혀있음)
                if all(landmarks[i][1] > landmarks[i-2][1] for i in [8, 12, 16, 20]):
                    gesture = "fist"
                # 손바닥 (모든 손가락이 펴져있음)
                elif all(landmarks[i][1] < landmarks[i-2][1] for i in [8, 12, 16, 20]):
                    gesture = "palm"
                # V자 (검지와 중지만 펴져있음)
                elif (landmarks[8][1] < landmarks[6][1] and 
                      landmarks[12][1] < landmarks[10][1] and
                      landmarks[16][1] > landmarks[14][1] and
                      landmarks[20][1] > landmarks[18][1]):
                    gesture = "peace"
                # 손가락 가리키기 (검지만 펴져있음)
                elif (landmarks[8][1] < landmarks[6][1] and
                      all(landmarks[i][1] > landmarks[i-2][1] for i in [12, 16, 20])):
                    gesture = "point"
                # L자 모양 (검지와 엄지만 펴져있음)
                elif (landmarks[8][1] < landmarks[6][1] and
                      landmarks[4][0] < landmarks[3][0] and
                      all(landmarks[i][1] > landmarks[i-2][1] for i in [12, 16, 20])):
                    gesture = "l_shape"
                # OK 사인 (엄지와 검지가 둥글게 만나고 나머지 손가락은 펴짐)
                elif (np.linalg.norm(np.array([thumb_tip[0], thumb_tip[1]]) - 
                                   np.array([index_tip[0], index_tip[1]])) < 0.1 and
                      all(landmarks[i][1] < landmarks[i-2][1] for i in [12, 16, 20])):
                    gesture = "ok_sign"
                
        return frame, gesture
    
    def run(self):
        """메인 실행 루프"""
        if not self.camera.isOpened():
            st.error("웹캠을 열 수 없습니다!")
            return
        
        # 웹캠 화면 표시 영역
        frame_window = st.image([])
        status_text = st.empty()
        
        try:
            while True:
                ret, frame = self.camera.read()
                if not ret:
                    st.error("웹캠 프레임을 읽을 수 없습니다!")
                    break
                
                # 손 제스처 감지
                processed_frame, gesture = self.detect_gesture(frame)
                
                # 제스처가 감지되면 명령 실행
                if gesture:
                    self.execute_command(gesture)
                    status_text.success(f"제스처 감지됨: {gesture}")
                else:
                    status_text.info("손을 카메라 앞에 보여주세요.")
                
                # 프레임 표시
                frame_window.image(processed_frame, channels="BGR")
                
        except Exception as e:
            st.error(f"오류 발생: {str(e)}")
        finally:
            self.camera.release()
            self.hands.close()

if __name__ == "__main__":
    app = JarvisHandControl()
    app.run()