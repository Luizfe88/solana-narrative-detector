# 🤖 Solana Narrative & Ideas Discovery

Uma ferramenta avançada de inteligência artificial para detectar narrativas emergentes e gerar ideias de produtos no ecossistema Solana.

> **Status:** Produção / Elite 🚀

## 🌟 Funcionalidades

- **Extração de Dados em Tempo Real:**
  - **GitHub:** Monitora repositórios Rust/Solana/Anchor criados nos últimos 14 dias.
  - **News RSS:** Coleta sinalizações e notícias de fontes premium (CoinTelegraph, Coindesk, CryptoPotato) sem necessidade de chaves de API.
- **Análise com LLM (Gemini):** Utiliza o Gemini Pro para correlacionar atividades de desenvolvimento com sentimento de mercado.
- **Interface Premium:** Dashboard interativo em Streamlit com design focado em UX.
- **Arquitetura Resiliente:** Sistema com tratamento de erros, retentativas automáticas e gerenciamento de loops assíncronos.

## 🛠️ Stack Técnica

- **Linguagem:** Python 3.10+
- **Frontend:** Streamlit
- **Dados:** RSS Feeds, GitHub API
- **IA:** Google Gemini Pro
- **Bibliotecas:** `httpx`, `asyncio`, `feedparser`, `pydantic`, `tenacity`

## 🚀 Como Executar

### 1. Pré-requisitos
- Python instalado
- Chaves de API (GitHub Token, Gemini API Key)

### 2. Instalação
```bash
pip install -r requirements.txt
```

### 3. Configuração
Crie um arquivo `.env` na raiz do projeto:
```env
GEMINI_API_KEY=sua_chave_aqui
GITHUB_TOKEN=seu_token_aqui
```

### 4. Iniciar o Sistema
```bash
streamlit run main.py
```

## 📂 Estrutura do Projeto

```text
├── src/
│   ├── engine/        # Lógica de síntese (LLM)
│   ├── extractors/    # Coletores de dados (GitHub, News)
│   ├── models/        # Schemas de dados (Pydantic)
│   └── utils/         # Configuração e Logger
├── main.py            # Dashboard Principal
├── config.yaml        # Parâmetros de busca e UI
└── requirements.txt   # Dependências
```

## 🛡️ Segurança e Resiliência

- **BaseExtractor:** Classe base que implementa lógica de `retry` exponencial para todas as requisições.
- **Async Robustness:** Gerenciamento customizado de loops para evitar falhas em ambientes mutli-thread do Streamlit.
- **Data Safety:** Proteção contra renderização de componentes vazios e falhas parciais de API.

---
Desenvolvido com 💜 para o ecossistema Solana.
