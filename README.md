# Concierge Turístico Inteligente - Maceió/Alagoas 🌴

Este é um projeto acadêmico de **RAG (Retrieval-Augmented Generation)** que atua como um assistente de turismo inteligente para Maceió e o estado de Alagoas. O sistema recebe as preferências do viajante (perfil, orçamento, interesse) e uma pergunta livre para formular recomendações detalhadas baseadas em uma base de conhecimento curada.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem**: Python 3.10+
- **Interface Gráfica**: Streamlit (estilizado com Glassmorphism)
- **Banco de Dados**: Supabase com extensão `pgvector`
- **Modelos de IA**:
  - **Embeddings**: Google Gemini `models/gemini-embedding-001` (768 dimensões)
  - **LLM / Geração**: Google Gemini `models/gemini-3.5-flash`

---

## 📂 Estrutura do Projeto

```text
projeto_final_oxetech/
│
├── .env                       # Credenciais confidenciais (Supabase e Gemini)
├── .env.example               # Template de variáveis de ambiente
├── requirements.txt           # Dependências de bibliotecas Python
├── README.md                  # Documentação do projeto
│
├── documentos/
│   └── base_maceio.md         # Base de conhecimento curada (Markdown)
│
└── src/
    ├── __init__.py
    ├── database.py            # Inicialização e sanitização da conexão Supabase
    ├── parser.py              # Parsing estruturado do Markdown e extração de metadados
    ├── ingest.py              # Geração de embeddings e inserção no banco de dados
    ├── search.py              # Motor de busca (vetorial + filtros em memória + RAG LLM)
    └── app.py                 # Interface interativa no Streamlit
```

---

## 🚀 Como Executar o Projeto

### 1. Configuração do Supabase
Crie uma tabela e a função RPC no seu painel do Supabase rodando a seguinte query SQL:

```sql
-- Criação da tabela de chunks com vetor de 768 dimensões (compatível com Google Gemini)
create table if not exists document_chunks (
    id uuid primary key default gen_random_uuid(),
    content text not null,
    metadata jsonb,
    embedding vector(768)
);

-- Criação da função de busca por similaridade de cosseno
create or replace function match_documents (
  query_embedding vector(768),
  match_threshold float,
  match_count int
)
returns table (
  id uuid,
  content text,
  metadata jsonb,
  similarity float
)
language sql stable
as $$
  select
    document_chunks.id,
    document_chunks.content,
    document_chunks.metadata,
    1 - (document_chunks.embedding <=> query_embedding) as similarity
  from document_chunks
  where 1 - (document_chunks.embedding <=> query_embedding) > match_threshold
  order by document_chunks.embedding <=> query_embedding asc
  limit match_count;
$$;
```

### 2. Configuração do Ambiente
Crie um arquivo `.env` na raiz do projeto com suas credenciais:

```env
SUPABASE_URL=https://sua-url-do-supabase.supabase.co
SUPABASE_SERVICE_ROLE_KEY=sua-chave-service-role
GEMINI_API_KEY=sua-chave-api-do-google-gemini
```

### 3. Instalação das Dependências
Instale as bibliotecas necessárias usando:

```bash
pip install -r requirements.txt
```

### 4. Executando a Ingestão de Dados
Para fazer o parsing da base de conhecimento, gerar os embeddings e subir os vetores para o Supabase, execute:

```bash
python src/ingest.py
```

### 5. Iniciando a Interface do Usuário
Para inicializar o Concierge Turístico no Streamlit, execute:

```bash
streamlit run src/app.py
```

A aplicação abrirá no seu navegador no endereço: `http://localhost:8501`.

---

## 💡 Destaques Acadêmicos da Implementação

1. **Modularidade Limpa**: Divisão estrita de responsabilidades (`parser.py`, `database.py`, `ingest.py`, `search.py`, `app.py`).
2. **Parser de Metadados customizado**: Em vez de usar splitters de texto cegos, o parser analisa a estrutura exata do markdown mantendo tags como *Localização*, *Avaliação*, *Preços* e *Público* como metadados ricos em JSON.
3. **Filtro Híbrido Pragmático**: A busca vetorial localiza os melhores candidatos semânticos e, em seguida, filtros determinísticos filtram os resultados pelo perfil exato do usuário. Caso não haja matches exatos, a inteligência ativa um *fallback suave* com explicação do Concierge ao usuário.
4. **Painel de Engenharia**: A interface do Streamlit exibe de forma transparente os Chunks recuperados diretamente do banco vetorial com seus respectivos **scores de similaridade**, demonstrando de forma clara o funcionamento interno do RAG.
