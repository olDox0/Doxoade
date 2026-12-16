# teste_html.py — exemplo correto de uso do modo web
from doxoade.tools.benzaiten_gui.core import BenzaitenWindow

print("Iniciando Doxoade Engine: HTML Base")
win = BenzaitenWindow("Meu WebApp", 800, 600, mode="web")

meu_design = """
<html>
    <head>
        <style>
            body {
                background-color: #2c3e50;
                color: white;
                font-family: Arial;
                text-align: center;
                margin-top: 20%;
            }
            h1 { color: #2ecc71; }
            button {
                background-color: #e74c3c;
                color: white;
                padding: 15px 30px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                cursor: pointer;
            }
            button:hover { background-color: #c0392b; }
        </style>
    </head>
    <body>
        <h1>Benzaiten Web Engine Ativa!</h1>
        <p>Renderizado por WebView2 (Chromium nativo do Windows).</p>
        <button onclick="alert('JavaScript Funcionando!')">Clique-me</button>
    </body>
</html>
"""

# CORRETO: load_html dentro do on_ready
# O webview só aceita conteúdo depois que a engine inicializou
@win.on_ready
def _pronto():
    win.load_html(meu_design)

win.run()