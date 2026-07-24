# Roteiro de Apresentação — Guia Tur MCZ 🌴

Este documento é um roteiro para apresentar o projeto **Guia Tur MCZ** como trabalho final dos dois cursos. A apresentação está dividida em duas partes, uma para cada curso, com duração total de aproximadamente **10 minutos**.

---

## Visão Geral (o que dizer no início)

> "Este projeto é um guia turístico inteligente sobre Maceió e Alagoas. O usuário preenche suas preferências (quem vai viajar, orçamento, interesse) e faz uma pergunta em linguagem natural. O sistema busca as melhores opções na base de dados e gera uma resposta personalizada usando inteligência artificial."

**Duração:** ~1 minuto

---

## Parte 1 — Interface com Streamlit (~4 minutos)

Esta parte demonstra o uso do **Streamlit** como ferramenta para criar interfaces interativas em Python.

### O que mostrar:

1. **Abrir a aplicação no navegador** (`streamlit run src/app.py`)
   - Mostrar que a interface roda no navegador, sem precisar de HTML ou JavaScript — tudo é feito em Python.

2. **Barra lateral — Filtros de preferências**
   - Mostrar os 3 filtros: perfil do viajante, orçamento e interesse.
   - Explicar: "Esses filtros são criados com `st.selectbox`, um componente pronto do Streamlit. O usuário escolhe e o valor já fica disponível no código Python."

3. **Fazer uma pergunta de exemplo**
   - Sugestão: *"Onde posso comer frutos do mar com um orçamento moderado?"*
   - Mostrar o campo de texto e o botão de busca.

4. **Mostrar a resposta na aba Concierge**
   - Apontar que a resposta aparece formatada, com estilo visual customizado via CSS.
   - Explicar: "O Streamlit permite injetar CSS para personalizar a aparência. Usei um tema escuro com efeito de glassmorphism."

### Pontos-chave para mencionar:
- O Streamlit facilita criar dashboards e interfaces sem conhecimento de front-end.
- Tudo roda com um único comando (`streamlit run`).
- Os componentes usados: `st.selectbox`, `st.text_input`, `st.button`, `st.tabs`, `st.spinner`, `st.markdown`.

---

## Parte 2 — Sistema RAG (~4 minutos)

Esta parte demonstra o uso de **RAG (Retrieval-Augmented Generation)** para fazer buscas inteligentes.

### O que mostrar:

1. **Trocar para a aba "Painel RAG"**
   - Mostrar os chunks recuperados do banco de dados com seus scores de similaridade.
   - Explicar: "Esses cards são os dados reais que o sistema encontrou no banco antes de enviar para a IA."

2. **Explicar o fluxo em linguagem simples:**

   > "O RAG funciona assim: quando o usuário digita uma pergunta, o sistema transforma esse texto em números (um vetor). Depois, ele compara esses números com os vetores que já estão no banco de dados, procurando os mais parecidos. Os resultados mais similares são enviados para o Google Gemini, que lê tudo e monta uma resposta personalizada."

3. **Mostrar a estrutura dos arquivos** (pode abrir o VS Code ou a pasta):
   - `parser.py` — lê a base de conhecimento (arquivo markdown) e extrai os dados estruturados.
   - `ingest.py` — gera os vetores (embeddings) e salva no banco de dados (Supabase).
   - `search.py` — faz a busca vetorial e chama a IA para gerar a resposta.
   - `app.py` — a interface que o usuário vê.

4. **Falar sobre o banco de dados:**
   - "Usei o Supabase com a extensão pgvector, que permite armazenar e comparar vetores diretamente no PostgreSQL."

### Pontos-chave para mencionar:
- RAG combina busca por similaridade com geração de texto por IA.
- A base de conhecimento é um arquivo Markdown curado manualmente sobre turismo em Maceió.
- O modelo de embeddings é o Google Gemini (`gemini-embedding-001`).
- O modelo que gera a resposta final é o Google Gemini (`gemini-3.5-flash`).

---

## Encerramento (~1 minuto)

> "Com esse projeto, consegui aplicar na prática os conceitos dos dois cursos: o Streamlit para criar uma interface interativa e o RAG para fazer buscas inteligentes com IA. O sistema é funcional e demonstra como essas tecnologias se complementam — o Streamlit cuida da experiência do usuário e o RAG cuida da inteligência por trás das respostas."

---

## Dicas Práticas para o Dia da Apresentação

- **Teste tudo antes:** Rode `streamlit run src/app.py` e faça uma busca de teste para garantir que tudo está funcionando.
- **Tenha uma pergunta preparada:** Use *"Qual a melhor praia para ir com crianças?"* — é simples e gera bons resultados.
- **Não se preocupe em decorar termos técnicos:** Use "vetor" ao invés de "embedding", "busca por parecido" ao invés de "similaridade de cosseno". O importante é mostrar que funciona.
- **Se der erro ao vivo:** Explique que depende de conexão com APIs externas (Supabase e Google Gemini) e mostre um print ou screenshot como backup.

---

## Comandos Rápidos (cola)

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar a ingestão de dados (só precisa fazer 1 vez)
python src/ingest.py

# Iniciar a interface
streamlit run src/app.py
```
