-- Saved outreach queues: one row per ranking run, one row per follower the user acted on.
create table public.outreach_runs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  profile jsonb not null,
  results jsonb not null,
  created_at timestamptz not null default now()
);
create index outreach_runs_user_created_idx on public.outreach_runs (user_id, created_at desc);

create table public.outreach_items (
  run_id uuid not null references public.outreach_runs (id) on delete cascade,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  handle text not null,
  status text not null check (status in ('queue', 'later', 'sent', 'skipped')),
  draft text not null default '',
  updated_at timestamptz not null default now(),
  primary key (run_id, handle)
);
create index outreach_items_user_idx on public.outreach_items (user_id);

alter table public.outreach_runs enable row level security;
alter table public.outreach_items enable row level security;

revoke all on table public.outreach_runs, public.outreach_items from anon, authenticated;
grant select, insert, delete on table public.outreach_runs to authenticated;
grant select, insert, update, delete on table public.outreach_items to authenticated;

create policy "Users read their own runs" on public.outreach_runs
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "Users create their own runs" on public.outreach_runs
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "Users delete their own runs" on public.outreach_runs
  for delete to authenticated using ((select auth.uid()) = user_id);

create policy "Users read their own items" on public.outreach_items
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "Users add items to their own runs" on public.outreach_items
  for insert to authenticated with check (
    (select auth.uid()) = user_id
    and exists (select 1 from public.outreach_runs r where r.id = run_id and r.user_id = (select auth.uid()))
  );
create policy "Users update their own items" on public.outreach_items
  for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy "Users delete their own items" on public.outreach_items
  for delete to authenticated using ((select auth.uid()) = user_id);
