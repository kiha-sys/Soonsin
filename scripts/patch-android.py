#!/usr/bin/env python3
"""`npx cap add android` + `npx cap sync android` 뒤 생성된 android/ 프로젝트를
한산도 슬롯 수군용으로 다듬는다. (CI에서 매번 새로 실행)

  1) AndroidManifest.xml : MainActivity 세로 고정(portrait)
  2) app/build.gradle    : versionName/versionCode, 릴리스 서명 설정(시크릿 키스토어 또는 디버그 키)
  3) res/                : 런처 아이콘(어댑티브 전경 포함)·스플래시를 android-icons/ 로 교체, 적응형 배경색
  4) strings.xml         : 앱 이름 '한산도 슬롯 수군'
  5) gradle.properties   : Gradle 메모리 상향

환경변수: APP_VERSION_NAME(기본 2.5.0), APP_VERSION_CODE(기본 1),
         ANDROID_KEYSTORE_PATH / ANDROID_KEYSTORE_PASSWORD / ANDROID_KEY_ALIAS / ANDROID_KEY_PASSWORD
"""
import os
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ANDROID = ROOT / "android"
RES = ANDROID / "app/src/main/res"
MANIFEST = ANDROID / "app/src/main/AndroidManifest.xml"
APP_GRADLE = ANDROID / "app/build.gradle"
STRINGS = RES / "values/strings.xml"
GRADLE_PROPS = ANDROID / "gradle.properties"
ICON_BG = RES / "values/ic_launcher_background.xml"
ANDROID_ICONS = ROOT / "android-icons"

APP_NAME = "한산도 슬롯 수군"
ICON_BG_HEX = "#10172A"
VERSION_NAME = os.environ.get("APP_VERSION_NAME", "2.5.0")
VERSION_CODE = os.environ.get("APP_VERSION_CODE", "1")

SIGNING_BLOCK = """    signingConfigs {
        release {
            def ksPath = System.getenv("ANDROID_KEYSTORE_PATH")
            if (ksPath == null || ksPath.isEmpty()) {
                ksPath = "${rootProject.projectDir}/app/debug-signing.keystore"
            }
            storeFile file(ksPath)
            storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD") ?: "android"
            keyAlias System.getenv("ANDROID_KEY_ALIAS") ?: "androiddebugkey"
            keyPassword System.getenv("ANDROID_KEY_PASSWORD") ?: "android"
        }
    }
"""


def must(cond, msg):
    if not cond:
        print("ERROR:", msg, file=sys.stderr)
        sys.exit(1)


def main():
    must(ANDROID.is_dir(), "android/ 폴더가 없습니다. 먼저 npx cap add android / cap sync android 를 실행하세요.")
    must(ANDROID_ICONS.is_dir(), "android-icons/ 폴더가 없습니다.")

    # 1) 세로 고정 ------------------------------------------------------------
    xml = MANIFEST.read_text(encoding="utf-8")
    if "screenOrientation" not in xml:
        new_xml, n = re.subn(
            r"(<activity\b)",
            r'\1\n            android:screenOrientation="portrait"',
            xml,
            count=1,
        )
        must(n == 1, "AndroidManifest.xml 에서 <activity> 를 찾지 못했습니다.")
        xml = new_xml
        MANIFEST.write_text(xml, encoding="utf-8")
    must('android:screenOrientation="portrait"' in xml, "세로 고정(portrait) 설정 실패")

    # 2) app/build.gradle ----------------------------------------------------
    g = APP_GRADLE.read_text(encoding="utf-8")

    m = re.search(r'applicationId\s+"([^"]+)"', g)
    must(m is not None, "applicationId 를 찾지 못했습니다.")
    app_id = m.group(1)

    g, n1 = re.subn(r'versionName\s+"[^"]*"', 'versionName "%s"' % VERSION_NAME, g, count=1)
    g, n2 = re.subn(r"versionCode\s+\d+", "versionCode %s" % VERSION_CODE, g, count=1)
    must(n1 == 1 and n2 == 1, "versionName/versionCode 를 찾지 못했습니다.")

    if "signingConfigs" not in g:
        g2, n3 = re.subn(r"(android\s*\{\s*\n)", r"\1" + SIGNING_BLOCK.replace("\\", "\\\\"), g, count=1)
        must(n3 == 1, "android { 블록을 찾지 못했습니다.")
        g = g2
    if "signingConfig signingConfigs.release" not in g:
        g2, n4 = re.subn(
            r"(buildTypes\s*\{\s*release\s*\{)",
            r"\1\n            signingConfig signingConfigs.release",
            g,
            count=1,
        )
        must(n4 == 1, "buildTypes { release { 블록을 찾지 못했습니다.")
        g = g2
    APP_GRADLE.write_text(g, encoding="utf-8")

    # 3) 아이콘·스플래시 교체 --------------------------------------------------
    copied = 0
    for src in sorted(ANDROID_ICONS.rglob("*.png")):
        rel = src.relative_to(ANDROID_ICONS)
        dst = RES / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        copied += 1
    must(copied >= 20, "아이콘/스플래시 파일이 너무 적습니다: %d" % copied)

    ICON_BG.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">%s</color>\n</resources>\n'
        % ICON_BG_HEX,
        encoding="utf-8",
    )

    # 4) 앱 이름 --------------------------------------------------------------
    STRINGS.write_text(
        "<?xml version='1.0' encoding='utf-8'?>\n<resources>\n"
        '    <string name="app_name">%s</string>\n'
        '    <string name="title_activity_main">%s</string>\n'
        '    <string name="package_name">%s</string>\n'
        '    <string name="custom_url_scheme">%s</string>\n'
        "</resources>\n" % (escape(APP_NAME), escape(APP_NAME), escape(app_id), escape(app_id)),
        encoding="utf-8",
    )

    # 5) Gradle 메모리 --------------------------------------------------------
    gp = GRADLE_PROPS.read_text(encoding="utf-8")
    if "org.gradle.jvmargs" in gp:
        gp = re.sub(
            r"org\.gradle\.jvmargs=.*",
            "org.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=512m -Dfile.encoding=UTF-8",
            gp,
            count=1,
        )
    else:
        gp += "\norg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=512m -Dfile.encoding=UTF-8\n"
    GRADLE_PROPS.write_text(gp, encoding="utf-8")

    print("patched android project: appId=%s versionName=%s versionCode=%s icons=%d portrait=on"
          % (app_id, VERSION_NAME, VERSION_CODE, copied))


if __name__ == "__main__":
    main()
