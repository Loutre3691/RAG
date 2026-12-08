from pathlib import Path
import json

MAX_CHUNK_SIZE = 2000


def create_json(chunks: list) -> None:
    try:
        file = Path("data/processed/chunks.json")
        with open(file, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=4, ensure_ascii=False)

    except IsADirectoryError:
        print(f"Error: problem")
        exit(1)

            
        

# Fonction qui permet de couper proprement les fichier .md en gerant titre et max_chunk_size
def segmentation_index_md(file_path: Path) -> list:
    sections = []
    pieces = []
    chunks = []
    content = file_path.read_text()
    chunk = ""

    # boucle permettant de couper a chaque titre
    for line in content.splitlines():
        if line.startswith("#") and chunk:
            sections.append(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    sections.append(chunk)

    # deuxieme boucle pour couper a MAX_CHUNK_SIZE
    for section in sections:
        for i in range(0, len(section), MAX_CHUNK_SIZE):
            pieces.append(section[i : i + MAX_CHUNK_SIZE])

    position = 0
    for piece in pieces:
        chunk_info = {}
        chunk_info["file_path"] = str(file_path)
        chunk_info["first_character_index"] = position
        chunk_info["last_character_index"] = position + len(piece) - 1
        chunk_info["text"] = piece
        position += len(piece)
        chunks.append(chunk_info)

    return chunks

# Fonction qui permet de couper proprement les fichier .py
def segmentation_index_py(file_path: Path) -> list:
    sections = []
    pieces = []
    chunks = []
    content = file_path.read_text()
    chunk = ""

    for line in content.splitlines():
        if (line.lstrip().startswith("def ") or line.lstrip().startswith("class ")) and chunk:
            sections.append(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    sections.append(chunk)

    for section in sections:
        for i in range(0, len(section), MAX_CHUNK_SIZE):
            pieces.append(section[i : i + MAX_CHUNK_SIZE])

    position = 0
    for piece in pieces:
        chunk_info = {}
        chunk_info["file_path"] = str(file_path)
        chunk_info["first_character_index"] = position
        chunk_info["last_character_index"] = position + len(piece) - 1
        chunk_info["text"] = piece
        position += len(piece)
        chunks.append(chunk_info)

    return chunks

# Fonction qui permet de trier la liste des fichier du zip vllm ne garder que les fichiers
# "f.is_files() et les .md et .py grace a f.suffix == ".md"
def get_vllm_files() -> list:
    files = []
    folder = Path("data/raw/vllm-0.10.1")

    for f in folder.rglob("*"): # .rglob("*") permet de regarder dans une adresse comme ls -R
        if f.is_file() and (f.suffix == ".md" or f.suffix == ".py"):
            files.append(f)
    return files

def main():
    files = get_vllm_files()
    all_chunks = []
    
    for f in files:
        if f.suffix == ".md":
            chunks = segmentation_index_md(f)
        else:
            chunks = segmentation_index_py(f)

        all_chunks += chunks

    create_json(all_chunks)

if __name__ == "__main__":
    main()