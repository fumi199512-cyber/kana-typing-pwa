const CACHE = "kana-typing-v19";
const ASSETS = [
  ".", "index.html", "manifest.webmanifest", "data/game.json",
  "assets/backgrounds/default.jpg",
  "assets/gif/Butter-Idle.gif", "assets/gif/Butter-Move.gif",
  "assets/gif/Butter-Groggy.gif", "assets/gif/Butter-High.gif",
  "assets/se/typing.m4a", "assets/se/typing_ng_KR.m4a",
  "icons/icon-192.png", "icons/icon-512.png",
  "icons/maskable-512.png", "icons/apple-touch-icon.png"
];
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS))
    .then(() => self.skipWaiting()));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return; // cross-origin: network
  event.respondWith(
    caches.match(event.request, {ignoreSearch: true}).then(hit =>
      hit || fetch(event.request).then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(event.request, copy));
        return res;
      })));
});
