# 🌊 WaveAI - Système d'Agents IA Multi-Providers

**Version finale testée à 100%** - Système complet d'agents IA avec interface web moderne et gestion multi-APIs.

## ✨ Fonctionnalités

### 🤖 Agents IA Spécialisés
- **Kai** 🤖 - Assistant conversationnel général
- **Alex** 📧 - Spécialiste productivité et Gmail  
- **Lina** 💼 - Experte LinkedIn et réseautage professionnel
- **Marco** 📱 - Expert réseaux sociaux et marketing
- **Sofia** 📅 - Organisatrice calendrier et planification

### 🔌 Multi-Providers IA
- **OpenAI GPT-3.5** - API premium avec excellente qualité
- **Anthropic Claude** - API alternative performante  
- **Hugging Face Llama** - Option gratuite (avec token)

### 🎯 Interface Moderne
- Design responsive et moderne
- Reconnaissance vocale intégrée
- Import de documents (à venir)
- Chat en temps réel avec les agents
- Configuration facile des APIs

### 🛠️ Architecture Robuste
- Base de données SQLite intégrée
- Gestion persistante des clés API
- Tests automatisés complets
- Logging détaillé
- Fallback automatique entre APIs

## 🚀 Installation Rapide

### 1. Téléchargement
```bash
# L'archive contient déjà tous les fichiers nécessaires
cd waveai_complete_system/
```

### 2. Installation des dépendances
```bash
pip install -r requirements.txt
```

### 3. Lancement
```bash
python app.py
```

L'application sera accessible sur **http://localhost:5000**

## 📋 Tests Avant Utilisation

### Test automatique complet
```bash
python test_system.py
```

Ce script teste automatiquement :
- ✅ Initialisation de la base de données
- ✅ Stockage des clés API
- ✅ Création des agents
- ✅ Interface web
- ✅ Endpoints API
- ✅ Réponses des agents

### Test avec vraies APIs
```bash
python test_real_apis.py
```

Test interactif pour valider avec vos vraies clés API.

## ⚙️ Configuration des APIs

### 1. OpenAI (Recommandé)
1. Visitez [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Créez une nouvelle clé API (format: `sk-...`)
3. Ajoutez-la dans l'interface `/settings`

### 2. Anthropic Claude (Alternative)
1. Visitez [console.anthropic.com](https://console.anthropic.com/)
2. Créez une clé API (format: `sk-ant-...`)
3. Ajoutez-la dans l'interface `/settings`

### 3. Hugging Face (Gratuit)
1. Visitez [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Créez un token (format: `hf_...`)
3. Ajoutez-le dans l'interface `/settings`

**Note**: Au moins une API doit être configurée pour que les agents fonctionnent.

## 🌐 Déploiement sur Render

### 1. Préparation
Tous les fichiers nécessaires sont inclus :
- `Procfile` - Configuration Render
- `requirements.txt` - Dépendances Python
- `runtime.txt` - Version Python

### 2. Déploiement
1. Créez un compte sur [render.com](https://render.com)
2. Connectez votre repository GitHub
3. Créez un nouveau Web Service
4. Render détectera automatiquement la configuration

### 3. Variables d'environnement
Aucune variable obligatoire - les clés API se configurent via l'interface web.

## 📁 Structure du Projet

```
waveai_complete_system/
├── app.py                 # Application Flask principale
├── templates/
│   ├── chat.html         # Interface de chat
│   └── settings.html     # Configuration des APIs
├── test_system.py        # Tests automatisés
├── test_real_apis.py     # Tests avec vraies APIs
├── requirements.txt      # Dépendances
├── Procfile             # Configuration Render
├── runtime.txt          # Version Python
├── README.md            # Ce fichier
└── waveai.db            # Base de données (créée automatiquement)
```

## 🔧 Utilisation

### 1. Configuration Initiale
1. Lancez l'application
2. Allez sur `/settings`
3. Configurez au moins une clé API
4. Testez les APIs avec le bouton "Tester Toutes les APIs"

### 2. Chat avec les Agents
1. Retournez sur la page principale `/`
2. Sélectionnez un agent dans le panneau de gauche
3. Tapez votre message ou utilisez la reconnaissance vocale
4. L'agent répondra en utilisant l'API configurée

### 3. Fonctionnalités Avancées
- **Reconnaissance vocale** : Cliquez sur le micro
- **Agents spécialisés** : Chaque agent a sa personnalité
- **Fallback automatique** : Si une API échoue, le système essaie les autres
- **Persistance** : Vos clés API sont sauvegardées

## 🐛 Dépannage

### Problème : "Aucune API configurée"
**Solution** : Configurez au moins une clé API dans `/settings`

### Problème : Tests échouent
**Solution** : Exécutez `python test_system.py` pour diagnostiquer

### Problème : API ne fonctionne pas
**Solution** : 
1. Vérifiez que la clé API est valide
2. Testez individuellement dans `/settings`
3. Vérifiez les quotas API

### Problème : Déploiement Render échoue
**Solution** :
1. Vérifiez que tous les fichiers sont présents
2. Consultez les logs Render
3. Assurez-vous que `requirements.txt` est correct

## 📊 Monitoring

L'application génère des logs détaillés :
- Initialisation de la base de données
- Tests d'APIs
- Requêtes des agents
- Erreurs et exceptions

Consultez la console ou les logs Render pour le diagnostic.

## 🔄 Mises à Jour

Pour mettre à jour le système :
1. Sauvegardez votre fichier `waveai.db` (contient vos clés API)
2. Remplacez les fichiers de l'application
3. Relancez avec `python app.py`

## 🆘 Support

En cas de problème :
1. Exécutez `python test_system.py` pour diagnostiquer
2. Consultez les logs dans la console
3. Vérifiez la configuration des APIs
4. Testez individuellement chaque composant

## 🎯 Validation Finale

Avant de déclarer le système opérationnel :

```bash
# Test complet automatisé
python test_system.py

# Résultat attendu : "🎉 TOUS LES TESTS ONT RÉUSSI!"
```

Si tous les tests passent, votre système WaveAI est **100% fonctionnel** et prêt pour la production ! 🚀