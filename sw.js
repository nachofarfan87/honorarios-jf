/* La app se mudó a estudiofarfan.netlify.app/honorarios/.
   Este service worker ya no cachea nada: se desinstala solo, borra lo que había
   guardado y recarga las pestañas abiertas, para que quien tenga la versión
   vieja instalada llegue a la nueva y no quede atrapado en una copia offline. */
self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const claves = await caches.keys();
    await Promise.all(claves.map((k) => caches.delete(k)));
    await self.registration.unregister();
    const abiertas = await self.clients.matchAll({ type: 'window' });
    abiertas.forEach((c) => c.navigate(c.url));
  })());
});
