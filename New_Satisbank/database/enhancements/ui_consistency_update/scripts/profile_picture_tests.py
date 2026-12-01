"""Approved profile image validation, privacy, storage and transaction tests."""
import io,json,tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from werkzeug.datastructures import MultiDict
from test_support import isolated,account,client_for,connect,OUT
checks=[]
def check(name,actual,expected=True):checks.append(dict(test=name,expected=expected,actual=actual,passed=actual==expected))
def image(format="PNG",size=(80,60),color="blue"):
 output=io.BytesIO();im=Image.new("RGB",size,color)
 options={}
 if format=="JPEG":
  exif=Image.Exif();exif[315]="Fictional isolated metadata";options["exif"]=exif
 im.save(output,format=format,**options)
 return output.getvalue()
with tempfile.TemporaryDirectory() as temporary,isolated() as (app,name):
 folder=Path(temporary)/"private-images";app.config["PROFILE_PHOTO_DIRECTORY"]=str(folder)
 user,_,password,_=account(name);other,_,_,_=account(name)
 client=client_for(app,user);foreign=client_for(app,other);anonymous=client_for(app)
 def state(uid=user):
  with connect(name) as db,db.cursor(dictionary=True) as c:
   c.execute("SELECT full_name,email,address,profile_photo,password,session_version FROM users WHERE id=%s",(uid,));return c.fetchone()
 def files():return sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()) if folder.exists() else []
 def post(raw,filename="photo.png",mime=None,fields=None,csrf=True,target=client):
  row=state(user if target is client else other)
  data=MultiDict(dict(profile_action="edit_profile",full_name=row["full_name"],email=row["email"],address=row["address"]))
  with target.session_transaction() as s:token=s["csrf_token"]
  if csrf:data.add("csrf_token",token)
  if fields:
   for k,v in fields.items():data[k]=v
  if raw is not None:data.add("profile_photo",(io.BytesIO(raw),filename,mime) if mime else (io.BytesIO(raw),filename))
  return target.post("/profile",data=data,content_type="multipart/form-data")
 other_initial=state(other)
 check("No image before upload",client.get("/profile/photo").status_code,404)
 check("Anonymous photo requires sign-in",anonymous.get("/profile/photo").status_code,302)
 for format,filename in [("PNG","photo.png"),("JPEG","photo.jpg"),("JPEG","photo.jpeg"),("WEBP","photo.webp")]:
  before=state();old=before["profile_photo"]
  response=post(image(format,size=(900,700)),filename)
  current=state();new=current["profile_photo"]
  check(format+" "+filename+" upload",response.status_code,302)
  check(format+" opaque random key",bool(new) and len(new)==37 and new.endswith(".webp") and new!=old)
  path=folder/str(user)/new
  check(format+" stored only in owner directory",path.is_file())
  with Image.open(path) as saved:
   check(format+" normalized WebP format",saved.format,"WEBP")
   check(format+" resized within 512",max(saved.size)<=512)
   check(format+" private metadata stripped",not saved.getexif() and not saved.info.get("exif") and not saved.info.get("icc_profile"))
  if old:check(format+" previous owned photo removed",not (folder/str(user)/old).exists())
  check(format+" password/session unchanged",current["password"]==before["password"] and current["session_version"]==before["session_version"])
  response=client.get("/profile/photo",buffered=True)
  check(format+" own picture retrieval",response.status_code,200)
  check(format+" correct image content type",response.mimetype,"image/webp")
  check(format+" private no-store response","no-store" in response.headers["Cache-Control"] and response.headers["X-Content-Type-Options"]=="nosniff")
  response.close()
 check("Own picture shown in Personal Information",b"data-profile-picture" in client.get("/profile").data)
 check("Other owner has no access to first user's image",foreign.get("/profile/photo").status_code,404)
 for query in ("user_id="+str(user),"id="+str(user),"filename=photo.webp","key=../photo.webp"):
  check("Photo owner/path injection rejected "+query,foreign.get("/profile/photo?"+query).status_code,400)
 before=state();oldfiles=files()
 check("Missing upload CSRF rejected",post(image(),csrf=False).status_code,400)
 check("CSRF rejection preserves image and account",state()==before and files()==oldfiles)
 for label,raw,filename,mime in [
  ("SVG",b"<svg xmlns='http://www.w3.org/2000/svg' onload='alert(1)'/>","photo.svg","image/svg+xml"),
  ("Disguised HTML",b"<html><script>alert(1)</script></html>","photo.jpg","image/jpeg"),
  ("Mismatched extension",image(),"photo.jpg","image/jpeg"),
  ("Traversal filename",image(),"../../photo.png","image/png"),
  ("Windows traversal",image(),"..\\photo.png","image/png"),
  ("Truncated file",image()[:32],"photo.png","image/png"),
  ("Empty file",b"","photo.png","image/png"),
  ("Unsupported MIME",image(),"photo.png","text/html"),
  ("Over two MB",b"x"*(2*1024*1024+1),"photo.png","image/png"),
  ("Over 16 megapixels",image(size=(4001,4000)),"photo.png","image/png")]:
  before=state();oldfiles=files()
  response=post(raw,filename,mime)
  check(label+" rejected",response.status_code,422)
  check(label+" preserves row and files",state()==before and files()==oldfiles)
 animated=io.BytesIO();Image.new("RGB",(20,20),"red").save(animated,format="PNG",save_all=True,append_images=[Image.new("RGB",(20,20),"blue")],duration=100,loop=0)
 before=state();oldfiles=files()
 check("Animated PNG rejected",post(animated.getvalue()).status_code,422)
 check("Animation rejection preserves row/files",state()==before and files()==oldfiles)
 check("Request over multipart limit rejected",post(b"x"*(3*1024*1024)).status_code,413)
 check("Oversize request preserves row/files",state()==before and files()==oldfiles)
 check("Personal validation runs before storing upload",post(image(),fields={"full_name":""}).status_code,422)
 check("Personal validation leaves no orphan",state()==before and files()==oldfiles)
 check("Form owner injection rejected",post(image(),fields={"owner_id":str(other)}).status_code,400)
 check("Owner injection preserves both accounts",state()==before and state(other)==other_initial)
 # Duplicate multipart files are rejected rather than silently choosing one.
 row=state();data=MultiDict(dict(profile_action="edit_profile",full_name=row["full_name"],email=row["email"],address=row["address"]))
 with client.session_transaction() as s:data.add("csrf_token",s["csrf_token"])
 data.add("profile_photo",(io.BytesIO(image()),"one.png"));data.add("profile_photo",(io.BytesIO(image()),"two.png"))
 check("Duplicate multipart file fields rejected",client.post("/profile",data=data).status_code,400)
 # A real file at the configured directory path simulates a failed storage operation.
 denied=Path(temporary)/"storage-not-a-directory";denied.write_text("isolated marker")
 app.config["PROFILE_PHOTO_DIRECTORY"]=str(denied)
 check("Storage error returned as validation error",post(image()).status_code,422)
 app.config["PROFILE_PHOTO_DIRECTORY"]=str(folder)
 check("Storage failure preserves existing picture and row",state()==before and files()==oldfiles)
 with patch("account_profile.queue_event",side_effect=RuntimeError("Isolated transaction failure")):
  check("Failed transaction handled safely",post(image()).status_code,503)
 check("Failed transaction rolls back account and removes new file",state()==before and files()==oldfiles)
 check("No temporary storage files remain",not any(p.suffix==".tmp" for p in folder.rglob("*")))
 # Each user can store and retrieve only their own independently generated picture.
 check("Second owner upload succeeds",post(image(color="red"),target=foreign).status_code,302)
 check("Second owner cannot receive first image",foreign.get("/profile/photo").data!=client.get("/profile/photo").data)
 check("Default public static path cannot expose private picture",anonymous.get("/instance/profile_photos/"+str(user)+"/"+state()["profile_photo"]).status_code,404)
result=dict(environment="Disposable database; fictional owners; temporary private storage removed on exit",checks=checks,passed=sum(x["passed"] for x in checks),failed=sum(not x["passed"] for x in checks))
(OUT/"profile_picture_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")
print(json.dumps({k:v for k,v in result.items() if k!="checks"},indent=2));print(json.dumps([x for x in checks if not x["passed"]],indent=2))
