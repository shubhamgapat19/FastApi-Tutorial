# Virtual Environments & Dependency Management

Virtual environments isolate project dependencies. Without them, all Python projects share the same packages — version conflicts guaranteed.

## Setting Up Virtual Environment

### Using `venv` (built-in)

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Deactivate
deactivate
```

### Using `uv` (modern & blazing fast)

```bash
# Install uv
pip install uv

# Create venv with uv
uv venv

# Activate
.venv\Scripts\activate    # Windows
source .venv/bin/activate # Mac/Linux

# Install packages (10-100x faster than pip)
uv pip install fastapi uvicorn
```

## Installing FastAPI Dependencies

```bash
# Core FastAPI + Uvicorn (ASGI server)
pip install fastapi uvicorn[standard]

# Or with uv
uv pip install fastapi uvicorn[standard]
```

### What Gets Installed

| Package | Purpose |
|---------|---------|
| `fastapi` | The web framework |
| `uvicorn[standard]` | ASGI server to run the app |
| `pydantic` | Data validation (installed with FastAPI) |
| `starlette` | Async toolkit (installed with FastAPI) |

## Managing Dependencies

### requirements.txt (traditional)

```bash
# Generate
pip freeze > requirements.txt

# Install from file
pip install -r requirements.txt
```

### My requirements.txt for this course:

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
pydantic==2.9.0
```

### pyproject.toml (modern approach)

```toml
[project]
name = "fastapi-learning"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
]
```

## My Setup Steps for This Project

```bash
# 1. Navigate to project folder
cd "c:\My Folder\MY FOLDER\DEV\FastApi"

# 2. Create virtual environment
python -m venv venv

# 3. Activate it
venv\Scripts\activate

# 4. Install FastAPI + Uvicorn
pip install fastapi uvicorn[standard]

# 5. Verify installation
python -c "import fastapi; print(fastapi.__version__)"
```

## VS Code Setup

1. Open Command Palette → `Python: Select Interpreter`
2. Choose the `venv` interpreter from my project folder
3. VS Code now uses the correct Python with FastAPI installed

## .gitignore for Python Projects

```
venv/
.venv/
__pycache__/
*.pyc
.env
```

## Key Takeaways

- ALWAYS use a virtual environment — never install packages globally
- `uv` is the future (super fast), but `pip` + `venv` works everywhere
- `requirements.txt` for simple projects, `pyproject.toml` for serious ones
- FastAPI only needs 2 packages: `fastapi` and `uvicorn[standard]`
- Activate venv before installing/running anything
