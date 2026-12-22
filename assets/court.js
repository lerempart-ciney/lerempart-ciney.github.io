/* Lien court + code personnel (15/12/2026).
   Lien envoyé au voyageur : https://sejour.lesremparts.be/K7P2QX (6 caractères, propre au séjour).
   À la 1re ouverture sur un téléphone, l'appli demande le code personnel à 4 chiffres donné par Sam.
   Le bon code donne le jeton du séjour, gardé sur ce téléphone : ensuite, plus besoin du code.
   Les anciens liens (index.html?…&s=…) marchent toujours, sans code. */
(function(){
  var m = location.pathname.match(/^\/([A-Za-z0-9]{6})\/?$/);
  if (!m) return;
  var c = m[1].toUpperCase();
  var get = function(k){ try { return localStorage.getItem(k); } catch(e){ return null; } };
  var set = function(k,v){ try { localStorage.setItem(k,v); } catch(e){} };
  RP.court = c;
  RP.codePerso = get('rp-code-' + c) || '';
  RP.oublierCourt = function(){ try { localStorage.removeItem('rp-c-' + c); } catch(e){} };
  var garde = get('rp-c-' + c);
  if (garde) {
    var q = new URLSearchParams(garde), ici = new URLSearchParams(location.search);
    ['v','p','l'].forEach(function(x){ if (ici.get(x)) q.set(x, ici.get(x)); });
    RP.lien = q;
    return;
  }
  RP.stop = true;
  var T = {
    fr:{t:'Votre guide personnel',p:'Ce guide est réservé à votre groupe. Entrez le code personnel à 4 chiffres reçu de Sam.',b:'Ouvrir mon guide',e:'Code incorrect. Vérifiez le message de Sam.',x:'Trop d’essais. Réessayez dans {n} min.',f:'Ce lien n’est plus valable (séjour terminé). Écrivez à Sam sur WhatsApp.',r:'Problème de connexion. Réessayez.',s:'Site officiel'},
    en:{t:'Your personal guide',p:'This guide is for your group only. Enter the 4-digit personal code you received from Sam.',b:'Open my guide',e:'Wrong code. Please check Sam’s message.',x:'Too many attempts. Try again in {n} min.',f:'This link is no longer valid (stay ended). Please message Sam on WhatsApp.',r:'Connection problem. Please try again.',s:'Official website'},
    nl:{t:'Uw persoonlijke gids',p:'Deze gids is alleen voor uw groep. Vul de persoonlijke code van 4 cijfers in die u van Sam kreeg.',b:'Mijn gids openen',e:'Verkeerde code. Kijk het bericht van Sam na.',x:'Te veel pogingen. Probeer opnieuw over {n} min.',f:'Deze link is niet meer geldig (verblijf afgelopen). Stuur Sam een bericht via WhatsApp.',r:'Verbindingsprobleem. Probeer opnieuw.',s:'Officiële website'},
    de:{t:'Ihr persönlicher Guide',p:'Dieser Guide ist nur für Ihre Gruppe. Geben Sie den 4-stelligen persönlichen Code von Sam ein.',b:'Meinen Guide öffnen',e:'Falscher Code. Bitte prüfen Sie Sams Nachricht.',x:'Zu viele Versuche. In {n} Min. erneut versuchen.',f:'Dieser Link ist nicht mehr gültig (Aufenthalt beendet). Schreiben Sie Sam auf WhatsApp.',r:'Verbindungsproblem. Bitte erneut versuchen.',s:'Offizielle Website'},
    es:{t:'Vuestra guía personal',p:'Esta guía es solo para vuestro grupo. Introducid el código personal de 4 cifras que os envió Sam.',b:'Abrir mi guía',e:'Código incorrecto. Revisad el mensaje de Sam.',x:'Demasiados intentos. Volved a probar en {n} min.',f:'Este enlace ya no es válido (estancia terminada). Escribid a Sam por WhatsApp.',r:'Problema de conexión. Volved a probar.',s:'Web oficial'}
  };
  var lg = (new URLSearchParams(location.search).get('l') || (navigator.language || 'fr')).slice(0,2).toLowerCase();
  var L = T[lg] || T.en;
  function ecran(){
    var sp = document.querySelector('.splash'); if (sp) sp.remove();
    var v = document.getElementById('view');
    v.innerHTML = '<section class="code-gate" style="min-height:100svh;display:flex;justify-content:center;align-items:center;padding:40px 0">'
      + '<div style="display:flex;flex-direction:column;gap:18px;width:100%;max-width:460px;padding:0 28px;box-sizing:border-box">'
      + '<div class="eyebrow">Les Remparts · Gîtes à Ciney</div>'
      + '<h1 style="margin:0;font-family:\'Cormorant Garamond\',serif;font-weight:400;font-size:2.4rem;line-height:1.1">' + L.t + '</h1>'
      + '<p class="muted" style="margin:0">' + L.p + '</p>'
      + '<form id="cg" class="field" style="display:flex;flex-direction:column;gap:16px" autocomplete="off">'
      + '<input id="cgc" inputmode="numeric" pattern="[0-9]*" maxlength="4" autocomplete="one-time-code" aria-label="Code" size="4" style="font-size:2rem;letter-spacing:.6em;text-align:center;width:100%;min-width:0;box-sizing:border-box">'
      + '<button class="btn" type="submit">' + L.b + '</button>'
      + '<p id="cge" role="alert" class="notice" hidden></p></form>'
      + '<p class="muted" style="margin:8px 0 0;font-size:.8rem">sejour.lesremparts.be · <a href="https://lesremparts.be/" rel="noopener">' + L.s + ' : lesremparts.be</a></p>'
      + '</div></section>';
    var f = document.getElementById('cg'), i = document.getElementById('cgc'), er = document.getElementById('cge');
    var dire = function(t){ er.textContent = t; er.hidden = !t; };
    i.focus();
    i.addEventListener('input', function(){ i.value = i.value.replace(/\D/g,'').slice(0,4); if (i.value.length === 4) f.requestSubmit ? f.requestSubmit() : f.dispatchEvent(new Event('submit')); });
    f.addEventListener('submit', function(ev){
      ev.preventDefault();
      if (i.value.length !== 4 || f.dataset.busy) return;
      f.dataset.busy = '1'; dire('');
      RP.api('ouvrir', null, {c: c, code: i.value}).then(function(j){
        var q = new URLSearchParams({g: j.g, a: j.a, d: j.d, s: j.s});
        set('rp-c-' + c, q.toString()); set('rp-code-' + c, i.value);
        location.reload();
      }).catch(function(e){
        delete f.dataset.busy; i.value = ''; i.focus();
        if (e.status === 401) dire(L.e);
        else if (e.status === 429) dire(L.x.replace('{n}', (e.donnees && e.donnees.bloque_min) || 15));
        else if (e.status === 404) dire(L.f);
        else dire(L.r);
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ecran); else ecran();
})();
