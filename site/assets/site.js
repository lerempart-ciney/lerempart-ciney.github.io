/* Les Remparts · site officiel. Petits comportements, sans dépendance. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  root.classList.remove('noscript');
  /* Dossier de ce script : les fichiers voisins (Leaflet) sont chargés depuis ce site, jamais depuis un autre. */
  var ICI = (d.currentScript ? d.currentScript.src : '').replace(/[^/]*$/, '');

  /* Textes de l'interface, par langue (attribut lang de la page) */
  var LG = (root.getAttribute('lang') || 'fr').slice(0, 2);
  var TX = {
    fr: { twoF: 'Utilisez deux doigts pour déplacer la carte.', eOld: 'La date d’arrivée est déjà passée.', eMail: 'Vérifiez votre adresse e-mail.', mapFail: 'La carte détaillée ne peut pas s’afficher ici.', osm: 'Ouvrir dans OpenStreetMap', cyc: 'RAVeL et vélo', hik: 'Promenades balisées', see: 'Voir la fiche', cap: 'Capacité : {n} personnes.', avail: 'Voir les disponibilités en ligne', age: 'Âge', under1: 'Moins de 1 an', yr: '{n} an', yrs: '{n} ans', child: 'Enfant {n}',
      eGite: 'Choisissez un gîte ou le domaine entier.', eDates: 'Indiquez vos dates d’arrivée et de départ.', eOrder: 'La date de départ doit suivre la date d’arrivée.', eMin: 'Séjour minimum 2 nuits : nous ne louons jamais pour une seule nuit.', eAdult: 'Indiquez au moins un adulte.', eCap: 'Ce choix accueille {n} personnes au maximum.', eName: 'Indiquez votre nom.', eAges: 'Indiquez l’âge de chaque enfant.', eContact: 'Indiquez votre nom et votre message.',
      hello: 'Bonjour,', want: 'Nous souhaiterions séjourner aux Remparts.', lodging: 'Logement', arr: 'Arrivée', dep: 'Départ', night: 'nuit', nights: 'nuits', guests: 'Voyageurs', adult: 'adulte', adults: 'adultes', kid: 'enfant', kids: 'enfants', from: 'Provenance', subj: 'Demande de séjour', subjC: 'Message depuis le site', locale: 'fr-BE' },
    en: { twoF: 'Use two fingers to move the map.', eOld: 'The arrival date has already passed.', eMail: 'Check your e-mail address.', mapFail: 'The detailed map cannot be displayed here.', osm: 'Open in OpenStreetMap', cyc: 'RAVeL and cycling', hik: 'Waymarked walks', see: 'See details', cap: 'Capacity: {n} guests.', avail: 'See availability online', age: 'Age', under1: 'Under 1 year', yr: '{n} year', yrs: '{n} years', child: 'Child {n}',
      eGite: 'Choose a gîte or the whole estate.', eDates: 'Enter your arrival and departure dates.', eOrder: 'The departure date must be after the arrival date.', eMin: 'Minimum stay 2 nights: we never rent for a single night.', eAdult: 'Enter at least one adult.', eCap: 'This choice sleeps {n} guests at most.', eName: 'Enter your name.', eAges: 'Enter the age of each child.', eContact: 'Enter your name and your message.',
      hello: 'Hello,', want: 'We would like to stay at Les Remparts.', lodging: 'Accommodation', arr: 'Arrival', dep: 'Departure', night: 'night', nights: 'nights', guests: 'Guests', adult: 'adult', adults: 'adults', kid: 'child', kids: 'children', from: 'Coming from', subj: 'Stay request', subjC: 'Message from the website', locale: 'en-GB' },
    nl: { twoF: 'Gebruik twee vingers om de kaart te verplaatsen.', eOld: 'De aankomstdatum ligt in het verleden.', eMail: 'Controleer uw e-mailadres.', mapFail: 'De gedetailleerde kaart kan hier niet worden getoond.', osm: 'Openen in OpenStreetMap', cyc: 'RAVeL en fietsroutes', hik: 'Bewegwijzerde wandelingen', see: 'Bekijk de fiche', cap: 'Capaciteit: {n} personen.', avail: 'Bekijk de beschikbaarheid online', age: 'Leeftijd', under1: 'Jonger dan 1 jaar', yr: '{n} jaar', yrs: '{n} jaar', child: 'Kind {n}',
      eGite: 'Kies een gîte of het hele domein.', eDates: 'Geef uw aankomst- en vertrekdatum op.', eOrder: 'De vertrekdatum moet na de aankomstdatum liggen.', eMin: 'Minimumverblijf 2 nachten: wij verhuren nooit voor één enkele nacht.', eAdult: 'Geef minstens één volwassene op.', eCap: 'Deze keuze biedt plaats aan maximaal {n} personen.', eName: 'Geef uw naam op.', eAges: 'Geef de leeftijd van elk kind op.', eContact: 'Geef uw naam en uw bericht op.',
      hello: 'Goedendag,', want: 'Wij zouden graag in Les Remparts verblijven.', lodging: 'Verblijf', arr: 'Aankomst', dep: 'Vertrek', night: 'nacht', nights: 'nachten', guests: 'Reizigers', adult: 'volwassene', adults: 'volwassenen', kid: 'kind', kids: 'kinderen', from: 'Herkomst', subj: 'Verblijfsaanvraag', subjC: 'Bericht via de website', locale: 'nl-BE' },
    de: { twoF: 'Verschieben Sie die Karte mit zwei Fingern.', eOld: 'Das Anreisedatum liegt in der Vergangenheit.', eMail: 'Überprüfen Sie Ihre E-Mail-Adresse.', mapFail: 'Die Detailkarte kann hier nicht angezeigt werden.', osm: 'In OpenStreetMap öffnen', cyc: 'RAVeL und Radwege', hik: 'Markierte Wanderwege', see: 'Details ansehen', cap: 'Kapazität: {n} Personen.', avail: 'Verfügbarkeit online ansehen', age: 'Alter', under1: 'Unter 1 Jahr', yr: '{n} Jahr', yrs: '{n} Jahre', child: 'Kind {n}',
      eGite: 'Wählen Sie ein Gîte oder das ganze Anwesen.', eDates: 'Geben Sie Ihr An- und Abreisedatum ein.', eOrder: 'Das Abreisedatum muss nach dem Anreisedatum liegen.', eMin: 'Mindestaufenthalt 2 Nächte: Wir vermieten nie für nur eine Nacht.', eAdult: 'Geben Sie mindestens einen Erwachsenen an.', eCap: 'Diese Wahl bietet Platz für höchstens {n} Personen.', eName: 'Geben Sie Ihren Namen ein.', eAges: 'Geben Sie das Alter jedes Kindes an.', eContact: 'Geben Sie Ihren Namen und Ihre Nachricht ein.',
      hello: 'Guten Tag,', want: 'Wir möchten gerne in Les Remparts übernachten.', lodging: 'Unterkunft', arr: 'Anreise', dep: 'Abreise', night: 'Nacht', nights: 'Nächte', guests: 'Gäste', adult: 'Erwachsener', adults: 'Erwachsene', kid: 'Kind', kids: 'Kinder', from: 'Herkunft', subj: 'Aufenthaltsanfrage', subjC: 'Nachricht über die Website', locale: 'de-DE' },
    es: { twoF: 'Use dos dedos para mover el mapa.', eOld: 'La fecha de llegada ya ha pasado.', eMail: 'Compruebe su dirección de correo electrónico.', mapFail: 'El mapa detallado no se puede mostrar aquí.', osm: 'Abrir en OpenStreetMap', cyc: 'RAVeL y bicicleta', hik: 'Paseos señalizados', see: 'Ver la ficha', cap: 'Capacidad: {n} personas.', avail: 'Ver la disponibilidad en línea', age: 'Edad', under1: 'Menos de 1 año', yr: '{n} año', yrs: '{n} años', child: 'Niño {n}',
      eGite: 'Elija un gîte o la finca entera.', eDates: 'Indique sus fechas de llegada y de salida.', eOrder: 'La fecha de salida debe ser posterior a la de llegada.', eMin: 'Estancia mínima de 2 noches: nunca alquilamos por una sola noche.', eAdult: 'Indique al menos un adulto.', eCap: 'Esta opción admite {n} personas como máximo.', eName: 'Indique su nombre.', eAges: 'Indique la edad de cada niño.', eContact: 'Indique su nombre y su mensaje.',
      hello: 'Hola:', want: 'Nos gustaría alojarnos en Les Remparts.', lodging: 'Alojamiento', arr: 'Llegada', dep: 'Salida', night: 'noche', nights: 'noches', guests: 'Viajeros', adult: 'adulto', adults: 'adultos', kid: 'niño', kids: 'niños', from: 'Procedencia', subj: 'Solicitud de estancia', subjC: 'Mensaje desde la web', locale: 'es-ES' }
  };
  var T = TX[LG] || TX.fr;
  function t(k, n) { return T[k].replace('{n}', n); }

  /* En-tête : fond au défilement, se cache en descendant, revient en remontant */
  var hd = d.querySelector('.hd'), lastY = 0;
  /* Page bloquée derrière le menu ou la visionneuse. « overflow: hidden » seul ne suffit pas sur iPhone. */
  var fige = null;
  function figer(oui) {
    var s = d.body.style;
    if (oui && fige === null) { fige = window.scrollY || 0; s.position = 'fixed'; s.top = -fige + 'px'; s.left = s.right = '0'; s.overflow = 'hidden'; }
    else if (!oui && fige !== null) { var y = fige; s.position = s.top = s.left = s.right = s.overflow = ''; window.scrollTo({ top: y, left: 0, behavior: 'instant' }); fige = null; }
  }
  function onScroll() {
    if (fige !== null) return;
    var y = window.scrollY || 0;
    if (hd) {
      hd.classList.toggle('solid', y > 40);
      hd.classList.toggle('hide', y > 400 && y > lastY + 4 && !d.body.classList.contains('menu-open'));
      if (y < lastY - 4) hd.classList.remove('hide');
    }
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* Menu mobile */
  var menu = d.getElementById('menu'), opener = d.querySelector('.burger');
  function setMenu(open) {
    if (!menu) return;
    menu.classList.toggle('open', open);
    menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    if (opener) opener.setAttribute('aria-expanded', open ? 'true' : 'false');
    d.body.classList.toggle('menu-open', open);
    figer(open);
    if (open) { var f = menu.querySelector('a,button'); if (f) f.focus({ preventScroll: true }); } else if (opener) opener.focus({ preventScroll: true });
  }
  /* Retour arrière du navigateur : la page revient avec le menu fermé */
  window.addEventListener('pageshow', function (e) { if (e.persisted && fige !== null) setMenu(false); });
  /* Écran élargi pendant que le menu est ouvert (rotation d'une tablette) */
  window.addEventListener('resize', function () { if (menu && menu.classList.contains('open') && opener && !opener.offsetWidth) setMenu(false); });
  if (opener) opener.addEventListener('click', function () { setMenu(true); });
  d.querySelectorAll('[data-close-menu]').forEach(function (b) { b.addEventListener('click', function () { setMenu(false); }); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu && menu.classList.contains('open')) setMenu(false); });

  /* Grande photo d'ouverture : montrée en fondu une fois entièrement décodée, jamais ligne par ligne. */
  d.querySelectorAll('.hero > picture img, .ghero > picture img').forEach(function (im) {
    var voir = function () { im.classList.add('vu'); };
    if (im.decode) im.decode().then(voir, voir);
    else if (im.complete) voir(); else im.onload = im.onerror = voir;
  });

  /* Apparitions douces */
  var rv = d.querySelectorAll('.rv');
  /* Cascade : les blocs voisins apparaissent l'un après l'autre (70 ms, 3 au plus).
     Le dévoilement commence un peu AVANT que le bloc entre à l'écran (marge 25 %) :
     même en défilant vite, les photos ne s'affichent pas en retard (remarque de Sacha, 01/12). */
  rv.forEach(function (el) {
    var i = 0, s = el.previousElementSibling;
    while (s) { if (s.classList.contains('rv')) i++; s = s.previousElementSibling; }
    if (i) el.style.transitionDelay = Math.min(i, 3) * 70 + 'ms';
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px 25% 0px', threshold: 0 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* Galerie plein écran */
  var lb = d.getElementById('lightbox');
  if (lb) {
    var items = Array.prototype.slice.call(d.querySelectorAll('.gallery [data-full], .pieces [data-full]')), cur = 0, img = lb.querySelector('img'), cnt = lb.querySelector('.lb-count'), leg = lb.querySelector('.lb-leg'), back = null;
    function show(i) {
      cur = (i + items.length) % items.length;
      var b = items[cur];
      var src = b.getAttribute('data-full');
      if (img.getAttribute('src') !== src) {
        img.classList.add('charge');
        img.onload = img.onerror = function () { img.classList.remove('charge'); };
        img.src = src;
      }
      img.alt = b.querySelector('img').alt;
      if (leg) leg.textContent = img.alt;
      /* Photos voisines chargées d'avance : le passage de l'une à l'autre est immédiat. */
      [1, -1].forEach(function (n) { new Image().src = items[(cur + n + items.length) % items.length].getAttribute('data-full'); });
      cnt.textContent = (cur + 1) + ' / ' + items.length;
    }
    function open(i) { back = d.activeElement; show(i); lb.classList.add('open'); lb.setAttribute('aria-hidden', 'false'); figer(true); lb.querySelector('.lb-close').focus({ preventScroll: true }); }
    function close() { lb.classList.remove('open'); lb.setAttribute('aria-hidden', 'true'); figer(false); if (back) back.focus({ preventScroll: true }); }
    items.forEach(function (b, i) { b.addEventListener('click', function () { open(i); }); });
    lb.querySelector('.lb-close').addEventListener('click', close);
    lb.querySelector('.lb-prev').addEventListener('click', function () { show(cur - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { show(cur + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.classList.contains('lb-fig')) close(); });
    d.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(cur - 1);
      if (e.key === 'ArrowRight') show(cur + 1);
      /* Le clavier reste dans la visionneuse tant qu'elle est ouverte. */
      if (e.key === 'Tab') {
        var bs = Array.prototype.slice.call(lb.querySelectorAll('button')), n = bs.indexOf(d.activeElement);
        e.preventDefault(); bs[(n + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus();
      }
    });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) show(cur + (dx < 0 ? 1 : -1)); sx = null; });
  }

  var calme = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Accueil : diaporama. Les photos suivantes sont chargées après la page ; pause au bouton et onglet caché. */
  var dia = d.querySelector('[data-diapo]'), pz = d.querySelector('[data-pause]');
  if (dia && pz && !calme && !(navigator.connection && navigator.connection.saveData)) window.addEventListener('load', function () {
    var vues = Array.prototype.slice.call(dia.querySelectorAll('img')), n = -1, arret = false, haut = matchMedia('(max-aspect-ratio: 4/5)').matches;
    function charge(i) { var v = vues[i]; if (v && !v.getAttribute('src')) v.src = v.getAttribute(haut ? 'data-src-p' : 'data-src'); }
    charge(0); pz.hidden = false;
    pz.addEventListener('click', function () { arret = !arret; pz.setAttribute('aria-pressed', arret ? 'true' : 'false'); });
    setInterval(function () {
      if (arret || d.hidden || window.scrollY > window.innerHeight) return;
      var i = n + 1 >= vues.length ? -1 : n + 1;
      if (i >= 0 && !(vues[i].complete && vues[i].naturalWidth)) { charge(i); return; }
      n = i;
      var montre = function () { vues.forEach(function (v, j) { v.classList.toggle('on', j === i); }); charge(i + 1); };
      /* Photo décodée avant le fondu : sinon le fondu saccade à la première apparition. */
      if (i >= 0 && vues[i].decode) vues[i].decode().then(montre, montre); else montre();
    }, 6000);
  });

  /* Bande de photos : flèches */
  var bd = d.querySelector('.bande');
  if (bd) {
    var fl = d.querySelectorAll('[data-vers]');
    var etat = function () { fl[0].disabled = bd.scrollLeft < 8; fl[1].disabled = bd.scrollLeft > bd.scrollWidth - bd.clientWidth - 8; };
    var va = function (sens) { bd.scrollBy({ left: sens * bd.querySelector('.vue').offsetWidth, behavior: calme ? 'auto' : 'smooth' }); };
    fl.forEach(function (b) { b.addEventListener('click', function () { va(+b.getAttribute('data-vers')); }); });
    bd.addEventListener('keydown', function (e) { if (e.target === bd && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); va(e.key === 'ArrowLeft' ? -1 : 1); } });
    bd.addEventListener('scroll', etat, { passive: true }); etat();
  }

  /* Chiffres clés qui montent (le vrai chiffre est dans la page : rien à charger) */
  if (!calme && 'IntersectionObserver' in window) {
    var ioC = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        ioC.unobserve(e.target);
        var b = e.target, fin = +b.textContent, t0 = null;
        requestAnimationFrame(function pas(ts) {
          if (t0 === null) t0 = ts;
          var x = Math.min((ts - t0) / 1100, 1);
          b.textContent = Math.round(fin * (1 - Math.pow(1 - x, 3)));
          if (x < 1) requestAnimationFrame(pas);
        });
      });
    }, { threshold: .6 });
    d.querySelectorAll('.figs b').forEach(function (b) { if (/^\d+$/.test(b.textContent)) ioC.observe(b); });
  }

  /* Région : filtres par catégorie et fiches dépliables */
  var places = d.querySelectorAll('.place');
  d.querySelectorAll('.filters button').forEach(function (b) {
    b.addEventListener('click', function () {
      var cat = b.getAttribute('data-cat');
      d.querySelectorAll('.filters button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      places.forEach(function (p) { p.hidden = !(cat === 'all' || (p.getAttribute('data-cats') || '').split(' ').indexOf(cat) >= 0); });
      d.querySelectorAll('.pin').forEach(function (p) { p.style.opacity = (cat === 'all' || (p.getAttribute('data-cats') || '').split(' ').indexOf(cat) >= 0) ? '1' : '.15'; });
      if (window.RMAP) window.RMAP.filter(cat);
    });
  });
  function openPlace(p, scroll) {
    var btn = p.querySelector(':scope > button'), was = p.classList.contains('open');
    p.classList.toggle('open', !was || scroll);
    btn.setAttribute('aria-expanded', p.classList.contains('open') ? 'true' : 'false');
    if (scroll) p.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  places.forEach(function (p) { p.querySelector(':scope > button').addEventListener('click', function () { openPlace(p, false); }); });
  d.querySelectorAll('.pin').forEach(function (pin) {
    function go() { var p = d.getElementById(pin.getAttribute('data-target')); if (p) { p.hidden = false; openPlace(p, true); } }
    pin.addEventListener('click', go);
    pin.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
  var lieu = location.hash.length > 1 && d.getElementById(location.hash.slice(1));
  if (lieu && lieu.classList.contains('place')) openPlace(lieu, true);

  /* Carte détaillée : chargée seulement au clic (aucune requête externe avant). Leaflet 1.9.4 est une copie locale. */
  var mapBtn = d.getElementById('load-map');
  if (mapBtn) mapBtn.addEventListener('click', function () {
    mapBtn.disabled = true; mapBtn.textContent = '…';
    var css = d.createElement('link'); css.rel = 'stylesheet'; css.href = ICI + 'leaflet/leaflet.css';
    var s = d.createElement('script'); s.src = ICI + 'leaflet/leaflet.js';
    /* Le style et le script doivent être chargés tous les deux avant de créer la carte */
    var ready = 0, both = function () { if (++ready === 2) build(); };
    css.onload = both; css.onerror = both; s.onload = both;
    var box = d.querySelector('.mapbox');
    var fail = function () {
      var old = d.getElementById('map'); if (old) old.remove();
      var data = JSON.parse(d.getElementById('places-data').textContent);
      var c = box.querySelector('.map-consent');
      c.style.pointerEvents = 'auto';
      c.innerHTML = '<div class="map-fail"><p class="small">' + T.mapFail + '</p><a class="btn ghost" style="background:var(--bg)" target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat=' + data.home.lat + '&mlon=' + data.home.lon + '#map=11/' + data.home.lat + '/' + data.home.lon + '">' + T.osm + '</a></div>';
    };
    var timer = setTimeout(fail, 8000);
    s.onerror = function () { clearTimeout(timer); fail(); };
    var build = function () {
      if (d.getElementById('map') || !window.L) return;
      var data = JSON.parse(d.getElementById('places-data').textContent);
      var holder = d.createElement('div'); holder.id = 'map'; holder.style.opacity = '0'; box.appendChild(holder);
      /* Téléphone : un doigt fait défiler la page, deux doigts déplacent ou zooment la carte */
      var touch = L.Browser.mobile || (window.matchMedia && matchMedia('(pointer:coarse)').matches);
      var hb = [[data.home.lat - 1.2, data.home.lon - 1.8], [data.home.lat + 1.2, data.home.lon + 1.8]];
      var m = L.map('map', { scrollWheelZoom: false, dragging: !touch, tap: false, touchZoom: true, bounceAtZoomLimits: false, minZoom: 8, maxZoom: 16, maxBounds: hb, maxBoundsViscosity: 1 });
      m.setView([data.home.lat, data.home.lon], 10);
      if (touch) {
        var hint = d.createElement('div'); hint.className = 'map-hint'; hint.textContent = T.twoF; box.appendChild(hint);
        var ht = null;
        holder.addEventListener('touchstart', function (e) {
          clearTimeout(ht);
          if (e.touches.length === 1) { hint.classList.add('on'); ht = setTimeout(function () { hint.classList.remove('on'); }, 1400); }
          else hint.classList.remove('on');
        }, { passive: true });
      }
      var tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 16, updateWhenZooming: false, keepBuffer: 1, attribution: '&copy; contributeurs OpenStreetMap' }).addTo(m);
      var wm = function (k) { return L.tileLayer('https://tile.waymarkedtrails.org/' + k + '/{z}/{x}/{y}.png', { maxZoom: 16, updateWhenZooming: false, keepBuffer: 1, opacity: .8, attribution: '<a href="https://waymarkedtrails.org">Waymarked Trails</a> (CC BY-SA)' }); };
      var cyc = wm('cycling').addTo(m), hik = wm('hiking');
      L.control.layers(null, (function () { var o = {}; o[T.cyc] = cyc; o[T.hik] = hik; return o; })(), { collapsed: false }).addTo(m);
      tiles.once('tileload', function () { clearTimeout(timer); holder.style.opacity = '1'; var c = box.querySelector('.map-consent'); if (c) c.remove(); var sv = box.querySelector('svg.static'); if (sv) sv.remove(); });
      var icon = function (c) { return L.divIcon({ className: '', html: '<span style="display:block;width:12px;height:12px;border-radius:50%;background:' + c + ';border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25)"></span>', iconSize: [12, 12], iconAnchor: [6, 6] }); };
      L.marker([data.home.lat, data.home.lon], { icon: icon('#1F1A17') }).addTo(m).bindPopup('<b>Les Remparts</b><br>Avenue de Namur 6, Ciney');
      /* Cercle de 50 km : seulement en vue large. De près, ce cercle en pointillés devient énorme et bloque le téléphone. */
      var ring = L.circle([data.home.lat, data.home.lon], { radius: 50000, color: '#C6AD83', weight: 1, fill: false, dashArray: '4 6', interactive: false }).addTo(m);
      m.on('zoomstart', function () { if (m.hasLayer(ring)) m.removeLayer(ring); });
      m.on('zoomend', function () { if (m.getZoom() <= 10) ring.addTo(m); });
      var marks = data.places.map(function (p) {
        var mk = L.marker([p.lat, p.lon], { icon: icon('#C6AD83') }).bindPopup('<b>' + p.name + '</b><br>' + p.time + '<br><a href="#' + p.id + '">' + T.see + '</a>');
        mk.cats = p.cats; mk.addTo(m); return mk;
      });
      window.RMAP = { filter: function (cat) { marks.forEach(function (mk) { var on = cat === 'all' || mk.cats.indexOf(cat) >= 0; if (on) mk.addTo(m); else m.removeLayer(mk); }); } };
      m.on('popupopen', function (e) {
        var a = e.popup.getElement().querySelector('a');
        if (a) a.addEventListener('click', function (ev) { ev.preventDefault(); var p = d.querySelector(a.getAttribute('href')); if (p) { p.hidden = false; openPlace(p, true); } });
      });
    };
    d.head.appendChild(css); d.head.appendChild(s);
  });

  /* Demande de séjour : prépare un message, que le visiteur envoie lui-même */
  /* Accueil : dates cohérentes (départ au moins 2 nuits après l'arrivée) */
  var ra = d.getElementById('r-a'), rd = d.getElementById('r-d');
  if (ra && rd) {
    var jour = function (v, n) { var x = v ? new Date(v + 'T12:00:00') : new Date(); x.setDate(x.getDate() + n); return new Date(x.getTime() - x.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
    ra.min = jour('', 0); rd.min = jour('', 2);
    ra.addEventListener('change', function () { if (!ra.value) return; rd.min = jour(ra.value, 2); if (rd.value && rd.value < rd.min) rd.value = rd.min; });
  }

  var form = d.getElementById('booking');
  if (form) {
    var cfg = JSON.parse(d.getElementById('booking-config').textContent);
    var q = new URLSearchParams(location.search);
    if (/^(1|2|3|domaine)$/.test(q.get('gite') || '')) { var r = form.querySelector('input[name="gite"][value="' + q.get('gite') + '"]'); if (r) r.checked = true; }
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var iso = function (dt) { return new Date(dt.getTime() - dt.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
    form.arrivee.min = iso(today);
    /* Dates choisies sur l'accueil */
    ['arrivee', 'depart'].forEach(function (k) { var v = q.get(k) || ''; if (/^\d{4}-\d{2}-\d{2}$/.test(v) && v >= iso(today)) form[k].value = v; });
    form.arrivee.addEventListener('change', function () { if (form.arrivee.value) { var n = new Date(form.arrivee.value); n.setDate(n.getDate() + 2); form.depart.min = iso(n); } });
    function capFor(g) { return cfg.capacites[g] || 0; }
    function update() {
      var g = (form.querySelector('input[name="gite"]:checked') || {}).value;
      var cap = capFor(g), adults = +form.adultes.value || 0, kids = +form.enfants.value || 0;
      var hint = d.getElementById('cap-hint');
      hint.textContent = g ? t('cap', cap) : '';
      var out = d.getElementById('ext-links'); out.innerHTML = '';
      if (g && cfg.liens[g]) { out.innerHTML = '<a class="link" target="_blank" rel="noopener" href="' + cfg.liens[g] + '">' + T.avail + '</a>'; }
      ageFields(kids);
      return { g: g, cap: cap, adults: adults, kids: kids };
    }
    function ageFields(n) {
      var box = d.getElementById('ages'), wrap = box.querySelector('.ages');
      box.hidden = !n;
      var cur = wrap.querySelectorAll('select');
      for (var i = cur.length; i < n; i++) {
        var opts = '<option value="">' + T.age + '</option><option>' + T.under1 + '</option>';
        for (var y = 1; y <= 17; y++) opts += '<option>' + t(y > 1 ? 'yrs' : 'yr', y) + '</option>';
        var l = d.createElement('label'); l.className = 'age';
        l.innerHTML = '<span>' + t('child', i + 1) + '</span><select name="age">' + opts + '</select>';
        wrap.appendChild(l);
      }
      for (var j = cur.length - 1; j >= n; j--) cur[j].parentNode.remove();
    }
    form.addEventListener('change', update); update();
    function build() {
      var s = update(), err = d.getElementById('form-err'), msg = '';
      var a = form.arrivee.value, dpt = form.depart.value;
      if (!s.g) msg = T.eGite;
      else if (!a || !dpt) msg = T.eDates;
      else if (a < iso(today)) msg = T.eOld;
      else if (dpt <= a) msg = T.eOrder;
      else if (Math.round((new Date(dpt) - new Date(a)) / 864e5) < 2) msg = T.eMin;
      else if (s.adults < 1) msg = T.eAdult;
      else if (s.adults + s.kids > s.cap) msg = t('eCap', s.cap);
      else if (!form.nom.value.trim()) msg = T.eName;
      else if (form.email.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.value.trim())) msg = T.eMail;
      var ages = [].map.call(form.querySelectorAll('select[name="age"]'), function (x) { return x.value; });
      if (!msg && ages.some(function (v) { return !v; })) msg = T.eAges;
      err.textContent = msg;
      if (msg) return null;
      var nuits = Math.round((new Date(dpt) - new Date(a)) / 864e5);
      var fmt = function (v) { return new Date(v + 'T12:00:00').toLocaleDateString(T.locale, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }); };
      var sep = LG === 'fr' ? ' : ' : ': ';
      return T.hello + '\n\n' + T.want + '\n\n' +
        T.lodging + sep + cfg.noms[s.g] + '\n' +
        T.arr + sep + fmt(a) + '\n' + T.dep + sep + fmt(dpt) + ' (' + nuits + ' ' + (nuits > 1 ? T.nights : T.night) + ')\n' +
        T.guests + sep + s.adults + ' ' + (s.adults > 1 ? T.adults : T.adult) + (s.kids ? ', ' + s.kids + ' ' + (s.kids > 1 ? T.kids : T.kid) + ' (' + ages.join(', ') + ')' : '') + '\n' +
        ((form.ville.value.trim() || form.pays.value.trim()) ? T.from + sep + [form.ville.value.trim(), form.pays.value.trim()].filter(Boolean).join(', ') + '\n' : '') +
        (form.message.value.trim() ? '\n' + form.message.value.trim() + '\n' : '') +
        '\n' + form.nom.value.trim() + (form.tel.value.trim() ? '\n' + form.tel.value.trim() : '') + (form.email.value.trim() ? '\n' + form.email.value.trim() : '');
    }
    var sum = d.getElementById('summary');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var t = build(); if (!t) return;
      sum.querySelector('pre').textContent = t;
      sum.querySelector('[data-wa]').href = 'https://wa.me/' + cfg.whatsapp + '?text=' + encodeURIComponent(t);
      sum.querySelector('[data-mail]').href = 'mailto:' + cfg.email + '?subject=' + encodeURIComponent(T.subj + ' · ' + cfg.noms[update().g]) + '&body=' + encodeURIComponent(t);
      sum.classList.add('on'); sum.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  /* Formulaire de contact : même principe */
  var cf = d.getElementById('contact-form');
  if (cf) {
    var cc = JSON.parse(d.getElementById('booking-config').textContent);
    cf.addEventListener('submit', function (e) {
      e.preventDefault();
      var err = d.getElementById('contact-err');
      if (!cf.nom.value.trim() || !cf.message.value.trim()) { err.textContent = T.eContact; return; }
      err.textContent = '';
      var t = cf.message.value.trim() + '\n\n' + cf.nom.value.trim() + (cf.email.value.trim() ? '\n' + cf.email.value.trim() : '');
      var via = e.submitter && e.submitter.value === 'wa' ? 'https://wa.me/' + cc.whatsapp + '?text=' + encodeURIComponent(t) : 'mailto:' + cc.email + '?subject=' + encodeURIComponent(T.subjC) + '&body=' + encodeURIComponent(t);
      window.location.href = via;
    });
  }

  /* Livre d'or : avis publics avec note (serveur Supabase « gites », route avis) */
  var af = d.getElementById('avis-form');
  if (af) {
    var AV = {
      fr: { none: 'Aucun avis pour le moment. Soyez le premier à écrire quelques mots !', fail: 'Les avis ne peuvent pas s’afficher pour le moment.', one: 'avis', many: 'avis', dom: 'Domaine entier', eNote: 'Choisissez une note de 1 à 5 étoiles.', eNom: 'Indiquez votre prénom ou votre nom.', eTxt: 'Votre avis est trop court (10 caractères au moins).', eLink: 'Les liens ne sont pas acceptés dans le livre d’or.', eSend: 'L’envoi n’a pas marché. Réessayez dans un moment.', ok: 'Merci ! Votre avis est publié.', wait: 'Merci ! Votre avis apparaîtra après relecture.', of: 'sur 5' },
      en: { none: 'No reviews yet. Be the first to write a few words!', fail: 'Reviews cannot be displayed at the moment.', one: 'review', many: 'reviews', dom: 'Whole estate', eNote: 'Choose a rating from 1 to 5 stars.', eNom: 'Enter your first name or name.', eTxt: 'Your review is too short (at least 10 characters).', eLink: 'Links are not accepted in the guestbook.', eSend: 'Sending failed. Please try again in a moment.', ok: 'Thank you! Your review is published.', wait: 'Thank you! Your review will appear after it has been read.', of: 'out of 5' },
      nl: { none: 'Nog geen beoordelingen. Schrijf als eerste een paar woorden!', fail: 'De beoordelingen kunnen nu niet worden getoond.', one: 'beoordeling', many: 'beoordelingen', dom: 'Volledig domein', eNote: 'Kies een score van 1 tot 5 sterren.', eNom: 'Vul uw voornaam of naam in.', eTxt: 'Uw beoordeling is te kort (minstens 10 tekens).', eLink: 'Links zijn niet toegestaan in het gastenboek.', eSend: 'Versturen is mislukt. Probeer het zo meteen opnieuw.', ok: 'Bedankt! Uw beoordeling is gepubliceerd.', wait: 'Bedankt! Uw beoordeling verschijnt na nalezing.', of: 'op 5' },
      de: { none: 'Noch keine Bewertungen. Schreiben Sie als Erste oder Erster ein paar Worte!', fail: 'Die Bewertungen können gerade nicht angezeigt werden.', one: 'Bewertung', many: 'Bewertungen', dom: 'Ganzes Anwesen', eNote: 'Wählen Sie 1 bis 5 Sterne.', eNom: 'Geben Sie Ihren Vornamen oder Namen ein.', eTxt: 'Ihre Bewertung ist zu kurz (mindestens 10 Zeichen).', eLink: 'Links sind im Gästebuch nicht erlaubt.', eSend: 'Das Senden hat nicht geklappt. Bitte versuchen Sie es gleich noch einmal.', ok: 'Danke! Ihre Bewertung ist veröffentlicht.', wait: 'Danke! Ihre Bewertung erscheint nach dem Lesen.', of: 'von 5' },
      es: { none: 'Todavía no hay opiniones. ¡Sea el primero en escribir unas palabras!', fail: 'Las opiniones no se pueden mostrar en este momento.', one: 'opinión', many: 'opiniones', dom: 'Finca entera', eNote: 'Elija una nota de 1 a 5 estrellas.', eNom: 'Indique su nombre.', eTxt: 'Su opinión es demasiado corta (10 caracteres como mínimo).', eLink: 'No se aceptan enlaces en el libro de visitas.', eSend: 'El envío ha fallado. Inténtelo de nuevo dentro de un momento.', ok: '¡Gracias! Su opinión está publicada.', wait: '¡Gracias! Su opinión aparecerá después de leerla.', of: 'sobre 5' }
    };
    var A = AV[LG] || AV.fr, acfg = JSON.parse(d.getElementById('avis-config').textContent), t0 = Date.now();
    var liste = d.getElementById('avis-liste');
    var etoiles = function (n) { var r = ''; for (var i = 1; i <= 5; i++) r += i <= Math.round(n) ? '★' : '☆'; return r; };
    var esc = function (x) { var e = d.createElement('i'); e.textContent = x; return e.innerHTML; };
    var charger = function () {
      fetch(acfg.api + '?a=avis').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
        var l = j.avis || [];
        if (!l.length) { liste.innerHTML = '<p class="muted">' + A.none + '</p>'; return; }
        d.getElementById('avis-resume').hidden = false;
        d.getElementById('avis-moy').textContent = String(j.moyenne).replace('.', LG === 'en' ? '.' : ',');
        d.getElementById('avis-et').textContent = etoiles(j.moyenne);
        d.getElementById('avis-nb').textContent = A.of + ' · ' + l.length + ' ' + (l.length > 1 ? A.many : A.one);
        liste.innerHTML = l.map(function (a) {
          var g = a.gite === 'domaine' ? A.dom : (acfg.gites[a.gite] || '');
          var dt = new Date(a.cree_le).toLocaleDateString(LG, { month: 'long', year: 'numeric' });
          return '<article class="avis"><div class="avis-h"><span class="avis-etoiles" role="img" aria-label="' + a.note + ' ' + A.of + '">' + etoiles(a.note) + '</span><span class="small muted">' + esc(dt) + (g ? ' · ' + esc(g) : '') + '</span></div><p>' + esc(a.texte).replace(/\n/g, '<br>') + '</p><b class="avis-nom">' + esc(a.nom) + '</b></article>';
        }).join('');
      }).catch(function () { liste.innerHTML = '<p class="muted">' + A.fail + '</p>'; });
    };
    charger();
    af.addEventListener('submit', function (e) {
      e.preventDefault();
      var err = d.getElementById('avis-err'), ok = d.getElementById('avis-ok'), n = af.querySelector('input[name=note]:checked');
      var nom = af.nom.value.trim(), txt = af.texte.value.trim();
      ok.textContent = '';
      if (!n) { err.textContent = A.eNote; return; }
      if (nom.length < 2) { err.textContent = A.eNom; return; }
      if (txt.length < 10) { err.textContent = A.eTxt; return; }
      if (/https?:|www\./i.test(nom + ' ' + txt)) { err.textContent = A.eLink; return; }
      err.textContent = '';
      var btn = af.querySelector('button[type=submit]'); btn.disabled = true;
      fetch(acfg.api + '?a=avis_ajout', { method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ nom: nom, texte: txt, note: +n.value, gite: af.gite.value, langue: LG, site: af.site.value, duree: Date.now() - t0 }) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw j; return j; }); })
        .then(function (j) { af.reset(); ok.textContent = j.publie ? A.ok : A.wait; charger(); })
        .catch(function (j) { err.textContent = (LG === 'fr' && j && j.erreur) || A.eSend; })
        .then(function () { btn.disabled = false; });
    });
  }

  /* Accueil : les derniers avis positifs du livre d'or (4 ou 5 étoiles, 3 au plus) */
  var acc = d.getElementById('avis-accueil');
  if (acc) {
    var AA = { fr: ['sur 5', 'avis'], en: ['out of 5', 'reviews'], nl: ['op 5', 'beoordelingen'], de: ['von 5', 'Bewertungen'], es: ['sobre 5', 'opiniones'] }[LG] || ['sur 5', 'avis'];
    var esc2 = function (x) { var e = d.createElement('i'); e.textContent = x; return e.innerHTML; };
    var et2 = function (n) { var r = ''; for (var i = 1; i <= 5; i++) r += i <= Math.round(n) ? '★' : '☆'; return r; };
    fetch(acc.getAttribute('data-api') + '?a=avis').then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j || !j.avis) return;
      var bons = j.avis.filter(function (a) { return a.note >= 4; }).slice(0, 3);
      if (!bons.length) return;
      acc.innerHTML = bons.map(function (a) {
        var t = a.texte.length > 260 ? a.texte.slice(0, 257).replace(/\s+\S*$/, '') + '…' : a.texte;
        return '<article class="avis"><span class="avis-etoiles" role="img" aria-label="' + a.note + ' ' + AA[0] + '">' + et2(a.note) + '</span><p>« ' + esc2(t) + ' »</p><b class="avis-nom">' + esc2(a.nom) + '</b></article>';
      }).join('');
      acc.hidden = false;
      var rs = d.getElementById('avis-resume-acc');
      if (rs && j.moyenne) { rs.textContent = et2(j.moyenne) + '  ' + String(j.moyenne).replace('.', LG === 'en' ? '.' : ',') + ' ' + AA[0] + ' · ' + j.total + ' ' + AA[1]; rs.hidden = false; }
    }).catch(function () {});
  }

  var y = d.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
})();
