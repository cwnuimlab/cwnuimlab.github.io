# 유지보수

Python 3로 data JSON을 수정하고 python build.py 실행 후 python -m http.server 8000으로 http://localhost:8000/ 확인. HTML은 사전 렌더링하여 런타임 JSON 실패에도 빈 화면이 되지 않는다. @/는 빌드시 페이지별 상대 경로로 변환.

## 구성원
data/members.json의 professor 및 people.sections. 해당 프로필 section의 columns 배열 내 html과 text를 수정. 신규 사진은 assets/images/members/에 저장 후 html의 src="@/assets/images/members/파일명.jpg"를 지정. image_count를 수정. 기존 프로필 section을 복사, id를 유일한 값으로 설정, 실제 이름·공개 이메일·연구분야 갱신. 삭제는 해당 section을 제거. 졸업 전환은 Alumni 제목 이후로 이동하고 실제 학위/소속/졸업논문 갱신. 교수 정보는 professor.sections.

## 연구실적
data/publications.json categories 아래 유형에 새 항목을 추가. 예시 형식(실제 논문 아님):
    {"citation":"[번호] 저자. 제목. 저널, 권(호), 페이지. 2026.12.","html":"<p>[번호] 저자. 제목. 저널, 권(호), 페이지. 2026.12.</p>","year":"2026","doi_or_url":""}
DOI가 실제 존재하면 HTML 링크를 href로 추가. 동일 연도 순서는 배열 순서, 연도별 내림차순은 빌드 자동. 국제/국내 저널, 학술대회, 챕터·프로시딩, 도서, 특허는 기존 유형을 사용. 원본 서지를 보존하며 미확인 등재 정보는 추가하지 않음.

## 과제·연구·소식
- projects.json: R&D/Non-R&D 섹션의 HTML 문단 추가. 실제 기간, 기관, 역할 및 종료 여부 정보 확인.
- research.json: 연구 상세/영상; 기존 YouTube data-video 형식을 참조.
- lab.json: 연구실 소개, 대표 이미지, 분야 카드, 최근 논문, 연락처, 모집 요약.
- gallery.json: 사진/캡션. 뉴스와 수상은 news.json, awards.json도 함께 갱신.
- recruitment.json: 모집 상세, 내규 링크. (홈 모집 요약은 lab.json)
- lectures.json: 강의 기록.
이미지는 assets/images의 적합한 분류 폴더에 저장. html에 적절한 alt, width, height, loading="lazy", class="source-img" 추가. 실패 안내를 실제 검증된 원본 이미지로 교체한다.
메뉴·페이지 수정은 build.py의 NAV/SUB/out 생성 규칙. 디자인은 assets/css/style.css, 인터랙션은 assets/js/main.js.

## Codex 활용
"data/publications.json에 첨부 논문 추가, 연도/저자/DOI 확인, build.py 실행, 로컬 테스트, main 배포"처럼 변경 범위를 지정. 실제 공개 권리·연구실 정보 확인, 기존 이력 보존.
