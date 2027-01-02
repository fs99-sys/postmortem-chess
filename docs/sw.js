// Keeps the whole app on the device. A new version downloads in the background and is used the next time the app opens.
const NAME = 'postmortem-f60838f340a8', FILES = ["./", "manifest.webmanifest", "schibsted-grotesk.woff2", "icon-180-d1f8b503.png", "icon-192-72cf9ac7.png", "icon-512-9a1bb416.png", "favicon-7f9d72af.png", "maia/worker.js", "maia/ort.mjs"];
addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))).then(() => skipWaiting())));
addEventListener('activate', e => e.waitUntil(caches.keys().then(K => Promise.all(K.filter(k => k.startsWith('postmortem-') && k !== NAME).map(k => caches.delete(k)))).then(() => clients.claim())));
addEventListener('fetch', e => {
  const u = new URL(e.request.url), home = new URL('./', registration.scope).pathname;
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.pathname.startsWith(home)) return; // Chess.com requests go straight out
  const page = e.request.mode === 'navigate' && (u.pathname === home || u.pathname === home + 'index.html');
  e.respondWith(caches.open(NAME).then(c => c.match(page ? home : e.request)).then(r => r || fetch(e.request)));
});
