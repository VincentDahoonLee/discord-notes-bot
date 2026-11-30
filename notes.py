import math
import re
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

NOTES_DIR = Path(__file__).parent / "notes"
NOTES_DIR.mkdir(exist_ok=True)
PAGE_SIZE = 10
CONTEXTS = app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True)
INSTALLS = app_commands.AppInstallationType(guild=True, user=True)

def clean_name(name: str) -> str:
    # make sure file name only has alphanumeric + "_" and "-"
    return re.sub(r"[^\w\- ]", "", name).strip()[:50]


def note_path(name: str) -> Path | None:
    name = clean_name(name)
    if name:
        return NOTES_DIR / f"{name}.md"
    else:
        return None

def all_notes() -> list[str]:
    return sorted(p.stem for p in NOTES_DIR.glob("*.md"))

class NameModal(discord.ui.Modal, title="Save as note"):
    name = discord.ui.TextInput(label="Note name", max_length=50)

    def __init__(self, message: discord.Message):
        super().__init__()
        self.message = message

    async def on_submit(self, interaction: discord.Interaction):
        path = note_path(self.name.value)
        if path is None:
            await interaction.response.send_message("That name has no usable characters.", ephemeral=True)
            return
        if path.exists():
            await interaction.response.send_message(f"A note named `{path.stem}` already exists.", ephemeral=True)
            return

        m = self.message
        text = m.content
        if m.attachments:
            text += "\n\nAttachments:\n" + "\n".join(a.url for a in m.attachments)

        path.write_text(
            f"# {path.stem}\n`From {m.author} on {m.created_at:%Y-%m-%d %H:%M}`\n\n{text}",
            encoding="utf-8",
        )
        await interaction.response.send_message(f"Saved as `{path.stem}`", ephemeral=True)


class NotesPager(discord.ui.View):
    def __init__(self, page: int = 0):
        super().__init__(timeout=120)
        self.page = page
        self.refresh()

    def total_pages(self) -> int:
        return max(1, math.ceil(len(all_notes()) / PAGE_SIZE))

    def refresh(self):
        # min and max pages, and disable buttons at edges
        self.page = max(0, min(self.page, self.total_pages() - 1))
        self.prev.disabled = self.page == 0
        self.next.disabled = self.page >= self.total_pages() - 1

    def make_embed(self) -> discord.Embed:
        notes = all_notes()
        start = self.page * PAGE_SIZE
        chunk = notes[start:start + PAGE_SIZE]
        desc = "\n".join(f"{start + i}. {n}" for i, n in enumerate(chunk, 1)) or "No notes yet."
        embed = discord.Embed(title="Notes", description=desc)
        embed.set_footer(text=f"Page {self.page + 1}/{self.total_pages()} • {len(notes)} total")
        return embed

    @discord.ui.button(label="< Prev", style=discord.ButtonStyle.secondary)
    async def prev(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.page -= 1
        self.refresh()
        await interaction.response.edit_message(embed=self.make_embed(), view=self)

    @discord.ui.button(label="Next >", style=discord.ButtonStyle.secondary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.page += 1
        self.refresh()
        await interaction.response.edit_message(embed=self.make_embed(), view=self)


class ConfirmDeleteModal(discord.ui.Modal, title="Confirm delete"):
    confirm = discord.ui.TextInput(label="Retype the note name to confirm")

    def __init__(self, path: Path):
        super().__init__()
        self.path = path
        self.confirm.placeholder = path.stem  # shows the name as a hint

    async def on_submit(self, interaction: discord.Interaction):
        if self.confirm.value.strip() != self.path.stem:
            await interaction.response.send_message(
                "Name didn't match.", ephemeral=True
            )
            return

        self.path.unlink(missing_ok=True)
        await interaction.response.send_message(f"Deleted `{self.path.stem}`.", ephemeral=True)

class Notes(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.save_menu = app_commands.ContextMenu(
            name="Save as Note",
            callback=self.save_note,
            allowed_contexts=CONTEXTS,
            allowed_installs=INSTALLS,
        )

    async def cog_load(self):
        self.bot.tree.add_command(self.save_menu)

    async def cog_unload(self):
        self.bot.tree.remove_command(self.save_menu.name, type=self.save_menu.type)

    async def save_note(self, interaction: discord.Interaction, message: discord.Message):
        if not message.content and not message.attachments:
            await interaction.response.send_message("That message is empty.", ephemeral=True)
            return
        await interaction.response.send_modal(NameModal(message))


    @app_commands.command(name="notes", description="View all notes")
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.allowed_installs(guilds=True, users=True)
    @app_commands.describe(page="Page number")
    async def notes(self, interaction: discord.Interaction, page: int = 1):
        view = NotesPager(page - 1)
        await interaction.response.send_message(embed=view.make_embed(), view=view)
    
    @app_commands.command(name="note", description="Open a saved note")
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.allowed_installs(guilds=True, users=True)
    @app_commands.describe(name="Name of the note")
    async def note(self, interaction: discord.Interaction, name: str):
        path = note_path(name)
        if path is None or not path.exists():
            await interaction.response.send_message(f"No note named `{name}`.", ephemeral=True)
            return

        await interaction.response.send_message(file=discord.File(path), ephemeral=True)

    @app_commands.command(name="delete_note", description="Delete a note")
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.allowed_installs(guilds=True, users=True)
    @app_commands.describe(name="Name of the note to delete")
    async def delete_note(self, interaction: discord.Interaction, name: str):
        path = note_path(name)
        if path is None or not path.exists():
            await interaction.response.send_message(f"No note named `{name}`.", ephemeral=True)
            return

        await interaction.response.send_modal(ConfirmDeleteModal(path))

async def setup(bot: commands.Bot):
    await bot.add_cog(Notes(bot))