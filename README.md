# cwnuimlab.github.io
Intelligent Immersive Media Lab, Changwon National University

국립창원대학교 지능형 실감미디어 연구실.
- 예정 URL: https://cwnuimlab.github.io/
- 대상 저장소: https://github.com/cwnuimlab/cwnuimlab.github.io
- main / root / 정적 HTML5, CSS3, Vanilla JS
- 상태: 파일 제작 및 HTTP 브라우저 테스트 완료, GitHub 쓰기 및 관리 권한 부족으로 미배포.

## 로컬 실행
    python build.py
    python -m http.server 8000
http://localhost:8000/ 접속. Python 3 표준 라이브러리 외 빌드 의존성 없음.

## 구조
- index.html 및 각 하위 페이지 index.html: 빌드 HTML
- data/: 콘텐츠 JSON
- assets/css/style.css, assets/js/main.js, assets/images/: UI 및 실제 원본 이미지
- build.py: JSON을 정적 HTML로 생성
- docs/: 이전 기록, 이미지 출처, 유지보수, 배포, 테스트

## 상세 문서
- [유지보수](docs/maintenance.md)
- [배포](docs/deployment.md)
- [이전 보고서](docs/migration-report.md)
- [원본 목록](docs/source-inventory.md)
- [디자인 비교](docs/design-comparison.md)
- [테스트](docs/test-report.md)
