# Bot Discord — Étude de marché Maroc (IA)

Bot Discord qui aide à évaluer un produit avant de le vendre au Maroc. Il utilise des **slash commands** et un modèle de langage (API OpenAI) pour estimer la rareté, l'équilibre offre/demande et l'opportunité business d'un produit.

> Projet réalisé à deux · Auteurs : *Saifeddine Najid* et *Mohamed Amine Habach*

![Démo de la commande /rarity](demo-rarity.png)

## Commandes

| Commande | Rôle |
|---|---|
| `/ping` | Vérifie que le bot répond |
| `/rarity produit` | Score de rareté au Maroc (1–10), canaux de vente habituels, concurrence, GO / NO-GO |
| `/opportunity produit` | Problème client, marché, concurrents, canaux, marge estimée, GO / NO-GO |
| `/bonplan produit [prix] [cible]` | Scores de demande et d'offre (0–10), écart, stratégie recommandée, décision |
| `/exist produit` | **Démo** : réponse simulée, à remplacer par une recherche réelle (scraping) |

⚠️ Les analyses sont **générées par un modèle de langage** : ce sont des estimations qualitatives, pas des données de marché mesurées. Elles servent d'aide à la réflexion, pas de base de décision unique.

## Points techniques

- **Slash commands** avec `discord.app_commands`, synchronisées sur un serveur précis (instantané) ou globalement.
- **Appels IA non bloquants** : l'appel OpenAI tourne dans un thread (`asyncio.to_thread`) pour ne pas figer le bot.
- **`defer()`** : le bot répond immédiatement à Discord (délai de 3 s) puis envoie l'analyse quand elle est prête.
- **Découpage des réponses longues** : les messages de plus de 2000 caractères (limite Discord) sont envoyés en plusieurs parties.
- **Secrets hors du code** : le token Discord et la clé OpenAI sont lus depuis un fichier `.env`, jamais versionné.

## Installation

```bash
git clone https://github.com/saifeddinenajid0-prog/discord-bot-etude-marche.git
cd discord-bot-etude-marche
pip install -r requirements.txt
```

1. Crée une application et un bot sur le [portail développeur Discord](https://discord.com/developers/applications), puis copie son **token**.
2. Invite le bot sur ton serveur avec les scopes `bot` et `applications.commands`.
3. Copie `.env.example` en `.env` et remplis tes valeurs :
   ```
   DISCORD_TOKEN=...
   OPENAI_API_KEY=...
   GUILD_ID=...          # ID de ton serveur (0 = synchronisation globale, plus lente)
   ```
4. Lance le bot :
   ```bash
   python bot.py
   ```

## Pistes d'amélioration

- [ ] Remplacer la réponse simulée de `/exist` par un vrai scraping (Jumia, Avito…)
- [ ] Croiser les estimations de l'IA avec des données réelles (prix observés, nombre d'annonces)
- [ ] Ajouter un cache pour éviter de relancer l'IA sur un produit déjà analysé

## Stack

Python · discord.py · OpenAI API · python-dotenv · asyncio
