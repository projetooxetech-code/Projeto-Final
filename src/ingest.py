import os
import sys
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from database import get_supabase_client
from parser import parse_markdown

# Carregar variáveis de ambiente
load_dotenv()

def ingest_data(file_path: str):
    """
    Carrega o arquivo Markdown, faz o parsing, gera embeddings com a API do Gemini (Google)
    e insere os registros na tabela 'document_chunks' do Supabase.
    """
    print(f"[*] Iniciando Ingestão dos dados a partir de: {file_path}")
    
    # 1. Parsing do Markdown
    try:
        items = parse_markdown(file_path)
        print(f"[+] Parser executado com sucesso. Encontrados {len(items)} locais.")
    except Exception as e:
        print(f"[!] Erro no parsing do arquivo: {e}")
        sys.exit(1)
        
    # 2. Inicializar Gerador de Embeddings da Google Gemini
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        print("[!] Erro: A variável GEMINI_API_KEY não está configurada no arquivo .env.")
        sys.exit(1)
        
    print("[*] Inicializando modelo de embeddings gemini-embedding-001 do Google...")
    try:
        embeddings_model = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001",
            google_api_key=gemini_key,
            output_dimensionality=768
        )
    except Exception as e:
        print(f"[!] Erro ao inicializar GoogleGenerativeAIEmbeddings: {e}")
        sys.exit(1)
    
    # Extrair os textos consolidados para gerar embeddings em lote
    texts = [item["content"] for item in items]
    
    print(f"[*] Gerando embeddings para {len(texts)} chunks com gemini-embedding-001...")
    try:
        embeddings = embeddings_model.embed_documents(texts)
        print("[+] Embeddings gerados com sucesso.")
        if embeddings and len(embeddings) > 0:
            print(f"[+] Dimensão do vetor gerado: {len(embeddings[0])} (Esperado: 768)")
    except Exception as e:
        print(f"[!] Erro ao gerar embeddings no Google Gemini: {e}")
        sys.exit(1)
        
    # 3. Inicializar Conexão com Supabase
    try:
        supabase = get_supabase_client()
        print("[+] Conexão com o Supabase estabelecida.")
    except Exception as e:
        print(f"[!] Erro de conexão com o Supabase: {e}")
        sys.exit(1)
        
    # 4. Limpar dados antigos
    print("[*] Limpando registros antigos na tabela 'document_chunks'...")
    try:
        # Deleta todos os registros que não possuem o UUID nulo (ou seja, todos)
        supabase.table("document_chunks") \
                .delete() \
                .neq("id", "00000000-0000-0000-0000-000000000000") \
                .execute()
        print("[+] Tabela limpa com sucesso.")
    except Exception as e:
        print(f"[!] Aviso ao limpar tabela: {e}")
        
    # 5. Inserir dados no Supabase
    print("[*] Preparando dados para inserção...")
    records = []
    for item, embedding in zip(items, embeddings):
        # Separar o 'content' dos outros metadados para não duplicar dados
        metadata = {k: v for k, v in item.items() if k != "content"}
        
        records.append({
            "content": item["content"],
            "metadata": metadata,
            "embedding": embedding
        })
        
    print(f"[*] Inserindo {len(records)} registros no Supabase...")
    try:
        # Inserção em lotes de 10 registros
        batch_size = 10
        for i in range(0, len(records), batch_size):
            batch = records[i:i+batch_size]
            supabase.table("document_chunks").insert(batch).execute()
            print(f"[+] Inseridos registros {i+1} a {min(i+batch_size, len(records))}...")
        print("[+++] Processo de ingestão concluído com sucesso com embeddings do Google Gemini!")
    except Exception as e:
        print(f"[!] Erro ao inserir dados no Supabase: {e}")
        sys.exit(1)

if __name__ == "__main__":
    markdown_file = "documentos/base_maceio.md"
    ingest_data(markdown_file)
