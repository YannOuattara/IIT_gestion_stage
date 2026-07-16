/**
 * IIT Signature Pad — composant canvas réutilisable pour les portails
 * Utilisation : inclure ce script dans le template, puis appeler iitInitSignaturePad()
 */
(function () {
    'use strict';

    /**
     * Initialise un pad de signature sur un élément canvas.
     * @param {string} canvasId   — id du <canvas>
     * @param {string} inputId    — id du <input type="hidden"> qui recevra le base64
     * @param {string} clearBtnId — id du bouton "Effacer"
     * @param {string} previewId  — (optionnel) id d'un <img> d'aperçu
     */
    function iitInitSignaturePad(canvasId, inputId, clearBtnId, previewId) {
        var canvas = document.getElementById(canvasId);
        var input  = document.getElementById(inputId);
        var clearBtn = document.getElementById(clearBtnId);
        if (!canvas || !input) return;

        var ctx = canvas.getContext('2d');
        var drawing = false;
        var lastX = 0, lastY = 0;

        // Fond blanc
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.strokeStyle = '#1a1a2e';
        ctx.lineWidth = 2.2;
        ctx.lineJoin = 'round';
        ctx.lineCap  = 'round';

        function getPos(e) {
            var rect = canvas.getBoundingClientRect();
            var scaleX = canvas.width  / rect.width;
            var scaleY = canvas.height / rect.height;
            if (e.touches) {
                return {
                    x: (e.touches[0].clientX - rect.left) * scaleX,
                    y: (e.touches[0].clientY - rect.top)  * scaleY,
                };
            }
            return {
                x: (e.clientX - rect.left) * scaleX,
                y: (e.clientY - rect.top)  * scaleY,
            };
        }

        function startDraw(e) {
            e.preventDefault();
            drawing = true;
            var pos = getPos(e);
            lastX = pos.x;
            lastY = pos.y;
            ctx.beginPath();
            ctx.moveTo(lastX, lastY);
        }

        function draw(e) {
            if (!drawing) return;
            e.preventDefault();
            var pos = getPos(e);
            ctx.beginPath();
            ctx.moveTo(lastX, lastY);
            ctx.lineTo(pos.x, pos.y);
            ctx.stroke();
            lastX = pos.x;
            lastY = pos.y;
            // Mettre à jour l'input caché avec le PNG base64 (sans préfixe)
            var dataUrl = canvas.toDataURL('image/png');
            input.value = dataUrl.split(',')[1];
            if (previewId) {
                var preview = document.getElementById(previewId);
                if (preview) preview.src = dataUrl;
            }
        }

        function stopDraw(e) {
            if (!drawing) return;
            drawing = false;
            var dataUrl = canvas.toDataURL('image/png');
            input.value = dataUrl.split(',')[1];
        }

        // Souris
        canvas.addEventListener('mousedown',  startDraw);
        canvas.addEventListener('mousemove',  draw);
        canvas.addEventListener('mouseup',    stopDraw);
        canvas.addEventListener('mouseleave', stopDraw);

        // Tactile
        canvas.addEventListener('touchstart', startDraw, { passive: false });
        canvas.addEventListener('touchmove',  draw,      { passive: false });
        canvas.addEventListener('touchend',   stopDraw);

        // Bouton Effacer
        if (clearBtn) {
            clearBtn.addEventListener('click', function (e) {
                e.preventDefault();
                ctx.fillStyle = '#ffffff';
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                input.value = '';
                if (previewId) {
                    var preview = document.getElementById(previewId);
                    if (preview) preview.src = '';
                }
            });
        }
    }

    // Exposition globale
    window.iitInitSignaturePad = iitInitSignaturePad;

    // Auto-initialisation via data-attributes
    document.addEventListener('DOMContentLoaded', function () {
        var pads = document.querySelectorAll('[data-iit-signature-pad]');
        pads.forEach(function (canvas) {
            var canvasId  = canvas.id;
            var inputId   = canvas.getAttribute('data-input-id');
            var clearId   = canvas.getAttribute('data-clear-id');
            var previewId = canvas.getAttribute('data-preview-id');
            if (canvasId && inputId) {
                iitInitSignaturePad(canvasId, inputId, clearId, previewId);
            }
        });
    });
})();
