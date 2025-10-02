# src/bot.py
import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

from music import GuildMusicPlayer  # Importamos la lógica de música

# Cargar token desde .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# Diccionario para manejar un reproductor por servidor
players: dict[int, GuildMusicPlayer] = {}

def get_player(guild_id: int) -> GuildMusicPlayer:
    if guild_id not in players:
        players[guild_id] = GuildMusicPlayer(guild_id)
    return players[guild_id]

@bot.event
async def on_ready():
    try:
        # ⚠️ Reemplaza con el ID real de tu servidor
        GUILD_ID = 571892714468016149
        guild = discord.Object(id=GUILD_ID)
        synced = await tree.sync(guild=guild)
        print(f"✅ Bot conectado como {bot.user}")
        print(f"🔧 Comandos sincronizados en {GUILD_ID}: {[cmd.name for cmd in synced]}")
    except Exception as e:
        print(f"⚠️ Error al sincronizar comandos: {e}")

# --- Comandos de música ---

@tree.command(name="join", description="Unir el bot al canal de voz actual")
async def join(interaction: discord.Interaction):
    if not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.response.send_message("Debes estar en un canal de voz.", ephemeral=True)

    channel = interaction.user.voice.channel
    player = get_player(interaction.guild_id)
    await player.ensure_voice(channel)
    await interaction.response.send_message(f"Conectado a: {channel.name}")

@tree.command(name="play", description="Reproducir una canción por URL o búsqueda")
@app_commands.describe(query="URL de YouTube o texto de búsqueda")
async def play(interaction: discord.Interaction, query: str):
    if not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.response.send_message("Debes estar en un canal de voz.", ephemeral=True)

    await interaction.response.defer()  # avisamos que estamos procesando

    player = get_player(interaction.guild_id)
    await player.ensure_voice(interaction.user.voice.channel)
    track = await player.add_query(query)

    if player.current and player.current.title == track.title:
        msg = f"▶️ Reproduciendo ahora: **{track.title}**"
    else:
        msg = f"➕ Añadido a la cola: **{track.title}**"
    await interaction.followup.send(msg)

@tree.command(name="pause", description="Pausar la reproducción")
async def pause(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    player.pause()
    await interaction.response.send_message("⏸️ Pausado.")

@tree.command(name="resume", description="Reanudar la reproducción")
async def resume(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    player.resume()
    await interaction.response.send_message("▶️ Reanudado.")

@tree.command(name="skip", description="Saltar la canción actual")
async def skip(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    player.skip()
    await interaction.response.send_message("⏭️ Saltada.")

@tree.command(name="stop", description="Detener y limpiar la cola")
async def stop(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    await player.stop()
    await interaction.response.send_message("🛑 Detenido y cola vaciada.")

@tree.command(name="leave", description="Desconectar del canal de voz")
async def leave(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    await player.disconnect()
    await interaction.response.send_message("👋 Desconectado.")

@tree.command(name="now", description="Mostrar la canción actual")
async def now(interaction: discord.Interaction):
    player = get_player(interaction.guild_id)
    if player.current:
        await interaction.response.send_message(
            f"🎶 Sonando: **{player.current.title}**\n{player.current.page}"
        )
    else:
        await interaction.response.send_message("No hay reproducción activa.")

# --- Ejecutar el bot ---
if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("❌ DISCORD_TOKEN no encontrado en .env")
    bot.run(TOKEN)