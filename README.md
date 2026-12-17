# RaZa Mini-Language Compiler

Simplified compiler for the **RaZa** mini-language with lexical, syntactic (LL(1) recursive descent), and semantic analysis, plus an interactive FastAPI web interface.

## Project Structure

- `compiler/`: `tokens.py`, `lexer.py`, `syntax_tree.py`, `parser.py`, `checker.py`, `analyzer.py`
- `static/`: `index.html`, `style.css`, `app.js`
- `app.py`: FastAPI server (`/`, `/api/samples`, `/api/analyze`)
- `tests/`: unit tests, integration tests, and `.raza` samples in `tests/samples/`
- `docs/`: `language_spec.md` and `architecture.md`
- `Dockerfile`: container image exposing port `8000`

## Local Setup

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://localhost:8000`.

## Running Tests

```bash
pytest
```

## Docker

```bash
docker build -t raza-compiler .
docker run -p 8000:8000 raza-compiler
```

Open `http://localhost:8000`.
