(function () {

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

    var navbar = document.getElementById('navbar');
    function onScroll() { navbar.classList.toggle('is-scrolled', window.scrollY > 60); }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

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

(function () {
    var root = document.querySelector('[data-journey]');
    if (!root) return;
    var tiles = Array.prototype.slice.call(root.querySelectorAll('[data-stage]'));
    var names = tiles.map(function (t) { return t.getAttribute('data-stage'); });
    var panels = names.map(function (name) { return document.getElementById(name); });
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
        panels[current].hidden = true;
        tiles[current].setAttribute('aria-expanded', 'false');
        tiles[current].classList.remove('is-active');
        current = null;
    }

    function open(i, opts) {
        var panel = panels[i];
        if (!panel) return;
        close();
        current = i;
        panel.hidden = false;
        tiles[i].setAttribute('aria-expanded', 'true');
        tiles[i].classList.add('is-active');
        if (opts.url) setUrl('#' + names[i]);
        if (opts.scroll) panel.scrollIntoView({ behavior: opts.instant ? 'instant' : 'smooth', block: opts.block || 'start' });
        if (opts.focus) panel.focus({ preventScroll: true });
    }

    tiles.forEach(function (tile, i) {
        tile.addEventListener('click', function () {
            if (current === i) { close(); setUrl(''); }
            else open(i, { url: true, scroll: true, block: 'nearest' });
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
                open(names.indexOf(link.getAttribute('data-goto')), { url: true, scroll: true, focus: true });
            });
        });
        panel.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') { close(); setUrl(''); tiles[i].focus(); }
        });
    });

    function fromAddress() {
        var hash = location.hash.slice(1);
        if (!hash) return;
        var i = names.indexOf(hash);
        var old = hash.match(/^(?:stage|step)-(\d+)$/);
        if (i < 0 && old) {
            var number = String(parseInt(old[1], 10));
            i = panels.map(function (p) { return p.getAttribute('data-legacy'); }).indexOf(number);
        }
        if (i >= 0) open(i, { scroll: true, instant: true });
        else if (old || !document.getElementById(hash)) root.scrollIntoView({ behavior: 'instant', block: 'start' });
    }
    fromAddress();
    window.addEventListener('hashchange', fromAddress);
})();

(function () {
    var quiz = document.querySelector('[data-quiz]');
    if (!quiz) return;
    var intro = quiz.querySelector('[data-quiz-intro]');
    var questions = Array.prototype.slice.call(quiz.querySelectorAll('[data-quiz-question]'));
    var results = Array.prototype.slice.call(quiz.querySelectorAll('[data-quiz-result]'));
    var progress = quiz.getAttribute('data-progress') || '';
    var priority = ['regular', 'dark', 'excelsa'];
    var scores;
    var current;

    if (!questions.length || !results.length) {
        intro.hidden = true;
        return;
    }

    function shuffle(container) {
        var items = Array.prototype.slice.call(container.children);
        for (var i = items.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var swap = items[i];
            items[i] = items[j];
            items[j] = swap;
        }
        items.forEach(function (item) { container.appendChild(item); });
    }

    function hideAll() {
        intro.hidden = true;
        questions.concat(results).forEach(function (el) { el.hidden = true; });
        quiz.querySelectorAll('video').forEach(function (video) { video.pause(); });
    }

    function reveal(el, heading) {
        el.hidden = false;
        heading.focus({ preventScroll: true });
        if (quiz.getBoundingClientRect().top < 0) quiz.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function showQuestion(index) {
        var question = questions[index];
        hideAll();
        shuffle(question.querySelector('[data-quiz-options]'));
        question.querySelector('[data-quiz-progress]').textContent = progress
            .replace('{n}', index + 1)
            .replace('{total}', questions.length);
        reveal(question, question.querySelector('.quiz__text'));
    }

    function showResult() {
        var best = priority.reduce(function (winner, bean) {
            return scores[bean] > scores[winner] ? bean : winner;
        });
        var result = results.filter(function (r) { return r.getAttribute('data-quiz-result') === best; })[0] || results[0];
        hideAll();
        reveal(result, result.querySelector('.quiz-result__name'));
        var video = result.querySelector('video');
        if (video) {
            var playing = video.play();
            if (playing && playing.catch) playing.catch(function () {});
        }
    }

    function start() {
        scores = { regular: 0, dark: 0, excelsa: 0 };
        current = 0;
        showQuestion(0);
    }

    quiz.addEventListener('click', function (event) {
        var option = event.target.closest('[data-bean]');
        if (option) {
            scores[option.getAttribute('data-bean')] += 1;
            current += 1;
            if (current < questions.length) showQuestion(current); else showResult();
        } else if (event.target.closest('[data-quiz-start], [data-quiz-retake]')) {
            start();
        }
    });
})();

(function () {
    if (!document.querySelector('[data-activities]')) return;
    document.addEventListener('click', function (event) {
        var opener = event.target.closest('[data-activity-open]');
        if (opener) {
            var dialog = document.getElementById(opener.getAttribute('data-activity-open'));
            if (dialog && dialog.showModal) dialog.showModal();
        } else if (event.target.closest('[data-activity-close]')) {
            event.target.closest('dialog').close();
        } else if (event.target.matches('.activity-dialog[open]')) {
            event.target.close();
        }
    });
})();
