# Pratique d'Anglais Locale (Local AI English Practice)

Un outil de pratique de prononciation anglaise respectueux de la vie priv\u00e9e, fonctionnant enti\u00e8rement en local sur votre machine. Entra\u00eenez-vous \u00e0 parler anglais avec une reconnaissance vocale en temps r\u00e9el, de l'audio de r\u00e9f\u00e9rence text-to-speech, et un retour sur la prononciation mot par mot — aucune API cloud n\u00e9cessaire.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Documentation in English](README.md)**

---

## Fonctionnalit\u00e9s

- **Reconnaissance Vocale** : Transcription en temps r\u00e9el avec Whisper (faster-whisper) et horodatage au niveau des mots
- **Synth\u00e8se Vocale** : Audio de r\u00e9f\u00e9rence en anglais am\u00e9ricain et britannique avec Piper TTS
- **Retour sur la Prononciation** : Notation mot par mot utilisant les scores de confiance de Whisper
- **Mod\u00e8les par Tier RAM** : Choisissez la taille du mod\u00e8le selon votre mat\u00e9riel (8GB / 16GB / 32GB RAM)
- **Mod\u00e8les Persistants** : Les mod\u00e8les sont t\u00e9l\u00e9charg\u00e9s une fois et mis en cache dans les volumes Docker
- **Interface Bilingue** : Interface disponible en anglais et en fran\u00e7ais
- **Biblioth\u00e8que de Phrases** : Phrases d'entra\u00eenement organis\u00e9es par difficult\u00e9 (D\u00e9butant, Interm\u00e9diaire, Avanc\u00e9)

---

## Architecture

```
┌──────────────┐     WebSocket     ┌──────────────────┐
│   Navigateur │ ◄───────────────► │   Whisper        │
│  (Frontend)  │                   │   (Service STT)  │
└──────┬───────┘                   └──────────────────┘
       │ HTTP
       │
       ▼
┌──────────────┐     HTTP          ┌──────────────────┐
│   Backend    │ ◄───────────────► │   Piper          │
│  (FastAPI)   │                   │   (Service TTS)  │
└──────────────┘                   └──────────────────┘
```

- **Service Whisper** (`docker/whisper/`): Serveur WebSocket faster-whisper pour la reconnaissance vocale avec horodatage des mots
- **Service Piper** (`docker/piper/`): Serveur HTTP Piper TTS pour g\u00e9n\u00e9rer l'audio de r\u00e9f\u00e9rence
- **Backend** (`backend/`): Application FastAPI faisant le pont entre le frontend et les services IA, fournissant le score de prononciation
- **Frontend** (`frontend/`): Application HTML/CSS/JS vanilla servie par le backend

---

## D\u00e9marrage Rapide

### Pr\u00e9requis

- Docker et Docker Compose (v2+)
- Au moins 8GB de RAM (16GB recommand\u00e9)

### Installation

```bash
# 1. Cloner le d\u00e9p\u00f4t
git clone <repo-url>
cd english-practice-local

# 2. Ex\u00e9cuter le script d'installation
chmod +x setup.sh
./setup.sh

# 3. D\u00e9marrer la pile
docker compose up -d

# 4. Ouvrir http://localhost:8000 dans votre navigateur
```

### Premier D\u00e9marrage et T\u00e9l\u00e9chargement des Mod\u00e8les

Au premier d\u00e9marrage, la pile t\u00e9l\u00e9chargera les mod\u00e8les Whisper et Piper. Cela peut prendre plusieurs minutes selon votre tier RAM et votre connexion internet :

| Tier RAM | Mod\u00e8le Whisper | Taille   | Temps Estim\u00e9 |
|----------|----------------|----------|---------------|
| 8gb      | tiny           | ~75MB    | ~1 minute     |
| 16gb     | small          | ~244MB   | ~3 minutes    |
| 32gb     | medium         | ~768MB   | ~8 minutes    |

Les mod\u00e8les sont mis en cache dans les volumes Docker et ne seront pas ret\u00e9l\u00e9charg\u00e9s aux d\u00e9marrages suivants.

---

## Configuration

### S\u00e9lection du Tier RAM

Modifiez `.env` pour s\u00e9lectionner votre tier RAM :

```bash
# Options : 8gb, 16gb, 32gb
RAM_TIER=8gb
```

| Tier | Mod\u00e8le Whisper | Pr\u00e9cision | Vitesse     | RAM Min. |
|------|-----------------|------------|-------------|----------|
| 8gb  | tiny            | Basique    | Rapide      | 8GB      |
| 16gb | small           | Bonne      | Mod\u00e9r\u00e9e  | 16GB     |
| 32gb | medium          | Excellente | Plus lente  | 32GB     |

### Autres Param\u00e8tres

| Variable | D\u00e9faut | Description |
|----------|---------|-------------|
| `PRONUNCIATION_THRESHOLD` | `0.6` | Seuil de confiance (0.0-1.0) pour marquer les mots comme m\u00ealprononc\u00e9s |
| `TTS_ACCENT` | `en-US` | Accent TTS par d\u00e9faut (`en-US` ou `en-GB`) |
| `BACKEND_PORT` | `8000` | Port de l'API Backend |
| `WHISPER_PORT` | `8765` | Port WebSocket Whisper |
| `PIPER_PORT` | `5000` | Port TTS Piper |
| `WHISPER_LANGUAGE` | `en` | Code langue de transcription Whisper |

---

## Comment Fonctionne le Retour sur la Prononciation

Le syst\u00e8me de retour sur la prononciation utilise le score de confiance mot par mot int\u00e9gr\u00e9 \u00e0 Whisper :

1. **Vous parlez** une phrase de r\u00e9f\u00e9rence dans votre microphone
2. **Whisper transcrit** votre parole avec des scores de confiance par mot et des horodatages
3. **Le backend aligne** vos mots transcrits par rapport \u00e0 la phrase de r\u00e9f\u00e9rence
4. **Chaque mot est not\u00e9** :
   - \u2705 **Correct** (vert) : Mot correspondu avec une confiance \u2265 seuil
   - \u274c **M\u00ealprononc\u00e9** (rouge) : Mot transcrit avec une faible confiance
   - \u274c **Manquant** (gris) : Mot non d\u00e9tect\u00e9 dans votre parole
5. **Score global** : pourcentage de mots correctement prononc\u00e9s

Le seuil de confiance est configurable via `PRONUNCIATION_THRESHOLD` dans `.env`.

---

## Utilisation

1. **S\u00e9lectionnez une phrase** dans la Biblioth\u00e8que de Phrases (panneau gauche)
2. **Cliquez sur "\u00c9couter"** pour entendre la prononciation de r\u00e9f\u00e9rence
3. **Cliquez sur "Commencer \u00e0 Parler"** et lisez la phrase \u00e0 haute voix
4. **Cliquez sur "Arr\u00eater"** une fois termin\u00e9
5. **Cliquez sur "V\u00e9rifier la Prononciation"** pour voir votre retour mot par mot
6. **R\u00e9visez le retour** : Les mots verts sont corrects, les mots rouges ont besoin de pratique, les mots gris ont \u00e9t\u00e9 manqu\u00e9s

---

## D\u00e9pannage

### Le conteneur ne d\u00e9marre pas

```bash
# V\u00e9rifier les logs
docker compose logs whisper
docker compose logs piper
docker compose logs backend
```

### Erreurs de m\u00e9moire insuffisante

R\u00e9duisez votre `RAM_TIER` dans `.env` ou diminuez les limites de m\u00e9moire :

```bash
RAM_TIER=8gb
WHISPER_MEMORY_LIMIT=1G
```

### Microphone ne fonctionne pas

- Assurez-vous que votre navigateur a les permissions microphone pour `localhost`
- Essayez Chrome ou Firefox (meilleur support Web Audio API)
- V\u00e9rifiez qu'aucune autre application n'utilise votre microphone

### \u00c9chec du t\u00e9l\u00e9chargement des mod\u00e8les

- V\u00e9rifiez votre connexion internet
- Les mod\u00e8les sont t\u00e9l\u00e9charg\u00e9s depuis HuggingFace (Whisper) et le d\u00e9p\u00f4t Piper
- Vous pouvez t\u00e9l\u00e9charger manuellement les mod\u00e8les et les placer dans les volumes Docker

### Transcription lente

- L'inf\u00e9rence CPU est attendue \u00eatre plus lente que GPU
- Utilisez le tier `8gb` (mod\u00e8le tiny) pour les performances les plus rapides
- Le tier `32gb` (mod\u00e8le medium) offre la meilleure pr\u00e9cision mais est plus lent

---

## Arr\u00eat et Nettoyage

```bash
# Arr\u00eater les services (les mod\u00e8les sont conserv\u00e9s)
docker compose down

# Arr\u00eater et supprimer les mod\u00e8les (ret\u00e9l\u00e9chargement au prochain d\u00e9marrage)
docker compose down -v
```

---

## Licence

MIT
