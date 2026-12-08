
# Plan RAG

1. Lister les fichiers            ✅
2. Garder .md et .py              ✅
3. Lire le contenu                ✅
4. Découper en chunks (max 2000 car.)
   - .md → par titres (#) ✅
   - .py → par fonctions/classes ✅
   - garder : chemin + 1er car. + dernier car. + text dans dict   ✅
5. Indexer (BM25 ou TF-IDF)
6. Sauver l'index dans data/processed/
7. Rechercher → top k
--- plus tard ---
8. Modèles pydantic
9. Envoyer au modèle → JSON
10. Évaluer (recall@k)

