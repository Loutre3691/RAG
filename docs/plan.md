
# Plan RAG

1. Lister les fichiers            ✅
2. Garder .md et .py              ✅
3. Lire le contenu                ✅
4. Découper en chunks (max 2000 car.)
   - .md → par titres (#) ✅
   - .py → par fonctions/classes ✅
   - garder : chemin + 1er car. + dernier car. + text dans dict   ✅
   - creation fichier json avec tous  ca ✅
5. Indexer (BM25 ou TF-IDF):
   - charger fichier json ✅
   - decouper texte en liste de mots de chaque chunk mais aussi de la question dans le terminal ✅
   - noter -> bm25 donne un score  ✅
   - mettre tous en minuscule pour reduire les recherches ( -6000 mot juste dans les fichiers du dossier raw) ✅
   - trir garder les k meillleurs --k ✅
   - renvoyer file_path + firts + last ✅
6. Sauver l'index dans data/processed/
7. Rechercher → top k
   command search ✅
8. autres command
8. Modèles pydantic
9. Envoyer au modèle → JSON
10. Évaluer (recall@k)

