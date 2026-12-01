# 📘 Learning Guide: How AI Vaidya Works and How to Build Projects Like It

This guide is for students who want to understand this project from the inside, run it on their own laptop, deploy it to the internet, and then build their own version.

Work through it in order. Each part ends with a short **Try it** task. Do the tasks, because you learn by changing the code, not by reading it.

---

## Part 0: What you need first

| Skill | Level needed | Where to learn (YouTube) |
|---|---|---|
| Python basics (functions, lists, dicts, loops) | Comfortable | [Python full course, freeCodeCamp](https://www.youtube.com/results?search_query=freecodecamp+python+full+course+for+beginners) |
| Using the terminal (cd, ls, running commands) | Basic | [Terminal / command line for beginners](https://www.youtube.com/results?search_query=command+line+crash+course+for+beginners) |
| Git and GitHub (clone, add, commit, push) | Basic | [Git and GitHub for beginners, freeCodeCamp](https://www.youtube.com/results?search_query=freecodecamp+git+and+github+for+beginners+crash+course) |
| HTML, CSS, a little JavaScript | Basic | [HTML CSS JavaScript crash course, Traversy Media](https://www.youtube.com/results?search_query=traversy+media+javascript+crash+course+for+beginners) |

> The YouTube links open a search for that topic, so you always see current videos. Pick a recent one (posted in the last 1–2 years) with good views and comments.

---

## Part 1: The big picture

AI Vaidya lets you upload an Ayurveda book (PDF or TXT) and ask questions about it. The AI answers **only from that book**, instead of making things up.

This technique is called **RAG (Retrieval-Augmented Generation)**:

1. **Retrieval:** find the parts of the book that relate to the question.
2. **Augmented:** add those parts to the prompt.
3. **Generation:** an AI model (LLM) writes the answer from them.

```
 ┌─────────────┐   upload PDF    ┌──────────────────────────────┐
 │             │ ──────────────▶ │  FastAPI backend (app.py)    │
 │  Browser    │                 │                              │
 │ (index.html)│   ask question  │  1. Extract text (PyMuPDF)   │
 │             │ ──────────────▶ │  2. Split into chunks        │
 │             │                 │  3. Find best chunks (TF-IDF)│
 │             │ ◀────────────── │  4. Send chunks + question   │──▶  Groq API (LLM)
 │             │   answer        │     to the LLM               │◀──  answer
 └─────────────┘                 └──────────────────────────────┘
```

📺 **Watch:**
- [What is RAG? (IBM Technology)](https://www.youtube.com/results?search_query=ibm+technology+what+is+retrieval+augmented+generation)
- [How LLMs work, explained simply](https://www.youtube.com/results?search_query=large+language+models+explained+simply)

---

## Part 2: The files

| File | What it does |
|---|---|
| `app.py` | The **backend**. A FastAPI server that receives uploads and questions, finds relevant text, calls the AI, and sends back answers. It also serves the web page. |
| `index.html` | The **frontend**. The web page you see: HTML for structure, CSS for looks, JavaScript to talk to the backend. |
| `requirements.txt` | The list of Python libraries the project needs. `pip install -r requirements.txt` installs them. |
| `env.example` | A template for your secret settings. You copy it to `.env` and put your own API key there. |
| `.env` | **Your secrets (API key). Never upload this to GitHub or share it.** |
| `.gitignore` | Tells Git which files to never upload (`.env`, `.venv`, and so on). |
| `render.yaml` | Instructions for Render (the hosting site) on how to build and start the app. |

---

## Part 3: Understanding the backend (`app.py`)

Open `app.py` next to this guide and find each piece.

### 3.1 FastAPI and routes
A **route** (or endpoint) is a URL the server responds to:

| Route | Method | What it does |
|---|---|---|
| `/` | GET | Sends the web page (`index.html`) |
| `/upload` | POST | Receives a PDF/TXT, extracts text, splits it into chunks |
| `/ask` | POST | Receives a question, finds the best chunks, asks the AI, returns the answer |
| `/document` | DELETE | Removes the uploaded document so you can load a different one |
| `/status` | GET | Says whether a document is loaded |
| `/health` | GET | Simple "I'm alive" check (Render uses it) |

`@app.post("/ask")` above a function means: *when someone sends a POST request to `/ask`, run this function.*

FastAPI gives you a free interactive test page. Run the app and open **http://localhost:8000/docs** to try every route from the browser.

📺 **Watch:**
- [FastAPI full course for beginners](https://www.youtube.com/results?search_query=fastapi+full+course+for+beginners)
- [What is a REST API?](https://www.youtube.com/results?search_query=what+is+a+rest+api+explained)
- [HTTP GET vs POST explained](https://www.youtube.com/results?search_query=http+get+vs+post+explained)

### 3.2 Reading the PDF
`extract_text_from_pdf()` uses **PyMuPDF** to pull plain text out of every page.

### 3.3 Chunking
`chunk_text()` splits the book into pieces of **500 words**, each overlapping the previous by **100 words**. The overlap keeps a sentence that falls on a boundary from being cut in half and lost.

Why chunk at all? An AI model can only read a limited amount of text at once (its *context window*), and sending a whole book would be slow and expensive. So we send only the most relevant pieces.

### 3.4 Retrieval with TF-IDF
`tfidf_score()` gives each chunk a score for how well it matches the question:
- **TF (term frequency):** how often the question's words appear in this chunk.
- **IDF (inverse document frequency):** rare words (like "turmeric") count more than common words (like "the").

`retrieve_top_chunks()` keeps the **top 4** chunks.

📺 **Watch:** [TF-IDF explained](https://www.youtube.com/results?search_query=tf-idf+explained+simply)

### 3.5 Calling the AI (Groq)
In `/ask`, we build a **prompt** containing:
- instructions ("answer ONLY from the text…"),
- the 4 chunks,
- the user's question,

and send it to Groq with `client.chat.completions.create(...)`. Groq runs the model (`openai/gpt-oss-20b` by default) and returns the answer.

The model name comes from the `GROQ_MODEL` setting. AI models get retired often, so being able to change it without editing code matters.

📺 **Watch:**
- [Prompt engineering basics](https://www.youtube.com/results?search_query=prompt+engineering+for+beginners)
- [Groq API tutorial with Python](https://www.youtube.com/results?search_query=groq+api+python+tutorial)

### 3.6 Environment variables and secrets
`load_dotenv()` reads `.env` and `os.getenv("GROQ_API_KEY")` reads the key. Keys live in `.env` (which Git ignores), **not** in the code, so they never end up on GitHub.

📺 **Watch:** [Python .env files and API keys](https://www.youtube.com/results?search_query=python+dotenv+environment+variables+api+keys)

**✏️ Try it:**
1. Change `k=4` to `k=6` in `/ask`. Do answers get better or worse?
2. Change the chunk `size` from 500 to 300. What changes?
3. Edit the prompt so the AI answers in simple language for a school student.

---

## Part 4: Understanding the frontend (`index.html`)

- **HTML** builds the layout: header, upload box, chat area, input box.
- **CSS** (inside `<style>`) handles colours, fonts and spacing. Colours are defined once at the top as variables (`--gold`, `--green`, …).
- **JavaScript** (inside `<script>`):
  - `fetch("/upload", …)` sends the file to the backend.
  - `fetch("/ask", …)` sends the question and shows the answer.
  - `marked` turns the AI's Markdown (`**bold**`, lists) into nice HTML, and `DOMPurify` makes it safe to display.

📺 **Watch:**
- [JavaScript fetch API explained](https://www.youtube.com/results?search_query=javascript+fetch+api+tutorial)
- [CSS variables tutorial](https://www.youtube.com/results?search_query=css+variables+custom+properties+tutorial)

**✏️ Try it:** change `--gold` to another colour and refresh the page.

---

## Part 5: Run it on your laptop

```bash
# 1. Get the code
git clone https://github.com/kungumabalaji/ai-vaidya-ayurveda.git
cd ai-vaidya-ayurveda

# 2. Create a virtual environment (a private box for this project's libraries)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install the libraries
pip install -r requirements.txt

# 4. Add YOUR OWN API key
cp env.example .env                # Windows: copy env.example .env
#    open .env and set:  GROQ_API_KEY=gsk_your_key_here
#    get a free key at https://console.groq.com/keys

# 5. Start the app
python3 app.py
```

Open **http://localhost:8000**. Press **Ctrl+C** in the terminal to stop.

### Common errors

| Error | Meaning | Fix |
|---|---|---|
| `command not found: python` | Mac/Linux uses `python3` | Use `python3` |
| `No module named 'pymupdf'` (or any module) | The virtual environment isn't active | Run `source .venv/bin/activate`, then `pip install -r requirements.txt` |
| `The api_key client option must be set` | `.env` is missing or empty | Create `.env` with `GROQ_API_KEY=...` and save it |
| `401 Invalid API Key` | The key is wrong, has extra text or spaces, or was deleted | Make a new key and paste **only** `GROQ_API_KEY=gsk_...` |
| `model ... has been decommissioned` | Groq retired the model | Pick a current model at https://console.groq.com/docs/models and set `GROQ_MODEL` in `.env` |

📺 **Watch:** [Python virtual environments explained](https://www.youtube.com/results?search_query=python+virtual+environment+venv+explained)

---

## Part 6: Put it on the internet (deploy on Render)

**Deploying** means running your app on a server in the cloud so anyone can open it with a link.

1. Push your code to **your own** GitHub repo.
2. Sign in to https://render.com with GitHub.
3. Click **New → Blueprint** and pick the repo. Render reads `render.yaml`:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. When it asks for `GROQ_API_KEY`, paste your key. This is how secrets are given to a server: as environment variables, **not** in the code.
5. Click **Apply** and wait 3–5 minutes for a link like `https://ai-vaidya.onrender.com`.

**Free plan limitations:**
- The app **sleeps** after 15 minutes without visitors, and the first visit afterwards takes about a minute.
- Uploaded files are stored in memory, so they **disappear on restart**.

Every `git push` makes Render redeploy automatically. This is called **continuous deployment**.

📺 **Watch:**
- [Deploy FastAPI on Render](https://www.youtube.com/results?search_query=deploy+fastapi+on+render+free)
- [What is deployment? Servers and hosting explained](https://www.youtube.com/results?search_query=web+hosting+and+deployment+explained+for+beginners)

---

## Part 7: Git workflow you will use every day

```bash
git status                  # what changed?
git add .                   # stage all changes
git commit -m "Describe what you changed"
git push                    # upload to GitHub (Render redeploys)
```

Rules:
- **Never commit `.env`** or API keys. If a key is ever pushed by mistake, delete it at console.groq.com and make a new one.
- Write commit messages that say *what* and *why*: "Increase chunks to 6 for better answers", not "update".

📺 **Watch:** [Git branching and pull requests](https://www.youtube.com/results?search_query=git+branches+and+pull+requests+tutorial+beginners)

---

## Part 8: Level up (project ideas)

Do these in order. Each one teaches a real industry skill.

| # | Upgrade | What you learn | Search on YouTube |
|---|---|---|---|
| 1 | Show **which page** of the PDF the answer came from | Metadata in RAG | `rag source citations page numbers` |
| 2 | Replace TF-IDF with **embeddings** (sentence-transformers) | Semantic search, vectors | [embeddings explained](https://www.youtube.com/results?search_query=vector+embeddings+explained+for+beginners) |
| 3 | Store chunks in **ChromaDB** or **FAISS** so uploads survive restarts | Vector databases | [ChromaDB tutorial python](https://www.youtube.com/results?search_query=chromadb+tutorial+python) |
| 4 | Support **several documents** at once | Data modelling | `rag multiple documents python` |
| 5 | **Stream** the answer word by word | Streaming responses, Server-Sent Events | [FastAPI streaming response](https://www.youtube.com/results?search_query=fastapi+streaming+response+llm) |
| 6 | Add **chat memory** (follow-up questions) | Conversation state | `llm chat history memory python` |
| 7 | Add **login** so each user has their own documents | Authentication | [FastAPI JWT authentication](https://www.youtube.com/results?search_query=fastapi+jwt+authentication+tutorial) |
| 8 | Write **tests** with pytest | Testing | [pytest tutorial](https://www.youtube.com/results?search_query=pytest+tutorial+for+beginners) |
| 9 | Package it with **Docker** | Containers | [Docker for beginners](https://www.youtube.com/results?search_query=docker+tutorial+for+beginners+full+course) |
| 10 | Support **Hindi/Tamil/Sanskrit** questions | Multilingual models | `multilingual rag llm` |

📺 **Full courses worth doing:**
- [RAG from scratch](https://www.youtube.com/results?search_query=rag+from+scratch+full+course)
- [Build a full-stack AI app with FastAPI](https://www.youtube.com/results?search_query=build+ai+app+fastapi+llm+full+project)
- [LangChain crash course](https://www.youtube.com/results?search_query=langchain+crash+course+python) (a popular library for RAG apps)

---

## Part 9: Official documentation (bookmark these)

| Topic | Link |
|---|---|
| FastAPI tutorial | https://fastapi.tiangolo.com/tutorial/ |
| Groq docs and models | https://console.groq.com/docs |
| PyMuPDF | https://pymupdf.readthedocs.io |
| Render Python deploy guide | https://render.com/docs/deploy-fastapi |
| MDN (HTML, CSS, JavaScript) | https://developer.mozilla.org |
| Git book (free) | https://git-scm.com/book |

---

## Checklist: can you…

- [ ] Explain RAG in two sentences?
- [ ] Run the app locally with your own API key?
- [ ] Explain what `/upload` and `/ask` do, step by step?
- [ ] Change the prompt and see the effect?
- [ ] Deploy it on Render and share the link?
- [ ] Complete at least one upgrade from Part 8?

If you can tick all six, you've learned the core of how modern AI apps are built. 🎉
