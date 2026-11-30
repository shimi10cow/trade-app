const CACHE_NAME = 'trade-app-v293';
const urlsToCache = [
  './manifest.json',
  './icon-192x192.png',
  './icon-512x512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(urlsToCache)));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(names => Promise.all(names.map(name => name !== CACHE_NAME ? caches.delete(name) : Promise.resolve())))
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  if (event.request.url.includes('script.google.com')) return;

  const url = new URL(event.request.url);
  const liveAsset = url.pathname.endsWith('/') ||
    url.pathname.endsWith('/index.html') ||
    url.pathname.endsWith('/app.js') ||
    url.pathname.endsWith('/ea_live.js') ||
    url.pathname.endsWith('/ea_ideas.js') ||
    url.pathname.endsWith('/opendata.js') ||
    url.pathname.endsWith('/mt5_tab.js') ||
    url.pathname.endsWith('/style.css') ||
    url.pathname.endsWith('/report.html') ||
    url.pathname.endsWith('/trade_chart.html') ||
    url.pathname.endsWith('/chart_core.js') ||              // the shared chart (2026-11-30): always fresh           // a trade's live chart (2026-11-27): always fresh               // the EA report page (2026-11-22): always fresh, never stored
    url.pathname.endsWith('/report_template.html');

  if (liveAsset) {
    // Code/UI files must always come from the network. Keeping old JS as an
    // offline fallback made deployments look successful while the PWA could
    // silently execute stale code.
    event.respondWith(fetch(event.request, { cache: 'no-store' }));
    return;
  }

  event.respondWith(
    caches.match(event.request).then(cached => cached || fetch(event.request).then(response => {
      if (response && response.status === 200 && response.type === 'basic') {
        const copy = response.clone();
        caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
      }
      return response;
    }))
  );
});