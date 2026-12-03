// The only script every site gets: the mobile menu, bottom sheets and the sent-form message. Pages work without it.
(function () {
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    var set = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      document.documentElement.classList.toggle('nav-open', open);
    };
    toggle.addEventListener('click', function () { set(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { set(false); toggle.focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  }
  // A bottom sheet: <button data-sheet="id"> opens <dialog class="sheet" id="id">; [data-close] inside closes it.
  // The browser holds focus inside, closes on Escape and gives focus back to the button.
  document.addEventListener('click', function (e) {
    var open = e.target.closest('[data-sheet]');
    var sheet = open && document.getElementById(open.getAttribute('data-sheet'));
    if (sheet && sheet.showModal && !sheet.open) { sheet.showModal(); return; }
    var close = e.target.closest('dialog.sheet [data-close]');
    if (close) close.closest('dialog').close();
    else if (e.target.matches && e.target.matches('dialog.sheet')) {
      // A tap on the dimmed page behind (the dialog's own padding is the dialog too, so check the point).
      var r = e.target.getBoundingClientRect();
      if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) e.target.close();
    }
  });
  // After a form post the server sends the visitor back with ?sent=<form name>: show that form's success block.
  var sent = new URLSearchParams(location.search).get('sent');
  if (sent) {
    var form = document.querySelector('form[action$="/forms/' + sent + '"]');
    var done = form && form.parentNode.querySelector('[data-sent]');
    if (form && done) { form.hidden = true; done.hidden = false; done.focus(); }
  }
})();
