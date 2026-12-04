# Simple PostgreSQL Health Check Agent

A small teaching lab: it runs 8 read-only health checks on a PostgreSQL database, asks a local AI (Ollama) to explain the results, and remembers your chat history.

---

## Setup (Windows) - follow these 4 steps

### Step 1: Install three programs (one time only)

| Program | Where | Notes |
|---|---|---|
| **Python** (3.10 or newer) | https://www.python.org/downloads/ | ⚠️ On the first install screen, **tick "Add python.exe to PATH"** |
| **PostgreSQL** | https://www.postgresql.org/download/ | Remember the password you set for the `postgres` user |
| **Ollama** | https://ollama.com/download | After installing, open a terminal and run: `ollama pull llama3.1:latest` |

### Step 2: Create the database

1. Open **pgAdmin** (installed with PostgreSQL).
2. Connect to your server, right-click **Databases** → **Create** → **Database...**
3. Name it `agent_memory` and click **Save**.

(The app creates its tables inside it automatically.)

### Step 3: Edit the `.env` file

Open `.env` in Notepad and replace `your_password_here` (two places) with your PostgreSQL password. Save the file.

If PostgreSQL and Ollama run on your own PC, leave everything else as it is.

| Setting | Meaning |
|---|---|
| `MEMORY_*` | Database where the app saves chat history (`agent_memory`) |
| `TARGET_*` | Database you want to health-check |
| `OLLAMA_URL` | Where Ollama is running (default `http://localhost:11434`) |
| `OLLAMA_MODEL` | AI model to use (`llama3.1:latest`) |

### Step 4: Double-click `start.bat`

- The **first run takes a few minutes**: it installs everything automatically.
- Then open **http://localhost:8501** in your browser.
- Next time, just double-click `start.bat` again.
- To stop the app, close the black window (or press `Ctrl+C` in it).

---

## Using the app

- Click **Run Health Check**, or type a question.
- Old chats appear in the sidebar. Select them to use as context. History survives restarts.
- To look at saved chats in pgAdmin (database `agent_memory`):
  `SELECT * FROM conversations;` and `SELECT * FROM messages ORDER BY id;`

---

## If something goes wrong

| Problem | Fix |
|---|---|
| `python is not recognized` / Python not found | Reinstall Python and tick **"Add python.exe to PATH"** |
| Cannot connect to database / password failed | Check the passwords in `.env`, and that PostgreSQL is running |
| `database "agent_memory" does not exist` | Do Step 2 again |
| Ollama / model error | Open the Ollama app, then run `ollama pull llama3.1:latest` |
| Port 8501 already in use | Close the other `start.bat` window first |
| Anything else strange | Delete the `.venv` folder and double-click `start.bat` again |

---

## Advanced: manual setup (Linux / macOS, or to learn the steps)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1
```

On Windows, if activation says "running scripts is disabled", run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

---

## Notes

- This is a local lab. Do not expose it to the internet: it has no login.
- Outside a lab, use a dedicated read-only monitoring account instead of `postgres`.
- The workflow panel shows each step (memory lookup, Ollama call, database checks, saving) with timings in seconds. Timings are shown for the current request only.
