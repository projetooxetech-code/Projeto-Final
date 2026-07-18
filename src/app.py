import streamlit as st
import os
from dotenv import load_dotenv
from search import generate_concierge_recommendations, search_similar_documents, filter_results

# Carregar variáveis de ambiente
load_dotenv()

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Concierge Turístico - Maceió/Alagoas",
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
        padding: 2.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    
    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .hero-subtitle {
        font-size: 1.2rem;
        color: #ccfbf1;
        margin-top: 0.5rem;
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
    
    /* Ajustes finais da resposta do Concierge */
    .concierge-response {
        background-color: #1e293b;
        border-left: 5px solid #0d9488;
        padding: 1.5rem;
        border-radius: 0 16px 16px 0;
        margin-top: 1.5rem;
        line-height: 1.6;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- HEADER / BANNER ---
st.markdown(
    """
    <div class="hero-container">
        <h1 class="hero-title">🌴 Concierge Turístico Inteligente</h1>
        <p class="hero-subtitle">Descubra os melhores passeios, praias, gastronomia e cultura de Maceió & Alagoas</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- SIDEBAR - CONFIGURAÇÃO DE FILTROS ---
st.sidebar.markdown("## 🔍 Filtros de Preferências")
st.sidebar.write("Personalize suas recomendações turísticas preenchendo seu perfil:")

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
perfil_selecionado = st.sidebar.selectbox("👨‍👩‍👧‍👦 Perfil do Viajante", perfil_opcoes)
perfil_filter = None if perfil_selecionado == "Qualquer Perfil" else perfil_selecionado

# Filtro de Faixa de Preço
preco_opcoes = ["Qualquer Orçamento", "Econômico", "Moderado", "Premium"]
preco_selecionado = st.sidebar.selectbox("💰 Orçamento / Faixa de Renda", preco_opcoes)
preco_filter = None if preco_selecionado == "Qualquer Orçamento" else preco_selecionado

# Filtro de Categoria
categoria_opcoes = [
    "Todas as Categorias", 
    "Praias e Passeios", 
    "Gastronomia", 
    "Bares e Vida Noturna", 
    "Pontos Turísticos e Cultura"
]
categoria_selecionada = st.sidebar.selectbox("🎯 Interesse Principal", categoria_opcoes)
categoria_filter = None if categoria_selecionada == "Todas as Categorias" else categoria_selecionada

# Ajuste fino de Similaridade Vetorial
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Parâmetros Técnicos (RAG)")
threshold_value = st.sidebar.slider("Limiar de Similaridade (Threshold)", min_value=0.1, max_value=0.9, value=0.25, step=0.05)
limit_value = st.sidebar.slider("Nº máximo de Chunks recuperados", min_value=3, max_value=20, value=12, step=1)

# Mensagem informativa no sidebar
st.sidebar.markdown("---")
st.sidebar.info(
    "💡 **Como funciona:** O sistema utiliza buscas vetoriais no Supabase (pgvector) baseadas nos seus filtros de preferência. "
    "Em seguida, a IA do Google Gemini (gemini-3.5-flash) analisa as melhores opções correspondentes para formular uma recomendação sob medida."
)

# --- CORPO PRINCIPAL ---
col_main, col_raw = st.columns([3, 2])

with col_main:
    st.markdown("### 🤖 O que você quer fazer hoje?")
    
    # Pergunta livre do usuário
    user_query = st.text_input(
        "Digite sua dúvida ou desejo de passeio (ex: 'Onde posso comer carne de sol?' ou 'Qual a melhor praia rasa?'):",
        placeholder="Procuro uma atividade tranquila de fim de tarde..."
    )
    
    buscar_click = st.button("✨ Receber Recomendações")

    if buscar_click or user_query:
        if not user_query.strip():
            st.warning("Por favor, digite alguma pergunta ou palavra-chave para iniciarmos!")
        else:
            with st.spinner("Consultando guia de turismo local e formulando sua resposta..."):
                # Executar RAG com os parâmetros informados
                resposta = generate_concierge_recommendations(
                    query=user_query,
                    perfil=perfil_filter,
                    preco=preco_filter,
                    categoria=categoria_filter,
                    threshold=threshold_value,
                    limit=limit_value
                )
                
                # Tratar e sanitizar a resposta contra assinaturas e estruturas brutas (defesa em profundidade)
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
                
                resposta_limpa = sanitize_output(resposta)
                
                # Exibir a resposta estruturada do RAG
                st.markdown("### 🤵 Recomendação do Concierge")
                st.markdown(
                    f'<div class="concierge-response">{resposta_limpa}</div>', 
                    unsafe_allow_html=True
                )

# --- EXIBIÇÃO DA ENGENHARIA DO VETOR (PIPELINE RAG VISUAL) ---
with col_raw:
    st.markdown("### 📊 Chunks Recuperados (pgvector)")
    st.write("Abaixo estão os dados reais retornados da tabela `document_chunks` no Supabase antes do processamento do LLM:")
    
    if user_query.strip():
        # Recuperar os chunks semânticos
        raw_docs = search_similar_documents(user_query, threshold=threshold_value, limit=limit_value)
        filtered_docs = filter_results(raw_docs, perfil=perfil_filter, preco=preco_filter, categoria=categoria_filter)
        
        if not raw_docs:
            st.warning("Nenhum item localizado no banco para essa pesquisa/threshold.")
        else:
            st.write(f"**Total de Chunks Semelhantes:** {len(raw_docs)}")
            st.write(f"**Chunks Filtrados por Perfil/Preço/Categoria:** {len(filtered_docs)}")
            
            # Exibir cards detalhados para cada atração recuperada
            for doc in (filtered_docs if filtered_docs else raw_docs[:5]):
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
        st.info("Insira uma pesquisa para visualizar o fluxo vetorial em tempo real.")
