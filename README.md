# Bot Discord Sederhana dengan Python

Project ini berisi bot Discord sederhana yang merespons perintah:

- `!ping` → membalas `Pong!`
- `!hello` → menyapa pengguna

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

## Catatan

Pastikan fitur "Message Content Intent" diaktifkan di portal Discord Developer untuk bot Anda.
