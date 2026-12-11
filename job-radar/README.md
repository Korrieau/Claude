# Job Radar

서브컬처 게임 PM 채용 공고를 자동으로 모아 주는 아이폰용 앱(PWA).

- 앱 주소: https://korrieau.github.io/Claude/
- 자동 수집: 매일 08:43 · 14:43 · 20:43 (한국 시간, GitHub Actions)
- Claude 버전: https://claude.ai/artifact/7BgqVVRH6AbAXK7dsHK8Vg (매일 08:43 Claude 수집 작업이 같은 데이터로 맞춤)

## 처음 한 번 설정

1. **Pages 켜기**: Settings → Pages → Source를 **GitHub Actions**로 선택
2. (선택) **Claude API 키**: 넣지 않으면 무료 기계번역 + 규칙 필터로 동작합니다.
   넣으면 Claude Haiku가 공고를 선별·번역·요약합니다. Settings → Secrets and variables → Actions → New repository secret → 이름 `ANTHROPIC_API_KEY`
3. **첫 수집 실행**: Actions 탭 → job-radar-collect → Run workflow
4. **아이폰 설치**: 사파리로 앱 주소 열기 → 공유 버튼 → 홈 화면에 추가
5. **동기화 저장소 만들기**: GitHub → New repository → 이름 `job-radar-sync` → **Private** 선택 → Create
6. **GitHub 토큰 만들기**(지금 수집 버튼·동기화용):
   GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token
   - Repository access: Only select repositories → `Claude`, `job-radar-sync`
   - Permissions → Actions: Read and write (지금 수집 버튼), Contents: Read and write (동기화)
   - 만든 토큰을 앱 → 내 스펙 → 맨 아래 SYNC → 토큰 칸에 붙여넣고 **토큰 저장**
7. **내 스펙 옮기기**: claude.ai 버전 → 내 스펙 · 설정 → **PWA로 스펙 내보내기** → 폰 앱 → **스펙 가져오기**에 붙여넣기

## 개인정보

- 공개 저장소에는 공고 데이터만 올라갑니다. 내 스펙·메모·관심 공고·읽음 표시는 폰(localStorage), Claude 앱 DB, 비공개 저장소 `job-radar-sync`에만 있습니다.
- 공고 데이터에서도 내 경력에 대한 판단(적합 여부·이유)은 빼고 올립니다. 점수는 폰에서 내 스펙으로 다시 계산합니다.
- 토큰은 폰에만 저장됩니다.

## 동기화 규칙

- 관심 공고·지원 상태: 항목마다 가장 최근에 바꾼 쪽이 이깁니다. 지운 항목도 기록해 다른 기기에서 지워집니다.
- 읽음 표시: 양쪽을 합칩니다.
- 내 스펙(필터 프리셋 포함): 가장 최근에 저장한 쪽이 이깁니다.
- 폰은 앱을 열 때·닫을 때·저장할 때 자동으로 맞추고, Claude 쪽은 매일 수집 작업 끝에 맞춥니다.

## 구조

| 경로 | 역할 |
|---|---|
| `tools/collect/actions_collect.py` | Actions 수집: 후보 찾기(run.py) → 마감 처리(close.py) → Haiku 또는 무료 번역 → `pwa/data/*.json` |
| `tools/export_pwa.py` | Claude 앱 DB 내보내기 → `pwa/data/*.json` (Actions가 찾은 공고는 유지) |
| `tools/build_pwa.py` | `job-radar-app.html` → `pwa/index.html` (앱을 고친 뒤 실행) |
| `tools/pwa_shim.js` | PWA용 저장소(정적 JSON + localStorage), 동기화, 지금 수집 |
| `pwa/` | 앱 화면 (GitHub Pages로 배포) |
| `.github/workflows/job-radar-collect.yml` | 정기 수집 + 배포 요청 |
| `.github/workflows/job-radar-pages.yml` | Pages 배포 |
