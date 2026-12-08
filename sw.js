/* Service worker do Rolê Belém. O build.py troca ce60da9e0c por um hash do index.html. */
const V = "rolezinhos-ce60da9e0c";
const SHELL = ["./", "index.html", "agenda.json", "locais.json", "manifest.webmanifest", "icons/icon-192.png", "img/logo-h.webp", "img/logo-h-branca.webp", "img/sol.webp"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(ks => Promise.all(ks.filter(k => k.startsWith("rolezinhos-") && k !== V).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

const put = (req, res) => {
  if (res && res.ok && res.type === "basic") { const c = res.clone(); caches.open(V).then(ch => ch.put(req, c)); }
  return res;
};

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // só o próprio site: login, Firestore e fontes ficam fora do cache
  if (url.origin !== location.origin) return;

  const dados = req.mode === "navigate" || /\/(agenda|locais|artistas)\.json$/.test(url.pathname);
  if (dados) {
    // rede primeiro (agenda sempre fresca); sem internet, usa a última cópia
    e.respondWith(
      fetch(req).then(res => put(req, res)).catch(() =>
        caches.match(req).then(r => r || caches.match("index.html"))
      )
    );
    return;
  }
  // imagens e demais arquivos: usa o cache e atualiza em segundo plano
  e.respondWith(
    caches.match(req).then(hit => {
      const rede = fetch(req).then(res => put(req, res)).catch(() => hit);
      return hit || rede;
    })
  );
});
