
# RAG

Le pipeline que vous allez concevoir consiste à ingérer et indexer une base de code, à récupérer les extraits les plus pertinents pour répondre à une question, à les transmettre à un modèle local de petite taille afin de générer une réponse étayée, et à évaluer la qualité de la récupération à l’aide de la métrique « recall@k »


## preambule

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

```
La taille des segments est configurable via un argument de ligne de commande (--max_chunk_size), avec une valeur par défaut de 2 000 caractères. Ne dépassez pas cette limite : Moulinette rejette toute source récupérée dépassant 2 000 caractères (sa valeur max_context_length), et une seule source trop longue invalide l’ensemble de votre sortie. Les segments plus petits sont acceptables ; veuillez signaler l’effet sur votre rapport de rappel (recall@k).
```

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
