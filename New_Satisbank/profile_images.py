"""Private owner-scoped image storage; original uploads and metadata are never retained."""
import io,os,re,secrets,warnings
from pathlib import Path
from PIL import Image,UnidentifiedImageError
MAX_BYTES=2*1024*1024
MAX_PIXELS=16_000_000
FORM_LIMIT=MAX_BYTES+64*1024
FORMATS={".jpg":"JPEG",".jpeg":"JPEG",".png":"PNG",".webp":"WEBP"}
class PhotoValidationError(ValueError):pass
def owner_directory(directory,owner):
 if isinstance(owner,bool) or not isinstance(owner,int) or owner<1:raise ValueError("Invalid owner")
 root=Path(directory).resolve()
 child=root/str(owner)
 if child.is_symlink() or child.resolve().parent!=root:raise OSError("Unsafe storage directory")
 return child
def photo_path(directory,owner,key):
 if not isinstance(key,str) or not re.fullmatch(r"[a-f0-9]{32}\.webp",key):return None
 try:
  folder=owner_directory(directory,owner)
  path=folder/key
  if path.is_symlink() or path.resolve().parent!=folder.resolve() or not path.is_file():return None
  return path
 except OSError:return None
def delete_photo(directory,owner,key):
 try:
  path=photo_path(directory,owner,key)
  if path:path.unlink(missing_ok=True)
 except OSError:
  # A failed cleanup must not undo a committed reference; the orphan remains private.
  pass
def prepare_photo(upload,directory,owner):
 filename=upload.filename or ""
 if not filename:return None
 if "/" in filename or "\\" in filename or "\x00" in filename or Path(filename).suffix.lower() not in FORMATS:
  raise PhotoValidationError("Choose a JPG, JPEG, PNG or WebP image.")
 if upload.mimetype not in ("image/jpeg","image/png","image/webp","application/octet-stream",""):
  raise PhotoValidationError("Choose a supported image file.")
 raw=upload.stream.read(MAX_BYTES+1)
 if not raw or len(raw)>MAX_BYTES:raise PhotoValidationError("Choose an image up to 2 MB.")
 try:
  with warnings.catch_warnings():
   warnings.simplefilter("error",Image.DecompressionBombWarning)
   with Image.open(io.BytesIO(raw)) as image:
    if image.format!=FORMATS[Path(filename).suffix.lower()]:raise PhotoValidationError("The image contents do not match its file extension.")
    if image.width*image.height>MAX_PIXELS:raise PhotoValidationError("Choose an image with at most 16 megapixels.")
    if getattr(image,"is_animated",False) or getattr(image,"n_frames",1)>1:raise PhotoValidationError("Choose a non-animated image.")
    image.verify()
   with Image.open(io.BytesIO(raw)) as image:
    image.load()
    from PIL import ImageOps
    image=ImageOps.exif_transpose(image)
    image.thumbnail((512,512))
    clean=Image.new("RGBA",image.size)
    clean.paste(image.convert("RGBA"))
    data=io.BytesIO();clean.save(data,format="WEBP",quality=85,method=4)
 except PhotoValidationError:raise
 except (UnidentifiedImageError,OSError,ValueError,Image.DecompressionBombError,Image.DecompressionBombWarning) as error:
  raise PhotoValidationError("This image is invalid or incomplete. Choose a different file.") from error
 folder=owner_directory(directory,owner);folder.mkdir(parents=True,exist_ok=True)
 key=secrets.token_hex(16)+".webp"
 temporary=folder/(key+".tmp")
 target=folder/key
 try:
  with temporary.open("xb") as f:
   f.write(data.getvalue());f.flush();os.fsync(f.fileno())
  temporary.replace(target)
 except BaseException:
  temporary.unlink(missing_ok=True)
  raise
 return key
