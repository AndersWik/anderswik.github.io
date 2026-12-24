/*
 * Service worker for 31, Scat. Made by _scripts/make-pwa.py, don't edit by hand.
 *
 * On install it saves every file the app needs in a cache. After that the app
 * loads from the cache, so it works without a connection. The cache name is a
 * hash of the files, so a new version of the app gets a new cache.
 */

const CACHE = "thirty-one-bfddcfdfc0";

const FILES = [
    "/assets/thirty-one/app.html",
    "/assets/thirty-one/images/apple-touch-icon.png",
    "/assets/thirty-one/images/favicon.svg",
    "/assets/thirty-one/images/icon-192.png",
    "/assets/thirty-one/images/icon-512.png",
    "/assets/thirty-one/images/icon-maskable-512.png",
    "/assets/thirty-one/manifest.webmanifest",
    "/assets/thirty-one/thirty-one.css",
    "/assets/thirty-one/thirty-one.js",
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
                    .filter(function (name) { return name.startsWith("thirty-one-") && name !== CACHE; })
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
