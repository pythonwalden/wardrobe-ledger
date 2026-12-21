import uuid
from pathlib import Path
MAX_UPLOAD_BYTES=10*1024*1024
ALLOWED_TYPES={'image/jpeg':'.jpg','image/png':'.png','image/webp':'.webp'}
def save_photo(photo_dir,content_type,data):
    if content_type not in ALLOWED_TYPES or len(data)>MAX_UPLOAD_BYTES: raise ValueError('图片必须是 JPG、PNG 或 WEBP，且不超过 10 MB')
    directory=Path(photo_dir).resolve(); directory.mkdir(parents=True,exist_ok=True); target=directory/(uuid.uuid4().hex+ALLOWED_TYPES[content_type]); target.write_bytes(data); return target.name
def delete_photo(photo_dir,filename):
    if not filename:return
    directory=Path(photo_dir).resolve(); target=(directory/Path(filename).name).resolve()
    if target.parent==directory and target.exists():target.unlink()
