# Discord Notes Bot

Stores notes and mentions with reminders.

## The Problem

I struggled with keeping track of things, and as I use discord a lot, having a bot would help keep me on track of things even when not focused.

## How It Works

Using discord.py and a discord app created through Discord's website, I interact with my account through apps and commands to keep myself up to date. 

## Tech Stack

- **Language:** Python
- **Libraries:** discord.py, python-openenv
- **External tools:** discord.py

## Setup

Step-by-step: how does someone who just cloned your repo get it
running?

Make sure to have python 3.10+ installed. Run in your terminal

```bash
git clone https://github.com/you/your-project
cd your-project
python -m pip install -r requirements.txt
```
to set up the directory. 
Create a discord bot through Discord's website, get its token, and install it to your account. Make sure the application.commands scope is available on download. Please do not leak the token.
Then, add an .env file to your directory and add to it:
    BOT_TOKEN= #add bot token here

Run main.py to get it started.

All commands (note, notes, delete_note) should be accessible from anywhere.

## Usage
/note -> gives specified note by note name.

/notes -> lists all notes in directory.

/delete_note -> deletes specified note by note name. Needs confirmation!

Right click on any message, hover over apps, hover over `Notes *w*`, and click Save as note. give a name, and it will save to the notes directory in the project directory.

Usage Video linked in [youtube](https://youtu.be/EUWj9JtQ7SI)

## Roadmap

Plan to make:
- a reminders system where i can save remimnders that will ping me at a specified time
- a better system to sort through all the notes
- better visuals

## Author

Vincent Lee

[Github](https://github.com/VincentDahoonLee)