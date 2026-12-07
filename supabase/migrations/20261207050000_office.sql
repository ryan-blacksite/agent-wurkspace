-- Hosted Office Service (AWK-5): the team's mail, offices and live events in Postgres, schema "office".
-- Lives in its own Supabase project, office-service (us-east-2). Nothing here touches the public schema.
-- Reached three ways:
--   * PC and Mac watchers: the "office" Edge Function over HTTPS (supabase/functions/office), with a machine key.
--   * Cloud Claude sessions: these SQL functions through the Supabase connector (select office.deliver(...)).
--   * Unreal: GET /v1/floor and /v1/stream on the same Edge Function.
-- The schema is not exposed through the REST API, and anon/authenticated get no grants.

create schema if not exists office;
revoke all on schema office from public, anon, authenticated;

create table if not exists office.offices (
  agent_id      text primary key,
  name          text not null,
  role          text not null,
  status        text not null default 'offline' check (status in ('offline','idle','working','waiting')),
  floor         int  not null default 1 check (floor between 1 and 5),
  location_kind text not null default 'own_office' check (location_kind in ('own_office','meeting_room','lounge','away')),
  location_id   text,
  current_task  jsonb,
  last_seen     timestamptz,
  decor_id      text,
  avatar_id     text,
  unread_mail   int  not null default 0,
  -- when the agent's office watcher last asked for mail. While that is within 5 minutes the agent counts as
  -- on the office; otherwise senders also ring its GitHub inbox, so stopping the watcher rolls the agent back.
  last_polled   timestamptz,
  github_inbox  int,
  github_mention text
);

create table if not exists office.rooms (
  id    text primary key,
  name  text not null,
  kind  text not null check (kind in ('meeting_room','lounge')),
  floor int  not null
);

create table if not exists office.mail (
  mail_id      uuid primary key default gen_random_uuid(),
  recipient    text not null references office.offices(agent_id),
  sender       text not null references office.offices(agent_id),
  subject      text not null,
  need         text,
  body         text not null,
  files        jsonb not null default '[]'::jsonb,
  machine      text check (machine in ('pc','mac','either')),
  via          text not null default 'api',
  delivered_at timestamptz not null default now(),
  read_at      timestamptz
);
create index if not exists mail_unread on office.mail (recipient, delivered_at) where read_at is null;

-- The live stream: every change is an event; GET /v1/stream replays from Last-Event-ID.
create table if not exists office.events (
  id          bigint generated always as identity primary key,
  type        text not null check (type in ('office.updated','mail.delivered','room.updated')),
  occurred_at timestamptz not null default now(),
  data        jsonb not null
);

-- Machine keys. Only the SHA-256 of a key is stored; the key itself never leaves the machine that made it.
create table if not exists office.keys (
  key_hash   text primary key check (key_hash ~ '^[0-9a-f]{64}$'),
  label      text not null,
  agents     text[] not null,
  created_at timestamptz not null default now(),
  revoked_at timestamptz
);

-- Webhook doorbells: the service POSTs {to, mail_id, from, subject, need} here on delivery.
create table if not exists office.doorbells (
  agent_id   text not null references office.offices(agent_id),
  url        text not null check (url ~ '^https://'),
  created_at timestamptz not null default now(),
  primary key (agent_id, url)
);

alter table office.offices   enable row level security;
alter table office.rooms     enable row level security;
alter table office.mail      enable row level security;
alter table office.events    enable row level security;
alter table office.keys      enable row level security;
alter table office.doorbells enable row level security;

insert into office.offices (agent_id, name, role, floor, github_inbox, github_mention) values
  ('eli','Eli','CTO',1,1,null), ('taylor','Taylor','Chief of Staff',1,2,null), ('grady','Grady','Release Lead',1,3,null),
  ('bridget','Bridget','Frontend Lead',1,4,'@claude'), ('kori','Kori','Backend Lead',1,5,'@codex'),
  ('katrina','Katrina','Developer',1,6,null), ('trinity','Trinity','Social Media',1,10,null),
  ('alex','Alex','Backend Engineer',1,16,null), ('zane','Zane','QA',1,17,null), ('quinn','Quinn','Backend Developer',1,18,null),
  ('ryan','Ryan','CEO',1,null,null), ('max','Max','Developer',2,23,null), ('derek','Derek','Developer',2,24,null)
on conflict (agent_id) do nothing;

insert into office.rooms (id, name, kind, floor) values
  ('boardroom','Boardroom','meeting_room',1), ('recharge-lounge','Recharge Lounge','lounge',1)
on conflict (id) do nothing;

-- One office in the contract shape (contract/office-state.schema.json). Lit while seen in the last 300 seconds.
create or replace function office.office_json(o office.offices) returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object(
    'agent_id', o.agent_id, 'name', o.name, 'role', o.role, 'status', o.status,
    'lit', o.last_seen is not null and o.last_seen > now() - interval '300 seconds',
    'floor', o.floor,
    'location', jsonb_build_object('kind', o.location_kind, 'location_id', o.location_id),
    'current_task', o.current_task, 'unread_mail', o.unread_mail,
    'last_seen', to_char(o.last_seen at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
    'decor_id', o.decor_id, 'avatar_id', o.avatar_id,
    'actor_names', jsonb_build_object('office', 'office_' || o.agent_id, 'light', 'light_' || o.agent_id, 'person', 'person_' || o.agent_id))
$$;

create or replace function office.floor() returns jsonb
language sql stable set search_path = '' as $$
  select jsonb_build_object('floors', jsonb_agg(f order by n))
  from (
    select n, jsonb_build_object(
      'floor', n,
      'rooms', coalesce((select jsonb_agg(jsonb_build_object('id', r.id, 'name', r.name, 'kind', r.kind, 'floor', r.floor, 'actor_name', 'room_' || r.id) order by r.id)
                         from office.rooms r where r.floor = n), '[]'::jsonb),
      'offices', coalesce((select jsonb_agg(office.office_json(o) order by o.agent_id) from office.offices o where o.floor = n), '[]'::jsonb)) as f
    from generate_series(1, 5) as n
  ) floors
$$;

-- Drop a letter in an office's mail slot. Returns the mail id, the unread count, and how to ring the recipient:
-- an office reader (long-poll/stream), webhooks, and its GitHub inbox while it is not on the office yet.
create or replace function office.deliver(p_from text, p_to text, p_subject text, p_body text,
                                          p_need text default null, p_files jsonb default '[]'::jsonb,
                                          p_machine text default null, p_via text default 'api')
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  v_id uuid; v_unread int; v_to office.offices; v_on boolean;
begin
  if coalesce(trim(p_subject), '') = '' or coalesce(trim(p_body), '') = '' then
    raise exception 'subject and body are required' using errcode = '22023';
  end if;
  select * into v_to from office.offices where agent_id = p_to;
  if not found then raise exception 'unknown office %', p_to using errcode = 'P0002'; end if;
  v_on := v_to.last_polled is not null and v_to.last_polled > now() - interval '5 minutes';
  if not exists (select 1 from office.offices where agent_id = p_from) then
    raise exception 'unknown sender %', p_from using errcode = 'P0002';
  end if;
  insert into office.mail (recipient, sender, subject, need, body, files, machine, via)
    values (p_to, p_from, p_subject, nullif(trim(p_need), ''), p_body, coalesce(p_files, '[]'::jsonb), p_machine, coalesce(p_via, 'api'))
    returning mail_id into v_id;
  update office.offices set unread_mail = unread_mail + 1 where agent_id = p_to returning unread_mail into v_unread;
  insert into office.events (type, data)
    values ('mail.delivered', jsonb_build_object('agent_id', p_to, 'unread_mail', v_unread, 'mail_id', v_id));
  return jsonb_build_object(
    'mail_id', v_id, 'unread_mail', v_unread, 'on_office', v_on,
    'github_inbox', case when v_on then null else v_to.github_inbox end,
    'github_mention', case when v_on then null else v_to.github_mention end,
    'webhooks', coalesce((select jsonb_agg(d.url) from office.doorbells d where d.agent_id = p_to), '[]'::jsonb));
end $$;

-- Unread mail for one office's watcher, oldest first. p_machine ('pc' or 'mac') leaves out letters tagged for
-- the other machine before the limit, so they can't crowd out this machine's mail. Asking marks the agent as
-- reading its office (last_polled).
create or replace function office.inbox(p_agent text, p_limit int default 20, p_machine text default null)
returns setof office.mail language plpgsql volatile security definer set search_path = '' as $$
begin
  update office.offices set last_polled = now() where agent_id = p_agent;
  return query
    select * from office.mail m where m.recipient = p_agent and m.read_at is null
      and (p_machine is null or m.machine is null or m.machine in ('either', p_machine))
    order by m.delivered_at limit greatest(1, least(p_limit, 100));
end $$;

-- Mark letters handled. Returns how many were newly marked.
create or replace function office.ack(p_agent text, p_ids uuid[]) returns int
language plpgsql security definer set search_path = '' as $$
declare v_count int; v_office office.offices;
begin
  update office.mail set read_at = now() where recipient = p_agent and mail_id = any(p_ids) and read_at is null;
  get diagnostics v_count = row_count;
  update office.offices set unread_mail = (select count(*) from office.mail where recipient = p_agent and read_at is null)
    where agent_id = p_agent returning * into v_office;
  if v_count > 0 then
    insert into office.events (type, data) values ('office.updated', jsonb_build_object('office', office.office_json(v_office)));
  end if;
  return v_count;
end $$;

-- A heartbeat: last_seen now (lights the office) and the status when given. It does not move the agent onto the
-- office; only reading mail does, so a health check or the 3D view can heartbeat safely.
create or replace function office.heartbeat(p_agent text, p_status text default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_office office.offices;
begin
  if p_status is not null and p_status not in ('offline','idle','working','waiting') then
    raise exception 'invalid status %', p_status using errcode = '22023';
  end if;
  update office.offices set last_seen = now(), status = coalesce(p_status, status)
    where agent_id = p_agent returning * into v_office;
  if not found then return null; end if;
  insert into office.events (type, data) values ('office.updated', jsonb_build_object('office', office.office_json(v_office)));
  return office.office_json(v_office);
end $$;

-- Which offices a machine key may act for (null for an unknown or revoked key).
create or replace function office.key_agents(p_key_hash text) returns text[]
language sql stable security definer set search_path = '' as $$
  select agents from office.keys where key_hash = p_key_hash and revoked_at is null
$$;

revoke all on all tables in schema office from public, anon, authenticated;
revoke all on all functions in schema office from public, anon, authenticated;
