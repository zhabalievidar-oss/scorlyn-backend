import os
import tempfile
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastsaver import FastSaver, FastSaverError

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FASTSAVER_API_KEY = os.environ.get("FASTSAVER_API_KEY", "fs_sk_3f3x0i6x8f1n5y4c2c2c6f7a3b2i")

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
        client = FastSaver(api_key=FASTSAVER_API_KEY)
        result = client.fetch(url)
        video_url = result.download_url

        if not video_url:
            raise HTTPException(status_code=502, detail="Не удалось получить ссылку на видео")

        tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        tmp_path = tmp.name
        tmp.close()

        with httpx.stream("GET", video_url, timeout=120, follow_redirects=True) as r:
            r.raise_for_status()
            with open(tmp_path, "wb") as f:
                for chunk in r.iter_bytes():
                    f.write(chunk)

        if not os.path.exists(tmp_path) or os.path.getsize(tmp_path) == 0:
            raise HTTPException(status_code=502, detail="Видео не скачалось")

        return FileResponse(
            tmp_path,
            media_type="video/mp4",
            filename="tiktok_no_watermark.mp4",
        )

    except FastSaverError as e:
        raise HTTPException(status_code=502, detail=f"FastSaver: {e}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
