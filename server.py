import os, subprocess, uuid
from pathlib import Path
from urllib.parse import urlparse
from mcp.server.fastmcp import FastMCP
from yt_dlp import YoutubeDL

ROOT = Path(__file__).resolve().parent / 'media'
ROOT.mkdir(exist_ok=True)
mcp = FastMCP('Media MCP', host='127.0.0.1', port=8765)

def validate(url):
    p = urlparse(url)
    if p.scheme != 'https' or p.hostname not in {'x.com','www.x.com','twitter.com','www.twitter.com','youtube.com','www.youtube.com','youtu.be','vimeo.com','www.vimeo.com'} or p.username or p.password:
        raise ValueError('Use an HTTPS link from X, YouTube or Vimeo.')
    return url

def source(media_id):
    uuid.UUID(media_id)
    p = ROOT / media_id / 'video.mp4'
    if not p.is_file(): raise ValueError('Unknown media ID')
    return p

@mcp.tool()
def get_video_metadata(url: str) -> dict:
    """Get metadata for a permitted public video."""
    with YoutubeDL({'quiet': True, 'noplaylist': True, 'socket_timeout': 20}) as y:
        d = y.extract_info(validate(url), download=False)
    return {k:d.get(k) for k in ('title','duration','width','height','uploader','webpage_url','description')}

@mcp.tool()
def download_video(url: str) -> dict:
    """Download a permitted public video as MP4. Returns a local media ID and path."""
    validate(url)
    mid = str(uuid.uuid4()); folder = ROOT / mid; folder.mkdir()
    opts = {'outtmpl':str(folder/'video.%(ext)s'), 'format':'bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]', 'merge_output_format':'mp4','noplaylist':True,'quiet':True,'socket_timeout':20,'max_filesize':200_000_000}
    with YoutubeDL(opts) as y: y.download([url])
    p = source(mid)
    return {'media_id':mid,'local_path':str(p),'bytes':p.stat().st_size}

@mcp.tool()
def extract_frames(media_id: str, interval_seconds: float = 2, max_frames: int = 30) -> dict:
    """Extract JPEG frames from a downloaded video."""
    p = source(media_id); interval_seconds = max(0.25,min(60,interval_seconds)); max_frames=max(1,min(100,max_frames))
    folder=p.parent/'frames'; folder.mkdir(exist_ok=True)
    for old in folder.glob('frame-*.jpg'): old.unlink()
    subprocess.run(['ffmpeg','-nostdin','-y','-i',str(p),'-vf',f'fps=1/{interval_seconds},scale=960:-2','-frames:v',str(max_frames),str(folder/'frame-%04d.jpg')],check=True,capture_output=True,timeout=180)
    return {'frames':[str(f) for f in sorted(folder.glob('*.jpg'))]}

@mcp.tool()
def extract_audio(media_id: str) -> dict:
    """Extract MP3 audio from a downloaded video."""
    p=source(media_id); out=p.parent/'audio.mp3'
    subprocess.run(['ffmpeg','-nostdin','-y','-i',str(p),'-vn','-c:a','libmp3lame',str(out)],check=True,capture_output=True,timeout=180)
    return {'local_path':str(out)}

if __name__ == '__main__':
    mcp.run(transport='streamable-http')
