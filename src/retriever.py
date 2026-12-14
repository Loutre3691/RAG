import json
from pathlib import Path
from .models import RagDataset, UnansweredQuestion, AnsweredQuestion
import math


# permet defaire le DF, compte le nombre de x ou apparait un seul mot dans tous les fichiers 
# pour deduire les mots trop courant comme  "of", "the" ....
def count_chunks_per_word(chunks_raw: list) -> dict:
    df_notes = {}
    
    for chunk in chunks_raw:
        for c in set(chunk):
            if c in df_notes:
                df_notes[c] = df_notes[c] + 1
            else:
                df_notes[c] = 1

    return df_notes


def BM25(chunks_raw: list, chunks_datasets_code: dict, chunks_datasets_docs: dict) -> None:
    fusion_datasets = chunks_datasets_code | chunks_datasets_docs

    df_notes = count_chunks_per_word(chunks_raw)

    for key, question in fusion_datasets.items():
        idf = {}
        notes_chunks = {}
        for i in range(len(chunks_raw)):
            note = 0

            # permet de compter Combien de fois ce mot q apparaît-il dans cette liste chunk
            for word in question:
                if word in df_notes:
                    idf[word] = math.log(len(chunks_raw) / df_notes[word]) # math.log -> coeff reduit / a quel point ce mot est rare
                    note += chunks_raw[i].count(word) * idf[word] # ajout des points a ce mot TF * IDF

            notes_chunks[i] = note # somme total des points de la question

        # tri par ordre de la plus grande note a la plus petite
        # plus la note est élevée, plus le chunk est pertinent pour répondre à la question
        sorted_notes_chunks = sorted(notes_chunks.items(), key=lambda pair: pair[1], reverse=True)
        print(sorted_notes_chunks[:5])

# Creation d'une liste de chunks de mots present dans la partie "text"
def chunks_raw() -> list:
    chunks_raw = []

    json_file = Path("data/processed/chunks.json")
    with open(json_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    for chunk in chunks:
        text = chunk["text"]
        words_list = text.split()
        chunks_raw.append(words_list)

    return chunks_raw

# ouvre fichier docs.json et code.json pour recuperer les questions et en creer un dict avec son id
def chunks_datasets(dataset_path: Path) -> dict:
    question_word = {}

    with open(dataset_path, "r", encoding="utf-8") as f:
        datasets_unanswered = json.load(f)
        
    rag_questions = datasets_unanswered["rag_questions"]
    for q in rag_questions:
        question_id = q["question_id"]
        question = q["question"].split()
        question_word[question_id] = question

    return question_word

# Permet de dispatcher selon le fichier docs ou code .json puis envoyer vers le BM25
def sort_chunks_data() -> None:
    try:
        chunks = chunks_raw()
        chunks_datasets_code = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_code_public.json"))
        chunks_datasets_docs = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_docs_public.json"))
        if not chunks_datasets_code and not chunks_datasets_docs:
            raise ValueError("file .json has no value") 
        BM25(chunks, chunks_datasets_code, chunks_datasets_docs)

    except(FileNotFoundError, json.JSONDecodeError, ValueError) as e:
        print(f"Error: {e}")


    


            







    

