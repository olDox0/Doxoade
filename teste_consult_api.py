from doxoade.API.consult_api import DoxoadeConsultAPI
import json

# 1. Inicialização (leve, mantém conexões SQLite otimizadas)
api = DoxoadeConsultAPI()

# 2. Cenário A: Agente buscando contexto para responder uma pergunta
query = "como usar decoradores em python"
snippets = api.search(query, limit=3)

for snippet in snippets:
    # O agente pode ler o snippet e decidir se busca o documento completo
    full_doc = api.get_document(snippet.path)
    print(f"--- {full_doc.title} ---")
    print(full_doc.content[:200] + "...") # Feed para o LLM

# 3. Cenário B: Expansão de Query para melhorar a busca (ML Feature)
related_terms = api.get_related_terms("decorador", limit=5)
expanded_query = f"decorador OR {' OR '.join([t.target for t in related_terms])}"
print(f"Query Expandida: {expanded_query}")

# 4. Cenário C: Exportação em Lote para Fine-Tuning ou Vector DB
# (Processa linha a linha, usando quase zero RAM, perfeito para datasets grandes)
with open("corpus_treinamento.jsonl", "w", encoding="utf-8") as f:
    for doc in api.export_corpus_iterator(category="python"):
        f.write(json.dumps(api.to_dict(doc), ensure_ascii=False) + "\n")

print("Exportação concluída com sucesso!")
