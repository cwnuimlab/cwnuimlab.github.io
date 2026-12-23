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
