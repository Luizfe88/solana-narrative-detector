import feedparser
import asyncio
from typing import List
from datetime import datetime
from src.extractors.base import BaseExtractor
from src.models.schemas import NewsItem
from src.utils.logger import setup_logger

logger = setup_logger("NewsExtractor")

class NewsExtractor(BaseExtractor):
    """Extrator de notícias via RSS (100% Gratuito e sem Chaves)."""
    
    def __init__(self):
        super().__init__()
        # Lista de feeds focados em cripto/mercado
        self.feeds = [
            "https://cointelegraph.com/rss/tag/solana",
            "https://www.coindesk.com/arc/outboundfeeds/rss/",
            "https://cryptopotato.com/feed/"
        ]

    async def fetch_news(self) -> List[NewsItem]:
        """Busca headlines recentes via RSS usando a robustez da BaseExtractor."""
        logger.info("Iniciando coleta de notícias via RSS...")
        
        loop = asyncio.get_running_loop()
        all_news = []
        
        # Fazemos as requisições de forma concorrente usando o self._get da base
        tasks = [self._get(url) for url in self.feeds]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, response in enumerate(responses):
            if isinstance(response, Exception):
                logger.error(f"Falha ao buscar feed {self.feeds[i]}: {response}")
                continue
                
            try:
                # Parseamos o conteúdo XML retornado pela BaseExtractor em executor para não travar
                feed = await loop.run_in_executor(None, feedparser.parse, response.text)
                
                for entry in feed.entries[:10]: # Pegar as 10 mais recentes de cada
                    # Filtrar apenas o que for relevante para Solana para economizar contexto
                    title = entry.get("title", "")
                    if any(keyword in title.lower() for keyword in ["sol", "solana"]):
                        all_news.append(NewsItem(
                            title=title,
                            url=entry.get("link", ""),
                            domain=entry.get("author", "Crypto News"),
                            published_at=entry.get("published", str(datetime.now()))
                        ))
            except Exception as e:
                logger.error(f"Erro ao processar feed {self.feeds[i]}: {e}")
        
        logger.info(f"Coletadas {len(all_news)} notícias relevantes via RSS.")
        return all_news

    async def close(self):
        """Mantido para compatibilidade, a BaseExtractor já tem o close do client."""
        await super().close()
