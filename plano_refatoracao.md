# Plano de Refatoração: Concierge Turístico Inteligente 🚀

Este plano detalha propostas de melhoria de arquitetura, interface e segurança a serem implementadas e validadas nas próximas etapas do projeto, focando em tornar a aplicação pronta para produção e ocultar complexidades técnicas do usuário final.

---

## 1. Melhorias de Interface e Experiência do Usuário (UI/UX)

- **Interface de Chat Conversacional (Chatbot)**:
  - Substituir o formulário estático e caixa de pergunta única pela API nativa de chat do Streamlit (`st.chat_message` e `st.chat_input`).
  - Manter o histórico da conversa na sessão (`st.session_state`) para permitir perguntas de acompanhamento (ex: *"Gostei da primeira opção, tem algum outro prato regional lá?"*).
  
- **Organização em Abas (Tabs)**:
  - Criar duas abas principais na interface:
    - **Aba 1: 🤵 Concierge**: Interface limpa e humanizada contendo apenas o chat e os filtros básicos de perfil na barra lateral. Oculta todos os detalhes técnicos.
    - **Aba 2: 🛠️ Painel de Engenharia (RAG)**: Espaço dedicado para professores e avaliadores analisarem em tempo real os chunks recuperados, scores de similaridade, tempo de latência e prompts de sistema enviados.

- **Visualização de Cartões Ricos**:
  - Exibir as recomendações finais do concierge como cards visuais elegantes contendo links diretos para mapas, botões de ação e estrelas douradas de avaliação (`⭐`), reduzindo a quantidade de texto puro.

---

## 2. Refinamento da Arquitetura e Engenharia de RAG

- **Histórico de Mensagens no RAG**:
  - Implementar memória de conversa (`ConversationBufferMemory` ou similar) no motor de busca (`src/search.py`) para que o Gemini entenda referências a mensagens anteriores.
  
- **Prompting Avançado com Templates**:
  - Migrar os prompts de texto concatenados manualmente para `ChatPromptTemplate` do LangChain, facilitando a manutenção e testes A/B de prompts.

- **Re-ranking de Resultados**:
  - Integrar um modelo de re-ranking (como Cohere ou heurísticas customizadas baseadas na avaliação das atrações) para reordenar os top-15 chunks recuperados pelo banco de dados antes de enviá-los ao LLM.

---

## 3. Banco de Dados e Ingestão de Dados

- **Ingestão via Painel Administrativo**:
  - Criar um botão "Sincronizar Base de Dados" na interface Streamlit, permitindo que administradores atualizem o arquivo `base_maceio.md` na pasta e cliquem para reprocessar e reenviar os vetores ao Supabase, eliminando a necessidade de rodar scripts via terminal.

- **Pesquisa Híbrida (Hybrid Search)**:
  - Evoluir a RPC `match_documents` para combinar pesquisa semântica por pgvector com pesquisa textual clássica (BM25 / Full-Text Search do PostgreSQL) para melhorar a precisão em termos exatos (nomes de pratos ou locais específicos).
