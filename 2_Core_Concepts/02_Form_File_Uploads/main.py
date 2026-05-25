"""
Form Data & File Uploads
==========================
Run: uvicorn main:app --reload
Requires: pip install python-multipart
Test: http://127.0.0.1:8000/docs (Swagger has file upload UI)
"""

from fastapi import FastAPI, Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse

app = FastAPI(title="Form Data & File Uploads")


# ============ HTML FORM (for testing in browser) ============

@app.get("/", response_class=HTMLResponse)
def home():
    """HTML page with forms to test uploads directly in browser."""
    return """
    <html>
    <head><title>Form & Upload Demo</title></head>
    <body style="font-family: sans-serif; max-width: 600px; margin: 40px auto;">
        <h1>Form Data & File Upload Demo</h1>
        
        <h2>1. Login Form</h2>
        <form action="/login" method="post">
            <input name="username" placeholder="Username" required><br><br>
            <input name="password" type="password" placeholder="Password" required><br><br>
            <button type="submit">Login</button>
        </form>
        
        <h2>2. Single File Upload</h2>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file" required><br><br>
            <button type="submit">Upload</button>
        </form>
        
        <h2>3. Multiple Files</h2>
        <form action="/upload-multiple" method="post" enctype="multipart/form-data">
            <input type="file" name="files" multiple required><br><br>
            <button type="submit">Upload All</button>
        </form>
        
        <h2>4. Profile (Form + File)</h2>
        <form action="/profile" method="post" enctype="multipart/form-data">
            <input name="username" placeholder="Username" required><br><br>
            <input name="bio" placeholder="Bio (optional)"><br><br>
            <input type="file" name="avatar"><br><br>
            <button type="submit">Save Profile</button>
        </form>
        
        <p><a href="/docs">→ Swagger Docs</a></p>
    </body>
    </html>
    """


# ============ FORM DATA ============

@app.post("/login")
def login(username: str = Form(), password: str = Form()):
    """
    Receives form data (not JSON!).
    Content-Type: application/x-www-form-urlencoded
    
    Form() tells FastAPI to read from form fields.
    """
    # Never log real passwords! This is just for learning.
    return {
        "message": "Login successful",
        "username": username,
        "password_length": len(password),
    }


@app.post("/register")
def register(
    username: str = Form(min_length=3, max_length=50),
    email: str = Form(),
    password: str = Form(min_length=8),
    full_name: str = Form(default=None),
):
    """Form with validation (same Field validators work with Form)."""
    return {
        "message": "Registered successfully",
        "user": {
            "username": username,
            "email": email,
            "full_name": full_name,
        }
    }


# ============ FILE UPLOAD (bytes — simple but memory-heavy) ============

@app.post("/upload-bytes")
def upload_as_bytes(file: bytes = File()):
    """
    Receives file as bytes — entire file loaded into memory.
    OK for small files, BAD for large ones.
    """
    return {"file_size_bytes": len(file)}


# ============ FILE UPLOAD (UploadFile — recommended) ============

@app.post("/upload")
async def upload_file(file: UploadFile):
    """
    UploadFile is the recommended way:
    - Streams to temp file (not all in RAM)
    - Gives you filename, content_type, size
    - Has async read/write/seek methods
    """
    contents = await file.read()

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
        "size_kb": round(len(contents) / 1024, 2),
    }


# ============ MULTIPLE FILE UPLOADS ============

@app.post("/upload-multiple")
async def upload_multiple(files: list[UploadFile]):
    """Upload multiple files at once."""
    results = []
    total_size = 0

    for file in files:
        contents = await file.read()
        size = len(contents)
        total_size += size
        results.append({
            "filename": file.filename,
            "content_type": file.content_type,
            "size_bytes": size,
        })

    return {
        "files_count": len(files),
        "total_size_kb": round(total_size / 1024, 2),
        "files": results,
    }


# ============ FORM + FILE TOGETHER ============

@app.post("/profile")
async def update_profile(
    username: str = Form(min_length=3),
    bio: str = Form(default=None),
    avatar: UploadFile | None = None,
):
    """
    Mix form fields with file upload.
    Content-Type: multipart/form-data (required for files)
    """
    result = {
        "username": username,
        "bio": bio,
        "avatar_uploaded": False,
    }

    if avatar and avatar.filename:
        contents = await avatar.read()
        result["avatar_uploaded"] = True
        result["avatar_filename"] = avatar.filename
        result["avatar_size_kb"] = round(len(contents) / 1024, 2)

    return result


# ============ FILE UPLOAD WITH VALIDATION ============

ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"]
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


@app.post("/upload-image")
async def upload_image(file: UploadFile):
    """
    Upload with validation:
    - Only allows image types
    - Max 5MB file size
    """
    # Validate content type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Allowed: {ALLOWED_IMAGE_TYPES}"
        )

    # Read and validate size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large: {len(contents)} bytes. Max: {MAX_FILE_SIZE} bytes (5MB)"
        )

    # In real app: save to disk or cloud storage
    # save_path = f"uploads/{file.filename}"
    # async with aiofiles.open(save_path, "wb") as f:
    #     await f.write(contents)

    return {
        "message": "Image uploaded successfully",
        "filename": file.filename,
        "content_type": file.content_type,
        "size_kb": round(len(contents) / 1024, 2),
    }


# ============ FORM DATA WITH COMPLEX TYPES ============

@app.post("/order")
def create_order(
    product_name: str = Form(),
    quantity: int = Form(ge=1, le=100),
    express_shipping: bool = Form(default=False),
    notes: str = Form(default=""),
):
    """Form with different field types — FastAPI handles conversion."""
    shipping_cost = 200 if express_shipping else 50
    return {
        "order": {
            "product": product_name,
            "quantity": quantity,
            "express": express_shipping,
            "notes": notes or None,
            "shipping_cost": shipping_cost,
        }
    }
