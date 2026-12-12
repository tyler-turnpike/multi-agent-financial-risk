import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent


class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    mock_llm: bool = (
        os.getenv("MOCK_LLM", "").lower() in ("1", "true", "yes")
        or not os.getenv("OPENAI_API_KEY", "")
    )

    model_quant: str = os.getenv("MODEL_QUANT", "gpt-4o-mini")
    model_qualitative: str = os.getenv("MODEL_QUALITATIVE", "gpt-4o-mini")
    model_bull: str = os.getenv("MODEL_BULL", "gpt-4o")
    model_bear: str = os.getenv("MODEL_BEAR", "gpt-4o")
    model_judge: str = os.getenv("MODEL_JUDGE", "gpt-4o")

    max_debate_rounds: int = int(os.getenv("MAX_DEBATE_ROUNDS", "4"))

    data_dir: Path = BASE_DIR / "data"
    financials_dir: Path = BASE_DIR / "data" / "financials"
    filings_dir: Path = BASE_DIR / "data" / "filings"
    chroma_dir: Path = BASE_DIR / ".chroma"


settings = Settings()
