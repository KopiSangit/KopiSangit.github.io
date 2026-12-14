// Kopi Sangit public site: scroll reveal, navbar background, mobile menu.
(function () {
    // Fade sections in as they scroll into view.
    var items = document.querySelectorAll('.reveal');
    if ('IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.15 });
        items.forEach(function (el) { observer.observe(el); });
    } else {
        items.forEach(function (el) { el.classList.add('is-visible'); });
    }

    // Solid navbar once the page is scrolled.
    var navbar = document.getElementById('navbar');
    function onScroll() { navbar.classList.toggle('is-scrolled', window.scrollY > 60); }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    // Mobile menu.
    var button = document.getElementById('hamburger');
    var menu = document.getElementById('mobile-menu');
    function setMenu(open) {
        menu.hidden = !open;
        button.classList.toggle('is-open', open);
        button.setAttribute('aria-expanded', String(open));
        if (open) navbar.classList.add('is-scrolled'); else onScroll();
    }
    button.addEventListener('click', function () { setMenu(menu.hidden); });
    menu.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('click', function () { setMenu(false); });
    });
})();

// F3: coffee journey. Tapping a stage opens its cards; #stage-2 (or the older
// #step-02) in the address opens that stage straight away, which is what the
// QR signs at each stage link to.
(function () {
    var root = document.querySelector('[data-journey]');
    if (!root) return;
    var tiles = Array.prototype.slice.call(root.querySelectorAll('[data-stage]'));
    var panels = tiles.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
    var current = null;

    root.classList.add('journey--interactive');
    panels.forEach(function (p) {
        p.hidden = true;
        p.querySelector('[data-close]').hidden = false;
    });

    function setUrl(hash) {
        if (window.history && history.replaceState) {
            history.replaceState(null, '', location.pathname + location.search + hash);
        }
    }

    function close() {
        if (current === null) return;
        panels[current - 1].hidden = true;
        tiles[current - 1].setAttribute('aria-expanded', 'false');
        tiles[current - 1].classList.remove('is-active');
        current = null;
    }

    function open(n, opts) {
        var panel = panels[n - 1];
        if (!panel) return;
        close();
        current = n;
        panel.hidden = false;
        tiles[n - 1].setAttribute('aria-expanded', 'true');
        tiles[n - 1].classList.add('is-active');
        if (opts.url) setUrl('#stage-' + n);
        if (opts.scroll) panel.scrollIntoView({ behavior: opts.instant ? 'instant' : 'smooth', block: opts.block || 'start' });
        if (opts.focus) panel.focus({ preventScroll: true });
    }

    tiles.forEach(function (tile, i) {
        tile.addEventListener('click', function () {
            if (current === i + 1) { close(); setUrl(''); }
            else open(i + 1, { url: true, scroll: true, block: 'nearest' });
        });
    });

    panels.forEach(function (panel, i) {
        panel.querySelector('[data-close]').addEventListener('click', function () {
            close();
            setUrl('');
            tiles[i].focus({ preventScroll: true });
        });
        panel.querySelectorAll('[data-goto]').forEach(function (link) {
            link.addEventListener('click', function (e) {
                e.preventDefault();
                open(parseInt(link.getAttribute('data-goto'), 10), { url: true, scroll: true, focus: true });
            });
        });
        panel.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') { close(); setUrl(''); tiles[i].focus(); }
        });
    });

    function fromAddress() {
        var m = location.hash.match(/^#(?:stage-(\d+)|step-(\d+))$/);
        if (m) open(parseInt(m[1] || m[2], 10), { scroll: true, instant: true });
    }
    fromAddress();
    window.addEventListener('hashchange', fromAddress);
})();
