import requests
import re
import os
import sqlite3

URL_EVENTOS_IF= "https://eventos.ifgoiano.edu.br/integra2025/"
ARQUIVO_ONLINE_TXT = "pagina_eventos.txt"
ARQUIVO_FALLBACK_TXT = "pagina.txt"
PASTA_DOWNLOAD = "download"
BANCO_DE_DADOS = "event.db"
URL_BASE = "https://eventos.ifgoiano.edu.br"

def obter_conteudo_html():
    """
    Tenta baixar o HTML do site. Se falhar, usa o arquivo de fallback local.
    """
    print(f"--- Tarefa 002: Tentando baixar o código-fonte de {URL_EVENTOS_IF} ---")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(URL_EVENTOS_IF, headers=headers, timeout=10)
        response.raise_for_status()
        html = response.text
        with open(ARQUIVO_ONLINE_TXT, "w", encoding="utf-8") as file:
            file.write(html)
        print(f"Download bem-sucedido. Conteúdo salvo em '{ARQUIVO_ONLINE_TXT}'.")
        return html
    except requests.exceptions.RequestException as e:
        print(f"\nAVISO: Não foi possível acessar o site. Erro: {e}")
        print(f"Usando o arquivo local de fallback: '{ARQUIVO_FALLBACK_TXT}'\n")
        if os.path.exists(ARQUIVO_FALLBACK_TXT):
            with open(ARQUIVO_FALLBACK_TXT, "r", encoding="utf-8") as file:
                return file.read()
        else:
            print(f"ERRO: O arquivo de fallback '{ARQUIVO_FALLBACK_TXT}' não foi encontrado. Não é possível continuar.")
            return None

def extrair_dados_palestrantes(html):
    """
    Usa expressões regulares para extrair os dados dos palestrantes do HTML.
    """
    print("\n--- Tarefa 003: Extraindo dados dos palestrantes com Expressões Regulares ---")
    
    # Padrão para encontrar o bloco de cada palestrante (card + modal)
    padrao_bloco = re.compile(
        r'<div class="col-12 col-lg-3 gy-3 palestrante-item".*?>(.*?)<div class="modal fade"', 
        re.DOTALL
    )
    # Padrão para o conteúdo dentro do modal
    padrao_modal = re.compile(
        r'<div class="modal-header">.*?<h4>(.*?)</h4>.*?<h6>(.*?)</h6>.*?<div class="modal-body">.*?<p>(.*?)</p>',
        re.DOTALL
    )

    cards = padrao_bloco.findall(html)
    modais = padrao_modal.findall(html)
    
    if not cards or not modais or len(cards) != len(modais):
        print("ERRO: Não foi possível encontrar ou parear os dados dos palestrantes. A estrutura do HTML pode ter mudado.")
        return []

    palestrantes = []
    for i, card in enumerate(cards):
        # Extrai a imagem do card
        match_imagem = re.search(r'<img src="([^"]+)"', card)
        
        # Os outros dados vêm do modal correspondente
        dados_modal = modais[i]
        
        if match_imagem:
            url_imagem = match_imagem.group(1)
            # Garante que a URL da imagem seja completa
            if url_imagem.startswith('/'):
                url_imagem = URL_BASE + url_imagem

            palestrante = {
                "nome_completo": dados_modal[0].strip(),
                "local_trabalho": dados_modal[1].strip(),
                "email": dados_modal[2].strip(),
                "url_imagem": url_imagem
            }
            palestrantes.append(palestrante)

    print(f"Foram extraídos dados de {len(palestrantes)} palestrantes.")
    return palestrantes

def baixar_imagens(palestrantes):
    """
    Baixa a imagem de cada palestrante para a pasta de download.
    """
    print("\n--- Tarefa 004: Baixando as imagens dos palestrantes ---")
    if not os.path.exists(PASTA_DOWNLOAD):
        os.makedirs(PASTA_DOWNLOAD)
        print(f"Pasta '{PASTA_DOWNLOAD}' criada.")
        
    for p in palestrantes:
        url = p["url_imagem"]
        nome_arquivo = url.split("/")[-1]
        caminho_arquivo = os.path.join(PASTA_DOWNLOAD, nome_arquivo)
        p["nome_arquivo_imagem"] = nome_arquivo # Adiciona o nome do arquivo ao dicionário
        
        try:
            resposta = requests.get(url, timeout=10)
            resposta.raise_for_status()
            with open(caminho_arquivo, "wb") as file:
                file.write(resposta.content)
            print(f" -> Imagem '{nome_arquivo}' baixada.")
        except requests.exceptions.RequestException as e:
            print(f" -> ERRO ao baixar '{nome_arquivo}': {e}")
            p["nome_arquivo_imagem"] = None # Marca como falha
            
    return palestrantes

def registrar_no_banco(palestrantes):
    """
    Cria o banco de dados SQLite e insere os dados extraídos.
    """
    print(f"\n--- Tarefas 005 e 006: Criando e populando o banco de dados '{BANCO_DE_DADOS}' ---")
    conn = sqlite3.connect(BANCO_DE_DADOS)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS speaker (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(255) NOT NULL,
        work VARCHAR(255) NOT NULL,
        email VARCHAR(255) NOT NULL,
        image VARCHAR(255) NOT NULL
    );
    """)

    # Limpa a tabela para evitar duplicatas em execuções repetidas
    cursor.execute("DELETE FROM speaker;")

    for p in palestrantes:
        if p.get("nome_arquivo_imagem"): # Apenas insere se a imagem foi baixada
            cursor.execute(
                "INSERT INTO speaker (name, work, email, image) VALUES (?, ?, ?, ?)",
                (p["nome_completo"], p["local_trabalho"], p["email"], p["nome_arquivo_imagem"])
            )

    conn.commit()
    conn.close()
    print("Dados registrados na tabela 'speaker' com sucesso!")


# --- Bloco Principal de Execução ---
if __name__ == "__main__":
    conteudo_pagina = obter_conteudo_html()

    if conteudo_pagina:
        lista_palestrantes = extrair_dados_palestrantes(conteudo_pagina)
        
        if lista_palestrantes:
            lista_palestrantes_com_imagens = baixar_imagens(lista_palestrantes)
            registrar_no_banco(lista_palestrantes_com_imagens)
            print("\n✅ Processo de automação concluído com sucesso!")
        else:
            print("\n❌ Processo de automação falhou na extração de dados.")
    else:
        print("\n❌ Processo de automação falhou ao obter o conteúdo HTML.")

    