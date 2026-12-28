# CWNU IMLab 홈페이지
https://cwnuimlab.github.io/

국립창원대학교 지능형 실감미디어 연구실의 독립 GitHub Pages 사이트.

## 유지보수
- `data/*.json`: 기존 Google Sites에서 이전한 콘텐츠와 원본 이미지 경로.
- `assets/images`: 연구실 원본 이미지 및 YouTube 영상 썸네일.
- `build.py`: 데이터에서 단일 홈페이지 및 기존 URL 호환 페이지 생성.
- `assets/css/style.css`, `assets/js/main.js`: 디자인 및 메뉴/사진/영상 인터랙션.
- `docs`: 이전, 디자인 및 배포 기록.

```sh
python build.py
python -m http.server 8000
```

메뉴는 `/#members`, 하위 목차는 `/#members/professor` 형식이며 기존 URL은 대응 섹션으로 이동한다.

### 자동 연동
- `data/publications.json`의 국제·국내 저널 기록을 추가하거나 수정한 후 `python build.py`를 실행하면 Publications와 Home의 Recent Publications(최신 5편)가 함께 생성됩니다. 날짜는 DOI 앞의 서지정보 기준이며, 채택일(Accepted)은 별도 표시합니다. 형식이 특수한 경우 `title`, `authors`, `venue` 필드를 지정할 수 있습니다.
- `data/gallery.json`의 Activities 섹션에서 활동을 추가하고 `activity_sort_date`를 지정하면 Gallery와 Home 캐러셀이 동일한 최신순 목록으로 생성됩니다. 날짜의 정밀도는 확인 가능한 수준에 따라 연도·월·일을 구분합니다. 기존 사진의 날짜가 불명확한 경우 순서 결정용 월/계절 기준을 사용합니다. `hidden_from_activities: true`는 원본을 보존하고 두 화면에서 숨깁니다.
- 생성된 `index.html`을 직접 수정하지 말고 원본 JSON 및 `build.py`를 수정합니다.
- `assets/images/logos/`에는 제공받은 투명 배경 로고 9종의 원본을 보관합니다. 홈 헤더와 푸터는 흰색 로고, 세부 페이지는 청색 로고를 사용합니다.
