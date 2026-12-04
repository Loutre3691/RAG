from pathlib import Path

MAX_CHUNK_SIZE = 2000

def segmentation_index_md(text: str) -> list:
    result_index_md = []
    read_md = text.read_text()
    chunk = ""

    # boucle permettant de couper a chaque titre 
    for line in read_md.splitlines():
        if line.startswith("#") and chunk:
            result_index_md.append(chunk)
            chunk = line + "\n"
        else:
            chunk += line + "\n"

    result_index_md.append(chunk)
    print(result_index_md)




    # for i in range(0, len(read_md), MAX_CHUNK_SIZE):
    #     result_index_md.append(read_md[i : i + MAX_CHUNK_SIZE])

    
    return result_index_md



def segmentation_index_py(text: str) -> list:
    result_index_py = []
    read_py = text.read_text()

    return result_index_py



# Fonction qui permet de trier la liste des fichier du zip vllm ne garder que les fichiers
# "f.is_files() et les .md et .py grace a f.suffix == ".md"
def sort_list_vllm() -> list:
    new_list = []
    dossier = Path("data/raw/vllm-0.10.1")

    for f in dossier.rglob("*"): # .rglob("*") permet de regarder dans une adresse comme ls -R
        if f.is_file() and f.suffix == ".md" or f.suffix == ".py":
            new_list.append(f)
    return new_list

def main():
    sort_list = sort_list_vllm()
    for f in sort_list:
        if f.suffix == ".md":
            index_md = segmentation_index_md(f)
        else:
            index_py = segmentation_index_py(f)


if __name__ == "__main__":
    main()