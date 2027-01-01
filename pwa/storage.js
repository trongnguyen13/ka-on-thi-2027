// Share one copy of each verified paper between individual exams and bulk downloads.
window.KA = (() => {
  const scope = new URL('./', location.href).href;
  const store = () => caches.open('ka-papers:' + scope);
  const key = (path, sha) => scope + path + '?v=' + sha;
  async function file(path, sha, signal) {
    const url = key(path, sha);
    const cache = await store();
    const saved = await cache.match(url);
    if (saved) return saved.text();
    const timeout = new AbortController();
    const stop = () => timeout.abort();
    signal?.addEventListener('abort', stop);
    const timer = setTimeout(stop, 45000);
    try {
      if (signal?.aborted) stop();
      const res = await fetch(url, {cache:'no-store',signal:timeout.signal,credentials:'omit'});
      if (!res.ok) throw Error(path);
      const bytes = await res.arrayBuffer();
      const hash = await crypto.subtle.digest('SHA-256',bytes);
      if (Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2,'0')).join('') !== sha)
        throw Error('Đề không khớp ' + path);
      await cache.put(url, new Response(bytes));
      return new TextDecoder().decode(bytes);
    } finally {
      clearTimeout(timer);
      signal?.removeEventListener('abort',stop);
    }
  }
  return {store, key, file};
})();
