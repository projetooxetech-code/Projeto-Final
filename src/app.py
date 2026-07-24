import streamlit as st
import os
from typing import Any
from dotenv import load_dotenv
from search import generate_concierge_recommendations, search_similar_documents, filter_results

# Carregar variáveis de ambiente
load_dotenv()

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Guia Tur MCZ — Turismo Inteligente em Maceió",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injetar CSS customizado para estética premium (Glassmorphism, gradientes e fontes modernas)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    /* Alterar fonte global */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif;
        background-color: #0f172a; /* Slate 900 */
        color: #f8fafc;
    }
    
    /* Top Banner / Header com gradiente tropical */
    .hero-container {
        background: linear-gradient(135deg, #0284c7 0%, #0d9488 50%, #0f766e 100%);
        padding: 2rem 2.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    
    .hero-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .hero-subtitle {
        font-size: 1.1rem;
        color: #ccfbf1;
        margin-top: 0.4rem;
        font-weight: 300;
    }
    
    /* Estilização da Barra Lateral */
    [data-testid="stSidebar"] {
        background-color: #1e293b; /* Slate 800 */
        border-right: 1px solid #334155;
    }
    
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #38bdf8; /* Sky 400 */
        font-weight: 600;
    }
    
    /* Estilização de botões */
    .stButton>button {
        background: linear-gradient(90deg, #0ea5e9 0%, #0d9488 100%);
        color: white;
        border: none;
        padding: 0.6rem 2rem;
        border-radius: 12px;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(14, 165, 233, 0.2);
        width: 100%;
    }
    
    .stButton>button:hover {
        background: linear-gradient(90deg, #38bdf8 0%, #14b8a6 100%);
        box-shadow: 0 6px 20px rgba(14, 165, 233, 0.4);
        transform: translateY(-2px);
        color: white;
    }
    
    /* Cards de Glassmorphism para os resultados */
    .card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.2rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    
    .card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.3);
    }
    
    .card-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #38bdf8;
        margin-bottom: 0.5rem;
    }
    
    .badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        font-size: 0.8rem;
        font-weight: 600;
        border-radius: 20px;
        margin-right: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    .badge-price {
        background-color: #059669; /* Verde */
        color: #ecfdf5;
    }
    
    .badge-public {
        background-color: #7c3aed; /* Roxo */
        color: #f5f3ff;
    }
    
    .badge-location {
        background-color: #0284c7; /* Azul */
        color: #f0f9ff;
    }
    
    .badge-rating {
        background-color: #d97706; /* Laranja */
        color: #fffbeb;
    }
    
    /* Resposta do Concierge */
    .concierge-response {
        background-color: #1e293b;
        border-left: 5px solid #0d9488;
        padding: 1.5rem;
        border-radius: 0 16px 16px 0;
        margin-top: 1rem;
        line-height: 1.7;
        font-size: 1rem;
    }
    
    /* Caixa de boas-vindas */
    .welcome-box {
        background: rgba(30, 41, 59, 0.5);
        border: 1px dashed rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        color: #94a3b8;
        margin-top: 1rem;
    }
    
    .welcome-box h3 {
        color: #38bdf8;
        margin-bottom: 0.5rem;
    }
    
    /* Estilo das Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px 12px 0 0;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
    }
    
    /* Painel RAG - header explicativo */
    .rag-header {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin-bottom: 1.2rem;
        font-size: 0.95rem;
        color: #94a3b8;
        line-height: 1.6;
    }
    
    .rag-header strong {
        color: #38bdf8;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- HEADER / BANNER ---
st.markdown(
    """
    <div class="hero-container">
        <h1 class="hero-title">🌴 Guia Tur MCZ</h1>
        <p class="hero-subtitle">Seu guia turístico inteligente para Maceió e Alagoas</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- SIDEBAR - CONFIGURAÇÃO DE FILTROS ---
st.sidebar.markdown("## 🔍 Suas Preferências")
st.sidebar.write("Conte um pouco sobre você para receber dicas personalizadas:")

# Filtro de Perfil de Público
perfil_opcoes = [
    "Qualquer Perfil", 
    "Famílias com crianças", 
    "Jovens", 
    "Jovens e Vida Noturna", 
    "Casais", 
    "Idosos e Acessibilidade", 
    "Surfistas", 
    "Aventureiros"
]
perfil_selecionado = st.sidebar.selectbox("👨‍👩‍👧‍👦 Quem vai viajar?", perfil_opcoes)
perfil_filter = None if perfil_selecionado == "Qualquer Perfil" else perfil_selecionado

# Filtro de Faixa de Preço
preco_opcoes = ["Qualquer Orçamento", "Econômico", "Moderado", "Premium"]
preco_selecionado = st.sidebar.selectbox("💰 Qual seu orçamento?", preco_opcoes)
preco_filter = None if preco_selecionado == "Qualquer Orçamento" else preco_selecionado

# Filtro de Categoria
categoria_opcoes = [
    "Todas as Categorias", 
    "Praias e Passeios", 
    "Gastronomia", 
    "Bares e Vida Noturna", 
    "Pontos Turísticos e Cultura"
]
categoria_selecionada = st.sidebar.selectbox("🎯 O que te interessa?", categoria_opcoes)
categoria_filter = None if categoria_selecionada == "Todas as Categorias" else categoria_selecionada

# Parâmetros técnicos (RAG) — em expander para ficar mais limpo
st.sidebar.markdown("---")
with st.sidebar.expander("⚙️ Parâmetros Técnicos (RAG)", expanded=False):
    threshold_value = st.slider("Limiar de Similaridade", min_value=0.1, max_value=0.9, value=0.25, step=0.05)
    limit_value = st.slider("Nº máximo de Chunks", min_value=3, max_value=20, value=12, step=1)
    st.caption("Ajuste fino para a busca vetorial no banco de dados.")

# Informação sobre o projeto
st.sidebar.markdown("---")
st.sidebar.info(
    "🌴 **Guia Tur MCZ** utiliza busca vetorial (Supabase + pgvector) "
    "e IA generativa (Google Gemini) para criar recomendações turísticas "
    "personalizadas sobre Maceió e Alagoas."
)

# --- CORPO PRINCIPAL COM ABAS ---
tab_concierge, tab_rag = st.tabs(["🤵 Concierge", "🛠️ Painel RAG"])

# Campo de pergunta (fora das abas para ser compartilhado)
user_query = st.sidebar.text_input(
    "💬 Faça sua pergunta:",
    placeholder="Ex: Onde posso comer frutos do mar?",
    label_visibility="visible"
)
buscar_click = st.sidebar.button("✨ Buscar Recomendações")

# Inicializar variáveis de estado para compartilhar entre abas
if "ultima_resposta" not in st.session_state:
    st.session_state.ultima_resposta = None
if "ultimos_raw_docs" not in st.session_state:
    st.session_state.ultimos_raw_docs = []
if "ultimos_filtered_docs" not in st.session_state:
    st.session_state.ultimos_filtered_docs = []
if "ultima_query" not in st.session_state:
    st.session_state.ultima_query = ""

# --- Processar busca quando solicitado ---
if buscar_click or (user_query and user_query != st.session_state.ultima_query):
    if not user_query.strip():
        st.sidebar.warning("Digite uma pergunta para começar!")
    else:
        with st.spinner("🔍 Consultando o guia de turismo e preparando sua resposta..."):
            # Executar RAG com os parâmetros informados
            resposta = generate_concierge_recommendations(
                query=user_query,
                perfil=perfil_filter,
                preco=preco_filter,
                categoria=categoria_filter,
                threshold=threshold_value,
                limit=limit_value
            )
            
            # Recuperar chunks para o Painel RAG
            raw_docs = search_similar_documents(user_query, threshold=threshold_value, limit=limit_value)
            filtered_docs = filter_results(raw_docs, perfil=perfil_filter, preco=preco_filter, categoria=categoria_filter)
            
            # Sanitizar a resposta
            def sanitize_output(resp: Any) -> str:
                if not resp:
                    return ""
                if isinstance(resp, list):
                    parts = []
                    for block in resp:
                        if isinstance(block, dict) and "text" in block:
                            parts.append(block["text"])
                        elif hasattr(block, "text"):
                            parts.append(getattr(block, "text", ""))
                        else:
                            parts.append(str(block))
                    return "".join(parts).strip()
                elif isinstance(resp, str):
                    resp_str = resp.strip()
                    # Se veio como string contendo representação literal de lista "[{'type': 'text', ...}]"
                    if resp_str.startswith("[{") and resp_str.endswith("}]"):
                        try:
                            import ast
                            parsed = ast.literal_eval(resp_str)
                            if isinstance(parsed, list):
                                return sanitize_output(parsed)
                        except Exception:
                            pass
                    return resp_str
                return str(resp).strip()
            
            # Salvar no estado da sessão
            st.session_state.ultima_resposta = sanitize_output(resposta)
            st.session_state.ultimos_raw_docs = raw_docs
            st.session_state.ultimos_filtered_docs = filtered_docs
            st.session_state.ultima_query = user_query

# --- ABA 1: CONCIERGE (interface limpa para o usuário) ---
with tab_concierge:
    if st.session_state.ultima_resposta:
        st.markdown("### 🤵 Recomendação do Guia")
        st.markdown(
            f'<div class="concierge-response">{st.session_state.ultima_resposta}</div>', 
            unsafe_allow_html=True
        )
    else:
        # Mensagem de boas-vindas
        st.markdown(
            """
            <div class="welcome-box">
                <h3>👋 Bem-vindo ao Guia Tur MCZ!</h3>
                <p>Preencha suas preferências na barra lateral e faça uma pergunta para receber recomendações personalizadas sobre Maceió e Alagoas.</p>
                <p style="margin-top: 1rem; font-size: 0.9rem;">
                    💡 <strong>Exemplos de perguntas:</strong><br>
                    "Qual a melhor praia para ir com crianças?"<br>
                    "Onde comer uma boa carne de sol?"<br>
                    "O que fazer à noite em Maceió?"
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

# --- ABA 2: PAINEL RAG (para professores/avaliadores) ---
with tab_rag:
    st.markdown(
        """
        <div class="rag-header">
            <strong>Como funciona este painel:</strong> Quando você faz uma pergunta, o sistema transforma 
            o texto em um vetor numérico (embedding) e busca os itens mais parecidos no banco de dados usando 
            similaridade de cosseno. Abaixo estão os resultados brutos dessa busca, antes de serem enviados 
            para a IA formular a resposta final.
        </div>
        """,
        unsafe_allow_html=True
    )
    
    raw_docs = st.session_state.ultimos_raw_docs
    filtered_docs = st.session_state.ultimos_filtered_docs
    
    if raw_docs:
        # Métricas resumidas
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📦 Chunks Recuperados", len(raw_docs))
        with col2:
            st.metric("🎯 Após Filtros", len(filtered_docs))
        with col3:
            if raw_docs:
                melhor_score = max(doc.get("similarity", 0) for doc in raw_docs)
                st.metric("⭐ Melhor Score", f"{melhor_score:.4f}")
        
        st.markdown("---")
        st.markdown("### 📊 Detalhes dos Chunks Recuperados")
        
        # Mostrar filtrados primeiro; se vazio, mostrar os brutos
        docs_para_exibir = filtered_docs if filtered_docs else raw_docs[:5]
        
        for doc in docs_para_exibir:
            meta = doc.get("metadata", {})
            similarity = doc.get("similarity", 0.0)
            
            # Formatação das badges
            precos = ", ".join(meta.get("preco", []))
            publicos = ", ".join(meta.get("publico", []))
            
            st.markdown(
                f"""
                <div class="card">
                    <div class="card-title">📍 {meta.get('nome')}</div>
                    <span class="badge badge-rating">⭐ {meta.get('avaliacao')}/5</span>
                    <span class="badge badge-price">💰 {precos}</span>
                    <span class="badge badge-public">👥 {publicos}</span>
                    <span class="badge badge-location">🗺️ {meta.get('localizacao')}</span>
                    <div style="font-size:0.9rem; color:#94a3b8; margin-top:0.5rem;">
                        <strong>Score de Similaridade:</strong> <code>{similarity:.4f}</code>
                    </div>
                    <p style="font-size:0.95rem; margin-top:0.5rem; color:#cbd5e1;">{meta.get('descricao')}</p>
                </div>
                """, 
                unsafe_allow_html=True
            )
    else:
        st.info("👈 Faça uma pergunta na barra lateral para ver os dados da busca vetorial aqui.")
