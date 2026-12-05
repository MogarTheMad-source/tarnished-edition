/* The home-screen shortcut only needs a service worker with a fetch listener
   to count as installable. The page itself is always fetched from the network,
   so a new build shows up as soon as it is published. */
self.addEventListener("install", function () {
  self.skipWaiting();
});

self.addEventListener("activate", function (event) {
  event.waitUntil(self.clients.claim());
});

self.addEventListener("fetch", function () {
  // Deliberately empty: let the browser handle every request normally.
});
