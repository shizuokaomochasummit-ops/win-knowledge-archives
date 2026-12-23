const CACHE_NAME = "win-trouble-navigator-v58";

const OLD_CACHE_PREFIXES = [
  "windows-knowledge-",
  "win-trouble-navigator-"
];

const APP_FILES = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./data/commands.json",
  "./data/windows/knowledge.json",
  "./data/nas/knowledge.json",
  "./data/windows/knowledge-drafts.json",
  "./data/windows/rejected-knowledge.json",
  "./data/nas/knowledge-drafts.json"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(APP_FILES))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key =>
            key !== CACHE_NAME &&
            OLD_CACHE_PREFIXES.some(prefix => key.startsWith(prefix))
          )
          .map(key => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);

  if (url.origin !== self.location.origin) return;

  if (url.pathname.endsWith("/data/windows/rejected-knowledge.json")) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  if (url.pathname.endsWith("/data/commands.json")) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  if (url.pathname.endsWith("/data/nas/knowledge-drafts.json")) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  if (url.pathname.endsWith("/data/windows/knowledge.json") || url.pathname.endsWith("/data/nas/knowledge.json") || url.pathname.endsWith("/data/windows/knowledge-drafts.json")) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          if (response.ok) {
            const copy = response.clone();

            caches.open(CACHE_NAME).then(cache =>
              cache.put(event.request, copy)
            );
          }

          return response;
        })
        .catch(() => caches.match(event.request))
    );

    return;
  }

  if (event.request.mode === "navigate") {
    event.respondWith(
      fetch(event.request).catch(() =>
        caches.match("./index.html")
      )
    );
  }
});
