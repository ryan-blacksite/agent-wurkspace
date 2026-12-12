-- Chat dashboard: conversation history, board room threads, browser key requests.
create table if not exists office.key_requests (
  key_hash text primary key check (key_hash ~ '^[0-9a-f]{64}$'),
  label text not null default 'dashboard',
  created_at timestamptz not null default now(),
  approved_at timestamptz
);
alter table office.key_requests enable row level security;

create or replace function office.request_key(p_hash text, p_label text)
returns boolean language plpgsql security definer set search_path to '' as $$
begin
  if p_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash' using errcode = '22023'; end if;
  if (select count(*) from office.key_requests where approved_at is null) >= 50 then return false; end if;
  insert into office.key_requests (key_hash, label) values (p_hash, left(coalesce(nullif(trim(p_label), ''), 'dashboard'), 60))
    on conflict (key_hash) do nothing;
  return true;
end $$;

create or replace function office.conversation(p_me text, p_other text, p_limit int default 100)
returns setof office.mail language sql stable security definer set search_path to '' as $$
  select * from (
    select * from office.mail m
     where (m.sender = p_me and m.recipient = p_other) or (m.sender = p_other and m.recipient = p_me)
     order by m.delivered_at desc limit greatest(1, least(p_limit, 300))
  ) t order by t.delivered_at
$$;

create or replace function office.tagged_thread(p_me text, p_tag text, p_limit int default 200)
returns setof office.mail language sql stable security definer set search_path to '' as $$
  select * from (
    select * from office.mail m
     where (m.sender = p_me or m.recipient = p_me)
       and position('[' || p_tag || ']' in m.subject) > 0
     order by m.delivered_at desc limit greatest(1, least(p_limit, 300))
  ) t order by t.delivered_at
$$;

revoke all on function office.request_key(text, text), office.conversation(text, text, int), office.tagged_thread(text, text, int) from public, anon, authenticated;
