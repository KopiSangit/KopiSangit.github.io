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
    document.querySelectorAll('.media input[type=file]').forEach(function (input) {
        input.addEventListener('change', function () {
            var name = document.querySelector('[data-name-for="' + input.id + '"]');
            if (name && input.files.length) name.textContent = 'New: ' + input.files[0].name + ' (press Save to upload)';
        });
    });
    document.querySelectorAll('button[data-clear]').forEach(function (button) {
        button.addEventListener('click', function () {
            var input = document.createElement('input');
            input.type = 'hidden';
            input.name = button.getAttribute('data-clear');
            input.value = 'on';
            button.form.appendChild(input);
            button.form.submit();
        });
    });
})();
