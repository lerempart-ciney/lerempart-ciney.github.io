// Les Remparts : répartition des adresses sur Cloudflare Pages.
// - lesremparts.be (et www) : le SITE OFFICIEL (dossier /site) à la racine.
// - sejour.lesremparts.be, lerempart.pages.dev : l'appli voyageurs, sans changement.
// - GitHub Pages (lerempart-ciney.github.io) n'exécute pas ce fichier : rien ne change là-bas.
const SITE_HOSTS = new Set(['lesremparts.be', 'www.lesremparts.be']);
const APPLI = 'https://sejour.lesremparts.be';
// Pages de l'appli : sur lesremparts.be, on les envoie vers sejour.lesremparts.be.
const APPLI_PAGES = /^\/(hote|tv|qr|livret)(\.html)?$|^\/videos\//;
// Paramètres d'un lien de séjour (index.html?l=&g=&a=&d=&s=).
const PARAMS_SEJOUR = ['s', 'l', 'g', 'a', 'd'];

function estSite(host) {
  // Aperçus de branche (xxx.lerempart.pages.dev) : comme le site, pour pouvoir tester.
  return SITE_HOSTS.has(host) || (host.endsWith('.lerempart.pages.dev'));
}

function sansSite(loc) {
  return loc.replace(/^(https?:\/\/[^/]+)?\/site(\/|$)/, '$1/');
}

// Seul lesremparts.be doit apparaître dans Google. Les autres adresses (appli voyageurs,
// pages.dev, aperçus) reçoivent « X-Robots-Tag: noindex ».
function cacher(r) {
  const h = new Headers(r.headers);
  h.set('X-Robots-Tag', 'noindex, nofollow');
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
}

// Lien court d'un séjour : sejour.lesremparts.be/K7P2QX (6 lettres/chiffres) → l'appli voyageurs,
// qui demande le code personnel (assets/court.js). Un vrai fichier ou dossier du même nom passe avant.
const LIEN_COURT = /^\/[A-Za-z0-9]{6}\/?$/;
async function appli(ctx, url) {
  const r = await ctx.next();
  if (r.status !== 404 || !LIEN_COURT.test(url.pathname)) return r;
  const page = await ctx.env.ASSETS.fetch(new Request(url.origin + '/', ctx.request));
  const h = new Headers(page.headers); h.set('Cache-Control', 'no-store');
  return new Response(page.body, { status: 200, headers: h });
}

// En-têtes de sécurité, ajoutés à toutes les réponses.
// CSP : les scripts viennent seulement de ce site ; les données partent seulement vers notre serveur Supabase.
// Un nouveau service externe (police, carte, statistiques…) doit être ajouté ici, sinon le navigateur le bloque.
const SUPABASE = 'https://pnqhxoemzprhcnomlkyk.supabase.co';
const CSP = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "font-src 'self'",
  `img-src 'self' data: blob: ${SUPABASE} https://lerempart-ciney.github.io https://tile.openstreetmap.org https://tile.waymarkedtrails.org`,
  "media-src 'self' blob:",
  `connect-src 'self' ${SUPABASE}`,
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
].join('; ');
function securiser(r, chemin, version) {
  const h = new Headers(r.headers);
  // L'écran TV peut être affiché dans l'interface d'une TV ; toutes les autres pages ne s'ouvrent jamais dans un autre site.
  const tv = /^\/tv(\.html)?$/.test(chemin);
  h.set('Content-Security-Policy', tv ? CSP : CSP + "; frame-ancestors 'none'");
  if (!tv) h.set('X-Frame-Options', 'DENY');
  h.set('Strict-Transport-Security', 'max-age=31536000');
  h.set('X-Content-Type-Options', 'nosniff');
  // Le lien d'un séjour contient son jeton : l'adresse complète ne part jamais vers un autre site.
  h.set('Referrer-Policy', 'strict-origin-when-cross-origin');
  // Vitesse : un fichier avec un numéro de version (?v=…) ne change jamais ; une photo est gardée un jour.
  if (r.status === 200 && /\/assets\//.test(chemin)) {
    if ((version && /\.(js|css)$/.test(chemin)) || /\.woff2$/.test(chemin)) h.set('Cache-Control', 'public, max-age=31536000, immutable');
    else if (/\.(webp|jpg|png|svg)$/.test(chemin)) h.set('Cache-Control', 'public, max-age=86400');
  }
  h.set('Permissions-Policy', 'geolocation=(), microphone=(), payment=(), usb=()');
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
}

export async function onRequest(ctx) {
  const url = new URL(ctx.request.url), chemin = url.pathname, version = url.searchParams.has('v');
  return securiser(await repondre(ctx, url), chemin, version);
}

async function repondre(ctx, url) {
  if (!estSite(url.hostname)) return cacher(await appli(ctx, url));
  if (url.hostname.endsWith('.pages.dev')) return cacher(await servir(ctx, url));
  return servir(ctx, url);
}

async function servir(ctx, url) {

  // www → adresse sans www
  if (url.hostname === 'www.lesremparts.be') {
    url.hostname = 'lesremparts.be';
    return Response.redirect(url.toString(), 301);
  }

  const p = url.pathname;
  // Liens de séjour et pages de l'appli → sejour.lesremparts.be (même chemin, mêmes paramètres)
  // Aperçu de branche : l'appli voyageurs s'essaie sur la même adresse (/hote, /DEMO11, lien avec s=…), sans toucher aux vraies pages.
  if (url.hostname.endsWith('.lerempart.pages.dev') && (LIEN_COURT.test(p) || APPLI_PAGES.test(p) || url.searchParams.has('s'))) return appli(ctx, url);
  const lienSejour = (p === '/' || p === '/index.html') && PARAMS_SEJOUR.some(k => url.searchParams.has(k));
  if (lienSejour || APPLI_PAGES.test(p)) {
    return Response.redirect(APPLI + p + url.search, 302);
  }
  // Anciennes adresses /site/... → adresse propre
  if (p === '/site' || p.startsWith('/site/')) {
    return Response.redirect(url.origin + sansSite(p) + url.search, 301);
  }

  // Le site officiel est servi depuis /site
  const cible = new URL(url);
  cible.pathname = '/site' + p;
  let r = await ctx.env.ASSETS.fetch(new Request(cible.toString(), ctx.request));
  if (r.status >= 300 && r.status < 400) {
    const loc = r.headers.get('Location');
    if (loc) {
      const h = new Headers(r.headers);
      h.set('Location', sansSite(loc));
      return new Response(r.body, { status: r.status, headers: h });
    }
  }
  if (r.status !== 404) return r;

  // Fichier absent du site : on essaie la racine (ex. images partagées), sinon page 404 du site
  const racine = await ctx.next();
  if (racine.status !== 404) return racine;
  const page404 = await ctx.env.ASSETS.fetch(new Request(url.origin + '/site/404'));
  return new Response(page404.body, { status: 404, headers: page404.headers });
}
