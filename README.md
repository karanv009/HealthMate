# HealthMate – Assignment 2 Starter (Medical RAG + Persistent Memory)

This starter builds on the supplied Streamlit + Gemini + LangGraph project.
It adds:

- PDF text extraction with `PyPDFLoader`
- Chunking with `RecursiveCharacterTextSplitter`
- Gemini embeddings (`gemini-embedding-001`)
- Persistent local Chroma vector storage
- Retrieval-augmented answers with PDF/page references
- SQLite long-term memory for non-clinical preferences, only after opt-in

## 1. Set up the environment

Use Python 3.11 or 3.12 in a virtual environment. From this project directory:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Configure the Gemini API key

Copy `.env.example` to `.env` and add a newly-created Google API key:

```env
GOOGLE_API_KEY=your_new_key
```

Do not commit or share `.env`. The previously uploaded archive contained a populated `.env`; revoke/rotate that key before using this starter.

## 3. Run the application

```bash
streamlit run app.py
```

## 4. Test PDF RAG

1. Open the sidebar and upload a small, text-based medical PDF.
2. Select **Process PDF**.
3. Wait for the success message showing how many chunks were indexed.
4. Ask a question that is clearly answered in that PDF.
5. Expand **Sources retrieved from your medical PDFs** and check the filename/page references.
6. Ask a question that the PDF does not cover. HealthMate should say the document does not provide enough evidence.

Scanned image-only PDFs are not OCR'd in this starter. Use a PDF with selectable text for the first test.

## 5. Test persistent memory

1. Tick **Allow HealthMate to remember my non-clinical preferences** in the sidebar.
2. Send a message such as: `I prefer vegetarian meals and simple recipes.`
3. Check that the preference appears under **Saved preferences**.
4. Restart Streamlit and run it again.
5. Tick the memory option again; the saved preference should still appear because it is stored in SQLite.
6. Use **Delete all saved memories** to test deletion.

This memory starter intentionally stores non-clinical preferences/goals only. It does not save diagnoses, symptoms, medicines, allergies, lab results, or clinical history.

## Important limitations

- The app uses a fixed `healthmate-demo-user` ID for a single-user local assignment demonstration. It is not authentication. Add real authentication and derive a unique user ID before supporting multiple people.
- Local Chroma and SQLite files persist on the local machine. A cloud deployment must use a durable persistent volume/database.
- PDF extraction is text-based. Scanned PDFs need OCR.
- RAG citations identify retrieved passages; they do not establish that the source itself is medically correct or current. Check document authorship, date and reliability.
- This is an educational prototype, not a diagnostic or treatment tool.
