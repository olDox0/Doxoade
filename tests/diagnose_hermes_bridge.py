# tests/diagnose_hermes_bridge.py
# -*- coding: utf-8 -*-
"""
Hermes Bridge Diagnostic System
Diagnostica cada camada da comunicação JS ↔ Python
"""
import sys
from pathlib import Path
from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
from doxoade.tools.doxcolors import Fore, Style

print(f"{Fore.CYAN}{'═' * 70}{Style.RESET_ALL}")
print(f"{Fore.WHITE}🔬 DIAGNÓSTICO DA PONTE HERMES{Style.RESET_ALL}")
print(f"{Fore.CYAN}{'═' * 70}{Style.RESET_ALL}\n")

# === FASE 1: Verificação da DLL ===
print(f"{Fore.YELLOW}[1/5] Verificando DLL Benzaiten...{Style.RESET_ALL}")
try:
    from doxoade.tools.benzaiten_gui.core import _dxlib
    print(f"   {Fore.GREEN}✅ DLL carregada: {_dxlib}{Style.RESET_ALL}")
    
    # Verifica se os símbolos existem
    symbols = ['dxgui_create_window', 'dxgui_run_loop', 'dxgui_set_msg_callback', 
               'dxgui_load_html', 'dxgui_eval_js']
    for sym in symbols:
        if hasattr(_dxlib, sym):
            print(f"   {Fore.GREEN}   ✓ {sym}{Style.RESET_ALL}")
        else:
            print(f"   {Fore.RED}   ✗ {sym} (AUSENTE){Style.RESET_ALL}")
except Exception as e:
    print(f"   {Fore.RED}❌ Falha ao carregar DLL: {e}{Style.RESET_ALL}")
    sys.exit(1)

# === FASE 2: Verificação do Bind ===
print(f"\n{Fore.YELLOW}[2/5] Testando webview_bind...{Style.RESET_ALL}")

win = BenzaitenWindow("Hermes Diagnostic", 800, 600, mode="web")

# Callback de teste
callback_triggered = []

def test_callback(msg):
    """Callback que registra cada mensagem recebida."""
    callback_triggered.append(msg)
    print(f"   {Fore.GREEN}[CALLBACK] Mensagem recebida: {msg[:100]}{Style.RESET_ALL}")

# Registra o callback
print(f"   {Fore.CYAN}   Registrando callback...{Style.RESET_ALL}")
win.on_message(test_callback)
print(f"   {Fore.GREEN}   ✓ Callback registrado{Style.RESET_ALL}")

# === FASE 3: Teste de Injeção HTML ===
print(f"\n{Fore.YELLOW}[3/5] Injetando HTML de teste...{Style.RESET_ALL}")

test_html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Hermes Bridge Diagnostic</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
            color: #cdd6f4;
            padding: 40px;
            min-height: 100vh;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
        }
        h1 {
            color: #a6e3a1;
            margin-bottom: 10px;
            font-size: 28px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .subtitle {
            color: #6c7086;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .panel {
            background: #313244;
            border-radius: 12px;
            padding: 25px;
            margin-bottom: 20px;
            border: 1px solid #45475a;
        }
        .panel h2 {
            color: #89b4fa;
            font-size: 18px;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .status-box {
            background: #1e1e2e;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #6c7086;
        }
        .status-box.success { border-left-color: #a6e3a1; }
        .status-box.error { border-left-color: #f38ba8; }
        .status-box.warning { border-left-color: #fab387; }
        .status-box.info { border-left-color: #89b4fa; }
        .btn {
            background: #89b4fa;
            color: #1e1e2e;
            border: none;
            padding: 12px 24px;
            margin: 8px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            font-size: 14px;
            transition: all 0.2s;
        }
        .btn:hover {
            background: #b4befe;
            transform: translateY(-2px);
        }
        .btn:active {
            transform: translateY(0);
        }
        .log {
            background: #11111b;
            border-radius: 8px;
            padding: 15px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 13px;
            max-height: 400px;
            overflow-y: auto;
            line-height: 1.6;
        }
        .log-entry {
            margin: 4px 0;
            padding: 4px 8px;
            border-radius: 4px;
        }
        .log-entry.success { color: #a6e3a1; background: #1e3a1e; }
        .log-entry.error { color: #f38ba8; background: #3a1e1e; }
        .log-entry.warning { color: #fab387; background: #3a2e1e; }
        .log-entry.info { color: #89b4fa; background: #1e2a3a; }
        .log-entry.debug { color: #9399b2; background: #2a2a3a; }
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }
        .metric {
            background: #1e1e2e;
            padding: 12px;
            border-radius: 6px;
            text-align: center;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #a6e3a1;
        }
        .metric-label {
            font-size: 12px;
            color: #6c7086;
            margin-top: 4px;
        }
        #test-element {
            background: #45475a;
            padding: 20px;
            border-radius: 8px;
            margin: 15px 0;
            text-align: center;
            transition: all 0.3s;
        }
        #test-element.modified {
            background: #a6e3a1;
            color: #1e1e2e;
            transform: scale(1.05);
        }
        .tag {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            margin: 2px;
        }
        .tag.ok { background: #a6e3a1; color: #1e1e2e; }
        .tag.fail { background: #f38ba8; color: #1e1e2e; }
        .tag.pending { background: #fab387; color: #1e1e2e; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔬 Hermes Bridge Diagnostic</h1>
        <div class="subtitle">Sistema de Diagnóstico Embarcado - WebView2 Bridge</div>

        <!-- Status do DOM -->
        <div class="panel">
            <h2>📊 Status do DOM</h2>
            <div class="grid">
                <div class="metric">
                    <div class="metric-value" id="dom-ready">-</div>
                    <div class="metric-label">DOM Ready</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="element-count">-</div>
                    <div class="metric-label">Elementos</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="js-errors">0</div>
                    <div class="metric-label">Erros JS</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="eval-status">-</div>
                    <div class="metric-label">Last Eval</div>
                </div>
            </div>
        </div>

        <!-- Elemento de Teste -->
        <div class="panel">
            <h2>🎯 Elemento de Teste</h2>
            <div id="test-element">
                <strong>Elemento #test-element</strong><br>
                <span id="element-status">Aguardando modificação...</span>
            </div>
            <div id="test-tags"></div>
        </div>

        <!-- Controles -->
        <div class="panel">
            <h2>🎮 Testes Disponíveis</h2>
            <button class="btn" onclick="testDOMModification()"> Testar Modificação DOM</button>
            <button class="btn" onclick="testJSExecution()">⚡ Testar Execução JS</button>
            <button class="btn" onclick="testBridgeJS()">📡 Testar Bridge JS→Python</button>
            <button class="btn" onclick="testEvalResponse()">💬 Testar Eval Python→JS</button>
            <button class="btn" onclick="clearLog()">🗑️ Limpar Log</button>
        </div>

        <!-- Log Detalhado -->
        <div class="panel">
            <h2>📝 Log de Diagnóstico</h2>
            <div class="log" id="diagnostic-log">
                <div class="log-entry info">Sistema inicializado...</div>
            </div>
        </div>
    </div>

    <script>
        // ===== SISTEMA DE DIAGNÓSTICO =====
        const Diagnostic = {
            errors: [],
            evalResults: [],
            domChecks: [],
            
            log(msg, type='info') {
                const logDiv = document.getElementById('diagnostic-log');
                const entry = document.createElement('div');
                entry.className = `log-entry ${type}`;
                const timestamp = new Date().toLocaleTimeString();
                entry.textContent = `[${timestamp}] ${msg}`;
                logDiv.appendChild(entry);
                logDiv.scrollTop = logDiv.scrollHeight;
            },

            checkDOM() {
                const checks = {
                    'document.readyState': document.readyState,
                    'document.body': !!document.body,
                    '#test-element': !!document.getElementById('test-element'),
                    '#element-status': !!document.getElementById('element-status'),
                    'Total elements': document.getElementsByTagName('*').length
                };

                // Atualiza métricas
                document.getElementById('dom-ready').textContent = document.readyState;
                document.getElementById('element-count').textContent = checks['Total elements'];
                
                this.domChecks.push(checks);
                this.log(`DOM Check: ${JSON.stringify(checks)}`, 'debug');
                return checks;
            },

            testModification() {
                const el = document.getElementById('test-element');
                const status = document.getElementById('element-status');
                
                if (!el) {
                    this.log('❌ Elemento #test-element NÃO encontrado!', 'error');
                    return false;
                }

                try {
                    // Teste 1: Mudar estilo
                    el.style.backgroundColor = '#a6e3a1';
                    el.style.color = '#1e1e2e';
                    el.classList.add('modified');
                    
                    // Teste 2: Mudar conteúdo
                    status.textContent = '✅ Modificado com sucesso!';
                    status.style.fontWeight = 'bold';
                    
                    // Teste 3: Adicionar tags de verificação
                    const tagsDiv = document.getElementById('test-tags');
                    tagsDiv.innerHTML = `
                        <span class="tag ok">Style OK</span>
                        <span class="tag ok">Class OK</span>
                        <span class="tag ok">Content OK</span>
                        <span class="tag ok">DOM Updated</span>
                    `;
                    
                    this.log('✅ Modificação DOM bem-sucedida', 'success');
                    document.getElementById('eval-status').textContent = 'OK';
                    return true;
                } catch (e) {
                    this.log(`❌ Erro na modificação: ${e.message}`, 'error');
                    document.getElementById('eval-status').textContent = 'FAIL';
                    return false;
                }
            },

            testJSExecution() {
                try {
                    // Teste complexo de JS
                    const testObj = {
                        name: 'Hermes Bridge',
                        version: '1.0',
                        test: function() { return 'OK'; }
                    };
                    
                    const result = testObj.test();
                    this.log(`✅ Execução JS: ${result}`, 'success');
                    return true;
                } catch (e) {
                    this.log(`❌ Erro execução JS: ${e.message}`, 'error');
                    this.errors.push(e);
                    document.getElementById('js-errors').textContent = this.errors.length;
                    return false;
                }
            }
        };

        // ===== CAPTURA DE ERROS GLOBAIS =====
        window.onerror = function(msg, url, line, col, error) {
            Diagnostic.log(`🚨 ERRO GLOBAL: ${msg} (L${line}:${col})`, 'error');
            Diagnostic.errors.push({msg, url, line, col, error});
            document.getElementById('js-errors').textContent = Diagnostic.errors.length;
            return false;
        };

        window.addEventListener('unhandledrejection', function(event) {
            Diagnostic.log(`🚨 Promise Rejected: ${event.reason}`, 'error');
            Diagnostic.errors.push(event.reason);
            document.getElementById('js-errors').textContent = Diagnostic.errors.length;
        });

        // ===== TESTES =====
        function testDOMModification() {
            Diagnostic.log(' Iniciando teste de modificação DOM...', 'info');
            const checks = Diagnostic.checkDOM();
            Diagnostic.log(`Check DOM: readyState=${checks['document.readyState']}`, 'debug');
            return Diagnostic.testModification();
        }

        function testJSExecution() {
            Diagnostic.log('⚡ Iniciando teste de execução JS...', 'info');
            return Diagnostic.testJSExecution();
        }

        function testBridgeJS() {
            Diagnostic.log('📡 Testando bridge JS→Python...', 'info');
            if (typeof window.__dx_send__ === 'function') {
                const msg = JSON.stringify({
                    action: 'diagnostic',
                    payload: { test: 'bridge_js', timestamp: Date.now() }
                });
                window.__dx_send__(msg);
                Diagnostic.log('✅ __dx_send__ executado', 'success');
            } else {
                Diagnostic.log('❌ __dx_send__ NÃO disponível', 'error');
            }
        }

        function testEvalResponse() {
            Diagnostic.log('💬 Aguardando resposta eval Python→JS...', 'info');
            // Este será chamado pelo Python via eval_js
        }

        function clearLog() {
            document.getElementById('diagnostic-log').innerHTML = 
                '<div class="log-entry info">Log limpo...</div>';
        }

        // ===== FUNÇÃO GLOBAL PARA PYTHON CHAMAR =====
        window.__dx_receive__ = function(json_str) {
            try {
                const response = JSON.parse(json_str);
                Diagnostic.log(`📨 Recebido do Python: ${JSON.stringify(response)}`, 'success');
                
                if (response.status === 'success') {
                    Diagnostic.log('✅ Resposta Python: SUCCESS', 'success');
                    // Tenta aplicar modificação quando receber resposta
                    if (response.payload && response.payload.action === 'eval_test') {
                        Diagnostic.testModification();
                    }
                } else {
                    Diagnostic.log(`❌ Erro Python: ${JSON.stringify(response.payload)}`, 'error');
                }
                
                Diagnostic.evalResults.push(response);
            } catch (e) {
                Diagnostic.log(`❌ Erro ao parsear resposta: ${e.message}`, 'error');
            }
        };

        // ===== INICIALIZAÇÃO =====
        document.addEventListener('DOMContentLoaded', function() {
            Diagnostic.log('🚀 DOMContentLoaded disparado', 'success');
            Diagnostic.checkDOM();
            
            // Verifica se __dx_send__ está disponível
            if (typeof window.__dx_send__ === 'function') {
                Diagnostic.log('✅ __dx_send__ disponível', 'success');
            } else {
                Diagnostic.log('❌ __dx_send__ NÃO disponível', 'error');
            }
        });

        // Log inicial
        Diagnostic.log('🔬 Sistema de Diagnóstico iniciado', 'info');
        Diagnostic.log(` User Agent: ${navigator.userAgent}`, 'debug');
        Diagnostic.checkDOM();
    </script>
</body>
</html>
"""

@win.on_ready
def _ready():
    print(f"   {Fore.GREEN}   ✓ WebView pronto{Style.RESET_ALL}")
    win.load_html(test_html)
    print(f"   {Fore.GREEN}   ✓ HTML injetado{Style.RESET_ALL}")
    
    # === FASE 4: Teste de eval_js ===
    print(f"\n{Fore.YELLOW}[4/5] Testando eval_js (Python→JS)...{Style.RESET_ALL}")
    try:
        # Tenta injetar JavaScript via eval
        win.eval_js("""
            (function() {
                // Verifica se o DOM está pronto
                if (document.readyState === 'loading') {
                    document.addEventListener('DOMContentLoaded', function() {
                        document.body.style.backgroundColor = '#2d5016';
                    });
                } else {
                    document.body.style.backgroundColor = '#2d5016';
                }
                return 'eval_ok';
            })();
        """)
        print(f"   {Fore.GREEN}   ✓ eval_js executado{Style.RESET_ALL}")
    except Exception as e:
        print(f"   {Fore.RED}   ✗ eval_js falhou: {e}{Style.RESET_ALL}")
    
    # === FASE 5: Resumo ===
    print(f"\n{Fore.YELLOW}[5/5] Resumo do Diagnóstico:{Style.RESET_ALL}")
    print(f"   {Fore.CYAN}   Aguardando interação do usuário...{Style.RESET_ALL}")
    print(f"   {Fore.WHITE}   → Clique em 'Testar Ponte JS→Python' na GUI{Style.RESET_ALL}")
    print(f"   {Fore.WHITE}   → Observe o terminal e o log na GUI{Style.RESET_ALL}")

print(f"\n{Fore.CYAN}🏃 Iniciando loop da GUI...{Style.RESET_ALL}")
print(f"   {Fore.WHITE}→ Clique nos botões para testar{Style.RESET_ALL}")
print(f"   {Fore.WHITE}→ Verifique o terminal e a GUI{Style.RESET_ALL}\n")

win.run()

print(f"\n{Fore.CYAN}{'═' * 70}{Style.RESET_ALL}")
print(f"{Fore.WHITE} RESULTADO DO DIAGNÓSTICO{Style.RESET_ALL}")
print(f"{Fore.CYAN}{'═' * 70}{Style.RESET_ALL}\n")

if callback_triggered:
    print(f"{Fore.GREEN}✅ CALLBACK FUNCIONANDO!{Style.RESET_ALL}")
    print(f"   Mensagens recebidas: {len(callback_triggered)}")
    for i, msg in enumerate(callback_triggered[:3], 1):
        print(f"   {i}. {msg[:100]}...")
else:
    print(f"{Fore.RED}❌ CALLBACK NÃO TRIGGERADO{Style.RESET_ALL}")
    print(f"   {Fore.YELLOW}   Possíveis causas:{Style.RESET_ALL}")
    print(f"   1. webview_bind não estabeleceu a ponte")
    print(f"   2. __dx_send__ não está exposto no JavaScript")
    print(f"   3. A thread do webview não está processando eventos")
    print(f"\n   {Fore.CYAN}   Próximo passo: Verificar dxgui_win.c{Style.RESET_ALL}")

print(f"\n{Fore.CYAN}{'═' * 70}{Style.RESET_ALL}\n")