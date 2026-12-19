const CACHE_NAME = 'lingjing-v1';
// 这里列出需要缓存的核心静态资源
const urlsToCache = [
  '/',
  '/static/index.html', // 假设你把html也放到了static或者根目录被flask serve
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(response => {
      return response || fetch(event.request);
    })
  );
});
