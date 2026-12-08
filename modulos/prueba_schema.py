"""Pruebas de las reglas de la base de datos (permiso verificado, revocación, licencias en proyectos de clientes)."""
import os, sqlite3
db = sqlite3.connect(':memory:')
db.executescript(open(os.path.join(os.path.dirname(__file__), '..', 'schema.sql')).read())
ok = 0
db.execute("insert into assets values('a1','frase','x.wav',48000,1,3000,'recording',null,'2026-11-21')")
db.execute("insert into consents(id,person_name,scope,signed_file_path,granted_at) values('c1','Cliente','client_project','firma.pdf','2026-11-21')")
try:
    db.execute("insert into voices(id,name,kind,consent_id,engine,engine_version,base_model_license) values('v1','cli','trained','c1','rvc-v2','2','MIT')"); raise SystemExit("dejó crear voz sin permiso verificado")
except sqlite3.DatabaseError: ok += 1
db.execute("update consents set verified_at='2026-11-21', verification_asset_id='a1' where id='c1'")
db.execute("insert into voices(id,name,kind,consent_id,engine,engine_version,base_model_license) values('v1','cli','trained','c1','rvc-v2','2','MIT')"); ok += 1
db.execute("insert into client_projects(id,client_name,consent_id) values('p1','Cliente','c1')")
db.execute("""insert into jobs(id,module,params_json,engine_version) values('j1','swap','{"client_project_id":"p1","engine":"rvc-v2"}','2')"""); ok += 1
try:
    db.execute("""insert into jobs(id,module,params_json,engine_version) values('j2','swap','{"client_project_id":"p1","engine":"vevo-1.5"}','1')"""); raise SystemExit("dejó usar motor no comercial")
except sqlite3.DatabaseError: ok += 1
db.execute("update consents set revoked_at='2026-12-01' where id='c1'")
assert db.execute("select status from voices where id='v1'").fetchone()[0] == 'revoked'; ok += 1
try:
    db.execute("insert into voices(id,name,kind,engine,engine_version,base_model_license) values('v2','x','trained','rvc-v2','2','MIT')"); raise SystemExit("voz clonada sin permiso")
except sqlite3.DatabaseError: ok += 1
# Licencia "no verificada" no es permiso, aunque parezca libre
db.execute("insert into model_licenses(component,license,commercial_model_use,commercial_output_use,redistribution) values('nuevo','MIT?',1,1,1)")
try:
    db.execute("""insert into jobs(id,module,params_json,engine_version) values('j3','swap','{"client_project_id":"p1","engine":"nuevo"}','1')"""); raise SystemExit("aceptó un motor no verificado")
except sqlite3.DatabaseError: ok += 1
# Voz bloqueada no se puede cambiar
db.execute("insert into consents(id,person_name,scope,signed_file_path,granted_at,verified_at) values('c2','Yo','personal','f.pdf','2026-11-21','2026-11-21')")
db.execute("insert into voices(id,name,kind,consent_id,engine,engine_version,base_model_license,locked) values('v3','mia','trained','c2','rvc-v2','2','MIT',1)")
try:
    db.execute("update voices set engine_version='3' where id='v3'"); raise SystemExit("cambió una voz bloqueada")
except sqlite3.DatabaseError: ok += 1
print(f"{ok} pruebas OK")
