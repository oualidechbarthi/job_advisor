# Conseiller d'offres d'emploi

Un web service REST avec **Flask** qui compare un CV (PDF) avec une offre d'emploi et répond **Postuler**, **Peut-être** ou **Passer**, avec les raisons.

**Essayer le site :** https://oualidechbarthi.github.io/job_advisor/

Le serveur gratuit s'endort après 15 minutes sans visite : la première comparaison peut prendre environ une minute.

Mini-projet du cours « Web Services » (Pr R. Alaoui), EST Salé, Bachelor Big Data & Intelligence Artificielle.

## Comment ça marche

1. La page (client) envoie le CV et l'offre à l'API avec une requête **POST**.
2. Flask lit le texte du PDF en mémoire. Le fichier n'est pas enregistré.
3. Un modèle de machine learning trouve le domaine de l'offre et celui du CV.
4. `compare.py` calcule un score sur 100 et écrit les raisons.
5. L'API répond en **JSON** et la page affiche le résultat.

| Critère | Points |
|---|---|
| Compétences techniques | 50 |
| Domaine (trouvé par le modèle) | 20 |
| Diplôme | 15 |
| Expérience | 15 |

Un critère absent de l'offre n'est pas compté. **70 ou plus** : Postuler. **40 à 69** : Peut-être. **Moins de 40** : Passer.

## Le modèle

- **Données :** 102 641 offres de ReKrute (2005-2022), 30 074 après nettoyage.
- **Méthode :** TF-IDF et régression logistique, entraînés sur les titres des offres, pour 10 domaines.
- **Résultat :** 74,4 % de bonnes réponses sur 6 015 offres de test (38,4 % en répondant toujours « Informatique »). F1 macro : 0,62.

## Limites

- Le modèle est faible sur les petites catégories, surtout « Télécoms / Réseaux » et « Banque ».
- Il a appris sur des titres courts, donc le domaine trouvé pour un CV entier est moins sûr.
- La décision vient de règles, pas du modèle : il n'existe pas de données avec la bonne décision pour chaque CV.
- Seules les compétences de la liste `SKILLS` sont reconnues.
- Un CV scanné (image) ne peut pas être lu.

## API

| Méthode | URL | Rôle |
|---|---|---|
| GET | `/` | Page web |
| GET | `/health` | Vérifier que l'API fonctionne |
| POST | `/predict` | Trouver le domaine d'un titre (JSON : `title`) |
| POST | `/compare` | Comparer un CV et une offre (formulaire : `cv`, `years`, `offer_title`, `offer_text`) |

## Lancer sur son ordinateur

```bash
# Télécharger le projet
git clone https://github.com/oualidechbarthi/job_advisor.git
# Entrer dans le dossier
cd job_advisor
# Créer l'environnement virtuel
python3 -m venv env
# Activer l'environnement
source env/bin/activate
# Installer les bibliothèques
pip install -r requirements.txt
# Démarrer le serveur : http://127.0.0.1:5000/
python app.py
```

Pour entraîner le modèle à nouveau :

```bash
# Installer aussi les outils pour les données
pip install -r requirements-train.txt
# Télécharger les offres
python download_data.py
# Nettoyer les données
python clean_data.py
# Entraîner, tester et enregistrer le modèle
python train_model.py
```

## Source des données

Jeu de données [adlbh/rekrute-2005-2022](https://huggingface.co/datasets/adlbh/rekrute-2005-2022) (Hugging Face), publié avec l'article *JobEdKG* de Y. Fettach, A. Bahaj et M. Ghogho, *Engineering Applications of Artificial Intelligence*, vol. 131, 2024. Les données ne sont pas incluses ici, car aucune licence n'est indiquée.
