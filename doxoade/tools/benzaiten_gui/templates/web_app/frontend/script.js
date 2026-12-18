"use strict";
(function() {
    const statusEl = document.getElementById("status");
    const pingBtn = document.getElementById("ping-btn");

    function setStatus(msg, state) {
        statusEl.textContent = msg;
        statusEl.className = state || "";
    }

    pingBtn.addEventListener("click", async () => {
        setStatus("Enviando ping...", "");
        try {
            if (window.dx_send) {
                const res = await window.dx_send("ping", { ts: Date.now() });
                if (res && res.status === "success") {
                    setStatus("✔ Conectado (" + (res.payload?.ts || "") + ")", "connected");
                } else {
                    setStatus("✖ Resposta inválida", "error");
                }
            } else {
                setStatus("⚠ dx_send não disponível (modo browser?)", "error");
            }
        } catch (e) {
            setStatus("✖ Erro: " + e.message, "error");
        }
    });

    if (window.dx_ready) {
        setStatus("✔ Pronto", "connected");
    } else {
        setStatus("Aguardando bridge...", "");
    }

    console.info("[App] {{APP_NAME}} inicializado");
})();
