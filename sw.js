/* Labadabaw service worker: keeps a copy of the app so it opens without internet.
   Data itself is kept offline by Firestore on the device. Bump VERSION when shipping app changes
   so devices fetch them (the page is network-first anyway). */
const VERSION='labadabaw-v1';
const SDK='https://www.gstatic.com/firebasejs/12.19.0/';
const SHELL=['./','./index.html','./manifest.webmanifest','./icons/icon.svg','./icons/icon-192.png','./icons/icon-512.png','./icons/favicon-32.png','./icons/apple-touch-icon.png',
  SDK+'firebase-app.js',SDK+'firebase-auth.js',SDK+'firebase-firestore.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>Promise.all(SHELL.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const timeout=(ms)=>new Promise((_,rej)=>setTimeout(()=>rej(new Error('timeout')),ms));
self.addEventListener('fetch',e=>{
  const req=e.request;if(req.method!=='GET')return;const u=new URL(req.url);
  const own=u.origin===self.location.origin;
  const sdk=u.hostname==='www.gstatic.com'&&u.pathname.startsWith('/firebasejs/');
  const font=u.hostname==='fonts.googleapis.com'||u.hostname==='fonts.gstatic.com';
  if(!(own||sdk||font))return; /* Firestore / sign-in traffic is never cached here */
  if(own&&(req.mode==='navigate'||u.pathname.endsWith('/')||u.pathname.endsWith('.html'))){
    /* the page: newest version when online, saved copy when offline or very slow */
    e.respondWith(Promise.race([fetch(req),timeout(5000)]).then(r=>{if(r.ok){const cp=r.clone();caches.open(VERSION).then(c=>c.put('./index.html',cp))}return r})
      .catch(()=>caches.match('./index.html').then(r=>r||caches.match('./'))));return}
  /* icons, SDK, fonts: saved copy first, refreshed in the background */
  e.respondWith(caches.match(req).then(hit=>{const net=fetch(req).then(r=>{if(r.ok||r.type==='opaque'){const cp=r.clone();caches.open(VERSION).then(c=>c.put(req,cp))}return r}).catch(()=>hit);return hit||net}));
});
