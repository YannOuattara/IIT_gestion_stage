document.addEventListener('DOMContentLoaded', function () {

    // ── Dropdown utilisateur (toggle au clic) ──────────────────
    var trigger = document.getElementById('iitUserDropdownTrigger');
    if (trigger) {
        trigger.addEventListener('click', function (e) {
            e.stopPropagation();
            trigger.classList.toggle('is-open');
        });

        // Fermer en cliquant ailleurs sur la page
        document.addEventListener('click', function () {
            trigger.classList.remove('is-open');
        });

        // Empêcher la fermeture quand on clique dans le dropdown lui-même
        var dropdown = document.getElementById('iitUserDropdown');
        if (dropdown) {
            dropdown.addEventListener('click', function (e) {
                e.stopPropagation();
            });
        }
    }

});
