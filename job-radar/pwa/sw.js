/* Job Radar service worker: shell cached, data/*.json network-first. */
const V = "jr-v18";
const SHELL = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/apple-touch-icon.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  const data = u.pathname.includes("/data/");
  const stat = /\/(art|fonts|icons)\//.test(u.pathname);
  if (stat) {  // cache-first for images/fonts
    e.respondWith(caches.match(e.request).then(h => h || fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(ca => ca.put(e.request, c)); } return r; })));
    return;
  }
  // data and shell: network first, cached copy when offline
  e.respondWith(fetch(e.request, data ? {cache: "no-cache"} : undefined).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(ca => ca.put(e.request, c)); } return r; })
    .catch(() => caches.match(e.request).then(h => h || caches.match("index.html"))));
});
