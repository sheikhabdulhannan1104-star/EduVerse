var staticCacheName = 'avatar-app-v1';

self.addEventListener('install', function(event) {
  event.waitUntil(
    caches.open(staticCacheName).then(function(cache) {
      return cache.addAll([
//        '/',
//         '/static/css/style.css',
//         '/static/js/app.js',
// 		'/isol/home'
        // Add more URLs to precache here
      ]);
    })
  );
});

self.addEventListener('fetch', function(event) {
  var requestUrl = new URL(event.request.url);
  
  if (requestUrl.origin === location.origin) {
    if (requestUrl.pathname === '/') {
      event.respondWith(
        caches.match('/').then(function(response) {
          return response || fetch(event.request);
        })
      );
      return;
    }
  }
  
  event.respondWith(
    caches.match(event.request).then(function(response) {
      return response || fetch(event.request);
    })
  );
});
