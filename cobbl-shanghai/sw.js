const NAME = "cobbl-shanghai-pages-f85a600b07ea5a79-42d7d6695d"
const URLS = ["./","./index.html","./THIRD_PARTY_NOTICES.txt","./assets/index-44f8itEh.css","./assets/index-BHL_jTqr.js","./assets/inria-sans-latin-400-normal-D_HmOBbc.woff","./assets/inria-sans-latin-400-normal-Ps-oYZQA.woff2","./assets/inria-sans-latin-700-normal-BEyDDWvq.woff2","./assets/inria-sans-latin-700-normal-D9Ep5Kum.woff","./assets/logo-CsZiP4GD.svg","./assets/map-engine-055nP_1X.js","./assets/map-engine-Ds4Udj8m.css","./assets/playfair-display-latin-wght-normal-BOwq7MWX.woff2","./assets/react-5FdOYYSF.js","./assets/rolldown-runtime-Dl_DZoUm.js","./assets/shanghai-BmsvmaKj.bin","./demo/bund.wav","./demo/wukang.wav","./demo/century.wav","./demo/manifest.json","./manifest.webmanifest","./icons/cobbl-180.png","./icons/cobbl-192.png","./icons/cobbl-512.png","./icons/cobbl-maskable.png"].map(p => new URL(p, self.registration.scope).href)
// Generated NAME and URLS are the entire offline allowlist.
// Never cache /exhibition, a team package, or user-created media here.
self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(NAME)
      await cache.addAll(URLS.map((url) => new Request(url, { cache: 'reload' })))
      await self.skipWaiting()
    })(),
  )
})
self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys())
        if (key.startsWith('cobbl-shanghai-pages-') && key !== NAME) await caches.delete(key)
      await self.clients.claim()
    })(),
  )
})
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET' || !URLS.includes(event.request.url)) return
  event.respondWith(
    (async () => {
      const cache = await caches.open(NAME)
      const hit = await cache.match(event.request)
      return hit || fetch(event.request)
    })(),
  )
})
