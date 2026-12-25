import os
import sqlite3
from pathlib import Path

import discord
from discord.ext import commands


DATABASE = Path(__file__).with_name("meslek_database.db")
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    activity=discord.Game(name="!meslekler veya !meslek <arama>"),
)


def find_jobs(search=""):
    with sqlite3.connect(DATABASE) as db:
        sql = """
            SELECT meslek_adi, kategori_sektor, gerekli_egitim_duzeyi,
                   temel_gorevler, gerekli_beceriler,
                   ortalama_aylik_maas_araligi_tl
            FROM meslekler
        """
        params = ()
        if search:
            sql += " WHERE meslek_adi LIKE ? OR kategori_sektor LIKE ?"
            params = (f"%{search}%", f"%{search}%")
        return db.execute(sql + " ORDER BY meslek_adi LIMIT 10", params).fetchall()


@bot.command()
async def meslekler(ctx):
    jobs = find_jobs()
    await ctx.send(
        "\n".join(f"- {name} ({sector})" for name, sector, *_ in jobs)
        or "Meslek bulunamadı."
    )


@bot.command(name="meslek")
async def meslek_bilgi(ctx, *, search: str):
    jobs = find_jobs(search)
    if not jobs:
        await ctx.send("Meslek bulunamadı.")
        return

    name, sector, education, duties, skills, salary = jobs[0]
    await ctx.send(
        f"**{name}** | {sector}\nEğitim: {education}\n"
        f"Görevler: {duties}\nBeceriler: {skills}\nMaaş: {salary}"
    )
@bot.command(name="meslek_arama")
async def meslek_arama(ctx):
    await ctx.send(f"Niteliklerin nedir?")
    response = await bot.wait_for("message", check=lambda m: m.author == ctx.author)
    user_skills = [
        skill.strip() for skill in response.content.lower().split(",")
    ]
    if any("ankle break" in skill for skill in user_skills):
        await ctx.send(
            "Ankle break! 🔥\n"
            "https://www.youtube.com/shorts/kqgSSHVuqTc"
        )
        return
    await ctx.send("İlgi alanların nedir?")
    response = await bot.wait_for("message", check=lambda m: m.author == ctx.author)
    user_interests = [
        interest.strip() for interest in response.content.lower().split(",")
    ]
    if any("futbol" in interest for interest in user_interests):
        await ctx.send(
            "Futbolcusun! ⚽\n"
            "https://www.youtube.com/shorts/Z3Z9NyvfZO8"
        )
        return
    await ctx.send("Aradığın meslek türü nedir?")
    response = await bot.wait_for(
        "message", check=lambda m: m.author == ctx.author
    )
    user_job_type = response.content.lower()
    jobs = find_jobs(user_job_type)
    await ctx.send(
        "\n".join(f"- {name} ({sector})" for name, sector, *_ in jobs)
        or "Bu türde meslek bulunamadı."
    )

if __name__ == "__main__":
    token = ("pirate_token")
    if not token:
        raise RuntimeError("DISCORD_BOT_TOKEN ortam değişkeni tanımlı değil.")
    bot.run(token)
