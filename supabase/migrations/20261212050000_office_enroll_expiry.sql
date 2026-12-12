-- Unapproved browser key requests expire after a day, so junk requests can't hold the 50 pending slots.
create or replace function office.request_key(p_hash text, p_label text)
returns boolean language plpgsql security definer set search_path to '' as $$
begin
  if p_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash' using errcode = '22023'; end if;
  delete from office.key_requests where approved_at is null and created_at < now() - interval '1 day';
  if (select count(*) from office.key_requests where approved_at is null) >= 50 then return false; end if;
  insert into office.key_requests (key_hash, label) values (p_hash, left(coalesce(nullif(trim(p_label), ''), 'dashboard'), 60))
    on conflict (key_hash) do nothing;
  return true;
end $$;

revoke all on function office.request_key(text, text) from public, anon, authenticated;
