/* Offline shell only. Pages are never cached, so no stale facts can be shown. */
var CACHE = 'oti-offline-v1';
var SHELL = ['offline.html', 'assets/css/site.css', 'assets/js/boot.js', 'assets/images/logo.svg'];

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
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(function () {
    return caches.match(new URL('offline.html', self.registration.scope).href);
  }));
});
