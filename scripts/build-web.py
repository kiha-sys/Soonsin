#!/usr/bin/env python3
"""원본 미니앱 index.html(수정 금지)을 배포용으로 복사하며 PWA <head> 메타·SW 등록만 덧붙인다.

    python3 scripts/build-web.py <원본 index.html> <출력 index.html>
게임 로직은 한 글자도 바꾸지 않는다.
"""
import sys

HEAD_ADD = '''<meta name="theme-color" content="#0d1228">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="한산도수군">
<meta name="application-name" content="한산도 슬롯 수군">
<link rel="manifest" href="./manifest.json">
<link rel="icon" type="image/png" sizes="32x32" href="./icons/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="./icons/icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="./icons/apple-touch-icon-180.png">
'''

SW_REG = '''<script>
/* PWA 서비스워커 — 웹 배포에서만 등록 (Capacitor 앱 내부에서는 건너뜀) */
if('serviceWorker' in navigator && !window.Capacitor && location.protocol.indexOf('http')===0){
  window.addEventListener('load', function(){ navigator.serviceWorker.register('./sw.js').catch(function(){}); });
}
</script>
'''


def main():
    src_path, out_path = sys.argv[1], sys.argv[2]
    src = open(src_path, encoding='utf-8').read()
    anchor = '<title>한산도 슬롯 수군</title>\n'
    assert src.count(anchor) == 1, 'title anchor not found'
    out = src.replace(anchor, anchor + HEAD_ADD, 1)
    assert out.count('</body>') == 1, 'body close not found'
    out = out.replace('</body>', SW_REG + '</body>', 1)
    open(out_path, 'w', encoding='utf-8').write(out)
    print('built', out_path, len(src), '->', len(out))


if __name__ == '__main__':
    main()
