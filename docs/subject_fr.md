
# RAG

Le pipeline que vous allez concevoir consiste à ingérer et indexer une base de code, à récupérer les extraits les plus pertinents pour répondre à une question, à les transmettre à un modèle local de petite taille afin de générer une réponse étayée, et à évaluer la qualité de la récupération à l’aide de la métrique « recall@k »


## PREAMBULE

![alt text](image-1.png)

Un modèle de langage est figé dans le temps. Tout ce qu’il « sait » a été arrêté au jour où son entraînement a pris fin. Interrogez-le sur une bibliothèque logicielle publiée le mois dernier, sur une base de code privée ou sur un rapport d’incident survenu hier : soit il ne saura pas quoi répondre, soit il inventera, avec aplomb, une réponse de toutes pièces. Réentraîner un modèle à chaque fois que le monde évolue est une opération extrêmement coûteuse ; nous avons donc recours à une astuce. Au lieu d’accumuler davantage de connaissances au sein même du modèle, nous lui permettons d’aller chercher l’information pertinente au moment où il formule sa réponse — un peu comme vous, qui ne mémorisez pas un manuel entier, mais savez exactement quelle page consulter.
Cela semble simple, en théorie. Mais en pratique, c’est une autre affaire. Ici, le « manuel » correspond à une base de code complète : des milliers de fichiers, des centaines de milliers de lignes. Extraire les deux ou trois fragments qui répondent réellement à une question — et uniquement ceux-là — revient à chercher une aiguille dans une botte de foin. Si vos recherches sont trop limitées, vous passez à côté de la réponse ; si elles sont trop larges, vous noyez le modèle sous une masse d’informations inutiles.
Nos intuitions humaines sont peu adaptées à une telle échelle, mais une ingénierie rigoureuse, elle, y parvient. L’objectif de ce projet est précisément de savoir extraire les éléments pertinents au sein d’une montagne de données, puis de permettre à un modèle compact de formuler une réponse fidèle en s’appuyant sur ces informations.


## INTRODUCTION

Nous avons découvert l’appel de fonctions (« function calling ») dans *call_me_maybe* ; cette fois, nous nous penchons sur le RAG. Avant de définir ce qu’est le RAG, intéressons-nous à sa fonction.
Un modèle ne « connaît » que les données sur lesquelles il a été entraîné ; or, le réentraîner pour y intégrer de nouvelles connaissances est un processus lent et coûteux. Le RAG adopte une approche différente : au lieu d’incorporer des connaissances dans le modèle, on lui donne accès à une source externe — au choix — dans laquelle il peut puiser au moment de formuler une réponse.
Concrètement, le RAG se décompose en quatre étapes :
• Indexation : organiser les données de manière à ce qu’elles puissent être interrogées.
• Récupération (« Retrieval ») : confronter une question à l’index pour en extraire les éléments les plus pertinents.
• Augmentation : filtrer ces éléments et les intégrer dans la fenêtre de contexte du modèle.
• Génération : exploiter ce contexte pour produire la réponse.


## INTRODUCTION COMMUNE

### Regles generales

- Python 3.10 
- flake8
- try-except
- Toutes les ressources (par exemple, les descripteurs de fichiers, les connexions réseau) doivent être correctement gérées afin d'éviter les fuites. Utilisez des gestionnaires de contexte lorsque cela est possible pour une gestion automatique.
- typing mypy
- docstring

### Makefile
- install: pip, uv, pipx
- run
- debug
- clean
- lint: Execute the commands flake8 . and mypy . --warn-return-any
--warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs
--check-untyped-defs
- lit-strict: execute flake8 and mypy --strict

### Directives supplementaires

- Creer testeur de programme pour verfier que le projet fonctionne, utiliser des framework comme pytest ou unitest
- inclure .gitignore file 
- recommande  d'utiliser un envirnnement virutel (venv) pour les dependances

### Exigences supllementaires

- les datas models doivent utiliser  pydantic pour la validation et la securite des types
- flake8
- Vous devez utiliser uv comme gestionnaire de projets et de paquets : le relecteur et la moulinette exécutent uniquement uv sync
- Votre système doit exposer une interface de ligne de commande (CLI) construite avec Python Fire, et des barres de progression (tqdm) pour les opérations de longue durée
- Qwen/Qwen3-06.B par default
- Outre les outils mentionnés ci-dessus, vous pouvez utiliser n'importe quelle bibliothèque de votre choix.

## PARTIE OBLIGATOIRE 

Vous allez concevoir un système de génération augmentée par la recherche (RAG) capable de répondre à des questions sur un code source. Vous importerez le dépôt vLLM fourni dans un index consultable, extrairez les extraits les plus pertinents pour une question, générerez une réponse à partir de ces extraits avec Qwen/Qwen3-0.6B et mesurerez la qualité de la recherche avec recall@k. Votre système sera évalué sur sa capacité à extraire les bons emplacements du code source et à produire des réponses basées sur ces emplacements.

### Indexation de la base de code

Tout commence par l'index. Lisez les fichiers que vous jugez utiles dans le dépôt vLLM fourni en pièces jointes, divisez-les en segments et créez un index interrogeable en quelques millisecondes. L'indexation de l'ensemble du corpus ne doit pas prendre plus de 5 minutes. Un fichier Python et une page Markdown ne se divisent pas de la même manière ; votre programme doit donc implémenter deux stratégies de segmentation distinctes.

- Decoupage du code python
- decoupage du markdown/txt

Pour la recherche proprement dite, implémentez au moins l'une des deux méthodes lexicales classiques. Le choix vous appartient:

- TF-IDF
- BM25

# 💡
`
La taille des segments est configurable via un argument de ligne de commande (--max_chunk_size), avec une valeur par défaut de 2 000 caractères. Ne dépassez pas cette limite : Moulinette rejette toute source récupérée dépassant 2 000 caractères (sa valeur max_context_length), et une seule source trop longue invalide l’ensemble de votre sortie. Les segments plus petits sont acceptables ; veuillez signaler l’effet sur votre rapport de rappel (recall@k).
`

*Indexation d'un corpus cible : l'indexeur découpe chaque fichier en morceaux et conserve l'index sous **data/processed/**.*

# 💡
`Les questions et le code source utilisent rarement les mêmes termes : une question peut paraphraser une idée ou citer un identifiant textuellement. Ce que vous conservez lors de l’indexation détermine lequel des deux vous pouvez encore faire correspondre.`


### Recuperation

Une fois l'index créé, vous pouvez effectuer des recherches. Pour une question donnée, votre système renvoie les k extraits les plus pertinents. Chaque résultat correspond à l'emplacement d'une source : un chemin de fichier et la plage de caractères (index du premier caractère, index du dernier caractère) qu'il couvre, avec une largeur maximale de 2 000 caractères.

# ⚠️
```
Le chemin d'accès au fichier (file_path) doit correspondre exactement à celui du corpus (par exemple : data/raw/vllm-0.10.1/docs/features/lora.md). Le correcteur compare les chemins tels quels ; un chemin avec un préfixe différent ne sera donc jamais accepté.
```

### Generation de reponses

Une fois les extraits pertinents récupérés, le système génère une réponse en langage naturel à l'aide de Qwen/Qwen3-0.6B. Le contexte récupéré est ensuite transmis au modèle dans les limites de son budget de jetons, et un JSON structuré est produit conformément aux modèles Pydantic fournis.

Une réponse satisfaisante est:

• **Cohérent** et compréhensible,
• **Fondé** sur les sources consultées, sans hallucination majeure, 
• **Pertinent** : il répond à la question réellement pos


# 💡
`
Le modèle Qwen/Qwen3-0.6B obligatoire présente des limites de raisonnement connues. Ces critères décrivent l'objectif que doit atteindre une réponse, et non une simple norme de réussite/échec : la notation privilégie la qualité de la recherche documentaire, la pertinence des sources et la stratégie de réponse à la perfection de la formulation finale. Une réponse valide est cohérente et s'appuie majoritairement sur les documents extraits, même si elle est partiellement incomplète en raison des limitations du modèle de base.
`

### Modeles de donnees

Implémentez les modèles pydantiques suivants ; ils valident les données échangées entre les étapes. 

Le modèle **MinimalSource** représente une source d’information unique :
- **MinimalSource Model**

``` python
class MinimalSource(BaseModel):
file_path: str
first_character_index: int
last_character_index: int
```

Les modèles **UnansweredQuestion** et **AnsweredQuestion** représentent respectivement une question sans réponse et une question avec réponse :

- **Modèles UnansweredQuestion et AnsweredQuestion**

```python
class UnansweredQuestion(BaseModel):
question_id: str = Field(default_factory=lambda:
str(uuid.uuid4()))
question: str
class AnsweredQuestion(UnansweredQuestion):
sources: List[MinimalSource]
answer: str
```

Le modele **RagDataset** représente un ensemble de données de questions RAG:

- **RagDataset Model**

```python
class RagDataset(BaseModel):
rag_questions: List[AnsweredQuestion | UnansweredQuestion]
```

les modeles **MinimalSearchResults** and **MinimalAnswer** representent les resultats de recherche et une reponse:

**MinimalSearchResults and MinimalAnswer Models**
```python
class MinimalSearchResults(BaseModel):
question_id: str
question: str
retrieved_sources: List[MinimalSource]

class MinimalAnswer(MinimalSearchResults):
answer: str
```

Les modeles **StudentSearchResults** et **StudentSearchResultsAndAnswer** representent les resultats de recherche et les resultats de recherche avec reponses:

**StudentSearchResults and StudentSearchResultsAndAnswer Models**

```python
class StudentSearchResults(BaseModel):
search_results: List[MinimalSearchResults]
k: int
class StudentSearchResultsAndAnswer(BaseModel):
search_results: List[MinimalAnswer]
k: int
```

Les modèles fournis constituent une base. Vous pouvez les enrichir en ajoutant de nouveaux modèles ou des champs supplémentaires (par exemple, dans le modèle des résultats de recherche) si votre implémentation le nécessite.


### Output

Chaque commande ecrit un fichier JSON qui est conforme aux modèles pydantiques fournis:

 - **Pour chaque operations**: utilise le modele **StudentSearchResults** avec:
    - **search_results**: List de **MinimalSearchResults** contenant **question_id**, **question** et **retrieved_sources**

- **Pour la generation de reponse**: Utilise **StudentSearchAndAnswer** model with: 
    - **search_results**: List de **MinimalAnswer** contenant **question_if**, **question**, **retrieved_sources** et **answer**
    - **k**: Nombre de resultats requis

- **Sources d'informations**: Chaque **MinimalSource** contient:
    - **file_path**: chemin de fichier source, relatif a la racine de ton projet, et ecrit exactement comme dans le corps ingere (*exemple: data/raw/vllm-0.10.1/...*); Il est comparé mot pour mot à la référence.
    - **first_character_index**: Position de départ du personnage
    - **last_character_index**: Position de fin du personnage

**Output Format**

Le résultat doit respecter les exigences minimales des modèles fournis, mais peut être amélioré comme suit :

*Example*: sortie **StudentSearchResults**
``` python
"search_results": 
[
    {
        "question_id": "q1",
        "question": "How to configure OpenAI server?",
        "retrieved_sources": 
        [
            {
                "file_path": "data/raw/vllm-0.10.1/docs/serving/openai_compatible_server.md",
                "first_character_index": 9867,
                "last_character_index": 10100
            },
            {
                "file_path": "data/raw/vllm-0.10.1/vllm/entrypoints/openai/api_server.py",
                "first_character_index": 267,
                "last_character_index": 400
            }
        ]
    }
],
"k": 10
```

Les réponses doivent suivre le modèle **StudentSearchResultsAndAnswer** : 
*Exemple :* Résultat de **StudentSearchResultsAndAnswer**
```python
"search_results": 
[
    {
        "question_id": "q1",
        "question": "How to configure OpenAI server?",
        "retrieved_sources": 
    [
    {
        "file_path": "data/raw/vllm-0.10.1/docs/serving/openai_compatible_server.md",
        "first_character_index": 9867,
        "last_character_index": 10100
    },
    {
        "file_path": "data/raw/vllm-0.10.1/vllm/entrypoints/openai/api_server.py",
        "first_character_index": 267,
        "last_character_index": 400
    }
],
"answer": "To configure the OpenAI compatible server in vLLM..."
    }
],
"k": 10
```

### Interface des Lignes de commande 

fournir une interface de ligne de commande avec **Python Fire**. chaque commande est invoque sous la forme de **uv run python -m src <command> [options]**. Les commandes suivantes sont requises (les options affichées sont le minimum ; vous pouvez ajouter les vôtres):

- **index –max_chunk_size < int >** \
    Ingérer les données brutes et créer l'index sous les données traitées.

- **search <query> -k < int >** \
    Renvoyer les k meilleures sources pour une requête unique

- **search_dataset –dataset_path < path > –k < int > –save_directory < dir >** \
    Effectuez une recherche sur l'ensemble des données et écrivez un fichier **JSON StudentSearchResults**.

- **answer < query > –k < int >**
    Répondre à une seule requête en utilisant le contexte récupéré.

- **answer_dataset –student_search_results_path < path > –save_directory < dir >**
    Générer des réponses pour un ensemble de données, en produisant un fichier **JSON StudentSearchResultsAndAnswer**.

- **evaluate –student_search_results_path < path > –dataset_path < path >**
    Signalez votre propre rappel@k par rapport à un ensemble de données de référence, pour vos propres tests.

Toutes les chemins input et output doivent etre des arguments d'interface de ligne de commande et jamais en hard-coded. Inclure des barres de progressions (tqdm) pour les opérations de longue durée et gérez correctement les entrées aberrantes (requête vide, requête incohérente, k=0, fichiers manquants, JSON malformé). L'interface en ligne de commande est testée avec ces cas limites et ne doit jamais planter avec une trace d'erreur non gérée.

# 💡
`
La commande `evaluate` est destinée à votre propre itération. Le rappel officiel `k` utilisé lors de la défense est calculé par l'exécutable Moulinette fourni, et non par votre code. Votre solution ne doit jamais importer ni appeler Moulinette.
`

### Presentation complete

Cette section présente le flux de travail complet, depuis les documents bruts jusqu'à l'évaluation et la génération des réponses, exactement comme le font les scripts d'examen de référence.

### Schéma de projet prévu pour l'évaluation

Lors de la soutenance, le processus de récupération des données est exécuté de bout en bout comme un flux automatisé unique (index → ​​search_dataset → moulinette evaluate_student_search_results) à l'aide de scripts d'examen de référence. Les commandes individuelles restent disponibles pour le débogage, mais pour que l'exécution automatisée soit reproductible sans restructuration manuelle, votre dépôt doit respecter la structure et les conventions suivantes :

- **src/**: ton module Python, execute en tant que **run python -m src < command >**

- **pyproject.toml** et **uv.lock** à la racine du dépôt, afin que la synchronisation UV fonctionne depuis la racine.

- **README.md** a la racine du depot

- **data/raw/**: les sources indexées (le référentiel vLLM fourni)

- **data/processed/**: l'index produit par la commande index

- **data/datasets/UnansweredQuestions/** et **data/datasets/AnsweredQuestions/**:
    les ensembles de données de la question.

- **data/output/search_results/< DatasetScope >/**: la sortie de **search_dataset**, delimite par l'ensemble des donnees.

- **data/output/search_results_and_answer/< DatasetScope >**/: La sortie de **answer_dataset**, delimite par l'ensemble des donnees

Tous les chemins d'entrée et de sortie **(--dataset_path, --save_directory, --student_search_results_path)** doivent être des arguments de ligne de commande configurables et ne doivent jamais être codés en dur : l'évaluateur les oriente vers les jeux de données et les répertoires de sortie dédiés. Si la structure ou l'interface de commande n'est pas respectée, les scripts de référence ne peuvent pas s'exécuter et les vérifications correspondantes sont considérées comme ayant échoué.

### Running the full pipeline

Le pipeline est piloté par quatre commandes, exécutées dans l'ordre : 
- indexer le corpus,
- effectuer une recherche dans l'ensemble des données,
- évaluer les résultats avec la moulinette,
- puis générer les réponses.

Les commandes de recherche et de réponse à requête unique présentées précédemment fonctionnent de la même manière pour une question à la fois.

1. **Indexer le corpus une seule fois :**

```bash
uv run python -m src index --max_chunk_size 2000
Ingestion complete! Indices saved under data/processed/
```

2. **Recherchez dans un jeu de données**. \
Utilisez toujours l'option **--save_directory** en fonction du jeu de données (**UnansweredQuestions ou AnsweredQuestions**) : les jeux de données publics partagent les mêmes noms de fichiers, donc enregistrer chaque exécution dans le même dossier écraserait les résultats précédents.
```bash
uv run python -m src search_dataset
--dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json
--k 10
--save_directory data/output/search_results/UnansweredQuestions
Saved student_search_results to data/output/search_results/UnansweredQuestions/dataset_docs_public.json
```

3. **Effectuez un score avec Moulinette** (renommez d'abord **moulinette-ubuntu/-fedora** en **moulinette**). Les résultats des étudiants apparaissent en premier, suivis du jeu de données de référence **AnsweredQuestions**.

```bash
/moulinette evaluate_student_search_results
data/output/search_results/UnansweredQuestions/dataset_docs_public.json
data/datasets/AnsweredQuestions/dataset_docs_public.json
--k 10 --max_context_length 2000
```
```bash
Student data is valid: True 
Evaluation Results
========================================
Recall@1: 0.450 Recall@3: 0.590 Recall@5: 0.650 Recall@10: 0.720
```


# 💡
`Ces chiffres illustrent uniquement le format de sortie. Ils ne constituent pas un score de référence. Les seuils à atteindre sont définis dans le chapitre « Évaluation ».`

4. **Générer des réponses à partir des résultats de la recherche :**
```bash
uv run python -m src answer_dataset
--student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json
--save_directory data/output/search_results_and_answer/UnansweredQuestions
Loaded 100 questions ... Processed 100 of 100 questions
Saved student_search_results_and_answer to .../UnansweredQuestions/dataset_docs_public.json
```

## EVALUATION

### Evaluation metrics

La qualité de la récupération est mesurée à l'aide d'une métrique de **recall@k**

### Calcul de Recall@k 
Pour chaque question, **`recall@k`** correspond à la proportion de sources correctes retrouvées parmi les k meilleurs résultats. Une source est considérée comme correcte lorsqu'un de vos résultats figure dans le même fichier et chevauche sa plage de caractères.

Le chevauchement étant faible (IoU de 0,05), il n'est pas nécessaire de faire correspondre exactement la plage de référence : récupérer un segment couvrant la bonne région du bon fichier suffit. Un résultat dans un fichier différent n'est jamais pris en compte, c'est pourquoi le **file_path** doit être exact.

![alt text](image.png)

*La moulinette valide votre sortie, puis indique le rappel pour différentes valeurs de **k.** Les documents doivent atteindre un rappel de 80 % à 5 et un code de 50 %.*

### Performances

Votre système doit respecter certaines performances minimales, énumérées ci-dessous :

• **Temps d'indexation** : 5 minutes maximum pour l'ensemble du corpus. 
• **Débit de recherche** : 90 secondes maximum pour 200 questions. 
• **Rappel à 5 ​​questions** : au moins 80 % pour les questions de documentation et 50 % pour les questions de code.

# README

Le fichier README.md doit contenir au moins : 
• La toute première ligne, en italique, doit indiquer : « Ce projet a été créé dans le cadre du programme 42 par <login1>[, <login2>[, <login3>[...]]]. » 

• Une section « **Description** » présentant clairement le projet, son objectif et un bref aperçu. 

• Une section « **Instructions** » contenant toutes les informations pertinentes concernant la compilation, l’installation et/ou l’exécution.

• Une section « **Ressources** » répertoriant les références classiques relatives au sujet (documentation, articles, tutoriels, etc.), ainsi qu’une description de l’utilisation de l’IA, précisant les tâches et les parties du projet concernées. 

➠ **Des sections supplémentaires peuvent être nécessaires selon le projet**(par exemple : exemples d’utilisation, liste des fonctionnalités, choix techniques, etc.

Pour ce projet, le fichier README.md doit également inclure : 

• **Architecture système** : Décrivez les composants de votre pipeline RAG et leurs interactions.\
 • **Stratégie de segmentation** : Expliquez votre approche de la segmentation des documents.\
 • **Méthode de recherche** : Détaillez l’algorithme de recherche et le mécanisme de classement.\
 • **Analyse des performances** : Discutez des scores de rappel à k et des performances du système.\
 • **Choix de conception** : Expliquez les principaux choix d’implémentation.\
 • **Difficultés rencontrées** : Documentez les difficultés rencontrées et les solutions apportées.\
 • **Exemples d’utilisation**: Fournissez des exemples clairs d’utilisation de votre système.