import tempfile
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from rahad_all_downloader import alldl, download

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    url: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/tiktok")
def get_tiktok_video(req: VideoRequest):
    url = req.url.strip()
    if not url or ("tiktok.com" not in url and "vm.tiktok" not in url):
        raise HTTPException(status_code=400, detail="Нужна ссылка на TikTok")

    try:
        result = alldl(url)
        if not result or not result.get("success"):
            raise HTTPException(status_code=502, detail="Не удалось извлечь видео")

        video_url = result["videoUrl"]

        tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        tmp.close()
        download(video_url, tmp.name)

        return FileResponse(
            tmp.name,
            media_type="video/mp4",
            filename="tiktok_no_watermark.mp4",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
