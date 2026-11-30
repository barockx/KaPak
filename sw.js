/* KaPak service worker: aplikasi tetap jalan tanpa internet dan selalu memakai versi terbaru saat online. */
const APP = "kapak-app-v4";
const EXT = "kapak-ext-v1";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./aturan.json",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/favicon-32.png",
  "./lib/jspdf.umd.min.js", "./lib/jspdf.plugin.autotable.min.js", "./lib/three.min.js"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(APP).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== APP && k !== EXT).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    // Jaringan dahulu: versi terbaru bila online, salinan tersimpan bila offline.
    e.respondWith(fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(APP).then(c => c.put(req, copy)); }
      return res;
    }).catch(() => caches.match(req, {ignoreSearch: true})
      .then(r => r || (req.mode === "navigate" ? caches.match("./index.html") : Response.error()))));
    return;
  }
  // Huruf (Google Fonts) dan pustaka cdnjs: pakai simpanan, perbarui di latar belakang.
  if (/fonts\.(googleapis|gstatic)\.com|cdnjs\.cloudflare\.com/.test(url.hostname)) {
    e.respondWith(caches.open(EXT).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(res => { if (res.ok || res.type === "opaque") c.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
  }
});
