// doxoade/tools/benzaiten_gui/templates/web_app/frontend/script.js
(function() {
    'use strict';

    const STATUS_EL_ID = 'status';
    const PING_BTN_ID = 'ping-btn';

    function updateStatus(msg, color = '#26BC5F') {
        const el = document.getElementById(STATUS_EL_ID);
        if (el) {
            el.textContent = msg;
            el.style.color = color;
            el.style.fontWeight = 'bold';
        }
    }

    function initApp() {
        console.log('[Script] App inicializado.');
        updateStatus('Pronto. Clique para testar.', '#A8A8B3');

        const btn = document.getElementById(PING_BTN_ID);
        if (!btn) {
            console.error('[Script] Botão ping-btn não encontrado!');
            return;
        }

        btn.addEventListener('click', async () => {
            console.log('[Script] Botão clicado!');
            updateStatus('Enviando ping...', '#00B37E');
            btn.disabled = true;

            try {
                if (!window.dx_send) {
                    throw new Error('window.dx_send não está definido!');
                }
                
                const response = await window.dx_send('ping', { 
                    ts: Date.now(), 
                    origin: 'ui' 
                });
                
                console.log('[Ping] Resposta recebida:', response);
                const serverTime = response.ts ? new Date(response.ts).toLocaleTimeString() : 'N/A';
                updateStatus(`✔ Conectado (${serverTime})`, '#26BC5F');

            } catch (err) {
                console.error('[Ping] Falha:', err);
                updateStatus(`✘ Erro: ${err.message || 'Falha na ponte'}`, '#B32E2E');
            } finally {
                btn.disabled = false;
            }
        });
    }

    // Inicia imediatamente ou aguarda DOM
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initApp);
    } else {
        initApp();
    }
})();
