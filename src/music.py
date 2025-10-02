# src/music.py
import asyncio
from typing import Optional
import discord
from yt_dlp import YoutubeDL

# Configuración de yt-dlp
YTDL_OPTS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "auto",
}
FFMPEG_OPTS = {
    "options": "-vn",
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5"
}

ytdl = YoutubeDL(YTDL_OPTS)

class Track:
    """Representa una canción en la cola"""
    def __init__(self, title: str, url: str, webpage_url: str):
        self.title = title
        self.url = url
        self.page = webpage_url

class GuildMusicPlayer:
    """Maneja la música de un servidor (guild)"""
    def __init__(self, guild_id: int):
        self.guild_id = guild_id
        self.voice_client: Optional[discord.VoiceClient] = None
        self.queue: asyncio.Queue[Track] = asyncio.Queue()
        self.play_next = asyncio.Event()
        self.current: Optional[Track] = None
        self._player_task: Optional[asyncio.Task] = None

    async def ensure_voice(self, channel: discord.VoiceChannel):
        """Conectar o mover el bot al canal de voz"""
        if self.voice_client and self.voice_client.channel == channel:
            return
        if self.voice_client and self.voice_client.is_connected():
            await self.voice_client.move_to(channel)
        else:
            self.voice_client = await channel.connect()

    async def add_query(self, query: str) -> Track:
        """Buscar canción y añadirla a la cola"""
        info = ytdl.extract_info(query, download=False)
        if "entries" in info:
            info = info["entries"][0]
        track = Track(
            title=info.get("title", "Unknown"),
            url=info.get("url"),
            webpage_url=info.get("webpage_url", query)
        )
        await self.queue.put(track)

        # Arranca el loop si no está activo
        if not self._player_task or self._player_task.done():
            self._player_task = asyncio.create_task(self._player_loop())

        return track

    async def _player_loop(self):
        """Loop que reproduce canciones de la cola"""
        while True:
            self.play_next.clear()
            self.current = await self.queue.get()

            if not self.voice_client:
                await asyncio.sleep(0.5)
                continue

            source = discord.FFmpegPCMAudio(self.current.url, **FFMPEG_OPTS)
            self.voice_client.play(
                source,
                after=lambda e: self._after_play(e)
            )
            await self.play_next.wait()

            if self.queue.empty() and (not self.voice_client or not self.voice_client.is_playing()):
                self.current = None
                break

    def _after_play(self, error: Optional[Exception]):
        if error:
            print(f"[Guild {self.guild_id}] Error: {error}")
        self.play_next.set()

    def pause(self):
        if self.voice_client and self.voice_client.is_playing():
            self.voice_client.pause()

    def resume(self):
        if self.voice_client and self.voice_client.is_paused():
            self.voice_client.resume()

    def skip(self):
        if self.voice_client and self.voice_client.is_playing():
            self.voice_client.stop()

    async def stop(self):
        while not self.queue.empty():
            try:
                self.queue.get_nowait()
                self.queue.task_done()
            except asyncio.QueueEmpty:
                break
        if self.voice_client:
            self.voice_client.stop()

    async def disconnect(self):
        await self.stop()
        if self.voice_client:
            await self.voice_client.disconnect()
            self.voice_client = None