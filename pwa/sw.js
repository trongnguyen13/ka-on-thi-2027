const assets = /*ASSETS*/;
const base = self.registration.scope;
const prefix = 'ka-shell:' + base + ':';
const version = prefix + '/*VERSION*/';
const urls = new Set(Object.keys(assets).map(path => new URL(path, base).href));

self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(version);
  await Promise.all(Object.entries(assets).map(async ([path, sha]) => {
    const url = new URL(path, base);
    const res = await fetch(url.href + '?v=' + sha, {cache:'reload'});
    if (!res.ok) throw Error(path);
    const bytes = await crypto.subtle.digest('SHA-256', await res.clone().arrayBuffer());
    if (Array.from(new Uint8Array(bytes), n => n.toString(16).padStart(2,'0')).join('') !== sha)
      throw Error('Bản cập nhật chưa đồng bộ ' + path);
    await cache.put(url, res);
  }));
})()));

// A single idle home screen may switch immediately. Never interrupt another tab.
self.addEventListener('message', event => {
  if (event.data !== 'activate-home') return;
  event.waitUntil((async () => {
    const tabs = (await self.clients.matchAll({type:'window',includeUncontrolled:true}))
      .filter(tab => tab.url.startsWith(base));
    if (tabs.length === 1 && tabs[0].id === event.source?.id &&
        [base,base+'index.html'].includes(tabs[0].url.split(/[?#]/)[0])) {
      await self.skipWaiting();
    }
  })());
});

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
