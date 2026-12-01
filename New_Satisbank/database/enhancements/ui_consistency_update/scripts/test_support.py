"""Disposable UI integration database; live connection is strictly read-only."""
import ast,contextlib,importlib.util,json,os,re,secrets,sys
from pathlib import Path
import mysql.connector
APP=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parents[1]
def config():
 node=next(n.value for n in ast.parse((APP/"app.py").read_bytes()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="DB_CONFIG" for t in n.targets))
 def val(n):
  if isinstance(n,ast.Constant):return n.value
  if isinstance(n,ast.Call) and ast.unparse(n.func)=="os.environ.get":return os.environ.get(val(n.args[0]),val(n.args[1]) if len(n.args)>1 else None)
  raise ValueError("Unsupported configuration expression")
 return {val(k):val(v) for k,v in zip(node.keys,node.values)}
def connect(name):
 c=config();c["database"]=name
 assert name.startswith("satisbank_rp_test_ui_")
 return mysql.connector.connect(**c)
@contextlib.contextmanager
def isolated():
 cfg=config();assert cfg["database"]=="satisbank_new"
 name="satisbank_rp_test_ui_"+secrets.token_hex(5)
 source=mysql.connector.connect(**cfg)
 tables=[];views=[];contents={}
 excluded={"users","user_preferences","sb_saved_banks","sb_saved_comparisons"}
 try:
  with source.cursor() as c:
   c.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY")
   c.execute("SELECT TABLE_NAME,TABLE_TYPE FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() ORDER BY TABLE_NAME")
   objects=c.fetchall()
   for table,kind in objects:
    assert re.fullmatch("[A-Za-z0-9_]+",table)
    c.execute("SHOW CREATE TABLE `"+table+"`");ddl=c.fetchone()[1]
    ddl=ddl.replace("`"+cfg["database"]+"`.","`"+name+"`.")
    ddl=re.sub(r"DEFINER=`[^`]*`@`[^`]*`","",ddl)
    (tables if kind=="BASE TABLE" else views).append((table,ddl))
    if kind=="BASE TABLE" and table not in excluded:
     c.execute("SELECT * FROM `"+table+"`")
     contents[table]=(c.column_names,c.fetchall())
 finally:source.rollback();source.close()
 admin=dict(cfg);admin.pop("database")
 db=mysql.connector.connect(**admin)
 try:
  with db.cursor() as c:
   c.execute("CREATE DATABASE `"+name+"` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
   c.execute("USE `"+name+"`");c.execute("SET FOREIGN_KEY_CHECKS=0")
   for _,ddl in tables:c.execute(ddl)
   for table,(columns,rows) in contents.items():
    for offset in range(0,len(rows),20):
     c.executemany("INSERT INTO `"+table+"` ("+",".join("`"+col+"`" for col in columns)+") VALUES ("+",".join(["%s"]*len(columns))+")",rows[offset:offset+20])
   pending=list(views)
   while pending:
    deferred=[]
    for table,ddl in pending:
     try:c.execute(ddl)
     except mysql.connector.Error as error:
      if error.errno!=1146:raise
      deferred.append((table,ddl))
    if len(deferred)==len(pending):raise RuntimeError("Unresolved isolated view dependencies")
    pending=deferred
   c.execute("SET FOREIGN_KEY_CHECKS=1");db.commit()
  os.environ["SATISBANK_DB_NAME"]=name
  os.environ["SATISBANK_NOTIFICATIONS_ENABLED"]="0"
  sys.path.insert(0,str(APP))
  from app import app,DB_CONFIG
  assert DB_CONFIG["database"]==name
  app.testing=True;app.config["TEMPLATES_AUTO_RELOAD"]=True;app.jinja_env.auto_reload=True
  app.secret_key=secrets.token_urlsafe(48)
  yield app,name
 finally:
  # Cleanup uses a fresh connection even if an isolated import lost its connection.
  cleanup=mysql.connector.connect(**admin)
  try:
   with cleanup.cursor() as c:
    assert re.fullmatch("satisbank_rp_test_ui_[a-f0-9]{10}",name)
    c.execute("DROP DATABASE IF EXISTS `"+name+"`")
  finally:cleanup.close();db.close()
def account(name):
 from werkzeug.security import generate_password_hash
 from werkzeug.datastructures import MultiDict
 from onboarding import load_catalog,read_form,saved_document,save_preferences,validate
 password="isolated-ui-"+secrets.token_urlsafe(24)
 with connect(name) as db,db.cursor() as c:
  email="ui-"+secrets.token_hex(6)+"@example.invalid"
  c.execute("INSERT INTO users(username,full_name,email,password,address,onboarding_completed,session_version) VALUES(%s,%s,%s,%s,%s,1,1)",(email,"UI Test Account",email,generate_password_hash(password),"Fictional UI Test Address"))
  user=c.lastrowid;db.commit()
  cat=load_catalog(db)
  form=MultiDict(dict(client_type="existing",current_banks=[next(iter(cat.banks))],services=[next(iter(cat.services))],preferences=[next(iter(cat.priorities))],service_quality="4",trust_security="5",digital_banking="3",accessibility=["Physical bank branches"]))
  answers=read_form(form,{k:[] for k in ("current_banks","services","preferences","accessibility")})
  assert not validate(answers,cat,form)
  save_preferences(db,user,saved_document(answers,{},cat))
 return user,email,password,form
def client_for(app,user=None):
 c=app.test_client();c.get("/login")
 if user:
  with c.session_transaction() as s:s.update(user_id=user,user="UI Test Account",session_version=1)
 return c
def browser_module():
 p=APP/"database/enhancements/profile_redesign/scripts/browser_driver.py"
 spec=importlib.util.spec_from_file_location("ui_browser_driver",p)
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
