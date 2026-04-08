import streamlit as st
import asyncio
import pandas as pd
from src.extractors.github import GithubExtractor
from src.extractors.news import NewsExtractor
from src.engine.synthesis import SynthesisEngine
from src.utils.logger import setup_logger

# Configuração da Página
st.set_page_config(
    page_title="Solana Narrative & Ideas Tool",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS para estética premium
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stButton>button {
        background: linear-gradient(45deg, #9945FF, #14F195);
        color: black;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        transition: 0.3s;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        border: none;
    }
    .card {
        padding: 1.5rem;
        border-radius: 12px;
        background-color: #1a1c24;
        border: 1px solid #30363d;
        margin-bottom: 1rem;
    }
    .narrative-title {
        color: #14F195;
        font-size: 1.25rem;
        font-weight: bold;
    }
    .idea-title {
        color: #9945FF;
        font-size: 1.25rem;
        font-weight: bold;
    }
    .evidencia {
        font-style: italic;
        color: #8b949e;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

logger = setup_logger("StreamlitApp")

@st.cache_data(ttl=3600)
def get_pipeline_results_cached():
    """Wrapper síncrono blindado para o Streamlit."""
    # Cria um novo loop específico para esta thread do Streamlit
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(run_pipeline_logic())
    finally:
        loop.close()

async def run_pipeline_logic():
    """Lógica principal do pipeline ETL."""
    github = GithubExtractor()
    news = NewsExtractor()
    engine = SynthesisEngine()
    
    try:
        # Rodar extratores concorrentemente
        repos_task = github.fetch_recent_repos()
        news_task = news.fetch_news()
        
        repos, news_items = await asyncio.gather(repos_task, news_task)
        insights = await engine.generate_insights(repos, news_items)
        
        return repos, news_items, insights
            
    except Exception as e:
        logger.exception(f"Erro no processamento interno: {e}")
        return None, None, None
    finally:
        await github.close()
        await news.close()

def main():
    st.title("🤖 Solana Narrative Discovery")
    st.markdown("Detector de tendências emergentes e gerador de ideias de produto orientado a dados.")
    
    col1, col2 = st.columns([1, 1])
    
    if st.button("🚀 Iniciar Detecção de Narrativas"):
        with st.status("Processando dados do ecossistema...", expanded=True) as status:
            st.write("Conectando ao GitHub e extraindo RSS Feeds...")
            repos, news_items, insights = get_pipeline_results_cached()
            
            if insights:
                st.write(f"Encontrados {len(repos)} repositórios e {len(news_items)} notícias/sinais.")
                status.update(label="Análise Concluída!", state="complete", expanded=False)
            else:
                status.update(label="Falha na Análise", state="error", expanded=False)

        if insights:
            st.divider()
            
            # --- Seção de Narrativas ---
            st.subheader("🌟 Narrativas Detectadas")
            
            if not insights.narrativas_detectadas:
                st.warning("O modelo não encontrou narrativas fortes o suficiente com os dados extraídos neste momento.")
            else:
                n_cols = st.columns(len(insights.narrativas_detectadas))
                for i, narrative in enumerate(insights.narrativas_detectadas):
                    with n_cols[i]:
                        st.markdown(f"""
                        <div class="card">
                            <div class="narrative-title">{narrative.titulo}</div>
                            <div style="font-size: 0.8rem; color: #14F195;">Potencial: {narrative.potencial_crescimento}</div>
                            <div class="evidencia">{narrative.evidencia}</div>
                        </div>
                        """, unsafe_allow_html=True)
            
            st.divider()
            
            # --- Seção de Ideias de Produto ---
            st.subheader("💡 Ideias de Projetos High-Conviction")
            for idea in insights.product_ideas:
                with st.expander(f"🚀 {idea.titulo_projeto} {f'({idea.narrativa_base})'}"):
                    st.markdown(f"**Por que agora?**\n{idea.por_que_agora}")
                    st.markdown(f"**Descrição Técnica:**\n{idea.descricao_tecnica}")
            
            # --- Dados Brutos (Tabelas) ---
            with st.sidebar:
                st.subheader("📊 Dados Brutos")
                if repos:
                    st.write("**GitHub Repos**")
                    df_repos = pd.DataFrame([{"Name": r.name, "Stars": r.stargazers_count} for r in repos])
                    st.dataframe(df_repos, hide_index=True)
                
                if news_items:
                    st.write("**CMC News/Signals**")
                    df_news = pd.DataFrame([{"Title": n.title, "Source": n.domain} for n in news_items])
                    st.dataframe(df_news, hide_index=True)
        else:
            st.error("Não foi possível gerar insights. Verifique suas chaves de API.")

    else:
        # State inicial
        st.info("Clique no botão acima para escanear o ecossistema Solana.")
        
        # Dashboard estático (Mockup do que será exibido)
        st.markdown("""
        ### O que o sistema analisa:
        - **GitHub:** Repos Rust/Solana/Anchor criados nos últimos 14 dias (top stars).
        - **Market Sentiment:** Headlines em tempo real via RSS (CoinTelegraph, Coindesk).
        - **LLM Reasoning:** O Gemini 1.5 Pro funde os dados para encontrar padrões não-óbvios.
        """)

if __name__ == "__main__":
    main()
