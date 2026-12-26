# 한산도 슬롯 수군 — 웹(PWA) · Android 배포 저장소

슬롯을 돌려 조선 수군을 소환하고 왜적을 막는 **슬롯 × 조선 수군 디펜스** 게임 《한산도 슬롯 수군》 v2.5 의
0원 웹 배포(GitHub Pages) 및 Google Play용 Android 빌드 파이프라인입니다.

| 항목 | 값 |
|---|---|
| 웹 (PWA) | https://kiha-sys.github.io/Soonsin/ |
| 개인정보처리방침 | https://kiha-sys.github.io/Soonsin/privacy.html |
| Android 앱 ID | `kr.kihasys.hansando` |
| 앱 이름 | 한산도 슬롯 수군 |
| 버전 | 2.5.0 (versionCode = GitHub Actions 실행 번호) |
| 빌드 | [Actions → Android Build (APK + AAB)](../../actions/workflows/android-build.yml) |
| 빌드 산출물 | [Release android-v2.5.0](../../releases/tag/android-v2.5.0) — 디버그 APK / 디버그 서명 AAB |

## 저장소 구성

```
index.html            게임 본체 (원본 미니앱 + PWA <head> 메타·서비스워커 등록만 추가. 게임 로직 동일)
manifest.json         PWA 매니페스트 (standalone, portrait)
sw.js                 오프라인 캐시 서비스워커 (버전 2.5.0)
privacy.html          개인정보처리방침 (한국어 + English summary)
icons/                PWA 아이콘 192/512/maskable-512/apple-touch-180/favicon-32
android-icons/        Android 런처 아이콘(mdpi~xxxhdpi, 적응형 전경 포함) + 스플래시
assets/icon-src.png   아이콘 원본 그림 1024×1024
scripts/build-web.py  원본 index.html → 배포용 index.html (PWA 메타 주입)
scripts/make-icons.py 원본 그림 → icons/, android-icons/ 생성
scripts/patch-android.py  cap add 후 Android 프로젝트 패치(세로 고정·아이콘·서명·버전)
package.json          @capacitor/core·cli·android 8.7.2
capacitor.config.json Capacitor 설정 (appId kr.kihasys.hansando, webDir www)
.github/workflows/android-build.yml  APK·AAB 자동 빌드
PLAY-STORE-CHECKLIST.md  Google Play 출시 체크리스트·스토어 문구 초안
```

## 웹 배포

`main` 브랜치에 푸시하면 GitHub Pages(`main` / 루트)가 자동으로 반영합니다.

## 게임을 고칠 때 (원본 → 이 저장소)

원본 미니앱(`mini-apps/hansando-slot-navy/index.html`)은 피클 미니앱·스토어 초안 보존을 위해 직접 수정하지 않고,
원본을 고친 뒤 아래처럼 배포용 `index.html`만 다시 만듭니다.

```bash
python3 scripts/build-web.py <원본 index.html 경로> index.html
# sw.js 의 VERSION, manifest.json 의 설명 등도 필요하면 함께 갱신 후 커밋
```

## Android 빌드

GitHub Actions가 `ubuntu-latest` + Node 22 + JDK 21 + Android SDK 36에서 매번 새로:

1. `www/` 에 웹 파일 복사
2. `npx cap add android` → `npx cap sync android`
3. `python3 scripts/patch-android.py` — 세로 고정, 아이콘·스플래시 교체, 앱 이름, 버전, 릴리스 서명 설정
4. `./gradlew assembleDebug` → `app-debug.apk`
5. `./gradlew bundleRelease` → `app-release.aab`
6. 아티팩트 업로드 + GitHub Release(`android-v2.5.0`) 첨부

### 서명

- 기본(시크릿 없음): 릴리스 AAB를 워크플로가 만든 **임시 디버그 키**로 서명합니다. 설치·점검용이며 Play 업로드에는 쓸 수 없습니다.
- Play 업로드용: 저장소 Secrets에 아래 4개를 넣으면 그 업로드 키로 서명합니다.
  `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`
  (생성·등록 방법은 [PLAY-STORE-CHECKLIST.md](PLAY-STORE-CHECKLIST.md) 참고)

## 개인정보

로그인·서버·광고·분석도구·제3자 SDK가 없고 개인정보를 수집하지 않습니다.
최고 웨이브·최고 점수·강화 기록·언어·음소거 설정만 기기 로컬 저장소(`localStorage`, 키 `hansando.*`)에 저장됩니다.
문의는 [GitHub Issues](https://github.com/kiha-sys/Soonsin/issues)로 받습니다.
