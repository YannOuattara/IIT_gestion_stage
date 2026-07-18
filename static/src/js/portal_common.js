document.addEventListener('DOMContentLoaded', function () {

    // ── Dropdown utilisateur ────────────────────────────────────
    var trigger = document.getElementById('iitUserDropdownTrigger');
    if (trigger) {
        trigger.addEventListener('click', function (e) {
            e.stopPropagation();
            trigger.classList.toggle('is-open');
        });
        document.addEventListener('click', function () {
            trigger.classList.remove('is-open');
        });
        var userDrop = document.getElementById('iitUserDropdown');
        if (userDrop) {
            userDrop.addEventListener('click', function (e) { e.stopPropagation(); });
        }
    }

    // ── Dropdown notifications ─────────────────────────────────
    (function () {
        // Créer le dropdown une seule fois et l'injecter dans le body
        var DROP_ID = 'iitNotifDropdown';
        if (document.getElementById(DROP_ID)) return;

        var drop = document.createElement('div');
        drop.id = DROP_ID;
        drop.setAttribute('aria-hidden', 'true');
        // Styles inline pour fonctionner sur tous les portails sans dépendance CSS
        drop.style.cssText = 'display:none;position:fixed;z-index:9999;width:340px;max-height:460px;' +
            'background:#fff;border-radius:14px;border:1px solid #e8e2ec;overflow:hidden;' +
            'box-shadow:0 8px 32px rgba(113,75,103,.16),0 2px 8px rgba(0,0,0,.08);' +
            'flex-direction:column;';
        drop.innerHTML =
            '<div class="iit-notif-drop__header">' +
                '<span class="iit-notif-drop__title">Notifications</span>' +
                '<button type="button" class="iit-notif-drop__mark-all">Tout marquer lu</button>' +
            '</div>' +
            '<div class="iit-notif-drop__body" id="iitNotifDropBody">' +
                '<p class="iit-notif-drop__loading">Chargement\u2026</p>' +
            '</div>';
        document.body.appendChild(drop);

        var body = document.getElementById('iitNotifDropBody');
        var loaded = false;

        function escHtml(s) {
            return String(s)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;');
        }

        var TYPE_COLOR = { info: '#3b82f6', succes: '#059669', avertissement: '#d97706', erreur: '#dc2626' };

        function renderItem(n) {
            var color = TYPE_COLOR[n.type] || TYPE_COLOR.info;
            var cls = 'iit-notif-drop__item' + (n.est_lue ? '' : ' iit-notif-drop__item--unread');
            return '<div class="' + cls + '">' +
                '<span class="iit-notif-drop__dot" style="background:' + color + '"></span>' +
                '<div class="iit-notif-drop__content">' +
                    '<div class="iit-notif-drop__item-title">' + escHtml(n.titre) + '</div>' +
                    '<div class="iit-notif-drop__item-msg">' + escHtml(n.message) + '</div>' +
                    '<div class="iit-notif-drop__item-date">' + escHtml(n.date) + '</div>' +
                '</div>' +
            '</div>';
        }

        function loadNotifs() {
            body.innerHTML = '<p class="iit-notif-drop__loading">Chargement\u2026</p>';
            fetch('/iit/notifications/data', { credentials: 'same-origin' })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    var list = data.notifications || [];
                    if (!list.length) {
                        body.innerHTML = '<p class="iit-notif-drop__empty">Aucune notification.</p>';
                    } else {
                        body.innerHTML = list.map(renderItem).join('');
                    }
                    loaded = true;
                })
                .catch(function () {
                    body.innerHTML = '<p class="iit-notif-drop__empty">Erreur de chargement.</p>';
                });
        }

        function openDrop(btn) {
            var rect = btn.getBoundingClientRect();
            var right = window.innerWidth - rect.right;
            var top = rect.bottom + window.scrollY + 6;
            drop.style.top = top + 'px';
            drop.style.right = Math.max(right, 8) + 'px';
            drop.style.left = 'auto';
            drop.style.display = 'flex';
            drop.setAttribute('aria-hidden', 'false');
            loadNotifs();
        }

        function closeDrop() {
            drop.style.display = 'none';
            drop.setAttribute('aria-hidden', 'true');
        }

        function markAllRead() {
            var csrf = (typeof odoo !== 'undefined' && odoo.csrf_token) ? odoo.csrf_token : '';
            fetch('/iit/notifications/tout-lire', {
                method: 'POST',
                credentials: 'same-origin',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: 'csrf_token=' + encodeURIComponent(csrf) + '&redirect_url=.'
            }).then(function () {
                // Masquer tous les badges de notification
                document.querySelectorAll(
                    '.iit-topnav__notif-badge, .iit-notif-count, .iit-bell-badge, .iit-notif-bell-badge'
                ).forEach(function (el) { el.style.display = 'none'; });
                loadNotifs();
            });
        }

        document.addEventListener('click', function (e) {
            // Bouton toggle notification
            var btn = e.target.closest('[data-notif-toggle]');
            if (btn) {
                e.stopPropagation();
                if (drop.getAttribute('aria-hidden') === 'false') {
                    closeDrop();
                } else {
                    openDrop(btn);
                }
                return;
            }
            // Marquer tout lu
            if (e.target.closest('.iit-notif-drop__mark-all')) {
                e.stopPropagation();
                markAllRead();
                return;
            }
            // Fermer si clic à l'extérieur
            if (!e.target.closest('#' + DROP_ID)) {
                closeDrop();
            }
        });

    })();

});
