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

메뉴는 `/members`, 하위 목차는 `/members/professor` 형식이다. 경로별 실제 HTML을 생성하며 History API로 전환한다. 기존 해시 링크와 이전 디렉터리 주소도 대응 섹션으로 정규화된다. 각 하위 목차는 상위 페이지와 본문을 공유하므로 canonical은 상위 페이지이다.

### 자동 연동
- `data/publications.json`의 국제·국내 저널 기록을 추가하거나 수정한 후 `python build.py`를 실행하면 Publications와 Home의 Recent Publications(최신 5편)가 함께 생성됩니다. 날짜는 DOI 앞의 서지정보 기준이며, 채택일(Accepted)은 별도 표시합니다. 형식이 특수한 경우 `title`, `authors`, `venue` 필드를 지정할 수 있습니다.
- `data/gallery.json`의 Activities 섹션에서 활동을 추가하고 `activity_sort_date`를 지정하면 Gallery와 Home 캐러셀이 동일한 최신순 목록으로 생성됩니다. 날짜의 정밀도는 확인 가능한 수준에 따라 연도·월·일을 구분합니다. 기존 사진의 날짜가 불명확한 경우 순서 결정용 월/계절 기준을 사용합니다. `hidden_from_activities: true`는 원본을 보존하고 두 화면에서 숨깁니다.
- 생성된 `index.html`을 직접 수정하지 말고 원본 JSON 및 `build.py`를 수정합니다.
- `assets/images/logos/`에는 제공받은 투명 배경 로고 9종의 원본을 보관합니다. 홈 헤더와 푸터는 흰색 로고, 세부 페이지는 청색 로고를 사용합니다.
- Gallery의 Activities 및 Awards는 각각 하나의 연속 그리드에서 행사 날짜 기준 최신순으로 정렬합니다. Awards의 `award_sort_date`는 확인 가능한 날짜로 기록하고 동일 행사 안에서는 수상 등급 및 번호 순서로 표시합니다. 날짜가 확인되지 않은 수상 기록은 해당 연도의 날짜 확인 기록 뒤에 배치합니다. 기자재는 연도별 자료가 아니므로 기존 순서를 유지합니다.
- Publications의 Patents에는 International Patents, Domestic Patents, Software Copyrights가 포함됩니다. `/publications/patents` 주소 및 기존 해시 주소를 지원합니다. 저작권 기록은 등록증·프로그램등록부에 기재된 명칭을 그대로 사용합니다. C-2026-057310은 확인된 전체 등록 명칭으로 표기합니다.

### Research 및 로고 관리
- `data/research-fields.json`: 3개 연구 분야의 개요, 12개 세부 연구, 기술 흐름도 및 관련 자료 선택자. 논문·과제·데모는 기존 각 데이터에서 빌드 시 해석하고 원문 서지정보 및 실제 레코드 링크를 생성한다. 연결할 실적이 중복되거나 누락된 경우 빌드에서 오류를 표시한다.
- Research 각 분야는 `/research/spatial-ai`, `/research/xr-digital-twins`, `/research/generative-ai`로 접근할 수 있으며 이전 `/research/interests` 및 기존 해시 링크도 유지된다.
- `assets/images/logos/imlab-symbol.png`: 제공된 원본 연구실 로고에서 컬러 심볼만 크롭한 투명 PNG. 헤더와 푸터의 연구실명은 실제 선택 가능한 HTML 텍스트로 표시한다. 원래 한·영 로고 파일은 보존한다.

### 홈 및 교수 수상 갱신
- Home 연구실 소개는 기존 대표 이미지를 처음부터 전체 너비 배경으로 사용하여 상단 메인 배경에서 자연스럽게 이어지며, 이미지 확대나 스크롤 고정 없이 일반 스크롤로 표시된다. Research Overview는 기존 연구 이미지 3개를 배경으로 사용하며 탭, 키보드, 좌우 드래그로 전환한다. 과도한 모션을 줄이기 위해 모션 축소 설정을 존중하며 연구 소개의 자동 전환은 수동 탐색으로 변경한다. Lab News & Activities의 자동 스크롤은 그대로 유지한다.
- `data/professor-awards.json`: 개인 명의 수상 및 공식 수상자 명기가 확인된 실적, 날짜(공식 발표일은 별도 표시), 수여 기관과 출처. Professor의 Awards 표는 연도·수상 명칭·수여 기관을 최신순으로 생성한다. 기업·학생팀·공동 수상 원본은 Gallery 자료에 유지한다.
- Undergraduate 작품 캡션은 `data/members.json`에서 수정한다. 영상 없는 기록도 같은 작품 그리드의 텍스트 카드로 생성한다.

### Color themes
- The default theme is Deep Navy. The sun/moon button in the common header switches between the dark palette and the original light palette.
- Theme selection is saved in the browser's local storage and restored before rendering on later visits, including direct URLs. Existing photos and color logos retain their original appearance; the white university logo is used for the dark campus panel.
- Dark palette: main #0B1524, section #111F31, card #16263A/#1B2C40, text #F1F5F9, cyan accents. Research flow diagrams have their own accessible tinted palettes.
- Navigation uses a transparent header at the top of Home; once scrolled or on an inner page, the current theme uses an 88%-opaque matching background with backdrop blur. The secondary navigation shares this glass treatment. Light mode changes the scrolled Home header's wordmark, navigation and controls back to dark text.
- Alumni 강인주 프로필에는 원본을 보존하고 별도 보정본 `members-inju-gang-retouched.jpg`를 참조한다. 중앙 배치, 화이트밸런스, 흰 배경과 옷감 반짝임을 보정한 이미지이다.
- Alumni 김형진의 흰 티셔츠는 흰 배경과 구분되는 무지 차콜 맨투맨으로 보정하여 별도 `members-hyeongjin-kim-retouched.jpg`를 참조한다. 원본 이미지 보존.
- Research flow feedback/support lanes retain the original dashed frame, label and separate visual inner card while using a single full-width button: hover, focus, click and keyboard operate across the whole box. The details panel reserves the maximum description height to prevent layout jumps during selection.

### Navigation and mobile images
- The desktop navigation opens a single submenu on hover, focus or button click. Leaving the menu, switching to another menu, Escape or navigation closes the previous submenu immediately. Mobile uses an exclusive inline accordion.
- At widths up to 970px Home's two full-width images and Research Overview retain the original image aspect ratios, with readable copy below; Research detail images retain their natural ratio. Desktop layouts remain unchanged. On narrow phones, flowchart columns wrap within the available width while retaining all interactive nodes.
