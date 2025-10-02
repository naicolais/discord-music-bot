# 🎵 Discord Music Bot

Bot de música para Discord con **slash commands** (`/join`, `/play`, `/pause`, `/resume`, `/skip`, `/stop`, `/leave`, `/now`), basado en `discord.py`, `yt-dlp` y `FFmpeg`.

## 🚀 Características
- Reproduce música desde YouTube (URL o búsqueda).
- Cola de canciones con reproducción secuencial.
- Comandos slash modernos (no requiere prefijos).
- Control de reproducción: pausa, resume, skip, stop.
- Comando `/now` para mostrar la canción actual.
- Para los k

## 📦 Requisitos
- Python 3.10+
- FFmpeg instalado y accesible en el PATH (`ffmpeg -version` debe funcionar en terminal).
- Token de bot de Discord (guardar en archivo `.env`).

## ⚙️ Instalación
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/TU_USUARIO/discord-music-bot.git
   cd discord-music-bot