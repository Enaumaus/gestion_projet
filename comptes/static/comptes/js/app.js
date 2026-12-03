// Comportements légers : menu mobile, état de chargement des formulaires,
// fermeture des messages, remplissage des comptes de démonstration.
(function () {
    document.addEventListener('click', function (e) {
        var bouton = e.target.closest('[data-menu]');
        if (bouton) {
            var ouvert = document.body.classList.toggle('menu-ouvert');
            bouton.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
            return;
        }
        if (document.body.classList.contains('menu-ouvert') && !e.target.closest('.barre')) {
            document.body.classList.remove('menu-ouvert');
        }
        var fermer = e.target.closest('[data-fermer]');
        if (fermer) { fermer.closest('.message').remove(); }
        var demo = e.target.closest('[data-demo]');
        if (demo) {
            var form = document.querySelector('form[data-connexion]');
            form.querySelector('[name=username]').value = demo.dataset.demo;
            form.querySelector('[name=password]').value = demo.dataset.mdp;
            form.querySelector('[name=password]').focus();
        }
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') { document.body.classList.remove('menu-ouvert'); }
    });
    // Affiche « en cours » sur le bouton pour éviter les doubles envois.
    document.addEventListener('submit', function (e) {
        var bouton = e.target.querySelector('button[type=submit]');
        if (bouton && !e.target.hasAttribute('data-sans-chargement')) {
            setTimeout(function () { bouton.classList.add('en-cours'); bouton.disabled = true; }, 0);
        }
    });
})();
