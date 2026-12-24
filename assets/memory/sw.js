/*
 * Service worker for Memory. Made by _scripts/make-pwa.py, don't edit by hand.
 *
 * On install it saves every file the app needs in a cache. After that the app
 * loads from the cache, so it works without a connection. The cache name is a
 * hash of the files, so a new version of the app gets a new cache.
 */

const CACHE = "memory-3031d51fb2";

const FILES = [
    "/assets/memory/app.html",
    "/assets/memory/images/apple-touch-icon.png",
    "/assets/memory/images/apple.svg",
    "/assets/memory/images/banana.svg",
    "/assets/memory/images/card-back.svg",
    "/assets/memory/images/cherries.svg",
    "/assets/memory/images/favicon.svg",
    "/assets/memory/images/grapes.svg",
    "/assets/memory/images/icon-192.png",
    "/assets/memory/images/icon-512.png",
    "/assets/memory/images/icon-maskable-512.png",
    "/assets/memory/images/kiwi.svg",
    "/assets/memory/images/lemon.svg",
    "/assets/memory/images/orange.svg",
    "/assets/memory/images/peach.svg",
    "/assets/memory/images/pear.svg",
    "/assets/memory/images/pineapple.svg",
    "/assets/memory/images/star.svg",
    "/assets/memory/images/strawberry.svg",
    "/assets/memory/images/watermelon.svg",
    "/assets/memory/manifest.webmanifest",
    "/assets/memory/memory.css",
    "/assets/memory/memory.js",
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
                    .filter(function (name) { return name.startsWith("memory-") && name !== CACHE; })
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
