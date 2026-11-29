/* Entreprise Felicioni — vanilla JS, sans dépendance */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* ---------- Menu mobile ---------- */
  var burger = document.querySelector('.burger');
  var menu = document.getElementById('menu-mobile');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var open = burger.getAttribute('aria-expanded') === 'true';
      burger.setAttribute('aria-expanded', String(!open));
      menu.dataset.open = String(!open);
    });
    menu.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        burger.setAttribute('aria-expanded', 'false');
        menu.dataset.open = 'false';
      }
    });
  }

  /* ---------- Révélations au scroll ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Comparateur avant / après ---------- */
  document.querySelectorAll('.compare').forEach(function (comp) {
    var range = comp.querySelector('.compare__range');
    var before = comp.querySelector('.compare__before');
    var after = comp.querySelector('.compare__after');
    var lblB = comp.querySelector('.compare__label--before');
    var lblA = comp.querySelector('.compare__label--after');
    if (!range) return;

    function apply(v) {
      comp.style.setProperty('--pos', v + '%');
      range.setAttribute('aria-valuetext', 'Après révélé à ' + Math.round(v) + '%');
      if (lblB) lblB.style.opacity = v < 22 ? '0' : '1';
      if (lblA) lblA.style.opacity = v > 78 ? '0' : '1';
    }
    range.addEventListener('input', function () { apply(+range.value); });
    apply(+range.value || 50);

    /* Animation d'invite unique au 1er passage dans le viewport */
    if (!reduce && 'IntersectionObserver' in window) {
      var hinted = false;
      var ho = new IntersectionObserver(function (ents) {
        ents.forEach(function (en) {
          if (en.isIntersecting && !hinted) {
            hinted = true; ho.disconnect();
            var start = performance.now(), dur = 900;
            function tick(now) {
              var t = Math.min((now - start) / dur, 1);
              // 50 -> 65 -> 50 (aller-retour doux)
              var eased = Math.sin(t * Math.PI); // 0..1..0
              var v = 50 + eased * 15;
              range.value = v; apply(v);
              if (t < 1) requestAnimationFrame(tick); else { range.value = 50; apply(50); }
            }
            requestAnimationFrame(tick);
          }
        });
      }, { threshold: 0.55 });
      ho.observe(comp);
    }
  });

  /* ---------- Onglets avant/après ---------- */
  var tabs = document.querySelectorAll('.ba__tab');
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var target = tab.getAttribute('data-panel');
      tabs.forEach(function (t) { t.setAttribute('aria-selected', String(t === tab)); });
      document.querySelectorAll('.ba__panel').forEach(function (p) {
        p.hidden = (p.id !== target);
      });
    });
  });

  /* ---------- Filtres de la galerie ---------- */
  var filterBtns = document.querySelectorAll('.filters button');
  var shots = Array.prototype.slice.call(document.querySelectorAll('.gallery button'));
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var cat = btn.getAttribute('data-filter');
      filterBtns.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
      shots.forEach(function (s) {
        s.hidden = (cat !== 'tout' && s.getAttribute('data-cat') !== cat);
      });
    });
  });

  /* ---------- Lightbox galerie ---------- */
  var lb = document.getElementById('lightbox');
  if (lb) {
    var lbImg = lb.querySelector('img');
    var triggers = shots;
    var current = null, lastFocus = null;
    /* La navigation ne parcourt que les vignettes visibles du filtre en cours */
    function visible() { return triggers.filter(function (t) { return !t.hidden; }); }
    function show(btn) {
      current = btn;
      lbImg.src = btn.getAttribute('data-full');
      lbImg.alt = btn.querySelector('img').getAttribute('alt');
    }
    function step(delta) {
      var list = visible();
      if (!list.length) return;
      var pos = list.indexOf(current);
      show(list[((pos + delta) % list.length + list.length) % list.length]);
    }
    function open(btn) { lastFocus = document.activeElement; show(btn); lb.dataset.open = 'true';
      document.body.style.overflow = 'hidden'; lb.querySelector('.lightbox__close').focus(); }
    function close() { lb.dataset.open = 'false'; document.body.style.overflow = '';
      lbImg.src = ''; if (lastFocus) lastFocus.focus(); }
    triggers.forEach(function (btn) { btn.addEventListener('click', function () { open(btn); }); });
    lb.querySelector('.lightbox__close').addEventListener('click', close);
    lb.querySelector('.lightbox__nav--prev').addEventListener('click', function () { step(-1); });
    lb.querySelector('.lightbox__nav--next').addEventListener('click', function () { step(1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (lb.dataset.open !== 'true') return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') step(-1);
      else if (e.key === 'ArrowRight') step(1);
    });
  }

  /* ---------- Formulaire (validation + honeypot + relais sitaly-forms) ----------
     Le relais Sitaly envoie la demande par e-mail à Enzo (via Brevo). Il attend
     name, phone, message (obligatoire), subject ; le champ piège s'appelle website. */
  var form = document.getElementById('devis-form');
  if (form) {
    var okBox = form.querySelector('.form__msg--ok');
    var errBox = form.querySelector('.form__msg--err');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      okBox.style.display = 'none'; errBox.style.display = 'none';
      // honeypot
      if (form.querySelector('[name="_gotcha"]').value) return;
      if (!form.checkValidity()) { form.reportValidity(); return; }

      var action = form.getAttribute('action') || '';
      var val = function (n) { var el = form.querySelector('[name="' + n + '"]'); return el ? el.value.trim() : ''; };
      var projet = val('type_projet');
      var msg = val('message');
      var payload = {
        name: val('nom'),
        phone: val('telephone'),
        subject: 'Demande de devis' + (projet ? ' : ' + projet : ''),
        message: 'Type de projet : ' + (projet || 'non précisé') + '\n\n' + (msg || '(pas de message, rappeler le client)') +
          '\n\nPage : ' + location.pathname,
        website: val('_gotcha')
      };
      var btn = form.querySelector('button[type="submit"]');
      var label = btn.textContent; btn.disabled = true; btn.textContent = 'Envoi…';
      fetch(action, { method: 'POST', body: JSON.stringify(payload), headers: { 'Content-Type': 'application/json', Accept: 'application/json' } })
        .then(function (r) {
          if (r.ok) { form.reset(); okBox.style.display = 'block'; okBox.scrollIntoView({ block: 'center' }); if (window.efTrack) window.efTrack('generate_lead', { formulaire: 'devis' }); }
          else throw new Error('bad');
        })
        .catch(function () {
          errBox.textContent = 'Envoi impossible pour le moment. Appelez-nous au 06 87 81 45 85, on vous répond directement.';
          errBox.style.display = 'block';
        })
        .finally(function () { btn.disabled = false; btn.textContent = label; });
    });
  }

  /* ---------- Année footer ---------- */
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();

  // ---------- Avis Google : dates relatives, "Lire la suite", carrousel ----------
  document.querySelectorAll('.gr-card__date[datetime]').forEach(function (t) {
    var d = new Date(t.getAttribute('datetime')); if (isNaN(d)) return;
    var days = Math.floor((Date.now() - d) / 864e5), txt;
    if (days < 1) txt = "aujourd’hui";
    else if (days < 7) txt = days === 1 ? 'hier' : 'il y a ' + days + ' jours';
    else if (days < 30) { var w = Math.floor(days / 7); txt = w === 1 ? 'il y a une semaine' : 'il y a ' + w + ' semaines'; }
    else if (days < 360) { var m = Math.min(11, Math.max(1, Math.round(days / 30.44))); txt = m === 1 ? 'il y a un mois' : 'il y a ' + m + ' mois'; }
    else { var y = Math.max(1, Math.floor((days + 5) / 365.25)); txt = y === 1 ? 'il y a un an' : 'il y a ' + y + ' ans'; }
    t.textContent = txt;
  });
  document.querySelectorAll('.gr-card').forEach(function (card) {
    var p = card.querySelector('.gr-card__text'), more = card.querySelector('.gr-card__more');
    if (!p || !more) return;
    if (p.scrollHeight > p.clientHeight + 2) {
      more.hidden = false;
      more.addEventListener('click', function () {
        var open = card.classList.toggle('is-open');
        more.textContent = open ? 'Réduire' : 'Lire la suite';
      });
    }
  });
  document.querySelectorAll('.gr-carousel').forEach(function (car) {
    var track = car.querySelector('.gr-track'), btns = car.querySelectorAll('.gr-nav__btn');
    if (!track) return;
    function update() {
      var max = track.scrollWidth - track.clientWidth - 2;
      btns.forEach(function (b) { b.disabled = b.dataset.dir === '-1' ? track.scrollLeft <= 2 : track.scrollLeft >= max; });
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var card = track.querySelector('.gr-card');
        var step = card ? card.getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 16) : track.clientWidth;
        track.scrollBy({ left: step * +b.dataset.dir, behavior: reduce ? 'auto' : 'smooth' });
      });
    });
    track.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  });

})();
