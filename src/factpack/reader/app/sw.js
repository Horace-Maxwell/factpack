// Keeps the app and the editions you have opened readable without a connection.
const APP = "factpack-app-__VERSION__", DATA = "factpack-data";
const SHELL = ["./", "app.css", "app.js", "app.webmanifest", "icon.svg", "icon-180.png", "icon-512.png"];

self.addEventListener("install", e => e.waitUntil(caches.open(APP).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys()
  .then(keys => Promise.all(keys.filter(k => k.startsWith("factpack-") && k !== APP && k !== DATA).map(k => caches.delete(k))))
  .then(() => self.clients.claim())));

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.includes("/api/")) return;
  const data = url.pathname.includes("/data/");
  // the network first, so a new edition or version is never hidden by an old copy; the copy when there is no network
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok && !r.redirected) { const copy = r.clone(); caches.open(data ? DATA : APP).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, {ignoreSearch: !data}).then(r => r || Response.error())));
});
