# Personalized Study and Quiz Assistant

A Streamlit, LangGraph, LangChain, ChromaDB, and SQLite application that turns uploaded study material into a personalized study package. The app contains separate planning, tutor, and assessment agents plus an editable, human-in-the-loop teacher review workflow.

## Features

- PDF, DOCX, and TXT document uploads
- Page-aware PDF and section-aware DOCX/TXT citations
- Sentence Transformer embeddings and persistent ChromaDB retrieval
- LangGraph workflow: Planning -> Tutor -> Assessment
- Personalized topics, priorities, objectives, and schedules
- Grounded tutor answers and revision notes
- MCQ, True/False, and Short Answer quizzes
- Automatic quiz scoring, explanations, weak-topic detection, and revision recommendations
- SQLite storage for documents, plans, summaries, quizzes, attempts, feedback, and approval state
- Teacher edit, approval, revision, and publish controls
- A clearly labeled demo mode that loads a sample TXT document when no OpenAI key is configured

## Project structure

```text
personalized-study-assistant/
├── app.py
├── agents/
├── rag/
├── workflow/
├── database/
├── pages/
├── utils/
├── data/
├── tests/
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Requirements

- Python 3.11 or newer
- An OpenAI API key for LLM generation (optional; demo mode is available)
- Internet access on the first run to download the embedding model

## Local installation

Windows PowerShell:

```powershell
cd "C:\Users\goddi\OneDrive\Apps\Desktop\Personalized Study and Quiz Assistant"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

Open the URL displayed by Streamlit, normally `http://localhost:8501`.

## API configuration

Add values to `.env`:

```dotenv
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
LLM_PROVIDER=openai
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
DATABASE_PATH=data/app.db
CHROMA_PATH=data/chroma
```

Do not commit `.env` or API keys. `.env.example` contains placeholders only.

If `OPENAI_API_KEY` is unset, the app uses labeled demo behavior:

- It retrieves real uploaded text through ChromaDB.
- It creates deterministic topic and quiz content from retrieved passages.
- It never presents that content as an API-generated answer.
- You can select **Load clearly labeled demo sample** on the Upload Documents page.

## Usage

1. Upload PDF, DOCX, or TXT files.
2. Select **Process uploaded files**.
3. Enter an exam date and daily available study hours.
4. Generate a learning package.
5. Chat with the AI Tutor or generate summaries.
6. Generate, complete, and submit a quiz.
7. Review quiz history and weak topics under Performance Analysis.
8. Edit and approve or request revisions in Teacher Review.
9. Publish only after the package is marked approved.

## Tests

```powershell
pytest -q
```

## Docker

Build and run:

```powershell
docker build -t personalized-study-assistant .
docker run --rm -p 8501:8501 --env-file .env personalized-study-assistant
```

Open `http://localhost:8501`.

The container stores SQLite and Chroma data inside the container by default. For persistent local data, add volumes:

```powershell
docker run --rm -p 8501:8501 --env-file .env `
  -v "${PWD}/data:/app/data" `
  personalized-study-assistant
```

## Streamlit Community Cloud

1. Create a GitHub repository and push this project.
2. In Streamlit Community Cloud, choose **New app**.
3. Select the repository, branch, and `app.py`.
4. Open **Advanced settings** and add `OPENAI_API_KEY`, `OPENAI_MODEL`, `EMBEDDING_MODEL`, `DATABASE_PATH`, and `CHROMA_PATH` as secrets or environment values.
5. Deploy.

Example Streamlit secrets:

```toml
OPENAI_API_KEY = "your_key_here"
OPENAI_MODEL = "gpt-4o-mini"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DATABASE_PATH = "/tmp/app.db"
CHROMA_PATH = "/tmp/chroma"
```

For Streamlit Community Cloud, use ephemeral `/tmp` storage unless the deployment includes a persistent external database or volume.

## GitHub upload

```powershell
git init
git add .
git commit -m "Build Personalized Study and Quiz Assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Never commit `.env`, API credentials, uploaded student documents, SQLite databases, or Chroma storage.
# study-and-quiz
