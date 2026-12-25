# Instagram View Analytics

Instagram 게시물·릴스의 조회수 변화를 기록하고 분석하는 로컬 데스크톱 앱입니다.

> 이 프로젝트는 실제 조회수 데이터를 기록·분석합니다. 가짜 조회수 생성, 자동 재생 트래픽, 계정/프록시 회전 기능은 포함하지 않습니다.

## 기능
- 게시물 및 릴스 URL 등록
- 조회수 스냅샷 수동 기록
- 최초 기록 대비 증가량 및 최근 변화량 계산
- SQLite 로컬 데이터베이스 저장

## 실행
Python 3.10 이상을 권장합니다.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## 데이터
데이터베이스는 실행 시 `data/instagram.db`에 자동 생성됩니다.

## 참고
Instagram의 개인별 시청자 목록은 일반 게시물·릴스 조회수 분석 API에서 제공되지 않습니다. 실제 인사이트 연동은 Meta가 허용하는 계정 유형과 권한 범위에서 별도로 구현합니다.
