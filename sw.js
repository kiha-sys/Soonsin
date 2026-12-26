/* 한산도 슬롯 수군 — 오프라인 캐시 최소 서비스워커
   버전을 올리면 이전 캐시는 activate에서 지워진다. 외부 요청은 다루지 않는다. */
var VERSION = '2.5.0';
var CACHE = 'hansando-slot-navy-v' + VERSION;
var ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './privacy.html',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/maskable-512.png',
  './icons/apple-touch-icon-180.png',
  './icons/favicon-32.png'
];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) { return c.addAll(ASSETS); }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k !== CACHE && k.indexOf('hansando-slot-navy-') === 0) return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // 페이지 이동은 항상 캐시의 index.html로 떨어뜨린다(오프라인 포함).
  if (req.mode === 'navigate') {
    e.respondWith(
      caches.match('./index.html').then(function (hit) {
        if (hit) return hit;
        return fetch(req).catch(function () { return caches.match('./'); });
      })
    );
    return;
  }

  // 그 밖의 정적 파일: 캐시 우선 + 뒤에서 갱신(stale-while-revalidate)
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(function (hit) {
      var net = fetch(req).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(CACHE).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () { return hit; });
      if (hit) return hit;
      return net;
    })
  );
});
