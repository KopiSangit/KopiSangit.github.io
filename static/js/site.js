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
