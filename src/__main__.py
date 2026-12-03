from pathlib import Path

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

  
if __name__ == "__main__":
    main()