import os
import random
import sqlite3
from datetime import datetime
from pathlib import Path

import discord
from discord.ext import commands

try:
    from groq import Groq
except ImportError:
    Groq = None


JOKES = [
    "Rencana yang jelas lebih baik daripada deadline yang kabur.",
    "Satu meeting tanpa keputusan adalah dua masalah yang menunggu.",
    "Progress kecil yang konsisten lebih baik daripada ambisi besar yang tertunda.",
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

DB_PATH = Path(__file__).resolve().parent / "tasks.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            priority TEXT NOT NULL DEFAULT 'medium',
            due_date TEXT,
            created_at TEXT NOT NULL
        )
        """
    )

    # Migrasi untuk database lama yang belum punya kolom priority/due_date
    try:
        cur.execute("SELECT priority FROM tasks LIMIT 1")
    except sqlite3.OperationalError:
        cur.execute("ALTER TABLE tasks ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'")

    try:
        cur.execute("SELECT due_date FROM tasks LIMIT 1")
    except sqlite3.OperationalError:
        cur.execute("ALTER TABLE tasks ADD COLUMN due_date TEXT")

    conn.commit()
    conn.close()


init_db()

intents = discord.Intents.default()
intents.message_content = False

bot = commands.Bot(command_prefix="!", intents=intents)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = None
use_groq_ai = False
if GROQ_API_KEY and Groq is not None:
    try:
        client = Groq(api_key=GROQ_API_KEY)
        use_groq_ai = True
    except Exception as exc:
        print(f"Failed to initialize Groq client: {exc}")


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print("Bot is ready!")
    try:
        guild_id = os.getenv("DISCORD_GUILD_ID")
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            synced = await bot.tree.sync(guild=guild)
            print(f"Synced {len(synced)} slash commands to guild {guild_id}")
        else:
            synced = await bot.tree.sync()
            print(f"Synced {len(synced)} slash commands globally")
    except Exception as exc:
        print(f"Failed to sync commands: {exc}")


def get_tasks_from_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, task, done, priority, due_date FROM tasks ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows


def smart_reply(question: str) -> str:
    global use_groq_ai
    q = question.lower().strip()

    if not q:
        return "Silakan ajukan pertanyaan atau ketik /help."

    task_context = ""
    tasks = get_tasks_from_db()
    if tasks:
        pending = [f"{task_id}. {task} [{priority}]" + (f" - due: {due_date}" if due_date else "") for task_id, task, done, priority, due_date in tasks if not done]
        done = [f"{task_id}. {task} [{priority}]" + (f" - due: {due_date}" if due_date else "") for task_id, task, done, priority, due_date in tasks if done]
        task_context = "Daftar tugas saat ini:\n"
        if pending:
            task_context += "Belum selesai:\n" + "\n".join(pending) + "\n"
        if done:
            task_context += "Selesai:\n" + "\n".join(done)

    if use_groq_ai and client is not None:
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "Kamu adalah asisten project manager yang profesional, ringkas, dan fokus pada tugas, prioritas, timeline, risiko, dan progress. Jawab singkat dalam bahasa Indonesia, hindari basa-basi. Jika ada data tugas, gunakan data tersebut saat menjawab."},
                    {"role": "user", "content": f"{task_context}\n\nPertanyaan: {question}"},
                ],
                temperature=0.5,
            )
            if response and getattr(response, "choices", None):
                text = response.choices[0].message.content
                if text:
                    return text
        except Exception as exc:
            print(f"Groq AI error: {exc}")
            use_groq_ai = False

    if task_context and any(word in q for word in ["apa", "siapa", "mana", "status", "progress", "sudah", "belum", "tugas"]):
        pending_count = sum(1 for _, _, done, _, _ in tasks if not done)
        done_count = sum(1 for _, _, done, _, _ in tasks if done)
        return f"Saat ini ada {pending_count} tugas belum selesai dan {done_count} tugas selesai."

    if any(word in q for word in ["halo", "hai", "hello", "hi"]):
        return "Halo! Saya asisten project manager. Saya bisa bantu rangkum prioritas, tugas, timeline, dan risiko. Coba /help untuk melihat fitur saya."
    if any(word in q for word in ["jam", "waktu", "time"]):
        now = datetime.now().strftime("%H:%M:%S")
        return f"Saat ini pukul {now}."
    if any(word in q for word in ["prioritas", "priority", "urgent"]):
        return "Prioritas utama: fokus pada hal yang memengaruhi deadline, risiko, dan nilai bisnis."
    if any(word in q for word in ["risiko", "risk", "masalah"]):
        return "Risiko yang perlu diawasi: keterlambatan, dependency, dan komunikasi yang tidak jelas."
    if any(word in q for word in ["timeline", "deadline", "target"]):
        return "Timeline harus jelas: tentukan milestone, owner, dan batas akhir setiap task."
    if any(word in q for word in ["lucu", "joke", "tertawa"]):
        return random.choice(JOKES)
    if any(word in q for word in ["quote", "motivasi", "semangat"]):
        return "“Kejelasan jadwal dan tanggung jawab adalah fondasi proyek yang sehat.”"
    if any(word in q for word in ["kode", "python", "discord"]):
        return "Saya bisa bantu mengatur progress, task, dan komunikasi proyek, bukan hanya coding."
    if any(word in q for word in ["siapa", "nama", "who"]):
        return "Saya adalah asisten project manager berbasis bot Discord yang membantu mengatur prioritas dan progress proyek."
    return "Saya fokus membantu mengatur tugas, prioritas, timeline, dan risiko proyek. Coba /help atau /ask <pertanyaan>."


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
        "• /ask <pertanyaan> - tanyakan prioritas, risiko, atau progress proyek\n"
        "• /taskadd <tugas> [prioritas] [tanggal] - tambah tugas\n"
        "• /tasklist - lihat daftar tugas\n"
        "• /taskdone <nomor> - tandai tugas selesai\n"
        "• /taskdelete <nomor> - hapus tugas\n"
        "• /taskclear - hapus semua tugas yang sudah selesai\n"
        "• /joke - dapatkan saran manajemen ringan\n"
        "• /time - lihat waktu sekarang\n"
        "• /about - info singkat tentang bot"
    )
    await interaction.response.send_message(help_text)


@bot.tree.command(name="ask", description="Tanyakan soal project management")
async def ask(interaction: discord.Interaction, question: str):
    await interaction.response.send_message(smart_reply(question))


@bot.tree.command(name="joke", description="Dapatkan lelucon singkat")
async def joke(interaction: discord.Interaction):
    await interaction.response.send_message(random.choice(JOKES))


@bot.tree.command(name="time", description="Lihat waktu sekarang")
async def time_command(interaction: discord.Interaction):
    now = datetime.now().strftime("%H:%M:%S")
    await interaction.response.send_message(f"Sekarang pukul {now}")


@bot.tree.command(name="about", description="Lihat info singkat tentang bot")
async def about(interaction: discord.Interaction):
    rows = get_tasks_from_db()
    total = len(rows)
    done = sum(1 for _, _, completed, _, _ in rows if completed)
    ai_status = "aktif" if use_groq_ai else "nonaktif"
    message = (
        "Bot manajemen proyek untuk Discord.\n"
        f"• Tugas tercatat: {total} (selesai: {done})\n"
        f"• Integrasi AI: {ai_status}\n"
        f"• Library: discord.py {discord.__version__}\n"
        "Ketik /help untuk melihat semua perintah."
    )
    await interaction.response.send_message(message)


@bot.tree.command(name="taskadd", description="Tambah tugas ke checklist")
async def task_add(interaction: discord.Interaction, task: str, priority: str = "medium", due_date: str | None = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (task, done, priority, due_date, created_at) VALUES (?, ?, ?, ?, ?)",
        (task, 0, priority.lower(), due_date, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    await interaction.response.send_message(f"Tugas ditambahkan: {task} | prioritas: {priority.lower()}" + (f" | deadline: {due_date}" if due_date else ""))


@bot.tree.command(name="tasklist", description="Lihat daftar tugas")
async def task_list(interaction: discord.Interaction):
    rows = get_tasks_from_db()
    if not rows:
        await interaction.response.send_message("Checklist kosong.")
        return

    lines = []
    for task_id, task, done, priority, due_date in rows:
        status = "✅" if done else "⬜"
        due_text = f" | due: {due_date}" if due_date else ""
        lines.append(f"{task_id}. {status} {task} | priority: {priority}{due_text}")

    await interaction.response.send_message("Checklist tugas:\n" + "\n".join(lines))


@bot.tree.command(name="taskdone", description="Tandai tugas selesai")
async def task_done(interaction: discord.Interaction, index: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT task FROM tasks WHERE id = ?", (index,))
    row = cur.fetchone()
    if row:
        cur.execute("UPDATE tasks SET done = 1 WHERE id = ?", (index,))
        conn.commit()
        conn.close()
        await interaction.response.send_message(f"Tugas selesai: {row[0]}")
    else:
        conn.close()
        await interaction.response.send_message("Nomor tugas tidak valid.")


@bot.tree.command(name="taskdelete", description="Hapus tugas dari checklist")
async def task_delete(interaction: discord.Interaction, index: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT task FROM tasks WHERE id = ?", (index,))
    row = cur.fetchone()
    if row:
        cur.execute("DELETE FROM tasks WHERE id = ?", (index,))
        conn.commit()
        conn.close()
        await interaction.response.send_message(f"Tugas dihapus: {row[0]}")
    else:
        conn.close()
        await interaction.response.send_message("Nomor tugas tidak valid.")


@bot.tree.command(name="taskclear", description="Hapus semua tugas yang sudah selesai")
async def task_clear(interaction: discord.Interaction):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM tasks WHERE done = 1")
    count = cur.fetchone()[0]
    if count == 0:
        conn.close()
        await interaction.response.send_message("Tidak ada tugas selesai yang bisa dihapus.")
        return

    cur.execute("DELETE FROM tasks WHERE done = 1")
    conn.commit()
    conn.close()
    await interaction.response.send_message(f"{count} tugas selesai dihapus dari checklist.")


@bot.tree.command(name="taskupdate", description="Perbarui prioritas atau deadline tugas")
async def task_update(interaction: discord.Interaction, index: int, priority: str | None = None, due_date: str | None = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT task FROM tasks WHERE id = ?", (index,))
    row = cur.fetchone()
    if not row:
        conn.close()
        await interaction.response.send_message("Nomor tugas tidak valid.")
        return

    if priority is None and due_date is None:
        conn.close()
        await interaction.response.send_message("Berikan minimal satu perubahan: prioritas atau deadline.")
        return

    updates = []
    values = []
    if priority is not None:
        updates.append("priority = ?")
        values.append(priority.lower())
    if due_date is not None:
        updates.append("due_date = ?")
        values.append(due_date)
    values.append(index)

    cur.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    await interaction.response.send_message(f"Tugas diperbarui: {row[0]}")


@bot.tree.command(name="status", description="Lihat ringkasan status proyek")
async def status_summary(interaction: discord.Interaction):
    rows = get_tasks_from_db()
    if not rows:
        await interaction.response.send_message("Belum ada tugas.")
        return

    total = len(rows)
    done = sum(1 for _, _, completed, _, _ in rows if completed)
    pending = total - done

    pending_by_priority = {}
    for _, _, completed, priority, _ in rows:
        if completed:
            continue
        key = (priority or "medium").lower()
        pending_by_priority[key] = pending_by_priority.get(key, 0) + 1

    order = {"high": 0, "medium": 1, "low": 2}
    priority_lines = [
        f"• Prioritas {name} belum selesai: {count}"
        for name, count in sorted(pending_by_priority.items(), key=lambda item: order.get(item[0], 3))
    ]

    message = "\n".join(
        [
            "Ringkasan proyek:",
            f"• Total tugas: {total}",
            f"• Selesai: {done}",
            f"• Belum selesai: {pending}",
            *priority_lines,
        ]
    )
    await interaction.response.send_message(message)


if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set. Set it in your environment or .env file.")
    bot.run(token)
