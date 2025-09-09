from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os

# Carpeta de tus vídeos
MEDIA_DIR = os.getenv("MEDIA_DIR", "media") # ruta que contiene tus archivos de video

VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".ogg"}

# Crear la app
app = FastAPI(title="Mini-Netflix")

# Permitir CORS (para desarrollo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Montar carpeta de medios en /media
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")

# Montar carpeta frontend en /frontend (para servir archivos estáticos)
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Endpoint raíz que sirve index.html
@app.get("/")
def root():
    return FileResponse("frontend/index.html")


@app.get("/api/movies")
def list_movies():
    """Devuelve JSON con los vídeos detectados en MEDIA_DIR."""
    movies = []
    try:
        for fname in sorted(os.listdir(MEDIA_DIR)):
            fpath = os.path.join(MEDIA_DIR, fname)
            if os.path.isfile(fpath):
                ext = os.path.splitext(fname)[1].lower()
                if ext in VIDEO_EXTS:
                    base = os.path.splitext(fname)[0]
                    # Buscar carátula con mismo nombre (jpg/png)
                    poster = None
                    for pext in (".jpg", ".jpeg", ".png", ".webp"):
                        pcand = os.path.join(MEDIA_DIR, base + pext)
                        if os.path.exists(pcand):
                            poster = f"/media/{base + pext}"
                            break
                    movies.append({
                        "title": base,
                        "filename": fname,
                        "url": f"/media/{fname}",
                        "poster": poster  # puede ser None -> frontend usará placeholder
                    })
    except Exception as e:
        print("Error al leer media dir:", e)
    return movies
