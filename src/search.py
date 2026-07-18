import os
import sys
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from database import get_supabase_client

# Carregar variáveis de ambiente
load_dotenv()

# Inicializar embeddings (mesmo modelo usado na ingestão)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("A variável GEMINI_API_KEY deve estar configurada no arquivo .env.")

embeddings_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GEMINI_API_KEY,
    output_dimensionality=768
)

def search_similar_documents(
    query: str, 
    threshold: float = 0.3, 
    limit: int = 15
) -> List[Dict[str, Any]]:
    """
    Gera o embedding para a query e faz a busca semântica no Supabase usando a RPC match_documents.
    """
    # 1. Gerar o vetor para a query
    try:
        query_vector = embeddings_model.embed_query(query)
    except Exception as e:
        print(f"[!] Erro ao gerar embedding da query: {e}")
        return []

    # 2. Consultar o Supabase via RPC
    try:
        supabase = get_supabase_client()
        response = supabase.rpc(
            "match_documents",
            {
                "query_embedding": query_vector,
                "match_threshold": threshold,
                "match_count": limit
            }
        ).execute()
        return response.data if response.data else []
    except Exception as e:
        print(f"[!] Erro ao buscar documentos no Supabase: {e}")
        return []

def filter_results(
    documents: List[Dict[str, Any]],
    perfil: Optional[str] = None,
    preco: Optional[str] = None,
    categoria: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Filtra os resultados recuperados em memória com base nos critérios do usuário.
    """
    filtered = []
    for doc in documents:
        metadata = doc.get("metadata", {})
        
        # Filtro de Perfil de Público
        if perfil:
            publico_list = metadata.get("publico", [])
            # Compara sem diferenciar maiúsculas/minúsculas
            if not any(perfil.lower() in p.lower() for p in publico_list):
                continue
                
        # Filtro de Faixa de Preço
        if preco:
            preco_list = metadata.get("preco", [])
            if not any(preco.lower() in pr.lower() for pr in preco_list):
                continue
                
        # Filtro de Categoria
        if categoria:
            cat_str = metadata.get("categoria", "")
            subcat_str = metadata.get("subcategoria", "")
            if (categoria.lower() not in cat_str.lower()) and (categoria.lower() not in subcat_str.lower()):
                continue
                
        filtered.append(doc)
    return filtered

def generate_concierge_recommendations(
    query: str,
    perfil: Optional[str] = None,
    preco: Optional[str] = None,
    categoria: Optional[str] = None,
    threshold: float = 0.25,
    limit: int = 15
) -> str:
    """
    Orquestra a busca semântica, aplica os filtros de preferências do usuário e
    chama o LLM Gemini para gerar a recomendação final de concierge.
    """
    # 1. Recuperar documentos semelhantes via busca vetorial
    raw_docs = search_similar_documents(query, threshold=threshold, limit=limit)
    
    # 2. Aplicar filtros em memória
    filtered_docs = filter_results(raw_docs, perfil=perfil, preco=preco, categoria=categoria)
    
    # 3. Preparar o contexto para a IA
    used_fallback = False
    if not filtered_docs:
        # Se os filtros forem muito restritivos e zerarem os resultados,
        # usamos os resultados brutos da busca semântica como fallback e avisamos o LLM
        filtered_docs = raw_docs[:5]
        used_fallback = True
        
    context_parts = []
    for doc in filtered_docs:
        meta = doc.get("metadata", {})
        similarity = doc.get("similarity", 0.0)
        context_parts.append(
            f"--- ATRAÇÃO: {meta.get('nome')} (Similaridade: {similarity:.2f}) ---\n"
            f"Categoria: {meta.get('categoria')} ({meta.get('subcategoria')})\n"
            f"Localização: {meta.get('localizacao')}\n"
            f"Avaliação: {meta.get('avaliacao')}/5\n"
            f"Faixa de Preço: {', '.join(meta.get('preco', []))}\n"
            f"Público: {', '.join(meta.get('publico', []))}\n"
            f"Preços/Info: {meta.get('info_precos')}\n"
            f"Descrição: {meta.get('descricao')}\n"
        )
    
    context_text = "\n".join(context_parts)
    
    # 4. Formular o Prompt do Concierge
    perfil_str = perfil if perfil else "Qualquer perfil"
    preco_str = preco if preco else "Qualquer orçamento"
    cat_str = categoria if categoria else "Qualquer categoria"
    
    system_prompt = (
        "Você é um Concierge Turístico Inteligente especialista em Maceió e Alagoas.\n"
        "Seu objetivo é sugerir roteiros, passeios, gastronomia e lazer de forma acolhedora, vibrante e precisa.\n\n"
        "Diretrizes:\n"
        "1. Baseie-se APENAS nas informações fornecidas no contexto abaixo.\n"
        "2. Seja empático e use o tom típico alagoano (caloroso, alegre).\n"
        "3. Indique as atrações pelos nomes exatos fornecidos no contexto.\n"
        "4. Destaque preços, localização e avaliações de forma clara.\n"
        "5. Se o contexto de fallback foi utilizado (sem correspondência exata de filtros), explique educadamente "
        "que adaptou as opções para trazer as melhores alternativas próximas.\n"
    )
    
    user_prompt = f"""
Preferências do Viajante:
- Perfil: {perfil_str}
- Faixa de Preço/Renda: {preco_str}
- Interesse Principal: {cat_str}

Pergunta do Usuário: "{query}"

Contexto das Atrações Recuperadas no Banco de Dados:
{context_text if context_text else 'Nenhuma atração encontrada na base de conhecimento.'}

{"AVISO: O contexto acima é de fallback (busca geral) porque nenhuma atração atendeu 100% aos filtros de perfil/preço." if used_fallback and context_text else ""}

Por favor, gere a resposta estruturada do concierge, indicando os locais ideais, por que eles combinam com o perfil e quanto devem gastar.
"""

    # 5. Chamar o LLM Gemini
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.3
        )
        messages = [
            ("system", system_prompt),
            ("user", user_prompt)
        ]
        response = llm.invoke(messages)
        content = response.content
        
        # Tratar retorno caso seja uma lista de blocos de conteúdo (comum em versões recentes do SDK do Gemini)
        if isinstance(content, list):
            text_parts = []
            for block in content:
                if isinstance(block, str):
                    text_parts.append(block)
                elif isinstance(block, dict):
                    if block.get("type") == "text":
                        text_parts.append(block.get("text", ""))
                elif hasattr(block, "text"):
                    text_parts.append(getattr(block, "text", ""))
            return "".join(text_parts).strip()
            
        return str(content).strip()
    except Exception as e:
        return f"Desculpe, ocorreu um erro ao contatar o Concierge Inteligente: {e}"

if __name__ == "__main__":
    # Teste rápido do RAG no terminal
    test_query = "Quero comer um bom chiclete de camarão ou frutos do mar em um lugar romântico"
    print(f"[*] Testando busca e geração para a query: '{test_query}'...")
    recommendation = generate_concierge_recommendations(
        query=test_query,
        perfil="Casais",
        preco="Premium"
    )
    print("\n--- RESPOSTA DO CONCIERGE ---")
    print(recommendation)
