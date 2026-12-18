from pathlib import Path
import json

# Fonction qui permet de trier la liste des fichier du zip vllm ne garder que les fichiers
# "f.is_files() et les .md et .py grace a f.suffix == ".md"
def get_vllm_files() -> list:
    files = []
    folder = Path("data/raw/vllm-0.10.1")

    for f in folder.rglob("*"): # .rglob("*") permet de regarder dans une adresse comme ls -R
        if f.is_file() and (f.suffix == ".md" or f.suffix == ".py"):
            files.append(f)
    return files

# Fonction qui permet de couper proprement les fichier .md en gerant titre et max_chunk_size
def segmentation_index_md(file_path: Path, max_chunk_size: int) -> list:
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

    # deuxieme boucle pour couper a max_chunk_size
    for section in sections:
        for i in range(0, len(section), max_chunk_size):
            pieces.append(section[i : i + max_chunk_size])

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
def segmentation_index_py(file_path: Path, max_chunk_size: int) -> list:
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
        for i in range(0, len(section), max_chunk_size):
            pieces.append(section[i : i + max_chunk_size])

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

# fonction permettant de creer le fichier json dans data/processed
def create_json(chunks: list) -> None:
    try:
        file = Path("data/processed/chunks.json")
        with open(file, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=4, ensure_ascii=False)

    except IsADirectoryError:
        print(f"Error: problem")
        exit(1)



