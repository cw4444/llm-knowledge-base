# kb — your personal knowledge base, powered by AI

You collect articles, papers, PDFs, whatever. You tell the AI to make sense of it. You ask it questions. That's it.

No databases. No complicated setup. Everything is just files on your computer that you can open in any text editor.

---

## What does it actually do?

1. You **add** stuff — paste in a URL, drop in a PDF, add a text file
2. You run **compile** — the AI reads everything and writes you a neat wiki: summaries, linked articles, an index
3. You **ask** it questions — "what are the main arguments in these papers?" / "summarise everything about X" — and it answers based on what you gave it

The wiki it creates is just normal `.md` (Markdown) files in a folder. You can open them in Notepad if you want.

---

## What you need before starting

**1. Python** — this is the engine that runs `kb`. Free, takes 2 minutes to install.

**2. An API key** — this is what lets `kb` talk to an AI. You'll need an account with one of these:
   - [Anthropic (Claude)](https://console.anthropic.com/) — recommended
   - [OpenAI (ChatGPT)](https://platform.openai.com/)
   - [xAI (Grok)](https://console.x.ai/)

They all charge per use but it's very cheap for personal use — a few cents per session.

---

## Step 1 — Install Python

> **Already have Python?** Open a terminal and type `python --version`. If you see something like `Python 3.11.x`, skip to Step 2.

### Windows

1. Go to **https://www.python.org/downloads/**
2. Click the big yellow **"Download Python 3.x.x"** button
3. Run the installer
4. **Important:** On the first screen, tick the box that says **"Add Python to PATH"** before clicking Install

   ![tick the PATH box](https://i.imgur.com/example.png)
   *(It's a small checkbox at the bottom of the installer window. Easy to miss.)*

5. Click **Install Now** and wait for it to finish

### Mac

1. Go to **https://www.python.org/downloads/**
2. Click the big yellow **"Download Python 3.x.x"** button
3. Open the `.pkg` file and follow the steps (just keep clicking Continue)

---

## Step 2 — Open a terminal

This is the black window where you type commands. It sounds scary. It isn't.

### Windows
Press **Windows key + R**, type `cmd`, press Enter.
Or: search for **"Command Prompt"** in the Start menu.

### Mac
Press **Cmd + Space**, type `Terminal`, press Enter.

You'll see a blinking cursor. That's where you type the commands in the steps below.

---

## Step 3 — Download kb

In your terminal, run this command to download `kb` to your computer:

```
git clone https://github.com/cw4444/llm-knowledge-base.git
```

Then move into the folder it just created:

```
cd llm-knowledge-base
```

> **No git?** That's fine — click the green **"Code"** button at the top of this page, then **"Download ZIP"**. Unzip it, then in your terminal navigate to that folder with `cd` followed by the folder path. For example: `cd C:\Users\YourName\Downloads\llm-knowledge-base-main`

---

## Step 4 — Install kb

Still in your terminal (in the `llm-knowledge-base` folder), run:

```
pip install -r requirements.txt
```

Wait for it to finish — you'll see a lot of text scrolling by, that's normal.

Then run:

```
pip install .
```

(Don't forget the dot at the end.)

You should see something like `Successfully installed llm-knowledge-base`. You now have the `kb` command.

> **Getting a "pip not found" error?** Try `pip3` instead of `pip`. Or try `python -m pip install -r requirements.txt`.

---

## Step 5 — Get an API key

You need to get a key from whichever AI service you're using. Here's how for each one:

### Anthropic (Claude) — recommended

1. Go to **https://console.anthropic.com/**
2. Sign up / log in
3. Click **"API Keys"** in the left sidebar
4. Click **"Create Key"**
5. Copy the key — it starts with `sk-ant-...`
6. **Save it somewhere** — you only see it once

### OpenAI (GPT-4)

1. Go to **https://platform.openai.com/**
2. Sign up / log in
3. Click your profile icon → **"API keys"**
4. Click **"Create new secret key"**
5. Copy the key — it starts with `sk-...`

### xAI (Grok)

1. Go to **https://console.x.ai/**
2. Sign up / log in
3. Go to **"API Keys"**
4. Create a key and copy it

---

## Step 6 — Create your first knowledge base

Pick a folder where you want to keep your research. Navigate to it in your terminal:

```
cd C:\Users\YourName\Documents
```

*(Mac: `cd ~/Documents`)*

Now create the knowledge base:

```
kb init my-research
cd my-research
```

This creates a folder called `my-research` with everything set up inside it.

Now add your API key. Just run:

```
kb key
```

It'll ask which provider you're using, then ask you to paste your key. Paste it and press Enter. Done — the key is saved, you never have to do this again.

---

## Step 7 — Add some stuff

### Add a web article

```
kb add https://www.example.com/some-article
```

`kb` fetches the article, strips out all the ads and menus, and saves the actual content.

### Add a PDF

```
kb add C:\Users\YourName\Downloads\research-paper.pdf
```

Mac: `kb add ~/Downloads/research-paper.pdf`

### Add a text or markdown file

```
kb add C:\Users\YourName\Documents\my-notes.txt
```

Add as many things as you like before moving to the next step.

---

## Step 8 — Build your wiki

Once you've added your sources, tell `kb` to make sense of them:

```
kb compile
```

The AI reads everything you added and writes a set of linked articles covering the key concepts, summaries, and connections between your sources. This takes 30–60 seconds depending on how much you've added.

When it's done, you'll see a list of files it created in the `wiki/` folder. Open any of them in Notepad (or any text editor) to read them.

---

## Step 9 — Ask it questions

Now the fun part:

```
kb ask "what are the main themes across all these articles?"
```

```
kb ask "summarise the arguments for and against X"
```

```
kb ask "what do these sources say about Y?"
```

The AI reads your wiki and answers based on what you actually gave it — not the internet in general, just your specific sources.

---

## All the commands

| Command | What it does |
|---|---|
| `kb init` | Create a new knowledge base in the current folder |
| `kb init my-topic` | Create a new knowledge base in a new folder called `my-topic` |
| `kb key` | Add or update an API key |
| `kb add <url or file>` | Add a web page, PDF, or text file |
| `kb compile` | Build (or update) your wiki from everything in `raw/` |
| `kb ask "question"` | Ask a question about your knowledge base |
| `kb status` | See how many sources and articles you have |

---

## What's in the folder?

After you've been using `kb` for a bit, your knowledge base folder looks like this:

```
my-research/
├── raw/          ← everything you've added (the originals)
│   ├── some-article.md
│   └── research-paper.md
└── wiki/         ← what the AI wrote from your sources
    ├── index.md  ← master list of everything
    ├── topic-one.md
    └── topic-two.md
```

You can open anything in `wiki/` with a text editor. If you use [Obsidian](https://obsidian.md/) — a free notes app — it renders the links between articles as a visual graph, which is very cool. But it works fine without it.

---

## Adding more stuff later

Just keep adding and recompiling:

```
kb add https://another-article.com
kb compile
```

`compile` is smart — it updates existing wiki articles rather than starting from scratch.

---

## Something went wrong?

**`kb: command not found`**

The install didn't register the command. Use the fallback runner instead:

```
python kb_run.py init
python kb_run.py add https://...
python kb_run.py compile
python kb_run.py ask "your question"
```

---

**`pip: command not found`**

Try `pip3` instead. Or `python -m pip install -r requirements.txt`.

---

**`No API key found`**

Run `kb key` from inside your knowledge base folder (you need to `cd` into it first).

---

**`Could not fetch: https://...`**

Some sites block automated fetching. Try saving the page as a `.txt` or `.pdf` manually and adding that file instead.

---

**The wiki looks wrong or incomplete**

Just run `kb compile` again. The AI sometimes needs a second pass, especially with a lot of sources.

---

## The boring part (what it costs)

`kb` itself is free. You pay for the AI calls:

- **Anthropic**: roughly $0.003 per 1,000 words processed
- **OpenAI**: similar pricing
- **xAI**: similar pricing

A typical `kb compile` on 10 articles costs a few cents. A `kb ask` costs a fraction of a cent. Unless you're compiling thousands of documents every day, the bill will be tiny.

---

Built with [Claude](https://claude.ai). Inspired by [this tweet from Andrej Karpathy](https://x.com/karpathy/status/2039805659525644595?s=20)).
