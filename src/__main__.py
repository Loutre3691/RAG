from pathlib import Path
from src import index, retriever
import fire

# Construit le fichier json avec les chunks selon max_size (2000 par default ou selon commande)
def build_index(max_chunk_size: int = 2000) -> None:
    files = index.get_vllm_files()
    all_chunks = []
    for f in files:
        if f.suffix == ".md":
            chunks = index.segmentation_index_md(f, max_chunk_size)
        else:
            chunks = index.segmentation_index_py(f, max_chunk_size)

        all_chunks.extend(chunks)

    index.create_json(all_chunks)

# Recherche la question note en commande
def search(question: str, k: int = 10) -> None:
    search_result = retriever.search_question(question, k)
    print(search_result)

if __name__ == "__main__":
    command = {
            "index" : build_index,
            "search" : search,
            # "answer": answer,
            # "evaluate" : evaluate
    }

    fire.Fire(command)
