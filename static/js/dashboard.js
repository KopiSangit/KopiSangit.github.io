(function () {
    var toggle = document.getElementById('sidebar-toggle');
    var sidebar = document.getElementById('sidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', function () { sidebar.classList.toggle('is-open'); });
    }
    document.querySelectorAll('form[data-confirm]').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            if (!window.confirm(form.getAttribute('data-confirm'))) e.preventDefault();
        });
    });
    document.querySelectorAll('[data-photo]').forEach(function (box) {
        var input = box.querySelector('[data-photo-input]');
        var chosen = box.querySelector('[data-photo-chosen]');
        var remove = box.querySelector('[data-photo-remove]');
        var thumb = box.querySelector('[data-photo-thumb]');
        input.addEventListener('change', function () {
            var file = input.files && input.files[0];
            chosen.textContent = file ? 'Chosen: ' + file.name + ' (saved when you press Save)' : '';
            if (file && remove) remove.checked = false;
            if (file && thumb && file.type.indexOf('image/') === 0 && window.URL) {
                var img = document.createElement('img');
                img.className = 'photo__thumb';
                img.alt = 'New photo';
                img.src = URL.createObjectURL(file);
                thumb.replaceWith(img);
                thumb = img;
            }
            box.classList.remove('is-removing');
        });
        if (remove) {
            remove.addEventListener('change', function () {
                if (remove.checked) { input.value = ''; chosen.textContent = 'It will be removed when you press Save.'; }
                else chosen.textContent = '';
                box.classList.toggle('is-removing', remove.checked);
            });
        }
    });
    document.querySelectorAll('[data-copy]').forEach(function (button) {
        button.addEventListener('click', function () {
            var input = button.parentNode.querySelector('input');
            input.select();
            var done = function () { button.textContent = 'Copied'; };
            if (navigator.clipboard) navigator.clipboard.writeText(input.value).then(done, function () { document.execCommand('copy'); done(); });
            else { document.execCommand('copy'); done(); }
        });
    });
})();
