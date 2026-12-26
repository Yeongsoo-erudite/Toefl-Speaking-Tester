# Toefl-Speaking-Tester

2026년 개편 토플 스피킹을 출퇴근길에 듣고 따라 말하며 연습하는 웹 페이지입니다.

- **Listen and Repeat**: 10개 상황, 70문장. 두 번 따라하기, 끊어서 쌓기, 실전(한 번 듣고 8~12초 안에 반복)
- **Take an Interview**: 10개 주제, 40문항. 45초 안에 끝나는 모범 답변, 문장별 따라하기, 실전 45초
- 통근 시간(10~45분)에 맞춘 코스 재생, 별표 모음, 녹음 비교, MP3 저장

문항과 답변은 시험 형식에 맞춰 새로 만든 연습용이며 ETS 기출이 아닙니다. TOEFL은 ETS의 상표이고, 이 저장소는 ETS와 관련이 없습니다.

## 실행

GitHub Pages에서 `main` 브랜치의 루트(`/`)를 게시하거나, 로컬에서 아래처럼 엽니다. `index.html`을 파일로 바로 열면 오디오를 불러오지 못합니다.

```
python3 -m http.server 8000
```

진도와 별표는 사용한 브라우저에만 저장됩니다.

## 구성

- `index.html`: 페이지 전체(화면, 재생기)
- `data.json`: 문항, 번역, 오디오 위치
- `lr-*.mp3`, `iv-*.mp3`, `fx.mp3`: 합성 음성과 신호음
- `tools/lr.txt`, `tools/iv.txt`: 문항 원본
- `tools/generate_audio.py`: 원본에서 오디오와 `data.json`을 만드는 스크립트. `kokoro-onnx`, `ffmpeg`, 그리고 [kokoro-onnx 배포 페이지](https://github.com/thewh1teagle/kokoro-onnx/releases)의 `kokoro-v1.0.onnx`, `voices-v1.0.bin`이 필요합니다. `tools` 폴더에서 실행하면 `out/`에 결과가 생깁니다.
