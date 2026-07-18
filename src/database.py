import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
if SUPABASE_URL:
    # Sanitiza a URL removendo caminhos adicionados incorretamente como /rest/v1/
    SUPABASE_URL = SUPABASE_URL.replace("/rest/v1/", "").strip("/")

# Preferência por service_role_key para operações de escrita/ingestão que possam contornar RLS
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")

def get_supabase_client() -> Client:
    """
    Inicializa e retorna o cliente do Supabase.
    """
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Configurações do Supabase ausentes no ambiente. "
            "Certifique-se de configurar SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY/SUPABASE_KEY no arquivo .env."
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)
