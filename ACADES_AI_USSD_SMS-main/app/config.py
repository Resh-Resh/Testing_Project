import os
from typing import Dict


def get_runtime_settings() -> Dict[str, str]:
    return {
        "chroma_db_path": os.getenv("CHROMA_DB_PATH", "/code/chroma_db"),
        "data_dir": os.getenv("DATA_DIR", "/code/data"),
    }
