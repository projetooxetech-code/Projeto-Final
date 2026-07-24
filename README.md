# Guia Tur MCZ — Turismo Inteligente em Maceió/Alagoas 🌴

Projeto acadêmico que utiliza **Streamlit** para criar uma interface interativa e **RAG (Retrieval-Augmented Generation)** para gerar recomendações turísticas inteligentes sobre Maceió e o estado de Alagoas.

O sistema recebe as preferências do viajante (perfil, orçamento, interesse) e uma pergunta em linguagem natural para formular recomendações personalizadas baseadas em uma base de conhecimento curada.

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
├── APRESENTACAO.md            # Roteiro de apresentação para os cursos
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
    └── app.py                 # Interface interativa no Streamlit (organizada em abas)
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
Para inicializar o Guia Tur MCZ no Streamlit, execute:

```bash
streamlit run src/app.py
```

A aplicação abrirá no seu navegador no endereço: `http://localhost:8501`.

---

## 💡 Destaques da Implementação

1. **Interface em Abas**: A aplicação é organizada em duas abas — "Concierge" (interface limpa para o usuário) e "Painel RAG" (detalhes técnicos para avaliação do funcionamento interno).
2. **Parser de Metadados customizado**: Em vez de usar splitters de texto genéricos, o parser analisa a estrutura do markdown mantendo tags como *Localização*, *Avaliação*, *Preços* e *Público* como metadados em JSON.
3. **Filtro Híbrido**: A busca vetorial localiza os melhores candidatos semânticos e, em seguida, filtros aplicam as preferências do usuário. Caso não haja correspondência exata, o sistema utiliza um *fallback* com as melhores alternativas disponíveis.
4. **Painel de Engenharia**: A aba "Painel RAG" exibe os chunks recuperados do banco vetorial com seus **scores de similaridade**, permitindo visualizar o funcionamento interno do RAG em tempo real.
