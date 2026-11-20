import os
import asyncio
import discord
from discord import app_commands
from dotenv import load_dotenv
from openai import OpenAI

# ================== ENV ==================
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))  # 0 = sync global (lent)

if not DISCORD_TOKEN:
    raise RuntimeError("❌ DISCORD_TOKEN manquant dans .env")
if not OPENAI_API_KEY:
    raise RuntimeError("❌ OPENAI_API_KEY manquant dans .env")

ai = OpenAI(api_key=OPENAI_API_KEY)

# ================== DISCORD CLIENT ==================
intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

DISCORD_MAX_LEN = 2000  # limite de caractères d'un message Discord


# ================== OPENAI (non bloquant) ==================
async def call_openai(prompt: str) -> str:
    print("🚀 Appel OpenAI lancé")

    def run():
        resp = ai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "Tu es un expert en étude de marché au Maroc. Réponds de façon structurée, concise et actionnable."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return resp.choices[0].message.content

    return await asyncio.to_thread(run)


async def send_long(interaction: discord.Interaction, text: str):
    """Envoie un texte en plusieurs messages s'il dépasse la limite Discord (2000 caractères)."""
    while text:
        if len(text) <= DISCORD_MAX_LEN:
            await interaction.followup.send(text)
            return
        cut = text.rfind("\n", 0, DISCORD_MAX_LEN)
        if cut <= 0:
            cut = DISCORD_MAX_LEN
        await interaction.followup.send(text[:cut])
        text = text[cut:].lstrip("\n")


async def ask_and_reply(interaction: discord.Interaction, prompt: str, header: str):
    """Appelle l'IA puis renvoie la réponse, avec gestion d'erreur."""
    try:
        result = await call_openai(prompt)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur OpenAI: `{e}`")
        return
    await send_long(interaction, f"{header}\n\n{result}")


# ================== READY / SYNC COMMANDS ==================
@client.event
async def on_ready():
    try:
        if GUILD_ID != 0:
            guild = discord.Object(id=GUILD_ID)
            tree.copy_global_to(guild=guild)
            await tree.sync(guild=guild)
            print(f"✅ Slash commands sync sur le serveur : {GUILD_ID} (instantané)")
        else:
            await tree.sync()
            print("⚠️ Slash commands sync GLOBAL (peut prendre 10-60 min)")
    except Exception as e:
        print("❌ Erreur sync slash commands:", e)

    print(f"✅ Bot connecté : {client.user}")


# ================== COMMANDS ==================
@tree.command(name="ping", description="Test du bot")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong ✅ (slash command)")


@tree.command(name="exist", description="[Démo] Vérifie si un produit existe déjà au Maroc (réponse simulée)")
@app_commands.describe(produit="Nom du produit")
async def exist(interaction: discord.Interaction, produit: str):
    # 1️⃣ Réponse immédiate (OBLIGATOIRE)
    await interaction.response.defer(thinking=True)

    # 2️⃣ Réponse simulée : à remplacer plus tard par du scraping (Jumia, Avito...)
    result = (
        f"🔎 Recherche Maroc pour : **{produit}**\n\n"
        "⚠️ *Mode démo : résultat simulé, aucune recherche réelle n'est encore effectuée.*\n"
        "✅ Produit trouvé chez quelques vendeurs.\n📦 Disponibilité limitée."
    )

    # 3️⃣ Réponse finale
    await interaction.followup.send(result)


@tree.command(name="rarity", description="Score de rareté au Maroc (IA)")
@app_commands.describe(produit="Nom du produit")
async def rarity(interaction: discord.Interaction, produit: str):
    await interaction.response.defer(thinking=True)

    prompt = f"""
Tu analyses la rareté d'un produit au Maroc.

Produit: {produit}

Donne :
1) Un score de rareté (1 = très courant, 10 = très rare)
2) Pourquoi (3-6 points)
3) Où on le trouverait normalement au Maroc (si connu) : (Jumia, Marjane, Electroplanet, Avito, Instagram shops…)
4) Niveau de concurrence (faible/moyen/fort)
5) Conclusion GO / NO-GO en 1 ligne
Réponds en français.
"""
    await ask_and_reply(
        interaction, prompt,
        f"⭐ **Analyse IA – Rareté Maroc**\n\n**Produit :** {produit}",
    )


@tree.command(name="opportunity", description="Avis opportunité business (IA)")
@app_commands.describe(produit="Nom du produit")
async def opportunity(interaction: discord.Interaction, produit: str):
    await interaction.response.defer(thinking=True)

    prompt = f"""
Évalue l'opportunité business au Maroc pour le produit suivant :

Produit: {produit}

Donne :
- Problème client ciblé
- Taille/présence du marché (qualitatif)
- Concurrents probables
- Canaux de vente recommandés
- Estimation marge (faible/moyenne/forte)
- GO / NO-GO + 1 justification
Réponds en français, format clair.
"""
    await ask_and_reply(
        interaction, prompt,
        f"📈 **Opportunité – Maroc**\n\n**Produit :** {produit}",
    )


@tree.command(name="bonplan", description="Estime offre vs demande au Maroc et conclut (IA)")
@app_commands.describe(
    produit="Nom du produit",
    prix="Prix d'achat en DH (optionnel)",
    cible="Clientèle visée (optionnel)",
)
async def bonplan(interaction: discord.Interaction, produit: str, prix: int = 0, cible: str = ""):
    await interaction.response.defer(thinking=True)

    prix_txt = f"{prix} DH" if prix and prix > 0 else "Non fourni"
    cible_txt = cible if cible and cible.strip() else "Non fourni"

    prompt = f"""
Tu es un expert en étude de marché au Maroc (commerce, e-commerce, distribution).
Ta mission: ESTIMER la DEMANDE et l'OFFRE pour un produit, puis les COMPARER.

PRODUIT: {produit}
PRIX ACHAT (si connu): {prix_txt}
CIBLE (si connue): {cible_txt}

Règles:
- Sois concret, orienté action.
- Si PRIX ACHAT est "Non fourni", propose une fourchette réaliste (min–max en DH) + hypothèse "prix d'achat estimé".
- Si CIBLE est "Non fourni", propose 2-3 segments clients probables au Maroc.
- Si une autre info manque, fais des hypothèses réalistes et indique-les.
- Réponds en FRANÇAIS.
- Donne des scores sur 10.

Sortie EXACTE (format obligatoire):
1) DEMANDE (0-10): <score>
   - Indices (3 à 6 points): ...
   - Risques demande: ...
2) OFFRE (0-10): <score>
   - Indices (3 à 6 points): ...
   - Risques offre: ...
3) COMPARAISON
   - GAP = DEMANDE - OFFRE: <valeur>
   - Interprétation: (demande>offre / équilibré / saturé)
4) STRATÉGIE RECOMMANDÉE (bullet points)
   - Canal (Jumia/Instagram/Marjane/Avito/B2B...):
   - Positionnement (prix / premium / entrée):
   - Différenciation:
5) DÉCISION: GO / NO-GO
   - Justification en 2-3 lignes
"""
    await ask_and_reply(
        interaction, prompt,
        f"✅ **Analyse Offre/Demande – Maroc**\n"
        f"**Produit :** {produit}\n"
        f"**Prix achat :** {prix_txt}\n"
        f"**Cible :** {cible_txt}",
    )


# ================== RUN ==================
if __name__ == "__main__":
    client.run(DISCORD_TOKEN)
