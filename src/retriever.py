import json
from pathlib import Path

def bm25() -> None:
    try:
        json_file = Path("data/processed/chunks.json")
        with open(json_file, "r") as f:
            chunks = json.load(f)
        
    except FileNotFoundError:
        print(f"Error: file nt found")