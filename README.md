# TD-PackMan

TouchDesigner 프로젝트별 Python 패키지 매니저.

TD는 하나의 Python 환경을 모든 프로젝트가 공유합니다. TD-PackMan은 프로젝트마다 독립된 `td_packages/` 폴더를 만들어 패키지를 격리합니다.

## 기능

- 프로젝트별 Python 패키지 독립 관리 (`pip install --target`)
- tkinter 기반 UI (추가 설치 불필요)
- `requirements.txt` 자동 생성/관리
- TD Python 경로 자동 감지 (macOS / Windows)
- TD 프로젝트 시작 시 `sys.path` 자동 설정

## 사용법

### 독립 실행 (TD 밖에서)

```bash
cd TD-PackMan
python -m tdpm /path/to/your/td/project
```

### TouchDesigner 안에서

1. `td/td_packman_init.py` 내용을 Text DAT에 붙여넣기
2. Execute DAT의 `onStart`에서 해당 Text DAT을 `run()`
3. 패키지 매니저 UI를 열려면: `launch_packman()` 호출

### 프로젝트 공유

```bash
# 상대방이 requirements.txt로 동일 환경 복원
# UI에서 "requirements.txt에서 설치" 버튼 클릭
```

## 프로젝트 구조

```
TD-PackMan/
├── tdpm/                    # Python 패키지
│   ├── __init__.py
│   ├── __main__.py          # CLI 진입점
│   ├── manager.py           # 코어 로직
│   └── ui.py                # tkinter UI
├── td/                      # TD용 스크립트
│   ├── td_packman_init.py   # TD 시작 시 초기화
│   └── td_packman_launch.py # UI 실행
├── .gitignore
└── README.md
```

## 동작 원리

1. 프로젝트 폴더에 `td_packages/` 디렉토리 생성
2. `pip install --target=./td_packages/` 로 패키지 설치
3. `sys.path.insert(0, 'td_packages/')` 로 import 가능하게 설정
4. `requirements.txt` 자동 동기화

## 요구사항

- Python 3.9+ (TouchDesigner 내장 Python)
- tkinter (Python 기본 포함)
