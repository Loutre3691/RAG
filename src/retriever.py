import json
from pathlib import Path
from .models import RagDataset, UnansweredQuestion, AnsweredQuestion
import math
import re
import fire
import uuid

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

def search_one(key: str, question: list, chunks_infos: list, chunks_raw: list, df_chunk_raw: dict, k: int) -> dict:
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

    search_result = {}
    search_result["question_id"] = key
    search_result["question"] = question
    search_result["retrieved_sources"] = []

    for pair in sorted_notes_chunks[:k]:
        pos_chunk = pair[0]

        chunk_param = {
            "file_path" : str(chunks_infos[pos_chunk]["file_path"]),
            "first_character_index" : chunks_infos[pos_chunk]["first_character_index"],
            "last_character_index" : chunks_infos[pos_chunk]["last_character_index"],
        }

        search_result["retrieved_sources"].append(chunk_param)

    return search_result

# Donne une note a chaque chunk pour chaque question, avec la formule TF x IDF :
#   TF  = combien de fois le mot de la question apparait dans CE chunk
#   IDF = a quel point le mot est rare dans l'ensemble des chunks
# Note du chunk = somme des TF x IDF de tous les mots de la question
# Plus la note est elevee, plus le chunk est pertinent : on trie du meilleur au moins bon
def BM25(chunks_infos: dict, chunks_raw: list,  fusion_datasets: dict, k: int) -> dict:
    df_chunk_raw = document_frequency(chunks_raw)

    for key, question in fusion_datasets.items():
        search_result = search_one(key, question, chunks_infos, chunks_raw, df_chunk_raw, k)
        
    return search_result

# Creation d'une liste de chunks de mots present dans la partie "text"
def load_chunks() -> list:
    chunks_words = []

    try:
        json_file = Path("data/processed/chunks.json")
        with open(json_file, "r", encoding="utf-8") as f:
                chunks = json.load(f)

    except FileNotFoundError:
        print("Error: chunks.json not found. Run 'uv run python -m src index' first.")
        exit(1)
    
    for chunk in chunks:
        text = chunk["text"]
        words_list = re.findall(r"[a-z0-9]+", text.lower())  # re.findall : garde toutes les suites de lettres minuscules et de chiffres du texte, permet denlever les char spec
        chunks_words.append(words_list)

    return chunks, chunks_words

# ouvre fichier docs.json et code.json pour recuperer les questions et en creer un dict avec son id
def chunks_datasets(dataset_path: Path) ->  any:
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
def sort_chunks_data(k: int) -> dict:
    try:
        chunks = load_chunks()
        chunks_datasets_code = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_code_public.json"))
        chunks_datasets_docs = chunks_datasets(Path("data/datasets/UnansweredQuestions/dataset_docs_public.json"))
        fusion_datasets = chunks_datasets_code | chunks_datasets_docs

        if not chunks_datasets_code and not chunks_datasets_docs:
            raise ValueError("file .json has no value")

        search_result = BM25(chunks[0], chunks[1], fusion_datasets, k)

    except(FileNotFoundError, json.JSONDecodeError, ValueError) as e:
        print(f"Error: {e}")

    return search_result


# Permet de gerer avec la command search + question
def search_question(question: str, k: int) -> dict:
    chunks_infos, chunks_words = load_chunks()
    df_chunk_raw = document_frequency(chunks_words)
    question_id = str(uuid.uuid4()) # identifiant unique universel
    question_words = re.findall(r"[a-z0-9]+", question.lower()) # permet de transformer la question en command en chunk et en minuscule en triant les char
    search_result = search_one(question_id, question_words, chunks_infos, chunks_words, df_chunk_raw, k)
    search_result["question"] = question

    return search_result


    


            







    

