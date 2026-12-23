# GitHub Pages 배포

대상 cwnuimlab/cwnuimlab.github.io, Public, main, root. 기존 저장소에는 조회 시 README.md만 있고, README 첫 두 줄을 보존했다. 현재 연결 계정 bgk9517은 pull=true, push=false, admin=false. cwnuimlab 계정 또는 대상 저장소 쓰기 및 Pages 관리 권한 필요.

## 인증 및 작업
    gh auth status
    gh api user --jq .login
    gh repo view cwnuimlab/cwnuimlab.github.io
    git clone https://github.com/cwnuimlab/cwnuimlab.github.io.git
    cd cwnuimlab.github.io
    git status
    git remote -v
    git branch -a
기존 저장소 루트에 ZIP의 내용을 병합하되 기존 수정과 이력을 보존한다. 새 파일과 수정사항을 확인한 후:
    python build.py
    python -m http.server 8000
검증 완료 후 서버 중단:
    git status
    git add .
    git diff --cached --stat
    git commit -m "Build CWNU IMLab website and migrate existing Google Sites content"
    git push origin main

Settings → Pages → Build and deployment → Source: Deploy from a branch → main / (root) → Save. 기존 설정이 맞으면 유지.
    gh api repos/cwnuimlab/cwnuimlab.github.io/pages
Pages Actions 배포 성공 확인 후 https://cwnuimlab.github.io/ 접속. HTTPS, 메뉴, 모바일, 이미지, 논문, 외부 링크, 404, 콘솔 확인. 강제 Push/이력 초기화 금지, 토큰·비밀번호·쿠키·개인 파일 공개 금지.

## 오류
인증: cwnuimlab 계정 또는 대상 저장소 write 권한. Pages 설정 불가: 관리자 권한 필요. 404: main/root, index.html, .nojekyll 및 배포 로그 확인. 이미지: image-manifest.json에서 실패 URL과 위치 확인 후 실제 원본 제공·교체. 충돌: git diff 및 git status 확인 후 안전하게 병합.

2026-12-23: cwnuimlab 소유 계정으로 main 브랜치에 배포 완료. 배포 URL은 https://cwnuimlab.github.io/ 이며 기존 README 기본 페이지가 아닌 IMLab Home을 반환하는 것을 확인했다. 기존 Pages 설정과 Git 이력은 보존했다.
