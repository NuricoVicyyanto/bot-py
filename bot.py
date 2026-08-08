import os
import random
from datetime import datetime
from pathlib import Path

import discord
from discord.ext import commands


JOKES = [
    "Kenapa programmer takut mati? Karena ada bug yang nggak bisa di-fix.",
    "Apa bedanya kopi dan programmer? Kopi bisa bikin ngantuk, programmer bikin bug.",
    "Kenapa komputer selalu dingin? Karena dia lagi tidak mengerti apa-apa.",
]


def load_env_file():
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()

intents = discord.Intents.default()

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print("Bot is ready!")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as exc:
        print(f"Failed to sync commands: {exc}")


def smart_reply(question: str) -> str:
    q = question.lower().strip()

    if not q:
        return "Silakan ajukan pertanyaan atau ketik /help."
    if any(word in q for word in ["halo", "hai", "hello", "hi"]):
        return "Halo! Saya bot Discord yang bisa bantu dengan perintah sederhana. Coba /help untuk melihat fitur saya."
    if any(word in q for word in ["jam", "waktu", "time"]):
        now = datetime.now().strftime("%H:%M:%S")
        return f"Sekarang pukul {now}."
    if any(word in q for word in ["cuaca", "weather"]):
        return "Saya belum bisa cek cuaca langsung, tapi saya bisa bantu cari informasi kota atau rekomendasi aktivitas."
    if any(word in q for word in ["lucu", "joke", "tertawa"]):
        return random.choice(JOKES)
    if any(word in q for word in ["quote", "motivasi", "semangat"]):
        return "“Langkah kecil hari ini bisa jadi kemenangan besar besok.”"
    if any(word in q for word in ["kode", "python", "discord"]):
        return "Saya bisa bantu dengan bot Discord Python, slash command, dan logika sederhana."
    if any(word in q for word in ["siapa", "nama", "who"]):
        return "Saya adalah bot Discord pintar sederhana yang dibuat dengan Python."
    return "Saya belum paham maksudmu, tetapi Anda bisa mencoba /help atau /ask <pertanyaan>."


@bot.tree.command(name="ping", description="Cek apakah bot aktif")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong!")


@bot.tree.command(name="hello", description="Sapa pengguna")
async def hello(interaction: discord.Interaction, name: str | None = None):
    display_name = name or interaction.user.display_name
    await interaction.response.send_message(f"Halo, {display_name}!")


@bot.tree.command(name="help", description="Lihat daftar perintah bot")
async def help_command(interaction: discord.Interaction):
    help_text = (
        "Perintah yang tersedia:\n"
        "• /ping - cek status bot\n"
        "• /hello - sapa pengguna\n"
        "• /ask <pertanyaan> - tanya bot dengan logika sederhana\n"
        "• /joke - dapatkan lelucon singkat\n"
        "• /time - lihat waktu sekarang"
    )
    await interaction.response.send_message(help_text)


@bot.tree.command(name="ask", description="Tanya bot dengan logika sederhana")
async def ask(interaction: discord.Interaction, question: str):
    await interaction.response.send_message(smart_reply(question))


@bot.tree.command(name="joke", description="Dapatkan lelucon singkat")
async def joke(interaction: discord.Interaction):
    await interaction.response.send_message(random.choice(JOKES))


@bot.tree.command(name="time", description="Lihat waktu sekarang")
async def time_command(interaction: discord.Interaction):
    now = datetime.now().strftime("%H:%M:%S")
    await interaction.response.send_message(f"Sekarang pukul {now}")


if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set. Set it in your environment or .env file.")
    bot.run(token)
