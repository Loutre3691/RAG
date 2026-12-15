import json
from pathlib import Path
from .models import RagDataset, UnansweredQuestion, AnsweredQuestion
import math
import re
import fire

K1 = 1.5 # reglage de la saturation (petit = les repetitions comptent peu, grand = elles comptent plus)

# dans combien de chunks le mot apparait
def document_frequency(chunks_raw: list) -> dict:
    df_notes = {}

    for chunk in chunks_raw:
        for c in set(chunk):
            if c in df_notes:
                df_notes[c] = df_notes[c] + 1
            else:
                df_notes[c] = 1

    return df_notes

# # TF : compte combien de fois le mot de la question apparait dans UN chunk
def term_frequency(word: str, chunks: list[str]) -> float:
    tf = 0

    for chunk in chunks:
        if word == chunk:
            tf += 1

    return tf

# Donne une note a chaque chunk pour chaque question, avec la formule TF x IDF :
#   TF  = combien de fois le mot de la question apparait dans CE chunk
#   IDF = a quel point le mot est rare dans l'ensemble des chunks
# Note du chunk = somme des TF x IDF de tous les mots de la question
# Plus la note est elevee, plus le chunk est pertinent : on trie du meilleur au moins bon
def BM25(chunks_raw: list, chunks_datasets_code: dict, chunks_datasets_docs: dict) -> None:
    fusion_datasets = chunks_datasets_code | chunks_datasets_docs

    df_chunk_raw = document_frequency(chunks_raw)

    for key, question in fusion_datasets.items():
        idf_rare = {}
        notes_chunks = {}
        for i in range(len(chunks_raw)):
            note = 0

            # permet de compter Combien de fois ce mot q apparaît-il dans cette liste chunk
            for word in question:
                if word in df_chunk_raw:
                    idf_rare[word] = math.log(len(chunks_raw) / df_chunk_raw[word]) # math.log -> coeff reduit / a quel point ce mot est rare
                    tf = term_frequency(word, chunks_raw[i])
                    tf_sature = (tf / (tf + K1)) * (K1 + 1) # saturation : plus le mot est repete, moins chaque repetition rapporte de points (plafond = K1 + 1)
                    note +=  tf_sature * idf_rare[word] # ajout des points a ce mot TF * IDF

            notes_chunks[i] = note # somme total des points de la question

        # tri par ordre de la plus grande note a la plus petite
        # plus la note est élevée, plus le chunk est pertinent pour répondre à la question
        sorted_notes_chunks = sorted(notes_chunks.items(), key=lambda pair: pair[1], reverse=True)

        
        # test, test2 = sorted_notes_chunks[0]
        # print(f"question = {question} \n -> bests chunks: {chunks_raw[test]}")
        # print()

# Creation d'une liste de chunks de mots present dans la partie "text"
def chunks_raw() -> list:
    chunks_raw = []

    json_file = Path("data/processed/chunks.json")
    with open(json_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    for chunk in chunks:
        text = chunk["text"]
        words_list = re.findall(r"[a-z0-9]+", text.lower())  # re.findall : garde toutes les suites de lettres minuscules et de chiffres du texte, permet denlever les char spec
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
        question = re.findall(r"[a-z0-9]+", q["question"].lower()) 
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


    


            







    

