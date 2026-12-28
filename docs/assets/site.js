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

  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
