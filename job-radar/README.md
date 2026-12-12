# Job Radar

서브컬처 게임 PM 채용 공고를 자동으로 모아 주는 아이폰용 앱(PWA).

- 앱 주소: https://korrieau.github.io/Claude/
- 자동 수집: 매일 아침 08:43 한 번 (한국 시간, GitHub Actions). 번역은 무료 기계번역, 선별은 규칙 필터
- Claude 버전: https://claude.ai/artifact/7BgqVVRH6AbAXK7dsHK8Vg (매일 09:31 Claude 작업이 Actions가 모은 공고를 가져오고 스펙을 폰용으로 암호화해 올림. 직접 수집은 하지 않음)

## 처음 한 번 설정

1. **Pages 켜기**: Settings → Pages → Source를 **GitHub Actions**로 선택
2. **첫 수집 실행**: Actions 탭 → job-radar-collect → Run workflow
3. **아이폰 설치**: 사파리로 **스펙 링크**(앱 주소 뒤에 `#k=...`가 붙은 링크, Claude가 따로 알려 줌)를 한 번 열기 → 공유 버튼 → 홈 화면에 추가.
   링크를 한 번 열면 스펙이 자동으로 들어오고, 그 뒤로는 매일 바뀐 스펙도 자동으로 맞춰집니다. 붙여넣을 것은 없습니다.
4. (선택) **관심 공고·읽음 동기화**: 비공개 저장소 `job-radar-sync`와 GitHub 토큰이 있을 때만 동작합니다.
   GitHub → Settings → Developer settings → Fine-grained tokens → Only select repositories(`Claude`, `job-radar-sync`) → Actions·Contents Read and write → 앱 → 내 스펙 → 동기화 칸에 붙여넣기

## 개인정보

- 공개 저장소에는 공고 데이터와 **암호화한 스펙**(`pwa/data/profile.enc`, AES-256-GCM)만 올라갑니다. 열쇠는 Claude 예약 작업과 폰에만 있고 저장소에는 없습니다.
- 관심 공고·읽음 표시는 폰(localStorage), Claude 앱 DB, (선택) 비공개 저장소 `job-radar-sync`에만 있습니다.
- 공고 데이터에서도 내 경력에 대한 판단(적합 여부·이유)은 빼고 올립니다. 점수는 폰에서 내 스펙으로 다시 계산합니다.
- 토큰은 폰에만 저장됩니다.

## 동기화 규칙

- 관심 공고·지원 상태: 항목마다 가장 최근에 바꾼 쪽이 이깁니다. 지운 항목도 기록해 다른 기기에서 지워집니다.
- 읽음 표시: 양쪽을 합칩니다.
- 내 스펙: Claude 쪽 스펙이 매일 암호화 파일로 올라오고, 폰은 그보다 최근에 바꾼 내용이 없을 때 받아 씁니다. "스펙 가져오기" 칸은 예비용으로 남겨 둡니다.
- 폰은 앱을 열 때·닫을 때·저장할 때 자동으로 맞추고, Claude 쪽은 매일 수집 작업 끝에 맞춥니다.

## 구조

| 경로 | 역할 |
|---|---|
| `tools/collect/actions_collect.py` | Actions 수집: 후보 찾기(run.py) → 마감 처리(close.py) → 규칙 필터 + 무료 기계번역 → `pwa/data/*.json` |
| `tools/encrypt_profile.py` | 스펙 암호화 → `pwa/data/profile.enc` (열쇠는 환경 변수로만 받음) |
| `tools/export_pwa.py` | Claude 앱 DB 내보내기 → `pwa/data/*.json` (Actions가 찾은 공고는 유지, `bodypacks/`가 있으면 원문 앞 600자·업무·자격 채움) |
| `tools/build_pwa.py` | `job-radar-app.html` → `pwa/index.html` (앱을 고친 뒤 실행) |
| `tools/pwa_shim.js` | PWA용 저장소(정적 JSON + localStorage), 동기화, 지금 수집 |
| `pwa/` | 앱 화면 (GitHub Pages로 배포) |
| `.github/workflows/job-radar-collect.yml` | 정기 수집 + 배포 요청 |
| `.github/workflows/job-radar-pages.yml` | Pages 배포 |
