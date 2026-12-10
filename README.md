# Bot Discord Sederhana dengan Python

Project ini berisi bot Discord untuk membantu mengelola tugas dan progress proyek,
dengan integrasi AI (Groq) yang sifatnya opsional.

## Perintah yang tersedia

Bot ini memakai slash command (`/`), bukan prefix `!`:

| Perintah | Fungsi |
| --- | --- |
| `/ping` | Cek apakah bot aktif |
| `/hello [nama]` | Menyapa pengguna |
| `/help` | Lihat daftar perintah |
| `/ask <pertanyaan>` | Tanya soal prioritas, risiko, atau progress proyek |
| `/taskadd <tugas> [prioritas] [tanggal]` | Tambah tugas ke checklist |
| `/tasklist` | Lihat daftar tugas |
| `/taskdone <nomor>` | Tandai tugas selesai |
| `/taskupdate <nomor> [prioritas] [tanggal]` | Ubah prioritas atau deadline tugas |
| `/taskdelete <nomor>` | Hapus tugas dari checklist |
| `/taskclear` | Hapus semua tugas yang sudah selesai |
| `/status` | Ringkasan status proyek |
| `/joke` | Dapatkan saran manajemen ringan |
| `/time` | Lihat waktu sekarang |

## Langkah cepat

1. Install dependency:
   ```bash
   pip install -r requirements.txt
   ```

2. Siapkan token bot Discord:
   - Buka https://discord.com/developers/applications
   - Buat aplikasi dan tambahkan bot
   - Copy token bot

3. Jalankan bot:
   ```bash
   set DISCORD_TOKEN=your_bot_token_here
   python bot.py
   ```

   Jika Anda menggunakan PowerShell:
   ```powershell
   $env:DISCORD_TOKEN="your_bot_token_here"
   python bot.py
   ```

4. Undang bot ke server Anda dengan URL OAuth2:
   - "bot" scope
   - permission: `Send Messages`

## Variabel environment

Semua variabel dibaca dari environment atau dari file `.env` di root project
(lihat `.env.example`).

| Variabel | Wajib | Keterangan |
| --- | --- | --- |
| `DISCORD_TOKEN` | Ya | Token bot dari Discord Developer Portal |
| `GROQ_API_KEY` | Tidak | Jika diisi, `/ask` memakai model Groq |
| `DISCORD_GUILD_ID` | Tidak | Jika diisi, slash command di-sync hanya ke guild tersebut |

## Catatan

Pastikan fitur "Message Content Intent" diaktifkan di portal Discord Developer untuk bot Anda.

## Cara berkontribusi

1. Buat branch baru dari branch default:
   ```bash
   git checkout feature/bot-discord-clean
   git pull
   git checkout -b nama-perubahan-anda
   ```
2. Lakukan perubahan, lalu commit:
   ```bash
   git add .
   git commit -m "feat: deskripsi singkat perubahan"
   ```
3. Push branch dan buka pull request ke `feature/bot-discord-clean`.
4. Pastikan `python bot.py` masih bisa dijalankan sebelum PR di-merge.

Gunakan pesan commit yang deskriptif, misalnya `fix:`, `feat:`, atau `docs:`.
