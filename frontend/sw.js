const CACHE_NAME = 'liveness-detector-v1';
const urlsToCache = [
    '/',
    '/index.html',
    '/style.css',
    '/app.js',
    '/manifest.json'
    // Tambahkan path ikon jika sudah ada
    // '/icon-192.png',
    // '/icon-512.png' 
];

// Instalasi Service Worker
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('Cache terbuka');
                return cache.addAll(urlsToCache);
            })
    );
});

// Mengambil Aset
self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                // Cache hit - kembalikan response
                if (response) {
                    return response;
                }
                // Jika tidak ada di cache, lanjutkan dengan permintaan jaringan
                return fetch(event.request);
            })
    );
});