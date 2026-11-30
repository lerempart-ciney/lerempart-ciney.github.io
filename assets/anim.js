/* Les Remparts · apparitions au défilement (voir assets/anim.css). Rien ne change dans le contenu ni l'ordre.
   RP.anim(nouvellePage) est appelé après chaque affichage : animations seulement quand on change de page,
   pas quand la page se met à jour toute seule (liste partagée, codes, etc.). */
(function(){
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), {rootMargin: '0px 0px -8% 0px', threshold: .08}) : null;
  const CIBLES = '.view > header, .view > section, .view > div:not(.zoom), .view > p, .tiles > .tile, .idx > *, .eqs > *, .pgrid > button, .piece-h, .stay-dates';
  RP.anim = nouvellePage => {
    const v = document.getElementById('view');
    if (!v || !io || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const els = [...v.querySelectorAll(CIBLES)].filter(el => !el.closest('.zoom') && !el.closest('.hero'));
    if (!nouvellePage) { els.forEach(el => el.classList.add('in')); return; }
    const h = innerHeight;
    let n = 0;
    els.forEach(el => {
      el.classList.add('rv');
      // Petit décalage entre les éléments d'une même rangée visible à l'ouverture.
      if (el.getBoundingClientRect().top < h) el.style.setProperty('--d', Math.min(n++ * .09, .6) + 's');
      io.observe(el);
    });
  };
})();
