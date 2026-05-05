import discord
from discord.ext import commands
from discord import app_commands
import random
import os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# ─── EVENTS ───────────────────────────────────────────────────────────────────

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'✅ {bot.user} est connecté et prêt !')

# ─── JEU 1 : PILE OU FACE ─────────────────────────────────────────────────────

@bot.tree.command(name="pileouface", description="Lance une pièce : pile ou face ?")
async def pileouface(interaction: discord.Interaction):
    result = random.choice(["🪙 Pile !", "🪙 Face !"])
    await interaction.response.send_message(f"{interaction.user.mention} → {result}")

# ─── JEU 2 : DÉ ───────────────────────────────────────────────────────────────

@bot.tree.command(name="de", description="Lance un dé à 6 faces")
async def de(interaction: discord.Interaction):
    result = random.randint(1, 6)
    faces = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]
    await interaction.response.send_message(f"{interaction.user.mention} a lancé le dé : {faces[result-1]} **({result})**")

# ─── JEU 3 : DEVINE LE NOMBRE ─────────────────────────────────────────────────

parties_en_cours = {}

@bot.tree.command(name="devine", description="Démarre une partie : devine un nombre entre 1 et 100")
async def devine(interaction: discord.Interaction):
    user_id = interaction.user.id
    nombre = random.randint(1, 100)
    parties_en_cours[user_id] = {"nombre": nombre, "essais": 0}
    await interaction.response.send_message(
        f"🎮 {interaction.user.mention} J'ai choisi un nombre entre **1 et 100**. Utilise `/essai <nombre>` pour deviner !",
        ephemeral=True
    )

@bot.tree.command(name="essai", description="Propose un nombre pour la partie en cours")
@app_commands.describe(nombre="Ton nombre entre 1 et 100")
async def essai(interaction: discord.Interaction, nombre: int):
    user_id = interaction.user.id
    if user_id not in parties_en_cours:
        await interaction.response.send_message("❌ Tu n'as pas de partie en cours ! Lance `/devine` d'abord.", ephemeral=True)
        return

    partie = parties_en_cours[user_id]
    partie["essais"] += 1
    secret = partie["nombre"]

    if nombre < secret:
        await interaction.response.send_message(f"📈 **{nombre}** c'est trop petit ! (essai {partie['essais']})", ephemeral=True)
    elif nombre > secret:
        await interaction.response.send_message(f"📉 **{nombre}** c'est trop grand ! (essai {partie['essais']})", ephemeral=True)
    else:
        essais = partie["essais"]
        del parties_en_cours[user_id]
        await interaction.response.send_message(
            f"🎉 {interaction.user.mention} **BRAVO !** Tu as trouvé **{secret}** en **{essais} essai(s)** !"
        )

# ─── JEU 4 : PIERRE FEUILLE CISEAUX ──────────────────────────────────────────

@bot.tree.command(name="pfc", description="Pierre, Feuille ou Ciseaux contre le bot !")
@app_commands.describe(choix="pierre, feuille ou ciseaux")
@app_commands.choices(choix=[
    app_commands.Choice(name="Pierre 🪨", value="pierre"),
    app_commands.Choice(name="Feuille 📄", value="feuille"),
    app_commands.Choice(name="Ciseaux ✂️", value="ciseaux"),
])
async def pfc(interaction: discord.Interaction, choix: app_commands.Choice[str]):
    options = ["pierre", "feuille", "ciseaux"]
    bot_choix = random.choice(options)
    emojis = {"pierre": "🪨", "feuille": "📄", "ciseaux": "✂️"}

    joueur = choix.value
    if joueur == bot_choix:
        resultat = "🤝 Égalité !"
    elif (joueur == "pierre" and bot_choix == "ciseaux") or \
         (joueur == "feuille" and bot_choix == "pierre") or \
         (joueur == "ciseaux" and bot_choix == "feuille"):
        resultat = "🏆 Tu as gagné !"
    else:
        resultat = "🤖 Le bot a gagné !"

    await interaction.response.send_message(
        f"{interaction.user.mention} → {emojis[joueur]} vs {emojis[bot_choix]}\n**{resultat}**"
    )

# ─── LANCEMENT ────────────────────────────────────────────────────────────────

bot.run(TOKEN)
