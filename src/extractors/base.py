import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from typing import Any, Dict, Optional
from src.utils.logger import setup_logger

logger = setup_logger("BaseExtractor")

class BaseExtractor:
    """Classe base para coletores de dados com httpx e tenacity."""
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout, follow_redirects=True)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((httpx.NetworkError, httpx.TimeoutException, httpx.HTTPStatusError)),
        before_sleep=lambda retry_state: logger.warning(
            f"Tentativa {retry_state.attempt_number} falhou. Tentando novamente em {retry_state.next_action.sleep}s..."
        )
    )
    async def _get(self, url: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, Any]] = None) -> httpx.Response:
        """Realiza requisição GET com tratamento de erro e retentativa."""
        response = await self.client.get(url, params=params, headers=headers)
        
        # Levantar erro para status 429 (Rate Limit) ou 5xx para disparar o retry
        if response.status_code == 429:
            logger.error(f"Rate limit atingido (429) em {url}")
            response.raise_for_status()
        elif response.status_code >= 500:
            logger.error(f"Erro no servidor ({response.status_code}) em {url}")
            response.raise_for_status()
            
        return response

    async def close(self):
        await self.client.aclose()
