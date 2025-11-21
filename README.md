# tractian-rag-project

---

## PT- BR

### Contexto
Construí um backend de RAG que aceita PDFs e responde perguntas usando ferramentas 100% gratuitas.Um documento é enviado, eu quebro o texto em pedaços inteligentes, guardo embeddings no Chroma e, quando chega uma pergunta, busco os melhores trechos e passo para um LLM local via Ollama.

### Por que escolhi cada ferramenta?
- **FastAPI**: leve, rápido de escrever e com docs automáticos que ajudam a testar a API sem esforço.
- **Docling**: extrai texto de PDFs preservando estruturas como títulos e listas; evita `pdfminer`  que perde formatação.
- **LangChain**: condutor do pipeline; cuida do text splitter, embeddings, retrieval e prompt em uma única abstração.
- **Sentence-Transformers (all-MiniLM-L6-v2)**: modelo pequeno, roda bem em CPU/GPU local e mantém boa qualidade sem custos.
- **ChromaDB**: banco vetorial que salva em disco (`data/chroma`), simples de operar e open source (para soluções mais robustas melhor utilizar Milvus ou Qdrant).
- **Ollama + llama3**: roda modelos localmente, sem depender de APIs pagas. O llama3 responde bem em português.

### Como rodar
1. **Instalar dependências**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Instalar e subir o Ollama**
   ```bash
   ollama pull llama3
   ollama serve   
   ```
3. **Subir a API**
   ```bash
   uvicorn app:app --reload
   ```
4. Abra `http://localhost:8000/docs` para testar.

### Variáveis de ambiente
| Variável | Default | Por quê? |
| --- | --- | --- |
| `DATA_DIRECTORY` | `data` | Onde guardo estado local |
| `CHROMA_DIRECTORY` | `data/chroma` | Persistência do Chroma |
| `EMBEDDING_MODEL_NAME` | `sentence-transformers/all-MiniLM-L6-v2` | Modelo rápido/leve |
| `CHUNK_SIZE` | `800` | Equilíbrio entre contexto e custo de embedding |
| `CHUNK_OVERLAP` | `120` | Evita cortar parágrafos no meio |
| `RETRIEVAL_TOP_K` | `4` | Número de chunks enviados ao LLM |
| `OLLAMA_MODEL` | `llama3` | Modelo default |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Endpoint do Ollama |
| `ANSWER_TEMPERATURE` | `0.1` | Respostas mais assertivas |

### Exemplos de uso
Upload:
```bash
curl -X POST http://localhost:8000/documents \
  -F "files=@/caminho/manual.pdf"
```
Pergunta:
```bash
curl -X POST http://localhost:8000/question \
  -H "Content-Type: application/json" \
  -d '{"question": "Sobre o que fala esse documento?"}'
```

### Estrutura do projeto
```
app.py                  # Rotas FastAPI
services/
├── docling_extrator.py # Extração de texto
├── rag_pipeline.py     # Pipeline RAG completo
└── vector_store.py     # Chunking, embeddings e Chroma
utils/
├── schemas.py          # Pydantic models
└── settings.py         # Config centralizada
data/chroma             # Onde faço a persistencia dos dados
```
---

##  English Version

### Context
It’s a Retrieval-Augmented Generation backend built entirely with free, local-friendly tools. You upload documents, I chunk + embed them, push vectors into Chroma, and route every question through a local LLM served by Ollama using only the relevant snippets.

### Getting started
1. **Install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Install & start Ollama**
   ```bash
   ollama pull llama3
   ollama serve
   ```
3. **Run the API**
   ```bash
   uvicorn app:app --reload
   ```
4. Open `http://localhost:8000/docs` to try the endpoints.

### Environment variables
| Variable | Default 
| --- | --- |
| `DATA_DIRECTORY` | `data` |
| `CHROMA_DIRECTORY` | `data/chroma` |
| `EMBEDDING_MODEL_NAME` | `sentence-transformers/all-MiniLM-L6-v2` | 
| `CHUNK_SIZE` | `800` | 
| `CHUNK_OVERLAP` | `120` | 
| `RETRIEVAL_TOP_K` | `4` | 
| `OLLAMA_MODEL` | `llama3` |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | 
| `ANSWER_TEMPERATURE` | `0.1` | 

### Sample requests
Upload:
```bash
curl -X POST http://localhost:8000/documents \
  -F "files=@/path/manual.pdf"
```
Question:
```bash
curl -X POST http://localhost:8000/question \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?"}'
```

### Project layout
```
app.py                  # FastAPI routes
services/
├── docling_extrator.py # PDF extraction
├── rag_pipeline.py     # End-to-end RAG orchestration
└── vector_store.py     # Chunking, embeddings, Chroma
utils/
├── schemas.py          # Pydantic models
└── settings.py         # Env-driven config
data/chroma             # Persistent vector store
```

