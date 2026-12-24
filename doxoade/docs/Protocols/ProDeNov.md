Vamos construir um **Protótipo Desacoplado de Mapa CRT em Grafo** (`skinwalker_city/adapters/map_proto.py`) sem mexer no `core/` por enquanto — exatamente como rascunho visual e estrutural (ProDeNov 1.5).

### Ideia do Protótipo (`Growing Grid Graph` + Canvas CRT)
Para evitar linhas cruzando por cima de textos e manter a estética **CRT minimalista (placa de circuito / radar vetorial)**:
1. O gerador planta a **Prefeitura** no centro de uma grade lógica (`5×3` slots, suportando até `15` zonas) e expande os demais distritos por crescimento ortogonal (`distância == 1`), adicionando depois **1 a 3 rotas extras em anel** entre vizinhos adjacentes.
2. **Resultado:** Todo grafo gerado é **100% conexo**, **simétrico**, sem nós sobrepostos e todas as arestas são linhas limpas horizontais (`────────`) e verticais (`│`), usando células `(char, style_key)` no mesmo princípio do seu `heatmap_renderer.py`.
3. Também já carrega os JSONs reais (`city_01`, `city_02`, `city_03`) para você visualizar nossas cidades atuais no formato CRT, além de gerar mapas procedurais de `12` zonas.

---

### Novo Arquivo Rascunho: `skinwalker_city/adapters/map_proto.py`

```python

```

---

### Como visualizar e testar o protótipo agora

Rode direto no terminal:

```bash
python -m skinwalker_city.adapters.map_proto
```

Veja como fica a estética **CRT fósforo verde** com os nós conectados e me diz se essa direção visual/estrutural de mapa te agrada (ex: espaçamento, estilo dos nós `[1◉PREF]`, densidade das rotas).

Assim que aprovar a cara do mapa (não precisa integrar no `core/` ainda se não quiser, ou já podemos integrar `neighbors` + `(x, y)` no schema), seguimos direto para o **Setor 04** + **`I11 (Overpop)`**, **`I12 (Enchente)`** e **`I10 (Estate Help)`**!
