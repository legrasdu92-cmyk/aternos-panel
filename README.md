# ⛏ Aternos Web Panel

Interface web pour démarrer/arrêter ton serveur Aternos depuis n'importe quel navigateur.

## 🚀 Lancement rapide

```bash
# 1. Installe les dépendances
pip install -r requirements.txt

# 2. Lance le serveur
python app.py

# 3. Ouvre http://localhost:5000 dans ton navigateur
```

## 🌐 Rendre accessible sur le réseau local

Par défaut l'app tourne sur `0.0.0.0:5000`, donc n'importe qui sur ton réseau Wi-Fi peut y accéder via ton IP locale :

```
http://192.168.X.X:5000
```

## ☁️ Déployer sur Railway (accessible 24/7)

1. Crée un compte sur [railway.app](https://railway.app)
2. Crée un nouveau repo GitHub et pousse ce dossier dedans :
   ```bash
   git init
   git add .
   git commit -m "init"
   git remote add origin https://github.com/TON_PSEUDO/aternos-panel.git
   git push -u origin main
   ```
3. Sur Railway → **New Project** → **Deploy from GitHub repo** → sélectionne ton repo
4. Railway détecte Python automatiquement et déploie 🎉
5. Dans **Settings → Networking** → **Generate Domain** pour obtenir une URL publique

C'est gratuit jusqu'à 500h/mois (suffisant pour un usage normal).

## ⚠️ Avertissement

Cet outil utilise l'API privée d'Aternos de manière non officielle.
L'utilisation automatisée est contre leurs CGU — fais des backups de ton monde.
