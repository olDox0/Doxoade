# tests/teste_hermes_benzaiten.py
# -*- coding: utf-8 -*-
"""
Teste Integrado: Benzaiten + Hermes Router
Valida a comunicação bidirecional JS ↔ Python
"""
import sys
import os
from pathlib import Path

# Adiciona o path do Doxoade
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
from doxoade.tools.benzaiten_gui.hermes_router import HermesRouter

print("🚀 Iniciando Teste Benzaiten + Hermes...")

# Cria a janela WebView2
win = BenzaitenWindow("Teste Hermes Bridge", 800, 600, mode="web")

# Inicializa o Hermes Router
router = HermesRouter(win)

# Registra handlers Python
def handle_ping(payload):
    print(f"   [PYTHON] PING recebido: {payload}")
    return {"status": "pong", "echo": payload}

def handle_sum(payload):
    a = payload.get("a", 0)
    b = payload.get("b", 0)
    result = a + b
    print(f"   [PYTHON] SUM: {a} + {b} = {result}")
    return {"result": result}

def handle_search(payload):
    query = payload.get("query", "")
    print(f"   [PYTHON] SEARCH: '{query}'")
    # Simula resultados de busca (depois será o NexusSearcher)
    return {
        "results": [
            {"id": 1, "title": f"Resultado 1 para '{query}'", "snippet": "..."},
            {"id": 2, "title": f"Resultado 2 para '{query}'", "snippet": "..."}
        ]
    }

router.register_action("ping", handle_ping)
router.register_action("sum", handle_sum)
router.register_action("search", handle_search)

# HTML de teste com interface completa
html_test = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #1e1e2e;
            color: #cdd6f4;
            padding: 40px;
            text-align: center;
        }
        h1 { color: #a6e3a1; }
        .test-panel {
            background: #313244;
            border-radius: 12px;
            padding: 30px;
            margin: 20px auto;
            max-width: 600px;
        }
        button {
            background: #89b4fa;
            color: #1e1e2e;
            border: none;
            padding: 12px 24px;
            margin: 10px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            font-size: 14px;
        }
        button:hover { background: #b4befe; }
        #log {
            background: #11111b;
            padding: 20px;
            border-radius: 8px;
            margin-top: 20px;
            text-align: left;
            font-family: 'Consolas', monospace;
            font-size: 13px;
            max-height: 300px;
            overflow-y: auto;
        }
        .success { color: #a6e3a1; }
        .error { color: #f38ba8; }
        .info { color: #89b4fa; }
    </style>
</head>
<body>
    <h1>🧪 Teste Hermes Bridge</h1>
    <p>Comunicação JS ↔ Python via __dx_send__</p>
    
    <div class="test-panel">
        <h3>Testes Disponíveis:</h3>
        <button onclick="testPing()"> Testar PING</button>
        <button onclick="testSum()">🔢 Testar SUM (5 + 7)</button>
        <button onclick="testSearch()">🔍 Testar SEARCH</button>
        <button onclick="testError()">❌ Testar Erro</button>
    </div>
    
    <div id="log">Aguardando comandos...</div>

    <script>
        // Driver Hermes (inline para teste)
        window.__dx_requests__ = {};
        let __req_counter__ = 0;
        
        window.__dx_receive__ = function(json_str) {
            try {
                const response = JSON.parse(json_str);
                const req_id = response.id;
                
                const log = document.getElementById('log');
                const status_class = response.status === 'success' ? 'success' : 'error';
                
                log.innerHTML += `<div class="${status_class}">✅ Resposta: ${JSON.stringify(response)}</div><br>`;
                
                if (window.__dx_requests__[req_id]) {
                    if(response.status === 'success') {
                        window.__dx_requests__[req_id].resolve(response.payload);
                    } else {
                        window.__dx_requests__[req_id].reject(response.payload);
                    }
                    delete window.__dx_requests__[req_id];
                }
            } catch (e) {
                console.error("Erro ao processar resposta:", e);
            }
        };
        
        window.dx_send = function(action, payload = {}) {
            return new Promise((resolve, reject) => {
                const req_id = 'req_' + (++__req_counter__);
                window.__dx_requests__[req_id] = { resolve, reject };
                
                const log = document.getElementById('log');
                log.innerHTML += `<div class="info">➡️ Enviando: ${action} (${JSON.stringify(payload)})</div><br>`;
                
                const request = JSON.stringify({ 
                    id: req_id, 
                    action: action, 
                    payload: payload 
                });
                
                window.__dx_send__(request);
            });
        };
        
        // Funções de teste
        async function testPing() {
            try {
                const res = await window.dx_send("ping", { msg: "Olá do WebView2!" });
                console.log("Ping result:", res);
            } catch (err) {
                console.error("Ping error:", err);
            }
        }
        
        async function testSum() {
            const res = await window.dx_send("sum", { a: 5, b: 7 });
            console.log("Sum result:", res);
        }
        
        async function testSearch() {
            const res = await window.dx_send("search", { query: "oxidation" });
            console.log("Search result:", res);
        }
        
        async function testError() {
            try {
                await window.dx_send("acao_inexistente", {});
            } catch (err) {
                console.error("Erro esperado:", err);
            }
        }
        
        // Mensagem inicial
        window.onload = function() {
            document.getElementById('log').innerHTML += 
                '<div class="success">✅ Bridge Hermes inicializada!<br></div>';
        };
    </script>
</body>
</html>
"""

@win.on_ready
def _pronto():
    print("[PYTHON] WebView pronto. Injetando HTML...")
    win.load_html(html_test)

print("🏃 Rodando loop da GUI...")
print("   → Clique nos botões para testar a comunicação")
print("   → Verifique o terminal para ver os logs Python")
print("")

win.run()

print("✅ Teste concluído!")