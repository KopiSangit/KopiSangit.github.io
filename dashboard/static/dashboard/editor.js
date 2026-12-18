(function () {
    var body = document.body;
    var frame = document.getElementById('editor-frame');
    var panel = document.getElementById('editor-panel');
    var content = document.getElementById('editor-panel-body');
    var chooser = panel.querySelector('[data-chooser]');
    var current = body.getAttribute('data-part') || '';
    var previewMap = JSON.parse(document.getElementById('editor-preview-map').textContent);
    var leaving = false;
    var UNSAVED = 'You have changes that are not saved yet. Leave them without saving?';
    var OFFLINE = 'That did not work. Check your internet connection and try again.';

    function isDirty(root) { return !!(root || content).querySelector('form.is-dirty'); }
    function okToLeave(root) { return !isDirty(root) || window.confirm(UNSAVED); }
    function select(key) { return content.querySelector('[data-block="' + CSS.escape(key) + '"]'); }

    function previewSrc() {
        var url = new URL(frame.getAttribute('data-src'), location.href);
        if (current) url.searchParams.set('part', current);
        return url.pathname + url.search;
    }
    function reloadPreview() {
        try { frame.contentWindow.location.replace(previewSrc()); } catch (e) { frame.src = previewSrc(); }
    }
    function showInPreview(scroll) {
        frame.contentWindow.postMessage({type: 'ks-show', part: current, scroll: scroll}, location.origin);
    }
    function rememberPart() {
        var url = new URL(location.href);
        if (current) url.searchParams.set('part', current); else url.searchParams.delete('part');
        history.replaceState(null, '', url.pathname + url.search);
    }
    function loggedOut(response) { return response.redirected && response.url.indexOf('/login/') !== -1; }

    function openPart(part, scroll) {
        var link = chooser.querySelector('[data-part="' + CSS.escape(part) + '"]');
        if (!link) return;
        body.classList.add('is-sheet-open');
        if (part === current) { showInPreview(scroll); return; }
        if (!okToLeave()) return;
        fetch(link.getAttribute('data-fetch'), {headers: {'X-Requested-With': 'XMLHttpRequest'}, credentials: 'same-origin'})
            .then(function (r) {
                if (loggedOut(r)) { leaving = true; location.reload(); return null; }
                if (!r.ok) throw new Error(r.status);
                return r.text();
            })
            .then(function (html) {
                if (html === null) return;
                content.innerHTML = html;
                current = part;
                body.classList.add('has-part');
                panel.scrollTop = 0;
                rememberPart();
                showInPreview(scroll);
                var title = content.querySelector('.ed-part__title');
                if (title) { title.setAttribute('tabindex', '-1'); title.focus({preventScroll: true}); }
            })
            .catch(function () { window.alert(OFFLINE); });
    }

    function closePart(hideSheet) {
        if (!okToLeave()) return false;
        content.innerHTML = '';
        current = '';
        body.classList.remove('has-part');
        if (hideSheet) body.classList.remove('is-sheet-open');
        rememberPart();
        showInPreview(false);
        return true;
    }

    chooser.addEventListener('click', function (e) {
        var link = e.target.closest('[data-part]');
        if (!link) return;
        e.preventDefault();
        openPart(link.getAttribute('data-part'), true);
    });
    panel.addEventListener('click', function (e) {
        if (e.target.closest('[data-editor-back]')) closePart(false);
        else if (e.target.closest('[data-editor-close]')) closePart(true);
    });
    document.querySelector('.ed-main').addEventListener('click', function (e) {
        if (e.target === e.currentTarget && body.classList.contains('is-sheet-open')) closePart(true);
    });
    document.querySelector('[data-editor-open]').addEventListener('click', function () {
        body.classList.add('is-sheet-open');
    });
    document.querySelectorAll('[data-leave]').forEach(function (link) {
        link.addEventListener('click', function (e) {
            if (!okToLeave()) { e.preventDefault(); return; }
            leaving = true;
        });
    });
    window.addEventListener('beforeunload', function (e) {
        if (!leaving && isDirty()) { e.preventDefault(); e.returnValue = ''; }
    });

    window.addEventListener('message', function (e) {
        if (e.origin !== location.origin || e.source !== frame.contentWindow || !e.data) return;
        if (e.data.type === 'ks-edit') openPart(e.data.part, false);
        if (e.data.type === 'ks-navigate') {
            var target = previewMap[e.data.path];
            if (!target || !okToLeave()) return;
            leaving = true;
            location.href = target;
        }
    });

    content.addEventListener('input', markDirty);
    content.addEventListener('change', markDirty);
    function markDirty(e) {
        var form = e.target.form;
        if (!form || e.target.readOnly) return;
        form.classList.add('is-dirty');
        var note = form.querySelector('.ed-note');
        if (note) note.remove();
    }

    content.addEventListener('submit', function (e) {
        var form = e.target;
        if (!form.hasAttribute('data-editor-form')) return;
        e.preventDefault();
        if (form.classList.contains('is-busy')) return;
        var confirmText = form.getAttribute('data-confirm');
        if (confirmText && !window.confirm(confirmText)) return;
        var scopeKey = form.getAttribute('data-scope');
        var scope = scopeKey && select(scopeKey);
        if (scope) {
            var others = Array.prototype.filter.call(scope.querySelectorAll('form.is-dirty'), function (f) { return f !== form; });
            if (others.length && !window.confirm(UNSAVED)) return;
        }
        var data = new FormData(form);
        if (e.submitter && e.submitter.name) data.append(e.submitter.name, e.submitter.value);
        form.classList.add('is-busy');
        form.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
        fetch(form.getAttribute('action'), {method: 'POST', body: data, headers: {'X-Requested-With': 'XMLHttpRequest'}, credentials: 'same-origin'})
            .then(function (r) {
                if (loggedOut(r)) { leaving = true; location.reload(); return null; }
                if (!r.ok) throw new Error(r.status);
                return r.text().then(function (html) {
                    var state = r.headers.get('X-Editor-Saved');
                    return {html: html, key: r.headers.get('X-Editor-Block'), saved: state === '1', failed: state === '0'};
                });
            })
            .then(function (res) {
                if (!res) return;
                var old = select(res.key);
                var holder = document.createElement('template');
                holder.innerHTML = res.html.trim();
                var fresh = holder.content.firstElementChild;
                if (old) old.replaceWith(fresh);
                if (res.saved) {
                    reloadPreview();
                    var publish = document.querySelector('[data-publish]');
                    if (publish) publish.classList.add('has-changes');
                } else if (res.failed) {
                    fresh.querySelectorAll('form.ed-form').forEach(function (f) { f.classList.add('is-dirty'); });
                    var error = fresh.querySelector('.field--error input:not([type=hidden]), .field--error textarea, .field--error select') || fresh.querySelector('.ed-form__errors');
                    if (error) { error.scrollIntoView({block: 'center'}); if (error.focus) error.focus({preventScroll: true}); }
                }
            })
            .catch(function () {
                form.classList.remove('is-busy');
                form.querySelectorAll('button').forEach(function (b) { b.disabled = false; });
                window.alert(OFFLINE);
            });
    });

    content.addEventListener('change', function (e) {
        var input = e.target;
        var box = input.closest('[data-photo]');
        if (!box) return;
        var chosen = box.querySelector('[data-photo-chosen]');
        var remove = box.querySelector('[data-photo-remove]');
        if (input.hasAttribute('data-photo-input')) {
            var file = input.files && input.files[0];
            chosen.textContent = file ? 'Chosen: ' + file.name + ' (saved when you press Save)' : '';
            if (file && remove) remove.checked = false;
            var thumb = box.querySelector('[data-photo-thumb]');
            if (file && thumb && file.type.indexOf('image/') === 0 && window.URL) {
                var img = document.createElement('img');
                img.className = 'photo__thumb';
                img.alt = 'New photo';
                img.src = URL.createObjectURL(file);
                img.setAttribute('data-photo-thumb', '');
                thumb.replaceWith(img);
            }
            box.classList.remove('is-removing');
        } else if (input === remove) {
            if (remove.checked) { box.querySelector('[data-photo-input]').value = ''; chosen.textContent = 'It will be removed when you press Save.'; }
            else chosen.textContent = '';
            box.classList.toggle('is-removing', remove.checked);
        }
    });

    content.addEventListener('click', function (e) {
        var button = e.target.closest('[data-copy]');
        if (!button) return;
        var input = button.parentNode.querySelector('input');
        input.select();
        var done = function () { button.textContent = 'Copied'; };
        if (navigator.clipboard) navigator.clipboard.writeText(input.value).then(done, function () { document.execCommand('copy'); done(); });
        else { document.execCommand('copy'); done(); }
    });
})();
