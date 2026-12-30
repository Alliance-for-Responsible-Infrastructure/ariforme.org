// ariforme.org: menu toggle, update sign-up, footer year.
(function () {
  var t = document.querySelector('.menu-toggle'), n = document.getElementById('site-nav');
  if (t && n) t.addEventListener('click', function () {
    var open = n.classList.toggle('open');
    t.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  // Same Google Form as the stopthecmpline.com sign-up (the campaign updates list).
  var FORM = 'https://docs.google.com/forms/d/e/1FAIpQLScfDjWnSbg-Y1G_DrChUZ-al5xMtjTAMYfYAe5tMkUsPbk9ug/formResponse';
  document.querySelectorAll('form.signup').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var inp = f.querySelector('input[type=email]'), btn = f.querySelector('button');
      var msg = f.parentNode.querySelector('.signup-msg');
      var e = (inp.value || '').trim();
      function say(s) { if (msg) { msg.textContent = s; msg.hidden = false; } }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) { say('Please enter a valid email address.'); inp.focus(); return; }
      btn.disabled = true;
      var body = new URLSearchParams(); body.append('entry.53464707', e);
      fetch(FORM, { method: 'POST', mode: 'no-cors', body: body })
        .then(function () { inp.value = ''; say('Thanks, you\u2019re on the list.'); })
        .catch(function () { say('Something went wrong. Please email contact@ariforme.org.'); })
        .finally(function () { btn.disabled = false; });
    });
  });

  // Rotating header (same behavior as stopthecmpline.com): 8 seconds a slide; stops on hover, focus or Pause.
  var root = document.getElementById('slider');
  if (root) {
    var slides = [].slice.call(root.querySelectorAll('.slide')), dots = [].slice.call(root.querySelectorAll('.dot'));
    var pause = root.querySelector('.pause'), cur = 0, timer = null, hover = false, focus = false;
    var stopped = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var show = function (n) {
      cur = (n + slides.length) % slides.length;
      slides.forEach(function (s, i) { var on = i === cur; s.classList.toggle('on', on); s.setAttribute('aria-hidden', on ? 'false' : 'true'); s.inert = !on; });
      dots.forEach(function (d, i) { d.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
    };
    var run = function () {
      clearInterval(timer);
      pause.textContent = stopped ? 'Play' : 'Pause';
      pause.setAttribute('aria-label', stopped ? 'Play rotating slides' : 'Pause rotating slides');
      if (!stopped && !hover && !focus) timer = setInterval(function () { show(cur + 1); }, 8000);
    };
    dots.forEach(function (d, i) { d.addEventListener('click', function () { show(i); run(); }); });
    root.querySelector('.prev').addEventListener('click', function () { show(cur - 1); run(); });
    root.querySelector('.next').addEventListener('click', function () { show(cur + 1); run(); });
    pause.addEventListener('click', function () { stopped = !stopped; run(); });
    root.addEventListener('mouseenter', function () { hover = true; run(); });
    root.addEventListener('mouseleave', function () { hover = false; run(); });
    root.addEventListener('focusin', function (e) { focus = e.target.matches(':focus-visible'); run(); });
    root.addEventListener('focusout', function () { focus = false; run(); });
    var x0 = null;
    root.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    root.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) { show(cur + (dx < 0 ? 1 : -1)); run(); }
    }, { passive: true });
    var m = /^#slide([1-9])$/.exec(location.hash);
    show(m ? Math.min(m[1], slides.length) - 1 : 0); run();
  }

  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();

/* principles page: the wheel and the list open and highlight each other */
(function(){
  var box=document.querySelector('.pwheel'); if(!box) return;
  var links=[].slice.call(box.querySelectorAll('.wheel a')), items=[].slice.call(box.querySelectorAll('.pdetail'));
  box.classList.add('js');
  function mark(){var o=items.filter(function(d){return d.open})[0];
    links.forEach(function(a){a.classList.toggle('on',!!o&&a.getAttribute('data-principle')===o.id)})}
  function show(id,scroll){var d=items.filter(function(x){return x.id===id})[0]; if(!d) return;
    items.forEach(function(x){x.open=x===d}); mark();
    if(scroll) d.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
  links.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();var id=a.getAttribute('data-principle');show(id,true);try{history.replaceState(null,'','#'+id)}catch(err){}})});
  items.forEach(function(d){d.addEventListener('toggle',function(){if(d.open)items.forEach(function(x){if(x!==d)x.open=false});mark()})});
  if(location.hash) show(location.hash.slice(1),true); else mark();
  window.addEventListener('hashchange',function(){show(location.hash.slice(1),true)});
})();
