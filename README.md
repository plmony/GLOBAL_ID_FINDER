# ECO ID Finder

Recherche des Global ID Salesforce par couple Customer Number et marché. Python 3.12 ou 3.13 conseillé.

## Lancement local

Installer les dépendances avec `python -m pip install -r requirements.txt`, puis ouvrir Lancer.cmd sous Windows ou exécuter `python -m streamlit run app.py`.
Les tests hors ligne se lancent avec `python -m unittest -v`.

## Utilisation

Préparer le bloc suivant dans un emplacement privé et le coller en une fois dans le champ masqué. Utiliser des guillemets doubles droits. Le champ accepte les lignes jointes par le navigateur. Les valeurs contenant un guillemet double ne sont pas prises en charge.

```toml
username = ""
password = ""
security_token = ""
domain = "login"
```

Utiliser login en production et test en sandbox. Coller les colonnes Order Number, Customer Number et Site depuis Excel. Les en-têtes sont facultatifs. Les identifiants doivent être conservés au format texte dans Excel pour préserver les zéros initiaux.

La connexion utilise simple-salesforce avec les quatre paramètres ci-dessus. Les clés uniques sont regroupées par marché en lots de 100. dior_gb correspond à GB et toute autre valeur valide à FR, comme dans la formule Excel. Les lignes vides sont ignorées. Les commandes restent dans leur ordre initial, doublons compris. Les cellules Global ID restent vides si aucun identifiant ou plusieurs identifiants distincts sont retournés.

Copier le tableau puis utiliser Ctrl+V dans Teams. Si le navigateur refuse la copie, utiliser Ctrl+C sur le tableau sélectionné. Le CSV est en UTF-8 avec BOM et séparateur point-virgule.

## GitHub et Streamlit Community Cloud

Dans Streamlit Community Cloud, choisir le dépôt `plmony/GLOBAL_ID_FINDER`, la branche main et app.py. Aucun secret à configurer.

Les identifiants et les commandes transitent par le serveur qui exécute le code. Utiliser un hébergement de confiance autorisé pour ces données, en HTTPS, et un compte à droits de lecture limités. Le code ne sauvegarde pas les identifiants sur disque et ne met pas les résultats en cache partagé. Effacer la session après utilisation. Ne jamais ajouter de données client ou d’identifiants au dépôt.

