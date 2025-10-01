# 📌 Projeto de Extração de Dados de Palestrantes – Integra 2025

Este projeto tem como objetivo **automatizar a extração de dados de palestrantes** do site [Integra 2025 - IF Goiano](https://eventos.ifgoiano.edu.br/integra2025/).  

Ele realiza as seguintes etapas:

1. 📥 Baixa o código-fonte (HTML) do site oficial do evento.  
2. 🔍 Extrai os dados dos palestrantes usando **expressões regulares**.  
3. 🖼️ Faz o **download das imagens** dos palestrantes.  
4. 🗄️ Registra todas as informações em um **banco de dados SQLite**.  

---

## ⚙️ Tecnologias Utilizadas

- **Python 3.8+**
- **Requests** → Para fazer requisições HTTP.  
- **Regex (re)** → Para processar e extrair dados do HTML.  
- **SQLite3** → Banco de dados local para armazenar os palestrantes.  
- **OS** → Manipulação de arquivos e diretórios.  

---

## 📂 Estrutura de Arquivos
├── main.py # Código principal
├── pagina_eventos.txt # HTML salvo da página (baixado automaticamente)
├── pagina.txt # Arquivo de fallback em caso de erro
├── download/ # Pasta com imagens dos palestrantes
├── event.db # Banco de dados SQLite
└── README.md # Documentação do projeto

---

## 🚀 Como Executar

1️⃣ Clonar o repositório
git clone https://github.com/seu-usuario/projeto-eventos.git
cd projeto-eventos

2️⃣ Criar e ativar um ambiente virtual (opcional, mas recomendado)
python -m venv venv
source venv/bin/activate   # Linux / Mac
venv\Scripts\activate      # Windows

3️⃣ Instalar dependências
pip install requests

4️⃣ Executar o script
python main.py

🗄️ Estrutura do Banco de Dados

O banco event.db contém a tabela speaker com os seguintes campos:

Campo	Tipo	Descrição
id	INTEGER PK	Identificador único
name	VARCHAR(255)	Nome completo do palestrante
work	VARCHAR(255)	Local de trabalho/instituição
email	VARCHAR(255)	E-mail do palestrante
image	VARCHAR(255)	Nome do arquivo da imagem local

⚠️ Possíveis Problemas

Caso o site esteja fora do ar ou bloqueie a requisição, o script tentará usar o arquivo local pagina.txt.

Se a estrutura HTML do site mudar, pode ser necessário ajustar as expressões regulares.

✅ Status

 Download do HTML

 Extração de dados com Regex

 Download das imagens

 Registro em banco SQLite









