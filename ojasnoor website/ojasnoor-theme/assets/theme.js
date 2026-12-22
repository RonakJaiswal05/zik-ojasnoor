/* OjasNoor theme interactions.
   Ported from the design prototype, with its hash router removed: pages are
   real Shopify routes now, so only the chrome behaviour carries over. */
(function () {
  'use strict';

  var $  = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Header ----------
     Three behaviours in one scroll handler:
       - a hairline once the page leaves the top
       - over a media hero the bar is transparent, turning solid past it
       - hides on scroll down, reappears on scroll up */
  var hdr = $('#hdr');
  if (hdr) {
    var mediaHero = $('[data-media-hero]');
    if (mediaHero) document.body.classList.add('has-media-hero');

    var lastY = window.scrollY;
    var ticking = false;

    function updateHeader() {
      var y = window.scrollY;

      hdr.classList.toggle('scrolled', y > 10);

      if (mediaHero) {
        /* Measured live from the hero's own bottom edge. Using a cached
           offsetHeight went wrong while the video was still loading: the
           height read as ~0, so the bar turned solid at the very top. */
        var bottom = mediaHero.getBoundingClientRect().bottom;
        hdr.classList.toggle('solid', bottom <= hdr.offsetHeight + 1);
      }

      /* Never hide at the very top, and ignore sub-pixel jitter. */
      var delta = y - lastY;
      if (Math.abs(delta) > 6) {
        if (delta > 0 && y > 220 && !hdr.classList.contains('mega-open')) {
          hdr.classList.add('hidden');
        } else if (delta < 0) {
          hdr.classList.remove('hidden');
        }
        lastY = y;
      }
      if (y <= 10) hdr.classList.remove('hidden');

      ticking = false;
    }

    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(updateHeader);
    }, { passive: true });

    updateHeader();
  }

  /* ---------- Overlay layers ---------- */
  var ovl = $('#ovl');

  function closeAll() {
    $$('.drawer, .search').forEach(function (el) {
      el.classList.remove('on');
      el.setAttribute('aria-hidden', 'true');
    });
    if (ovl) ovl.classList.remove('on');
    if (hdr) hdr.classList.remove('mega-open');
    document.body.style.overflow = '';
  }

  function openLayer(el) {
    if (!el) return;
    closeAll();
    el.classList.add('on');
    el.setAttribute('aria-hidden', 'false');
    if (ovl) ovl.classList.add('on');
    document.body.style.overflow = 'hidden';
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeAll();
  });

  /* ---------- Mega menu ---------- */
  if (hdr) {
    var mega = $('#mega');
    if (mega) {
      hdr.addEventListener('mouseleave', function () { hdr.classList.remove('mega-open'); });
      $$('[data-act="mega"]').forEach(function (btn) {
        btn.addEventListener('mouseenter', function () { hdr.classList.add('mega-open'); });
        btn.addEventListener('click', function (e) {
          e.preventDefault();
          hdr.classList.toggle('mega-open');
        });
      });
    }
  }

  /* ---------- Mobile menu, built from the desktop nav ---------- */
  function buildMenu() {
    var menu = $('#mMenu');
    if (!menu || menu.dataset.built) return menu;

    var items = $$('.nav a, .nav button').map(function (el) {
      var href = el.getAttribute('href') || '#';
      return '<a class="mlink" href="' + href + '">' + el.textContent + '</a>';
    }).join('');

    menu.innerHTML =
      '<div class="dr-h"><p class="eyebrow">Menu</p>' +
      '<button class="ibtn" aria-label="Close" data-act="closeAll">' +
      '<svg class="ico" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>' +
      '<div class="dr-b">' + items + '</div>';

    menu.dataset.built = '1';
    return menu;
  }

  /* ---------- Search panel ----------
     Suggestions come from Shopify's predictive search endpoint, debounced
     so typing doesn't fire a request per keystroke. */
  function buildSearch() {
    var panel = $('#searchPanel');
    if (!panel || panel.dataset.built) return panel;

    panel.innerHTML =
      '<div class="container search-in">' +
      '<form class="sbox" action="/search" method="get" role="search">' +
      '<svg class="ico" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg>' +
      '<input type="search" name="q" placeholder="Search products, ingredients, concerns" aria-label="Search" autocomplete="off">' +
      '<button class="ibtn" type="button" aria-label="Close" data-act="closeAll">' +
      '<svg class="ico" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
      '</form>' +
      '<div class="found" data-search-results></div>' +
      '</div>';

    var input = $('input[name="q"]', panel);
    var out   = $('[data-search-results]', panel);
    var timer, lastQuery;

    function render(items) {
      if (!items.length) {
        out.innerHTML = '<p class="small">No matches yet.</p>';
        return;
      }
      out.innerHTML = items.map(function (p) {
        var img = p.featured_image && p.featured_image.url
          ? '<img src="' + p.featured_image.url + '" alt="" width="56" height="70" loading="lazy">'
          : '';
        var meta = p.type || (p.published_at ? 'Journal' : 'Page');
        return '<a href="' + p.url + '">' +
               '<div class="thumb">' + img + '</div>' +
               '<div class="stack" style="gap:2px;min-width:0">' +
               '<span class="h3" style="font-size:15px">' + p.title + '</span>' +
               '<span class="small">' + meta + '</span>' +
               '</div>' +
               (p.price ? '<span class="price" style="font-size:14px">' + p.price + '</span>' : '') +
               '</a>';
      }).join('');
    }

    function search(q) {
      if (q === lastQuery) return;
      lastQuery = q;

      if (q.length < 2) { out.innerHTML = ''; return; }

      fetch(root + 'search/suggest.json?q=' + encodeURIComponent(q) +
            '&resources[type]=product,page,article&resources[limit]=4', {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          var r = (data.resources && data.resources.results) || {};
          var items = []
            .concat(r.products || [])
            .concat(r.pages || [])
            .concat(r.articles || []);
          render(items);
        })
        .catch(function () { out.innerHTML = ''; });
    }

    input.addEventListener('input', function () {
      clearTimeout(timer);
      var q = input.value.trim();
      timer = setTimeout(function () { search(q); }, 220);
    });

    panel.dataset.built = '1';
    return panel;
  }

  /* ---------- Delegated actions ---------- */
  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-act]');
    if (!el) return;
    var act = el.dataset.act;

    if (act === 'closeAll') { closeAll(); return; }

    if (act === 'menu')   { e.preventDefault(); openLayer(buildMenu()); return; }

    if (act === 'search') {
      e.preventDefault();
      var panel = buildSearch();
      openLayer(panel);
      var input = $('input[name="q"]', panel);
      if (input) setTimeout(function () { input.focus(); }, 120);
      return;
    }

    /* Footer columns collapse on mobile only; the heading is the toggle. */
    if (act === 'fcol') {
      var col = el.closest('.fcol');
      if (col) col.classList.toggle('open');
      return;
    }
  });

  /* ---------- Accordions ---------- */
  document.addEventListener('click', function (e) {
    var head = e.target.closest('.acc-h');
    if (!head) return;
    var acc = head.closest('.acc');
    if (acc) acc.classList.toggle('open');
  });

  /* ---------- Scroll reveal ---------- */
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var pre = $$('.pre');

  if (reduce || !('IntersectionObserver' in window)) {
    pre.forEach(function (el) { el.classList.remove('pre'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('rv');
        entry.target.classList.remove('pre');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -10% 0px' });
    pre.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Toast ---------- */
  var toastEl = $('#toast');
  var toastTimer;
  window.ojasToast = function (msg) {
    if (!toastEl) return;
    $('#toastTxt', toastEl).textContent = msg;
    toastEl.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('on'); }, 2600);
  };

  /* ---------- Cart ----------
     Mutations go through the AJAX API, then the drawer is re-rendered from
     the `cart-drawer` section so Liquid stays the single source of truth
     for its markup. */
  var drawer = $('#cartDrawer');

  /* Shopify.routes is injected by content_for_header; fall back for safety
     (theme editor previews and the password page can load without it). */
  var root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';

  function setCount(n) {
    var badge = $('#cnt');
    if (badge) badge.textContent = n > 0 ? n : '';
  }

  function refreshDrawer() {
    return fetch(root + '?sections=cart-drawer', {
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (drawer && data['cart-drawer']) drawer.innerHTML = data['cart-drawer'];
      });
  }

  function cartState() {
    return fetch(root + 'cart.js', {
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    }).then(function (r) { return r.json(); });
  }

  /* Add to cart: every product form on the page posts through here. */
  document.addEventListener('submit', function (e) {
    var form = e.target.closest('form[action*="/cart/add"]');
    if (!form) return;
    e.preventDefault();

    var button = form.querySelector('[type="submit"]');
    if (button) button.disabled = true;

    fetch(root + 'cart/add.js', {
      method: 'POST',
      body: new FormData(form),
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
      .then(function (r) {
        if (!r.ok) return r.json().then(function (err) { throw err; });
        return r.json();
      })
      .then(function () { return Promise.all([refreshDrawer(), cartState()]); })
      .then(function (results) {
        setCount(results[1].item_count);
        openLayer(drawer);
      })
      .catch(function (err) {
        window.ojasToast((err && err.description) || 'Could not add that to your bag.');
      })
      .then(function () {
        if (button) button.disabled = false;
      });
  });

  /* Quantity changes and removal inside the drawer. */
  document.addEventListener('click', function (e) {
    var control = e.target.closest('[data-cart-qty]');
    if (!control) return;
    e.preventDefault();

    fetch(root + 'cart/change.js', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
      body: JSON.stringify({ line: Number(control.dataset.cartQty), quantity: Number(control.dataset.to) })
    })
      .then(function (r) { return r.json(); })
      .then(function (cart) {
        setCount(cart.item_count);
        return refreshDrawer();
      })
      .catch(function () { window.ojasToast('Could not update your bag.'); });
  });

  /* The header bag icon opens the drawer rather than navigating. */
  document.addEventListener('click', function (e) {
    var link = e.target.closest('[data-act="cart"]');
    if (!link || !drawer) return;
    e.preventDefault();
    openLayer(drawer);
  });
})();

/* Currency toggle, display mode (snippets/currency-toggle).
   Used only while the store sells in INR alone. The choice is kept in the
   browser; in USD mode every INR amount on the page (including ones added
   later by the cart drawer) is shown as approximate USD at the theme's
   rate. Native mode (Shopify Markets) needs no script: it is a form. */
(function () {
  var tg = document.querySelector('.cur-tg[data-mode="display"]');
  if (!tg) return;
  var KEY = 'ojn-cur';
  var rate = parseFloat(tg.getAttribute('data-rate')) || 85;
  var cur = 'INR';
  try { if (localStorage.getItem(KEY) === 'USD') cur = 'USD'; } catch (e) {}

  tg.querySelectorAll('button[data-cur]').forEach(function (b) {
    b.setAttribute('aria-pressed', b.getAttribute('data-cur') === cur ? 'true' : 'false');
    b.addEventListener('click', function () {
      var want = b.getAttribute('data-cur');
      if (want === cur) return;
      try { localStorage.setItem(KEY, want); } catch (e) {}
      location.reload();
    });
  });
  if (cur !== 'USD') return;

  document.documentElement.setAttribute('data-currency', 'USD');
  var RE = /(?:\u20b9|Rs\.?|INR)\s?([0-9][0-9,]*(?:\.[0-9]{1,2})?)/g;
  var usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
  var SKIP = /^(SCRIPT|STYLE|TEXTAREA|INPUT|SELECT|OPTION|NOSCRIPT)$/;

  function fixText(node) {
    var t = node.nodeValue;
    if (!t || t.search(RE) === -1) return;
    var p = node.parentNode;
    if (!p || SKIP.test(p.nodeName) || p.closest('.cur-tg')) return;
    node.nodeValue = t.replace(RE, function (_, n) {
      return usd.format(parseFloat(n.replace(/,/g, '')) / rate);
    });
  }
  function fixTree(root) {
    if (root.nodeType === 3) return fixText(root);
    if (root.nodeType !== 1 || SKIP.test(root.nodeName)) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(fixText);
    if (root.querySelectorAll) root.querySelectorAll('[data-cur-note]').forEach(function (el) { el.hidden = false; });
  }
  fixTree(document.body);
  new MutationObserver(function (muts) {
    muts.forEach(function (m) {
      if (m.type === 'characterData') fixText(m.target);
      m.addedNodes && m.addedNodes.forEach(fixTree);
    });
  }).observe(document.body, { childList: true, subtree: true, characterData: true });
})();
