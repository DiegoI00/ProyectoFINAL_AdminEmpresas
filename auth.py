import hashlib,hmac,secrets,time,sqlite3,re
ITER=310000
class Auth:
 def __init__(self,repo):self.repo=repo
 def register(self,user,password):
  user=user.strip().lower()
  if not re.fullmatch(r'[a-z0-9_.-]{3,40}',user) or not 8<=len(password)<=128:raise ValueError('Usuario: 3–40 caracteres; contraseña: 8–128 caracteres.')
  salt=secrets.token_hex(16); digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),ITER).hex()
  try:
   with self.repo.connect() as c: return c.execute('INSERT INTO users(username,salt,digest) VALUES(?,?,?)',(user,salt,digest)).lastrowid
  except sqlite3.IntegrityError:raise ValueError('Usuario no disponible.')
 def login(self,user,password):
  with self.repo.connect() as c:
   row=c.execute('SELECT * FROM users WHERE username=?',(user.strip().lower(),)).fetchone()
   salt=bytes.fromhex(row['salt']) if row else bytes(16)
   digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,ITER).hex()
   if not row or not hmac.compare_digest(digest,row['digest']):return None
   token=secrets.token_urlsafe(32); key=hashlib.sha256(token.encode()).hexdigest()
   c.execute('DELETE FROM sessions WHERE expires<?',(time.time(),));c.execute('INSERT INTO sessions VALUES(?,?,?)',(key,row['id'],time.time()+28800));return token
 def user(self,token):
  if not token:return None
  with self.repo.connect() as c:
   row=c.execute('SELECT u.id,u.username FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?',(hashlib.sha256(token.encode()).hexdigest(),time.time())).fetchone();return dict(row) if row else None
 def logout(self,token):
  with self.repo.connect() as c:c.execute('DELETE FROM sessions WHERE token=?',(hashlib.sha256(token.encode()).hexdigest(),))
