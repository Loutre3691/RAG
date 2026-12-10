import json
from pathlib import Path
from .models import RagDataset, UnansweredQuestion, AnsweredQuestion

def BM25(chunks_raw: list, chunks_datasets_code: dict, chunks_datasets_docs: dict) -> None:




def chunks_raw() -> list:
    try:
        json_file = Path("data/processed/chunks.json")
        with open(json_file, "r") as f:
            chunks = json.load(f)
        
    except FileNotFoundError:
        print(f"Error: file nt found")

    # Boucle pour faire une liste de mots de chaque chunks de mon fichier .json cree plus tot
    chunks_raw = []
    for chunk in chunks:
        text = chunk["text"]
        words_list = text.split(" ")
        chunks_raw.append(words_list)

    return chunks_raw

def chunks_datasets(dataset_path: Path) -> dict:
    try:
        with open(dataset_path, "r") as f:
            datasets_unanswered = json.load(f)

    except FileNotFoundError:
        print(f"Error: file nt found")

    question_word = {}
    rag_questions = datasets_unanswered["rag_questions"]
    for q in rag_questions:
        question_id = q["question_id"]
        question = q["question"].split(" ")
        question_word[question_id] = question

    return question_word

def sort_chunks_data() -> None:
    chunks_raw = chunks_raw()
    chunks_datasets_code = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_code_public.json"))
    chunks_datasets_docs = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_docs_public.json"))
    BM25(chunks_raw, chunks_datasets_code, chunks_datasets_docs)


            







    

