/*
 * Service worker for Cluster Pop. Made by _scripts/make-pwa.py, don't edit by hand.
 *
 * On install it saves every file the app needs in a cache. After that the app
 * loads from the cache, so it works without a connection. The cache name is a
 * hash of the files, so a new version of the app gets a new cache.
 */

const CACHE = "cluster-pop-aedf1e25d1";

const FILES = [
    "/assets/cluster-pop/app.html",
    "/assets/cluster-pop/cluster-pop.css",
    "/assets/cluster-pop/cluster-pop.js",
    "/assets/cluster-pop/images/apple-touch-icon.png",
    "/assets/cluster-pop/images/favicon.svg",
    "/assets/cluster-pop/images/icon-192.png",
    "/assets/cluster-pop/images/icon-512.png",
    "/assets/cluster-pop/images/icon-maskable-512.png",
    "/assets/cluster-pop/images/ocean/blocker-rock-1.svg",
    "/assets/cluster-pop/images/ocean/piece-coral.svg",
    "/assets/cluster-pop/images/ocean/piece-jellyfish.svg",
    "/assets/cluster-pop/images/ocean/piece-pearl.svg",
    "/assets/cluster-pop/images/ocean/piece-seaglass.svg",
    "/assets/cluster-pop/images/ocean/piece-shell.svg",
    "/assets/cluster-pop/images/ocean/piece-starfish.svg",
    "/assets/cluster-pop/images/ocean/whirlpool.svg",
    "/assets/cluster-pop/images/space/black-hole.svg",
    "/assets/cluster-pop/images/space/blocker-rock-1.svg",
    "/assets/cluster-pop/images/space/piece-asteroid.svg",
    "/assets/cluster-pop/images/space/piece-comet.svg",
    "/assets/cluster-pop/images/space/piece-crystal.svg",
    "/assets/cluster-pop/images/space/piece-moon.svg",
    "/assets/cluster-pop/images/space/piece-planet.svg",
    "/assets/cluster-pop/images/space/piece-sun.svg",
    "/assets/cluster-pop/manifest.webmanifest",
    "/assets/js/keep-awake.js",
    "/css/style.css",
    "/assets/fonts/Ubuntu/Ubuntu-Regular.ttf",
    "/assets/fonts/Ubuntu/Ubuntu-Medium.ttf",
    "/assets/fonts/Ubuntu/Ubuntu-Bold.ttf",
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
];

// Save all files when the worker is installed. They are fetched past the
// browser's own cache ("reload"), so a new version never saves old files,
// such as an old icon the browser still had from a visit a few minutes ago.
self.addEventListener("install", function (event) {
    event.waitUntil(
        caches.open(CACHE)
            .then(function (cache) {
                return cache.addAll(FILES.map(function (file) {
                    return new Request(file, { cache: "reload" });
                }));
            })
            .then(function () { return self.skipWaiting(); })
    );
});

// Delete the caches of older versions.
self.addEventListener("activate", function (event) {
    event.waitUntil(
        caches.keys()
            .then(function (names) {
                return Promise.all(names
                    .filter(function (name) { return name.startsWith("cluster-pop-") && name !== CACHE; })
                    .map(function (name) { return caches.delete(name); }));
            })
            .then(function () { return self.clients.claim(); })
    );
});

// Answer from the cache first, and only go to the network for anything else.
// The address of the app may have ?values in it, so they are ignored.
self.addEventListener("fetch", function (event) {
    if (event.request.method !== "GET") return;

    event.respondWith(
        caches.match(event.request, { ignoreSearch: true }).then(function (cached) {
            return cached || fetch(event.request);
        })
    );
});
