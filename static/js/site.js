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
    var answers;
    var shuffled;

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
        if (!shuffled[index]) {
            shuffle(question.querySelector('[data-quiz-options]'));
            shuffled[index] = true;
        }
        question.querySelectorAll('[data-bean]').forEach(function (option) {
            var chosen = answers[index] === option.getAttribute('data-bean');
            option.classList.toggle('is-chosen', chosen);
            option.setAttribute('aria-pressed', chosen ? 'true' : 'false');
        });
        question.querySelector('[data-quiz-progress]').textContent = progress
            .replace('{n}', index + 1)
            .replace('{total}', questions.length);
        reveal(question, question.querySelector('.quiz__text'));
    }

    function showResult() {
        var scores = { regular: 0, dark: 0, excelsa: 0 };
        answers.forEach(function (bean) { scores[bean] += 1; });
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
        answers = [];
        shuffled = [];
        showQuestion(0);
    }

    quiz.addEventListener('click', function (event) {
        var option = event.target.closest('[data-bean]');
        if (option) {
            var index = questions.indexOf(option.closest('[data-quiz-question]'));
            answers = answers.slice(0, index);
            answers.push(option.getAttribute('data-bean'));
            if (answers.length < questions.length) showQuestion(answers.length); else showResult();
        } else if (event.target.closest('[data-quiz-back]')) {
            var back = questions.indexOf(event.target.closest('[data-quiz-question]')) - 1;
            if (back >= 0) showQuestion(back);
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

(function () {
    var videos = document.querySelectorAll('video.products__persona, video.quiz-result__video');
    if (!videos.length || !window.HTMLCanvasElement) return;
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var DARK = 18;
    var EDGE = 2;

    function clearBackground(data, w, h) {
        var seen = new Uint8Array(w * h);
        var stack = new Int32Array(w * h);
        var top = 0;
        function push(i, edge) {
            if (seen[i]) return;
            seen[i] = 1;
            var p = i * 4;
            if (edge || Math.max(data[p], data[p + 1], data[p + 2]) < DARK) stack[top++] = i;
        }
        for (var b = 0; b < EDGE; b++) {
            for (var x = 0; x < w; x++) { push(b * w + x, true); push((h - 1 - b) * w + x, true); }
            for (var y = 0; y < h; y++) { push(y * w + b, true); push(y * w + w - 1 - b, true); }
        }
        var cleared = 0;
        while (top) {
            var i = stack[--top];
            data[i * 4 + 3] = 0;
            cleared++;
            var cx = i % w;
            if (cx > 0) push(i - 1);
            if (cx < w - 1) push(i + 1);
            if (i >= w) push(i - w);
            if (i < w * (h - 1)) push(i + w);
        }
        return cleared;
    }

    function whenNear(el, callback) {
        if (!('IntersectionObserver' in window)) return callback();
        var observer = new IntersectionObserver(function (entries) {
            if (entries.some(function (entry) { return entry.isIntersecting; })) {
                observer.disconnect();
                callback();
            }
        }, { rootMargin: '600px 0px' });
        observer.observe(el);
    }

    var items = [];
    var ticking = false;

    function tick(now) {
        items.forEach(function (item) { item(now); });
        if (items.length) window.requestAnimationFrame(tick); else ticking = false;
    }

    videos.forEach(function (video) {
        var canvas = document.createElement('canvas');
        canvas.className = video.className + ' persona-canvas';
        canvas.setAttribute('aria-hidden', 'true');
        var ctx = canvas.getContext('2d', { willReadFrequently: true });
        var autoplay = video.hasAttribute('autoplay');
        var lazy = video.getAttribute('preload') === 'none';
        var ready = false;
        var drawn = false;
        var drawnAt = -1;
        var stepping = false;
        var seeking = false;
        var asking = false;
        var base = 0;

        function size() {
            var rect = canvas.getBoundingClientRect();
            var ratio = Math.min(window.devicePixelRatio || 1, 2);
            var aspect = video.videoHeight / video.videoWidth;
            var height = Math.round(Math.max(rect.height, rect.width * aspect) * ratio) || 320;
            if (Math.abs(height - canvas.height) < 2) return false;
            canvas.height = height;
            canvas.width = Math.round(height / aspect);
            drawnAt = -1;
            return true;
        }

        function draw() {
            if (!ready) {
                video.parentNode.insertBefore(canvas, video);
                if (window.getComputedStyle(canvas).aspectRatio === 'auto') {
                    canvas.style.aspectRatio = video.videoWidth + ' / ' + video.videoHeight;
                }
                ready = true;
            }
            size();
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            try {
                var frame = ctx.getImageData(0, 0, canvas.width, canvas.height);
            } catch (e) {
                canvas.remove();
                video.classList.remove('is-hidden');
                items.splice(items.indexOf(update), 1);
                return;
            }
            var cleared = clearBackground(frame.data, canvas.width, canvas.height);
            if (cleared > canvas.width * canvas.height * 0.98) return;
            ctx.putImageData(frame, 0, 0);
            drawn = true;
            drawnAt = video.currentTime;
            video.classList.add('is-hidden');
        }

        function wanted() {
            return autoplay || !video.closest('[hidden]');
        }

        function play() {
            if (still || asking) return;
            asking = true;
            var playing = video.play();
            if (playing && playing.then) {
                playing.then(function () { asking = false; }, function () { asking = false; stepping = true; });
            } else {
                asking = false;
            }
        }

        function step(now) {
            if (seeking || !video.duration) return;
            if (!base) base = now - video.currentTime * 1000;
            seeking = true;
            video.currentTime = ((now - base) / 1000) % video.duration;
        }

        function onScreen() {
            var rect = canvas.getBoundingClientRect();
            return rect.bottom > 0 && rect.top < window.innerHeight;
        }

        function update(now) {
            if (!wanted()) { base = 0; return; }
            if (!video.videoWidth) return;
            if (!still) {
                if (stepping) step(now);
                else if (video.paused) play();
            }
            if (!stepping && video.readyState >= 2 && (!drawn || (video.currentTime !== drawnAt && onScreen()))) draw();
        }

        function start(src) {
            video.muted = true;
            video.preload = 'auto';
            video.addEventListener('seeked', function () {
                seeking = false;
                if (stepping && wanted() && (!drawn || onScreen())) draw();
            });
            video.src = src;
            video.load();
            items.push(update);
            if (!ticking) { ticking = true; window.requestAnimationFrame(tick); }
        }

        function fetchAndStart() {
            if (!(window.fetch && window.URL && URL.createObjectURL)) return start(source);
            fetch(source)
                .then(function (response) { if (!response.ok) throw new Error(response.status); return response.blob(); })
                .then(function (blob) { start(URL.createObjectURL(blob)); }, function () { start(source); });
        }

        var source = video.getAttribute('src');
        video.removeAttribute('autoplay');
        video.removeAttribute('src');
        video.load();
        if (lazy) whenNear(video.closest('section:not([hidden])') || video, fetchAndStart); else fetchAndStart();
    });
})();
