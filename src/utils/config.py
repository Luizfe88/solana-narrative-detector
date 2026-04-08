from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
import yaml
from typing import Any, Dict, Optional

# Carregar .env se existir
load_dotenv()

class AppSettings(BaseSettings):
    """Configurações vindas do arquivo .env"""
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
    
    GEMINI_API_KEY: str
    GITHUB_TOKEN: str
    CMC_API_KEY: Optional[str] = None
    CRYPTOPANIC_API_KEY: Optional[str] = None
    LOG_LEVEL: str = "INFO"

class YamlConfig:
    """Carrega configurações do arquivo yaml"""
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self._data = yaml.safe_load(f)
            
    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    @property
    def github_params(self) -> Dict[str, Any]:
        return self._data.get("search_params", {}).get("github", {})

    @property
    def news_params(self) -> Dict[str, Any]:
        return self._data.get("search_params", {}).get("news", {})

    @property
    def llm_params(self) -> Dict[str, Any]:
        return self._data.get("llm_params", {})

# Singleton instances
settings = AppSettings()
config = YamlConfig()
