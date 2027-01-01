const assets = {"De-goc.html": "0bb7dc064e84503800ac088514c8ee1eefa04ec99a429f0aef73415df3aa38fc", "Hoc-va-tu-kiem.html": "d1b70649195c144eb33b1dd69284b14d9dee089651341836697a35b006049a12", "Kiem-tra.html": "1eaa13373db7e42b90d4666d01e1b9e99864a30d2d43de35ad74a471b996516f", "app.webmanifest": "aaecb22509bde8a7343d731132dfeb2e5e161d474e443d39223c38110523e942", "apple-touch-icon.png": "2a08fa250589b3ccf696f5c0c1b726db9b87972c38e8d62e89ce85ea63361500", "desk.svg": "4065bf8e5ee3deb57d87e8fdf3679324b023fceaba67d7d1f585ee292263c418", "home.js": "56a2046c179368583d3d3d5f74420c19c4b84717a71c62114a7e486777ed6430", "index.html": "4b3ca0477d922097d0f04ceb42caebc991fef35e1371f8ec797030f9f42cfee6", "ka-192.png": "27f0159566bd179dc2ba1d6f898f3a94b3c6b07ccf3906b2763f087f373a3905", "ka-512.png": "358e0692de2a80a6c316b9fa653518c65722c4145e3424f22e3ca3e20e781039", "packs.js": "b78599442a0c46821198e463b92957a128bc39dcdd9e9c828506bd06eda9c96f", "register.js": "8f717b04c6ab1a847bee1efa8db7e172f9a39cbb0ed46be9b8961690791196ac", "storage.js": "e3b00af964f282c603b27bca89b96ebe6a85963577855dbe85ab73bf2abbeda6", "style.css": "9f79df065a0fcd9dd1e03dece741120fd80dcdcea9ee0eee15b631c345dbbedd", "tablet.css": "8e5324d8af022c2030ed91646822394f365457b1f2a6694b4d46e2a24d7a153b"};
const base = self.registration.scope;
const prefix = 'ka-shell:' + base + ':';
const version = prefix + '92b7e3a570af8f66';
const urls = new Set(Object.keys(assets).map(path => new URL(path, base).href));

self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(version);
  await Promise.all(Object.entries(assets).map(async ([path, sha]) => {
    const url = new URL(path, base);
    const res = await fetch(url, {cache:'reload'});
    if (!res.ok) throw Error(path);
    const bytes = await crypto.subtle.digest('SHA-256', await res.clone().arrayBuffer());
    if (Array.from(new Uint8Array(bytes), n => n.toString(16).padStart(2,'0')).join('') !== sha)
      throw Error('Bản cập nhật chưa đồng bộ ' + path);
    await cache.put(url, res);
  }));
})()));

self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const key of await caches.keys())
    if (key.startsWith(prefix) && key !== version) await caches.delete(key);
  await self.clients.claim();
})()));

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  url.search = url.hash = '';
  const target = url.href === base ? base + 'index.html' : url.href;
  if (urls.has(target)) event.respondWith(
    caches.open(version).then(async cache => (await cache.match(target)) || fetch(event.request))
  );
});
