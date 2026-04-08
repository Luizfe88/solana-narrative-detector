from typing import List, Optional
from pydantic import BaseModel, Field

# --- GitHub Models ---
class GithubRepo(BaseModel):
    name: str
    full_name: str
    description: Optional[str] = "Sem descrição"
    html_url: str
    stargazers_count: int
    forks_count: int
    readme_snippet: Optional[str] = ""

class GithubSearchResponse(BaseModel):
    total_count: int
    items: List[GithubRepo]

# --- News/Market Models ---
class NewsItem(BaseModel):
    title: str
    url: str
    domain: Optional[str] = "CoinMarketCap"
    published_at: str

class CMCResponse(BaseModel):
    data: List[NewsItem]

# --- Output Models (LLM) ---
class Narrative(BaseModel):
    titulo: str = Field(..., description="Nome da Narrativa (ex: cNFTs para Gamificação)")
    evidencia: str = Field(..., description="Explicação baseada nos dados do GitHub/News")
    potencial_crescimento: str = Field(..., description="Alto/Médio")

class ProductIdea(BaseModel):
    titulo_projeto: str = Field(..., description="Nome do dApp/Ferramenta")
    narrativa_base: str = Field(..., description="Nome da narrativa conectada")
    descricao_tecnica: str = Field(..., description="O que construir e qual stack usar")
    por_que_agora: str = Field(..., description="Justificativa baseada nos sinais extraídos")

class SynthesisOutput(BaseModel):
    narrativas_detectadas: List[Narrative]
    product_ideas: List[ProductIdea]
