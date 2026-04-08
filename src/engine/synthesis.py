from typing import List
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from src.models.schemas import GithubRepo, NewsItem, SynthesisOutput
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger("SynthesisEngine")

class SynthesisEngine:
    """Motor de síntese que utiliza LLM para detectar narrativas e gerar ideias."""
    
    def __init__(self):
        # Usando aliases 'latest' para garantir o roteamento correto e evitar erros 404
        self.primary_model = "gemini-pro-latest"
        self.fallback_model = "gemini-flash-latest"
        
        self.llm = ChatGoogleGenerativeAI(
            model=self.primary_model,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.1,
            max_output_tokens=2048,
        )
        self.fallback_llm = ChatGoogleGenerativeAI(
            model=self.fallback_model,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.1,
            max_output_tokens=2048,
        )

    def _prepare_data_string(self, repos: List[GithubRepo], news: List[NewsItem]) -> str:
        """Formata os dados brutos em uma string limpa para o LLM."""
        data_str = "--- DADOS DO GITHUB (REPOSITÓRIOS RECENTES) ---\n"
        for r in repos:
            data_str += f"Projeto: {r.name}\nDescrição: {r.description}\nREADME: {r.readme_snippet}\nStars/Forks: {r.stargazers_count}/{r.forks_count}\n---\n"
            
        data_str += "\n--- SINAIS SOCIAIS / NOTÍCIAS (COINMARKETCAP) ---\n"
        for n in news:
            data_str += f"Título: {n.title}\nDomínio: {n.domain}\nData: {n.published_at}\n---\n"
            
        return data_str

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
    async def _invoke_chain(self, chain, input_data: dict) -> SynthesisOutput:
        """Invoca a chain com lógica de retry."""
        return await chain.ainvoke(input_data)

    async def generate_insights(self, repos: List[GithubRepo], news: List[NewsItem]) -> SynthesisOutput:
        """Gera narrativas e ideias de produto baseadas nos dados."""
        if not repos and not news:
            logger.warning("Nenhum dado fornecido para o motor de síntese.")
            return SynthesisOutput(narrativas_detectadas=[], product_ideas=[])

        prompt_system = (
            "Você é um Analista de Venture Capital sênior especializado no ecossistema Solana. "
            "Sua função é analisar dados brutos do GitHub e manchetes de mercado para detectar padrões ocultos "
            "e narrativas emergentes que ainda não são óbvias para o grande público.\n\n"
            "Aja de forma analítica e vá direto ao ponto. Foque em infraestrutura, DePIN, novos padrões de tokenização (ex: Token-2022) "
            "e ferramentas de desenvolvedor. Ignore notícias de preço (pump/dump) de memecoins.\n\n"
            "Com base nas narrativas detectadas, crie entre 3 a 5 ideias de produtos concisas, acionáveis e tecnicamente viáveis "
            "para desenvolvedores construírem. Responda ESTRITAMENTE usando o schema JSON fornecido."
        )

        prompt_user = f"Aqui estão os dados brutos extraídos:\n\n{self._prepare_data_string(repos, news)}"

        chat_prompt = ChatPromptTemplate.from_messages([
            ("system", prompt_system),
            ("human", prompt_user)
        ])

        # Tentar com o modelo principal
        try:
            logger.info(f"Iniciando síntese com modelo principal: {self.primary_model}")
            structured_llm = self.llm.with_structured_output(SynthesisOutput)
            chain = chat_prompt | structured_llm
            return await self._invoke_chain(chain, {})
            
        except Exception as e:
            if self.fallback_llm:
                logger.warning(f"Modelo principal ({self.primary_model}) falhou. Tentando redundância com {self.fallback_model}... Erro: {e}")
                try:
                    structured_llm_fb = self.fallback_llm.with_structured_output(SynthesisOutput)
                    chain_fb = chat_prompt | structured_llm_fb
                    return await self._invoke_chain(chain_fb, {})
                except Exception as fallback_error:
                    logger.error(f"Erro crítico: Modelo de redundância também falhou: {fallback_error}")
                    raise fallback_error
            else:
                logger.error(f"Erro na síntese do LLM e não há modelo de fallback configurado: {e}")
                raise e
