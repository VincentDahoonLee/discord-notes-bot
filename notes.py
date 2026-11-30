import re
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

NOTES_DIR = Path(__file__).parent / "notes"
NOTES_DIR.mkdir(exist_ok=True)


def clean_name(name: str) -> str:
    # make sure file name only has alphanumeric + "_" and "-"
    return re.sub(r"[^\w\- ]", "", name).strip()[:50]


def note_path(name: str) -> Path | None:
    name = clean_name(name)
    if name:
        return NOTES_DIR / f"{name}.md"
    else:
        return None


class Notes(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="note", description="Open a saved note")
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.describe(name="Name of the note")
    async def note(self, interaction: discord.Interaction, name: str):
        path = note_path(name)
        if path is None or not path.exists():
            await interaction.response.send_message(f"No note named `{name}`.", ephemeral=True)
            return

        await interaction.response.send_message(file=discord.File(path), ephemeral=True)



async def setup(bot: commands.Bot):
    await bot.add_cog(Notes(bot))