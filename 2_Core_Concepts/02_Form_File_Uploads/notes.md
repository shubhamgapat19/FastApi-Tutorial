# Form Data & File Uploads

Not all API data comes as JSON. HTML forms send `application/x-www-form-urlencoded` and file uploads use `multipart/form-data`. FastAPI handles both.

## Prerequisites

```bash
pip install python-multipart
```

This package is required for form/file handling — FastAPI won't parse them without it.

## Form Data

```python
from fastapi import Form

@app.post("/login")
def login(username: str = Form(), password: str = Form()):
    return {"username": username}
```

- `Form()` tells FastAPI: "this comes from form fields, not JSON"
- Cannot mix `Form()` and JSON body in the same endpoint (HTTP limitation)

## File Upload

```python
from fastapi import File, UploadFile

# Simple file (loaded into memory — bad for large files)
@app.post("/upload-bytes")
def upload_bytes(file: bytes = File()):
    return {"size": len(file)}

# UploadFile (streaming — good for large files)
@app.post("/upload")
async def upload(file: UploadFile):
    contents = await file.read()
    return {"filename": file.filename, "size": len(contents)}
```

## UploadFile vs bytes

| Feature | `bytes = File()` | `UploadFile` |
|---------|-----------------|--------------|
| Memory | Loads entire file in RAM | Streams to temp file |
| Large files | Bad (eats RAM) | Good (spools to disk) |
| Metadata | No | filename, content_type, size |
| Async methods | No | read(), write(), seek(), close() |

## UploadFile Properties

```python
file.filename      # "photo.jpg"
file.content_type  # "image/jpeg"
file.size          # bytes (may be None until read)
file.file          # underlying SpooledTemporaryFile
```

## Multiple File Uploads

```python
@app.post("/upload-multiple")
async def upload_multiple(files: list[UploadFile]):
    return [{"name": f.filename, "size": f.size} for f in files]
```

## Mixing Form + File

```python
@app.post("/profile")
async def update_profile(
    username: str = Form(),
    bio: str = Form(default=None),
    avatar: UploadFile | None = None,
):
    return {"username": username, "has_avatar": avatar is not None}
```

## File Validation Tips

```python
ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp"]
MAX_SIZE = 5 * 1024 * 1024  # 5MB

@app.post("/upload-image")
async def upload_image(file: UploadFile):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Only JPEG/PNG/WebP allowed")
    
    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(400, "File too large (max 5MB)")
    
    # Save file...
    return {"filename": file.filename}
```

## Key Takeaways

- Install `python-multipart` — required for forms and files
- `Form()` for form fields, `UploadFile` for file uploads
- Always use `UploadFile` over `bytes` for real apps (memory efficient)
- Can't mix JSON body with Form/File in same endpoint
- Validate file type and size before processing
- Use `list[UploadFile]` for multiple files
