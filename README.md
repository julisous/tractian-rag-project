# tractian-rag-project

![Tela 1](tela1.png)
![Tela 2](tela2.png)

---

##  PT-BR

### Visão geral
Este repositório reúne tudo o que é necessário para construir um fluxo de RAG local e sem custos. Os PDFs enviados são convertidos em texto com Docling, quebrados em pedaços pelo LangChain, transformados em embeddings com Sentence-Transformers e guardados em um Chroma persistente. As perguntas passam por um LLM servido pelo Ollama, e a interface  permite acompanhar a resposta em formato de chat com streaming.

### Destaques
- Upload de múltiplos PDFs via API ou interface web.
- Chunking ajustável e embeddings salvos em disco para consultas futuras.
- Recuperação semântica com citações dos trechos relevantes.
- Chat em tempo real com tokens transmitidos à medida que chegam.
- Todo o stack roda offline utilizando apenas ferramentas gratuitas.

### Escolhas técnicas
- **FastAPI** para expor rotas e documentação automática, facilitando assim os testes.
- **Docling** porque preserva estrutura dos pdf`s (tabelas, listas e títulos).
- **LangChain** como camada de orquestração de splitting (quebra do texto em trechos), embeddings (vetores que representam semanticamente cada trecho para ficar mais fácil de buscar por similaridade) e prompts (instruções enviadas ao LLM).
- **Sentence-Transformers (all-MiniLM-L6-v2)** para equilibrar custo computacional e qualidade (para muitos textos recomendo all-mpnet-base-v2).
- **ChromaDB** para persistir vetores (para soluções robustas usar Milvus ou Qdrant).
- **Ollama + llama3** permitindo respostas em português com um modelo local.

### Guia rápido
1. **Configuração**
   ```bash
   cp .env.example .env
   # altere OLLAMA_BASE_URL no container 
2. **Dependências locais**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Ollama**
   ```bash
   ollama pull llama3
   ollama serve
   ```
4. **API**
   ```bash
   uvicorn app:app --reload
   ```
5. Acesse `http://localhost:8000/` para usar o chat **TractianIA** ou `http://localhost:8000/docs` para testar as rotas manualmente.

### Deploy com Podman/Docker
```bash
cp .env.example .env
podman build -t tractian-rag .
podman run --rm -p 8000:8000 --env-file .env tractian-rag
```

### Variáveis de ambiente
| Variável | Default | Observação |
| --- | --- | --- |
| `DATA_DIRECTORY` | `data` | Base de armazenamento local |
| `CHROMA_DIRECTORY` | `data/chroma` | Diretório de persistência do Chroma |
| `EMBEDDING_MODEL_NAME` | `sentence-transformers/all-MiniLM-L6-v2` | Modelo HuggingFace utilizado |
| `CHUNK_SIZE` | `800` | Tamanho dos trechos |
| `CHUNK_OVERLAP` | `120` | Sobreposição entre trechos |
| `RETRIEVAL_TOP_K` | `4` | Quantidade de pedaços recuperados por pergunta |
| `OLLAMA_MODEL` | `llama3` | Modelo carregado pelo Ollama |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Endpoint local do Ollama |
| `ANSWER_TEMPERATURE` | `0.1` | Temperatura das respostas |

### Exemplos de utilização
Upload:
```bash
curl -X POST http://localhost:8000/documents \
  -F "files=@/caminho/manual.pdf"
```
Perguntas diretas:
```bash
curl -X POST http://localhost:8000/question \
  -H "Content-Type: application/json" \
  -d '{"question": "Sobre o que fala esse documento?"}'
```
Streaming de resposta:
```bash
curl -N -X POST http://localhost:8000/question/stream \
  -H "Content-Type: application/json" \
  -d '{"question": "Liste instruções de segurança."}'
```

### Estrutura
```
app.py                  # Rotas FastAPI e integração com o front
services/
├── docling_extrator.py # Wrapper de extração de texto
├── rag_pipeline.py     # Pipeline para ingestão dos dados
└── vector_store.py     # Chunking, embeddings e Chroma
utils/
├── schemas.py          # Modelos Pydantic
└── settings.py         # Configuração via env
static/index.html       # Interface TractianIA
data/chroma             # Vetores que foram persistidos
```

---

## English

### Overview
This repository bundles everything required for a cost-free local RAG pipeline. PDFs are converted to text with Docling, chunked via LangChain, embedded using Sentence-Transformers, and stored in a persistent Chroma database. Questions are answered by an Ollama-hosted LLM, and the **TractianIA** interface streams the reply in a chat-like experience.

### Highlights
- Upload multiple PDFs through the API or web UI.
- Adjustable chunking with embeddings persisted on disk for future retrieval.
- Semantic search that cites the source snippets used.
- Real-time chat that streams tokens as they arrive.
- Entirely offline stack powered only by free tools.

### Technology choices
- **FastAPI** exposes clean routes and automatic docs for quick testing.
- **Docling** keeps PDF structure intact (tables, lists, headings).
- **LangChain** orchestrates splitting (breaking text into manageable pieces), embeddings (semantic vectors for similarity search), and prompts (instructions sent to the LLM).
- **Sentence-Transformers (all-MiniLM-L6-v2)** balance compute cost and quality; for larger corpora consider `all-mpnet-base-v2`.
- **ChromaDB** handles vector persistence (Milvus or Qdrant are good upgrades for heavier workloads).
- **Ollama + llama3** deliver local answers in Portuguese without external APIs.

### Quick guide
1. **Configuration**
   ```bash
   cp .env.example .env
   # adjust OLLAMA_BASE_URL when running inside containers
   ```
2. **Local dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Ollama**
   ```bash
   ollama pull llama3
   ollama serve
   ```
4. **API**
   ```bash
   uvicorn app:app --reload
   ```
5. Visit `http://localhost:8000/` for the **TractianIA** chat or `http://localhost:8000/docs` for Swagger.

### Podman/Docker deployment
```bash
cp .env.example .env
podman build -t tractian-rag .
podman run --rm -p 8000:8000 --env-file .env tractian-rag
```

### Environment variables
| Variable | Default | Notes |
| --- | --- | --- |
| `DATA_DIRECTORY` | `data` | Local storage root |
| `CHROMA_DIRECTORY` | `data/chroma` | Chroma persistence path |
| `EMBEDDING_MODEL_NAME` | `sentence-transformers/all-MiniLM-L6-v2` | HuggingFace model |
| `CHUNK_SIZE` | `800` | Chunk length |
| `CHUNK_OVERLAP` | `120` | Overlap between chunks |
| `RETRIEVAL_TOP_K` | `4` | Retrieved chunks per query |
| `OLLAMA_MODEL` | `llama3` | Model name served by Ollama |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Local Ollama endpoint |
| `ANSWER_TEMPERATURE` | `0.1` | Response temperature |

### Usage examples
Upload:
```bash
curl -X POST http://localhost:8000/documents \
  -F "files=@/path/manual.pdf"
```
Direct question:
```bash
curl -X POST http://localhost:8000/question \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this document about?"}'
```
Streaming response:
```bash
curl -N -X POST http://localhost:8000/question/stream \
  -H "Content-Type: application/json" \
  -d '{"question":"List the safety instructions."}'
```

### Structure
```
app.py                  # FastAPI routes + frontend integration
services/
├── docling_extrator.py # Text extraction wrapper
├── rag_pipeline.py     # Data ingestion and QA pipeline
└── vector_store.py     # Chunking, embeddings, Chroma
utils/
├── schemas.py          # Pydantic models
└── settings.py         # Env-driven configuration
static/index.html       # tractianIA interface
data/chroma             # Persisted vectors
```
