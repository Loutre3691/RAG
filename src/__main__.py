from pathlib import Path

MAX_CHUNK_SIZE = 2000

# Fonction qui permet de couper proprement les fichier .md en gerant titre et max_chunk_size
def segmentation_index_md(text: Path) -> list:
    cut_title = []
    cut_max_size = []
    read_md = text.read_text()
    chunk = ""

    # boucle permettant de couper a chaque titre
    for line in read_md.splitlines():
        if line.startswith("#") and chunk:
            cut_title.append(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    cut_title.append(chunk)

    # deuxieme boucle pour couper a MAX_CHUNK_SIZE
    for section in cut_title:
        for i in range(0, len(section), MAX_CHUNK_SIZE):
            cut_max_size.append(section[i : i + MAX_CHUNK_SIZE])

    return cut_max_size

# Fonction qui permet de couper proprement les fichier .py
def segmentation_index_py(text: Path) -> list:
    cut_funct = []
    cut_max_size = []
    read_py = text.read_text()
    chunk = ""

    for line in read_py.splitlines():
        if (line.lstrip().startswith("def ") or line.lstrip().startswith("class ")) and chunk:
            cut_funct.append(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    cut_funct.append(chunk)

    for section in cut_funct:
        for i in range(0, len(section), MAX_CHUNK_SIZE):
            cut_max_size.append(section[i : i + MAX_CHUNK_SIZE])

    return cut_max_size

# Fonction qui permet de trier la liste des fichier du zip vllm ne garder que les fichiers
# "f.is_files() et les .md et .py grace a f.suffix == ".md"
def sort_list_vllm() -> list:
    new_list = []
    dossier = Path("data/raw/vllm-0.10.1")

    for f in dossier.rglob("*"): # .rglob("*") permet de regarder dans une adresse comme ls -R
        if f.is_file() and (f.suffix == ".md" or f.suffix == ".py"):
            new_list.append(f)
    return new_list

def main():
    sort_list = sort_list_vllm()
    for f in sort_list:
        if f.suffix == ".md":
            index_md = segmentation_index_md(f)
        else:
            index_py = segmentation_index_py(f)
            exit(0)


if __name__ == "__main__":
    main()