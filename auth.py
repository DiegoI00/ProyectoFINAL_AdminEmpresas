import hashlib,hmac,secrets,time,sqlite3,re
ITER=310000
class AuthError(ValueError):
 def __init__(self,code,message,status):
  super().__init__(message);self.code=code;self.status=status
class Auth:
 def __init__(self,repo):self.repo=repo
 def register(self,user,password):
  user=user.strip().lower()
  if not re.fullmatch(r'[a-z0-9_.-]{3,40}',user) or not 8<=len(password)<=128:raise ValueError('Usuario: 3–40 caracteres; contraseña: 8–128 caracteres.')
  salt=secrets.token_hex(16); digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),ITER).hex()
  try:
   with self.repo.connect() as c: return c.execute('INSERT INTO users(username,salt,digest) VALUES(?,?,?)',(user,salt,digest)).lastrowid
  except sqlite3.IntegrityError:raise AuthError('ACCOUNT_EXISTS','Ya existe una cuenta con ese usuario. Inicia sesión o elige otro nombre.',409)
 def login(self,user,password):
  try:return self.login_checked(user,password)
  except AuthError:return None
 def login_checked(self,user,password):
  with self.repo.connect() as c:
   row=c.execute('SELECT * FROM users WHERE username=?',(user.strip().lower(),)).fetchone()
   salt=bytes.fromhex(row['salt']) if row else bytes(16)
   digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,ITER).hex()
   if not row:raise AuthError('ACCOUNT_NOT_FOUND','No existe una cuenta con ese usuario. Si es tu primera vez, selecciona Crear cuenta.',401)
   if not hmac.compare_digest(digest,row['digest']):raise AuthError('WRONG_PASSWORD','Contraseña incorrecta. Verifica tus datos e intenta de nuevo.',401)
   token=secrets.token_urlsafe(32); key=hashlib.sha256(token.encode()).hexdigest()
   c.execute('DELETE FROM sessions WHERE expires<?',(time.time(),));c.execute('INSERT INTO sessions VALUES(?,?,?)',(key,row['id'],time.time()+28800));return token
 def user(self,token):
  if not token:return None
  with self.repo.connect() as c:
   row=c.execute('SELECT u.id,u.username FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?',(hashlib.sha256(token.encode()).hexdigest(),time.time())).fetchone();return dict(row) if row else None
 def logout(self,token):
  with self.repo.connect() as c:c.execute('DELETE FROM sessions WHERE token=?',(hashlib.sha256(token.encode()).hexdigest(),))
