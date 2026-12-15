from pathlib import Path
from src import index, retriever
import fire


__all__: [
            "index",
            "search",
            "answer",
            "evaluate"
    ]

if __name__ == "__main__":
    fire.Fire()
    files = index.get_vllm_files()
    all_chunks = []
    
    for f in files:
        if f.suffix == ".md":
            chunks = index.segmentation_index_md(f)
        else:
            chunks = index.segmentation_index_py(f)

        all_chunks.extend(chunks)

    index.create_json(all_chunks)   
    retriever.sort_chunks_data()