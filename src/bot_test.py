# src/bot_test.py
import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

# Cargar token desde .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

@bot.event
async def on_ready():
    try:
        # ⚠️ Reemplaza con el ID real de tu servidor
        GUILD_ID = 1423117241704124478
        guild = discord.Object(id=GUILD_ID)

        synced = await tree.sync(guild=guild)
        print(f"✅ Bot conectado como {bot.user}")
        print(f"🔧 Comandos sincronizados en {GUILD_ID}: {[cmd.name for cmd in synced]}")
    except Exception as e:
        print(f"⚠️ Error al sincronizar comandos: {e}")

# --- Comando de prueba ---
@tree.command(name="ping", description="Responde con pong")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("🏓 pong!")

if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("❌ DISCORD_TOKEN no encontrado en .env")
    bot.run(TOKEN)