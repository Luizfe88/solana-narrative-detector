import asyncio
from datetime import datetime, timedelta
from typing import List
from src.extractors.base import BaseExtractor
from src.models.schemas import GithubRepo, GithubSearchResponse
from src.utils.config import settings, config
from src.utils.logger import setup_logger

logger = setup_logger("GithubExtractor")

class GithubExtractor(BaseExtractor):
    """Extrator do GitHub focado em projetos Solana/Rust recentes."""
    
    def __init__(self):
        super().__init__()
        self.headers = {
            "Authorization": f"token {settings.GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }

    async def fetch_recent_repos(self) -> List[GithubRepo]:
        """Busca repositórios criados/atualizados nos últimos 14 dias com tags específicas."""
        days_back = config.github_params.get("days_back", 14)
        date_limit = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        
        # Construir query: solana OR anchor OR rust-bpf
        queries = config.github_params.get("queries", ["solana"])
        query_str = " ".join(queries) + f" created:>={date_limit}"
        
        params = {
            "q": query_str,
            "sort": "stars",
            "order": "desc",
            "per_page": config.github_params.get("max_results", 15)
        }
        
        url = "https://api.github.com/search/repositories"
        
        try:
            logger.info(f"Buscando repositórios GitHub com query: {query_str}")
            response = await self._get(url, params=params, headers=self.headers)
            data = GithubSearchResponse(**response.json())
            
            # Extrair READMEs concorrentemente
            tasks = [self._enrich_with_readme(repo) for repo in data.items]
            enriched_repos = await asyncio.gather(*tasks)
            
            return enriched_repos
        except Exception as e:
            logger.error(f"Erro ao buscar dados do GitHub: {e}")
            return []

    async def _enrich_with_readme(self, repo: GithubRepo) -> GithubRepo:
        """Busca os primeiros caracteres do README.md e limpa markdown desnecessário."""
        readme_url = f"https://api.github.com/repos/{repo.full_name}/readme"
        headers = {**self.headers, "Accept": "application/vnd.github.v3.raw"}
        
        try:
            response = await self._get(readme_url, headers=headers)
            if response.status_code == 200 and response.text:
                clean_text = self._clean_markdown(response.text)
                limit = config.github_params.get("max_readme_chars", 1000)
                repo.readme_snippet = clean_text[:limit]
            else:
                repo.readme_snippet = "README não disponível ou vazio."
        except Exception as e:
            logger.warning(f"Falha ao enriquecer README para {repo.name}: {e}")
            repo.readme_snippet = "Erro ao carregar README."
            
        return repo

    def _clean_markdown(self, text: str) -> str:
        """Remove badges, imagens e tabelas básicas para economizar tokens."""
        import re
        # Remover badges/imagens markdown: ![alt](url) ou [![alt](url)](link)
        text = re.sub(r'\[?!\[.*?\]\(.*?\)\]\(.*?\)', '', text)
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
        # Remover tabelas simples (linhas que começam e terminam com |)
        text = re.sub(r'^\|.*\|$', '', text, flags=re.MULTILINE)
        # Remover links HTML ou tags simples
        text = re.sub(r'<.*?>', '', text)
        # Normalizar espaços
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()
