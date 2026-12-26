# Google Play 출시 체크리스트 — 한산도 슬롯 수군

> 앱 ID `kr.kihasys.hansando` · 버전 2.5.0 · 한국어(중국어 지원) · 세로 고정
> 웹 https://kiha-sys.github.io/Soonsin/ · 개인정보처리방침 https://kiha-sys.github.io/Soonsin/privacy.html

---

## 0. 현재 준비 상태

| 항목 | 상태 |
|---|---|
| GitHub 공개 저장소 | https://github.com/kiha-sys/Soonsin |
| 웹(PWA) 배포 | GitHub Pages `main` / 루트 → https://kiha-sys.github.io/Soonsin/ (HTTP 200 확인) |
| 개인정보처리방침 | https://kiha-sys.github.io/Soonsin/privacy.html |
| 앱 아이콘 512×512 | `icons/icon-512.png` (Play 등록용), Android 런처용은 `android-icons/` |
| Android 빌드 | `.github/workflows/android-build.yml` → `app-debug.apk`, `app-release.aab` (워크플로 파일은 `ci/android-build.yml` 사본을 GitHub 웹에서 `.github/workflows/android-build.yml`로 넣으면 활성화) |
| 빌드 산출물 | Release https://github.com/kiha-sys/Soonsin/releases/tag/android-v2.5.0 (로컬 빌드 APK·AAB) |
| 서명 | 시크릿 없음 = 임시 디버그 키로 서명(Play 업로드 불가) → **업로드 키 등록 필요(2항)** |
| Play 개발자 계정 | **아직 없음 → 등록 필요(1항)** |

---

## 1. Google Play 개발자 계정 등록 (1회, $25)

- [ ] https://play.google.com/console → Google 계정으로 로그인 → **개발자 계정 만들기**
- [ ] 개발자 계정 유형: **개인** (조직이면 D-U-N-S 번호 필요)
- [ ] 등록 수수료 **US$25 1회 결제**(카드)
- [ ] 개발자 이름·연락처 이메일·웹사이트(선택: https://kiha-sys.github.io/Soonsin/) 입력
- [ ] **신원 확인**: 개인은 신분증 사진 + 주소 확인(신용카드 명세서 등) 제출 → 보통 1~2일 소요
- [ ] 결제 프로필(수익 배분용, 무료 앱이어도 필수): 이름·주소·세금 정보 입력
- [ ] 참고: 연락처 이메일은 Play Console **비공개**로 두고, 스토어 페이지에는 개인 이메일 대신
      [GitHub Issues](https://github.com/kiha-sys/Soonsin/issues) 또는 웹페이지 링크만 노출

## 2. 업로드 키(서명 키) 만들기 — 이 PC에서 1회

Play에 올리는 AAB는 **업로드 키**로 서명해야 합니다(디버그 키 서명은 업로드 거부).
아래 명령으로 생성한 파일과 비밀번호는 **절대 저장소에 커밋하지 말고** 안전한 곳(금고/오프라인 백업)에 보관하세요.
잃어버리면 Play Console에서 업로드 키 재설정 요청을 해야 합니다.

```bash
# 1) 업로드 키스토어 생성 (JDK만 있으면 됨: keytool)
keytool -genkeypair -v -keystore upload-keystore.jks -alias upload \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=Hansando Slot Navy, OU=Games, O=kihasys, L=Seoul, C=KR"

# 2) GitHub Actions 시크릿용 base64
base64 -w0 upload-keystore.jks > upload-keystore.jks.b64

# 3) 저장소 시크릿 4개 등록 (gh CLI 로그인 상태에서)
gh secret set ANDROID_KEYSTORE_BASE64  -R kiha-sys/Soonsin < upload-keystore.jks.b64
gh secret set ANDROID_KEYSTORE_PASSWORD -R kiha-sys/Soonsin   # keytool에서 입력한 비밀번호
gh secret set ANDROID_KEY_ALIAS         -R kiha-sys/Soonsin   # upload
gh secret set ANDROID_KEY_PASSWORD      -R kiha-sys/Soonsin   # keytool에서 입력한 비밀번호
```

- [ ] 키스토어 파일 + 비밀번호 오프라인 백업 (분실 시 재설정 번거로움)
- [ ] 시크릿 4개 등록 후 Actions → **Android Build (APK + AAB)** → *Run workflow* 로 다시 빌드
      → 새 `app-release.aab` 이 업로드 키로 서명됨
- [ ] (키 없이도 확인용 빌드는 계속 가능: 디버그 키 서명 AAB — 설치 테스트용으로는 APK 사용)

## 3. 빌드 산출물 받기

- **이미 나온 빌드 (2026-12-26 로컬 빌드, Capacitor 8.7.2 · JDK 21 · SDK 36)**: https://github.com/kiha-sys/Soonsin/releases/tag/android-v2.5.0
  - `hansando-slot-navy-v2.5.0-debug.apk` (6.5MB) — 기기 설치 테스트용(`adb install`) · `kr.kihasys.hansando` · versionCode 1 · targetSdk 36 · portrait
  - `hansando-slot-navy-v2.5.0-release-debugsigned.aab` (5.3MB) — Play 업로드용 번들 후보(임시 디버그 키 서명 → 2항의 업로드 키 등록 후 워크플로로 다시 빌드한 AAB를 올리는 걸 권장)
- Actions 실행 결과(아티팩트): https://github.com/kiha-sys/Soonsin/actions/workflows/android-build.yml
  - `hansando-slot-navy-apk-v2.5.0` → `hansando-slot-navy-v2.5.0-debug.apk` (기기 설치 테스트: `adb install`)
  - `hansando-slot-navy-aab-v2.5.0` → `hansando-slot-navy-v2.5.0-release.aab` (**Play Console 업로드용**)
- 같은 파일이 GitHub Release `android-v2.5.0` 에도 첨부됩니다: https://github.com/kiha-sys/Soonsin/releases
- `versionCode` 는 워크플로 실행 번호로 자동 증가합니다(Play는 이전 업로드보다 큰 정수 요구).

## 4. Play Console 앱 만들기

- [ ] Play Console → **앱 만들기**
- [ ] 앱 이름: `한산도 슬롯 수군` (30자 이내)
- [ ] 기본 언어: **한국어**
- [ ] 앱(게임 아님) / **게임** 선택
- [ ] 무료 / 유료: **무료**
- [ ] 선언: 정부 앱 아님, 뉴스 앱 아님 등 체크박스

## 5. 스토어 등록 정보 초안

### 앱 이름 (최대 30자)
```
한산도 슬롯 수군
```

### 짧은 설명 (최대 80자)
```
슬롯을 돌려 판옥선·거북선을 소환하고 학익진으로 왜적을 막는 도트 슬롯 디펜스!
```

### 상세 설명 (최대 4000자)
```
⚓ 한산도 슬롯 수군 — 슬롯을 돌려 학익진을 완성하라!

매 턴 슬롯을 돌려 판옥선·거북선·포병·궁병을 소환하고, 몰려오는 왜적을 막아내는 슬롯 × 조선 수군 디펜스 게임입니다.
혼자 가볍게, 짧게 흘려보내는 오토배틀 디펜스로 즐겨 보세요.

■ 어떻게 노나요?
• 슬롯 3칸이 멈춰 같은 수군 심볼이 맞으면 배가 소환됩니다
• 같은 배를 모아 합치면 더 강한 함선으로 진화합니다
• 당첨된 슬롯폭탄은 바로 발사! 게이지를 모으면 필살기 3종(학익진·화공·명량 회오리)이 터집니다
• 레벨업할 때마다 3가지 강화 중 하나를 골라 나만의 진형을 만드세요
• 웨이브 10과 20에는 거대한 보스 함대가 기다립니다

■ 이런 점이 좋아요
• 100% 도트 그래픽, 한 손으로 누르는 손맛 좋은 조작
• 한 판이 짧고 가벼운 슬롯 디펜스
• 한국어 / 중국어 지원
• 광고 없음, 로그인 없음, 개인정보 수집 없음
• 인터넷 연결 없이도 플레이 가능 (홈 화면에 추가하면 앱처럼 실행)

■ 개인정보
이 게임은 계정·서버·광고·분석도구가 없으며 어떤 개인정보도 수집하지 않습니다.
최고 웨이브·최고 점수·설정은 내 기기 안에만 저장되며 언제든 지울 수 있습니다.
개인정보처리방침: https://kiha-sys.github.io/Soonsin/privacy.html

다시, 한산도로 — 바다를 지켜 주세요! 🌊
```

### 앱 카테고리·태그
- [ ] 카테고리: **게임 → 아케이드** (또는 게임 → 전략)
- [ ] 태그: 슬롯, 디펜스, 전략, 도트, 캐주얼, 오토배틀

### 그래픽 자산
- [ ] 앱 아이콘 512×512: `icons/icon-512.png` (32-bit PNG)
- [ ] **그래픽 이미지(특징 화면) 1024×500**: 스토어 상단 배너 (게임 화면 + '한산도 슬롯 수군' 문구, 없으면 미등록 가능하나 있으면 노출에 유리)
- [ ] **휴대전화 스크린샷 최소 2장** (권장 4장+): 웹 버전 https://kiha-sys.github.io/Soonsin/ 을 열어
      타이틀·슬롯 스핀·학익진·보스전 화면 캡처 (세로 1080×1920 또는 9:16)
- [ ] 7인치/10인치 태블릿 스크린샷: 선택(없으면 태블릿에서 흐리게 보일 수 있음)

### 개인정보처리방침 URL
```
https://kiha-sys.github.io/Soonsin/privacy.html
```

## 6. 앱 콘텐츠 설문 (Play Console → 콘텐츠)

- [ ] **개인정보처리방침 URL**: 위 주소 입력
- [ ] **앱 액세스**: "모든 기능이 로그인 없이 사용 가능" 선택 (앱이 로그인을 요구하지 않음)
- [ ] **광고**: 앱에 광고가 없습니다 → **아니요**
- [ ] **콘텐츠 등급 설문** (IARC): 카테고리 게임 → 폭력: **만화/판타지 전투, 피·사체 표현 없음**
      → 사용자 간 상호작용 없음, 위치 공유 없음, 디지털 구매 없음, 광고 없음 → 예상 등급: **전체 이용가 ~ 12세 이용가**
- [ ] **타깃층**: **13세 이상** (아동을 대상으로 하지 않음 → Families 정책 대상에서 제외)
- [ ] **광고 ID**: 사용하지 않음 (광고 ID 라이브러리 미포함)
- [ ] **정부 승인 앱**: 아님
- [ ] **뉴스 앱**: 아님
- [ ] **주요 기능**: 게임 (선언서 서명)
- [ ] **데이터 보안(Data safety)**:
  - 데이터 수집: **없음** / 데이터 공유: **없음**
  - 데이터 전송 중 암호화: 해당 없음 (전송하는 데이터 없음)
  - 사용자가 데이터 삭제 요청 가능: **아니요** (수집하지 않음; 기기 저장 데이터는 이용자가 직접 삭제)
  - 독립적 보안 검토: **아니요**
  - 참고 문구: "게임 기록은 기기 로컬 저장소에만 저장되며 서버로 전송되지 않습니다."
- [ ] **광고가 포함되어 있습니다**: 아니요 (광고를 포함하지 않음)

## 7. 비공개 테스트 (신규 개인 개발자 계정 의무)

> 2023-11 이후 만든 **신규 개인 개발자 계정**은 프로덕션 출시 전
> **최소 12명의 테스터가 14일 연속 옵트인(가입) 상태를 유지**해야 합니다.
> (14일 중 테스터가 옵트아웃하면 기간이 끊깁니다.)

- [ ] Play Console → **테스트 → 비공개 테스트 → 새 트랙 만들기**
- [ ] AAB 업로드 (`app-release.aab`) → 출시 노트 작성 (아래 예시) → **검토로 보내기**
- [ ] **테스터**: 이메일 목록 직접 입력(최대 100명) 또는 Google 그룹 끌어오기
      - 최소 **12명** (초중고·가족·지인 이메일; 본인 계정 포함 가능 여부는 콘솔 안내 확인)
- [ ] **초대 링크 복사 → 테스터에게 전달** → 각자 링크에서 "테스트 참여" 클릭 → Play 스토어에서 설치
      - 테스터는 Play 스토어 앱에서 *테스트 참여* 페이지를 열어 참여해야 설치 가능
- [ ] 14일 동안 테스터 전원이 옵트인 상태 유지 (설치·업데이트 확인 요청)
- [ ] 14일 경과 후 **프로덕션 출시 신청** → Google 검토(보통 수 시간~며칠) → 승인되면 공개

출시 노트 예시 (비공개 테스트):
```
v2.5.0 첫 테스트 빌드
- 슬롯 × 조선 수군 디펜스 본편 (웨이브 1~20, 보스 2종)
- 슬롯폭탄, 필살기 3종(학익진·화공·명량 회오리), 레벨업 3선택 강화
- 한국어/중국어 지원
```

## 8. 프로덕션 출시

- [ ] 프로덕션 트랙 → **새 버전 만들기** → 최신 `app-release.aab` 업로드
- [ ] 출시 국가: 대한민국 (필요 시 추가)
- [ ] 스토어 등록 정보 최종 확인 → **출시 시작**
- [ ] 승인 후: https://play.google.com/store/apps/details?id=kr.kihasys.hansando 공개

## 9. 출시 후 점검

- [ ] 웹 버전이 항상 최신인지 확인 (Pages 배포 상태)
- [ ] 앱 업데이트 시: `index.html`·`manifest.json` 푸시 → 워크플로가 새 versionCode 로 AAB 생성 → Play Console 업로드
- [ ] 업로드 키·비밀번호 백업 보관
- [ ] 개인정보처리방침 변경 시 `privacy.html` 갱신 + 시행일 수정 + Play Console 개인정보처리방침 URL 그대로 유효 확인

## 10. 참고: Play 정책 관련 확인 사항

- 대상 SDK: **Android 16 (API 36)** — 2026-08 이후 신규 앱·업데이트 요구 사항 충족 (Capacitor 8.7.2 기본값)
- 앱은 웹 콘텐츠를 Android WebView(Capacitor)로 감싼 형태이며, 로그인·결제·광고·수집 없음
- AndroidManifest 권한: `INTERNET` 1개만 선언 (WebView 표준). 실제 네트워크 통신 없음
- 세로 고정(portrait), 화면 회전 없음
- 앱 이름·설명에 타사 상표·등급 표현 없음
