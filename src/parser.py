import re
from pathlib import Path
from typing import List, Dict, Any

def parse_markdown(file_path: str) -> List[Dict[str, Any]]:
    """
    Realiza o parsing estruturado do arquivo base_maceio.md.
    
    Retorna uma lista de dicionários contendo os metadados de cada local
    e a string consolidada (content) para geração de embeddings.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    items = []
    current_category = ""
    current_subcategory = ""
    current_item = None
    
    # Expressões regulares para captura de cabeçalhos e campos
    category_regex = re.compile(r"^##\s+CATEGORIA\s+\d+:\s*(.*)$", re.IGNORECASE)
    subcategory_regex = re.compile(r"^###\s+subcategoria:\s*(.*)$", re.IGNORECASE)
    item_regex = re.compile(r"^####\s+(.*)$")
    
    field_regex = re.compile(r"^-\s+\*\*(.*?):\*\*\s*(.*)$")
    
    # Auxiliar para limpar listas no formato [Valor 1] [Valor 2]
    def parse_brackets(text: str) -> List[str]:
        return [val.strip("[] ") for val in re.findall(r"\[.*?\]", text)]
        
    for line in lines:
        line_str = line.strip()
        if not line_str:
            continue
            
        # 1. Identificar Categoria
        cat_match = category_regex.match(line_str)
        if cat_match:
            current_category = cat_match.group(1).strip()
            continue
            
        # 2. Identificar Subcategoria
        subcat_match = subcategory_regex.match(line_str)
        if subcat_match:
            current_subcategory = subcat_match.group(1).strip()
            continue
            
        # 3. Identificar Início de um Novo Local/Item
        item_match = item_regex.match(line_str)
        if item_match:
            # Se já existia um item anterior sendo processado, salva-o
            if current_item:
                items.append(current_item)
                
            item_name = item_match.group(1).strip()
            current_item = {
                "nome": item_name,
                "categoria": current_category,
                "subcategoria": current_subcategory,
                "localizacao": "",
                "avaliacao": 0.0,
                "preco": [],
                "publico": [],
                "info_precos": "",
                "descricao": ""
            }
            continue
            
        # 4. Preencher os campos do item atual
        if current_item:
            field_match = field_regex.match(line_str)
            if field_match:
                field_name = field_match.group(1).strip()
                field_value = field_match.group(2).strip()
                
                if "Localização" in field_name:
                    current_item["localizacao"] = field_value
                elif "Avaliação" in field_name:
                    # Extrai a nota como float, ex: "4.7/5" -> 4.7
                    try:
                        val = field_value.split("/")[0]
                        current_item["avaliacao"] = float(val)
                    except ValueError:
                        current_item["avaliacao"] = 0.0
                elif "Faixa de Preço" in field_name:
                    current_item["preco"] = parse_brackets(field_value)
                elif "Perfil de Público" in field_name:
                    current_item["publico"] = parse_brackets(field_value)
                elif "Informações" in field_name:
                    current_item["info_precos"] = field_value
                elif "Descrição" in field_name:
                    current_item["descricao"] = field_value
                    
    # Adicionar o último item após sair do loop
    if current_item:
        items.append(current_item)
        
    # Gerar a string consolidada 'content' para busca semântica em cada item
    for item in items:
        precos_str = ", ".join(item["preco"])
        publicos_str = ", ".join(item["publico"])
        
        content = (
            f"Nome do Local: {item['nome']}\n"
            f"Categoria: {item['categoria']} - {item['subcategoria']}\n"
            f"Localização: {item['localizacao']}\n"
            f"Avaliação: {item['avaliacao']}/5.0\n"
            f"Faixa de Preço: {precos_str}\n"
            f"Perfil de Público: {publicos_str}\n"
            f"Preços e Informações: {item['info_precos']}\n"
            f"Descrição: {item['descricao']}"
        )
        item["content"] = content
        
    return items

if __name__ == "__main__":
    # Teste rápido local do parser
    import json
    try:
        parsed_data = parse_markdown("documentos/base_maceio.md")
        print(f"Total de itens parseados: {len(parsed_data)}")
        print("\nExemplo do primeiro item parseado:")
        print(json.dumps(parsed_data[0], indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Erro ao executar parser: {e}")
