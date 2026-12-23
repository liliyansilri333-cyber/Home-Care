# HomeCare

Prototype de suivi des patients à domicile, développé avec Python et Streamlit.

## Déploiement GitHub / Streamlit Community Cloud
1. Créez un dépôt GitHub nommé `HomeCare`.
2. Ajoutez `streamlit_app.py` et `requirements.txt` à la racine du dépôt.
3. Sur https://share.streamlit.io/, choisissez **Create app**.
4. Sélectionnez votre dépôt, la branche `main` et le fichier `streamlit_app.py`.
5. Cliquez sur **Deploy**.

## Test local
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Important : prototype pédagogique seulement. N'utilisez que des données fictives. Le fichier SQLite peut être temporaire sur un hébergement gratuit ; ne stockez pas de vrais dossiers médicaux.
