from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import cv2
import shutil
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI()

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html")

@app.get("/upload_image", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse(request, "upload.html")

@app.post("/upload_image", response_class=HTMLResponse)
async def upload_image(
    request: Request,
    file: UploadFile = File(...),
):
    # Get operation and intensity from form
    form = await request.form()
    operation = form.get("operation", "grayscale")
    intensity = int(form.get("intensity", 5))

    # Save uploaded image
    input_path = os.path.join(BASE_DIR, "static", file.filename)
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Read image
    img = cv2.imread(input_path)

    # Apply chosen operation
    if operation == "grayscale":
        result = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    elif operation == "blur":
        k = intensity * 2 + 1  # must be odd number
        result = cv2.GaussianBlur(img, (k, k), 0)

    elif operation == "edge":
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        result = cv2.Canny(gray, 100, 200)

    elif operation == "invert":
        result = cv2.bitwise_not(img)

    else:
        result = img

    # Save output
    output_path = os.path.join(BASE_DIR, "static", "output.jpg")
    cv2.imwrite(output_path, result)

    return templates.TemplateResponse(request, "result.html", {
        "original": f"/static/{file.filename}",
        "result": "/static/output.jpg",
        "operation": operation
    })