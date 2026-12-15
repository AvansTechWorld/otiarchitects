/* Offline shell and asset cache.
   Pages are never cached, so no stale facts can be shown. The shell, posters,
   app files and whichever tier the visitor loads (scene.js, the three.js vendor
   file, timeline and sound) are cached on demand, so repeat visits and offline
   use do not spend data. */
var CACHE = 'oti-shell-v2';
var SHELL = ['offline.html', 'assets/css/site.css', 'assets/js/boot.js', 'assets/js/app.js',
  'assets/images/logo.svg', 'assets/images/favicon.svg'];
for (var i = 1; i <= 8; i++) SHELL.push('assets/images/posters/ch-' + i + '-pom.webp');

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return Promise.all(SHELL.map(function (u) {
      var url = new URL(u, self.registration.scope).href;
      return c.add(url)['catch'](function () {});
    }));
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).catch(function () {
      return caches.match(new URL('offline.html', self.registration.scope).href);
    }));
    return;
  }
  /* only cache-first the static shell and assets, never pages or form endpoints */
  if (!/\/assets\/(css|js|vendor|images|audio|data)\//.test(url.pathname)) return;
  e.respondWith(caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res && res.ok) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) { c.put(req, copy); });
      }
      return res;
    })['catch'](function () { return hit; });
    return hit || net;
  }));
});
