from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class AppConfig:
    files_folder: Path = field(default_factory=lambda: Path("data/v1/docs"))
    result_folder: Path = field(default_factory=lambda: Path("data/md_docs"))
    collection_name: str = field(default_factory=lambda: "finance_documents")
    persist_dir: Path = field(default_factory=lambda: Path("data/chroma"))
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    llm_provider: str = "openai"
    llm_model: Optional[str] = None
    
    guardrails_enabled: bool = True
    guardrails_max_input_length: int = 10000
    guardrails_max_output_length: int = 50000


cfg = AppConfig()
