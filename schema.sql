-- Motor local del plugin vocal. SQLite, un solo usuario.
pragma foreign_keys = on;

create table assets (
  id text primary key,
  name text not null,
  path text not null,
  sample_rate integer not null,
  channels integer not null check (channels in (1,2)),
  duration_ms integer not null check (duration_ms > 0),
  kind text not null check (kind in ('capture','upload','output','recording')),
  daw_position_samples integer,              -- para devolver al mismo lugar
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

create table consents (
  id text primary key,                       -- uuid
  person_name text not null,
  scope text not null check (scope in ('personal','band','students','commercial','client_project')),
  signed_file_path text not null,            -- copia del permiso firmado (obligatoria)
  verification_asset_id text references assets(id) on delete restrict,  -- frase al azar grabada por el dueño
  verified_at text,                          -- cuándo se comprobó que la voz del material es la del dueño
  retention text not null default 'delete_on_completion'
    check (retention in ('delete_on_completion','hand_over','keep')),     -- qué pasa con el modelo al terminar
  expires_at text,                           -- vencimiento del permiso, si lo tiene
  granted_at text not null,                  -- ISO 8601 UTC
  revoked_at text,
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);



create table voices (
  id text primary key,
  name text not null,
  kind text not null check (kind in ('instant','trained','blend','designed')),
  consent_id text references consents(id) on delete restrict,
  status text not null default 'queued' check (status in ('queued','training','ready','failed','revoked')),
  model_path text,
  engine text not null,                      -- p. ej. rvc-v2, seed-vc
  engine_version text not null,
  base_model_license text not null,          -- licencia del modelo base (p. ej. MIT); ver model_licenses
  prompt text,                               -- solo para kind = designed
  reference_transcript text,                 -- texto de la referencia (perfil reproducible)
  seed integer,                              -- semilla para repetir el mismo resultado
  locked integer not null default 0 check (locked in (0,1)),
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  -- sin consentimiento no hay voz clonada ni mezclada
  check (kind = 'designed' or consent_id is not null)
);
create index voices_consent on voices(consent_id);

create table voice_sources (                 -- audios usados para entrenar
  voice_id text not null references voices(id) on delete cascade,
  asset_id text not null references assets(id) on delete restrict,
  primary key (voice_id, asset_id)
);

create table voice_blend_parts (
  blend_voice_id text not null references voices(id) on delete cascade,
  source_voice_id text not null references voices(id) on delete restrict,
  weight real not null check (weight > 0 and weight <= 1),
  primary key (blend_voice_id, source_voice_id)
);

create table pitch_analyses (
  id text primary key,
  asset_id text not null references assets(id) on delete cascade,
  model text not null,
  notes_json text not null,                  -- [{start_ms,end_ms,midi,drift,vibrato}]
  f0_path text not null,                     -- curva fina en archivo aparte
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
create index pitch_asset on pitch_analyses(asset_id);

create table jobs (
  id text primary key,
  module text not null check (module in ('clean','tune','align','swap','choir','stems','train','design','transcribe')),
  status text not null default 'queued' check (status in ('queued','running','done','failed','cancelled')),
  params_json text not null,                 -- parámetros exactos para repetir el render
  engine_version text not null,
  voice_id text references voices(id) on delete set null,
  progress real not null default 0,
  error text,
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  finished_at text
);
create index jobs_status on jobs(status, created_at);
create index jobs_voice on jobs(voice_id);

create table job_inputs (
  job_id text not null references jobs(id) on delete cascade,
  asset_id text not null references assets(id) on delete restrict,
  role text not null check (role in ('main','guide','dub','reference','training')),
  primary key (job_id, asset_id)
);

create table job_outputs (
  job_id text not null references jobs(id) on delete cascade,
  asset_id text not null references assets(id) on delete cascade,
  label text not null,                       -- p. ej. clean, tuned, dub_1_aligned, choir_S2
  primary key (job_id, asset_id)
);
create index outputs_asset on job_outputs(asset_id);

-- Si se revoca un permiso, sus voces quedan inutilizables al instante
create trigger revoke_consent_voices after update of revoked_at on consents
when new.revoked_at is not null
begin
  update voices set status = 'revoked' where consent_id = new.id;
end;

-- No se puede entrenar ni usar una voz cuyo permiso no esté verificado
create trigger voice_needs_verified_consent before insert on voices
when new.consent_id is not null
  and (select verified_at from consents where id = new.consent_id) is null
begin
  select raise(abort, 'el permiso de esta voz no está verificado');
end;

create table style_profiles (               -- estilo medido del cantante (vibrato, ataques, tendencia rítmica)
  id text primary key,
  voice_id text not null references voices(id) on delete cascade,
  vibrato_hz real, vibrato_cents real, attack_cents real, timing_ms real,
  source_assets_json text not null,          -- de qué tomas se midió
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
create index style_voice on style_profiles(voice_id);

create table client_projects (              -- trabajos con clientes (modo cliente)
  id text primary key,
  client_name text not null,
  consent_id text not null references consents(id) on delete restrict,
  songs_json text not null default '[]',     -- canciones autorizadas
  ai_disclosure_informed integer not null default 0 check (ai_disclosure_informed in (0,1)),
  status text not null default 'open' check (status in ('open','delivered','closed')),
  closed_at text,
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
create index client_consent on client_projects(consent_id);

create table model_licenses (               -- registro de licencias por componente (idea tomada de VoiceStudio)
  component text primary key,                -- p. ej. rvc-v2, seed-vc, vevo-1.5
  license text not null,
  -- tres permisos DISTINTOS: usar el modelo comercialmente, usar comercialmente lo que produce, redistribuirlo
  commercial_model_use integer not null check (commercial_model_use in (0,1)),
  commercial_output_use integer not null check (commercial_output_use in (0,1)),
  redistribution integer not null check (redistribution in (0,1)),
  status text not null default 'not_verified' check (status in ('verified','not_verified','restricted')),
  evidence_url text,                         -- dónde se leyó la licencia
  revision text,                             -- versión exacta de pesos o código revisada
  reviewed_at text,
  notes text
);
insert into model_licenses values
  ('rvc-v2','MIT',1,1,1,'verified','https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI','revisar al instalar','2026-11-21','código; verificar también el modelo base preentrenado'),
  ('vevo-1.5','CC BY-NC-ND 4.0',0,0,0,'restricted','https://huggingface.co/amphion/Vevo1.5',null,'2026-11-21','solo estudio interno'),
  ('seed-vc','revisar',0,0,0,'not_verified',null,null,null,'repositorio archivado');

-- Un trabajo para un cliente exige licencia VERIFICADA con uso comercial del modelo y de la salida.
-- "No verificado" no es permiso (regla tomada de VoiceStudio).
create trigger client_jobs_commercial_only before insert on jobs
when json_extract(new.params_json, '$.client_project_id') is not null
  and coalesce((select status = 'verified' and commercial_model_use = 1 and commercial_output_use = 1
                from model_licenses where component = json_extract(new.params_json, '$.engine')), 0) = 0
begin
  select raise(abort, 'motor sin licencia comercial verificada: no se puede usar en un proyecto de cliente');
end;

-- Una voz bloqueada no se puede modificar (como el bloqueo de perfiles de VoiceStudio)
create trigger voice_locked before update of model_path, engine, engine_version on voices
when old.locked = 1
begin
  select raise(abort, 'voz bloqueada: desbloquéala antes de cambiarla');
end;

create table output_watermarks (            -- marca de agua inaudible en todo audio con voz clonada
  job_id text not null references jobs(id) on delete cascade,
  asset_id text not null references assets(id) on delete cascade,
  method text not null,                      -- p. ej. audioseal (verificar licencia)
  payload text not null,                     -- identifica estudio, proyecto y fecha; nunca datos personales
  primary key (job_id, asset_id)
);
