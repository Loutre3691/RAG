import json
from pathlib import Path
from .models import RagDataset, UnansweredQuestion, AnsweredQuestion
import math


# permet defaire l'IDF, compte le nombre de x ou apparait un seul mot dans tous les fichiers 
# pour deduire les mots trop courant comme  "of", "the" ....
def count_chunks_per_word(chunks_raw: list) -> dict:
    idf_notes = {}
    
    for chunk in chunks_raw:
        for c in set(chunk):
            if c in idf_notes:
                idf_notes[c] = idf_notes[c] + 1
            else:
                idf_notes[c] = 1

    return idf_notes

def BM25(chunks_raw: list, chunks_datasets_code: dict, chunks_datasets_docs: dict) -> None:
    fusion_datasets = chunks_datasets_code | chunks_datasets_docs

    idf_note = count_chunks_per_word(chunks_raw)

    for key, question in fusion_datasets.items():
        coeff_dict = {}
        notes_chunks = {}
        for i in range(len(chunks_raw)):
            note = 0

            # permet de compter Combien de fois ce mot q apparaît-il dans cette liste chunk
            for q in question:
                if q in idf_note:
                    coeff_dict[q] = math.log(len(chunks_raw) / idf_note[q]) # math.log permet de reduire les coefficients
                    note += chunks_raw[i].count(q) * coeff_dict[q]

            notes_chunks[i] = note
        sorted_notes_chunks = sorted(notes_chunks.items(), key=lambda pair: pair[1], reverse=True)
        print(sorted_notes_chunks[:5])

        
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
    chunks = chunks_raw()
    chunks_datasets_code = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_code_public.json"))
    chunks_datasets_docs = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_docs_public.json"))
    BM25(chunks, chunks_datasets_code, chunks_datasets_docs)


            







    

