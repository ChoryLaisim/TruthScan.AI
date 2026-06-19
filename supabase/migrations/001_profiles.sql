-- =============================================================
-- TruthScan AI — Supabase Migration 001
-- Creates: profiles table, RLS policies, trigger, storage bucket
-- Run this once in your Supabase SQL editor.
-- =============================================================

-- ----------------------------------------------------------------
-- 1. PROFILES TABLE
-- ----------------------------------------------------------------
create table if not exists public.profiles (
  id          uuid        primary key references auth.users(id) on delete cascade,
  email       text        not null,
  full_name   text,
  avatar_url  text,
  role        text        not null default 'user' check (role in ('user', 'admin')),
  created_at  timestamptz not null default now()
);

-- ----------------------------------------------------------------
-- 2. ROW LEVEL SECURITY
-- ----------------------------------------------------------------
alter table public.profiles enable row level security;

create or replace function public.is_admin(user_id uuid)
returns boolean
language sql
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.profiles
    where id = user_id and role = 'admin'
  );
$$;

-- Any authenticated user can read their own row
create policy "Users can view own profile"
  on public.profiles
  for select
  using (auth.uid() = id);

-- Any authenticated user can update their own row (non-role columns enforced by API)
create policy "Users can update own profile"
  on public.profiles
  for update
  using (auth.uid() = id)
  with check (auth.uid() = id);

-- Admins can read ALL profiles
create policy "Admins can view all profiles"
  on public.profiles
  for select
  using (public.is_admin(auth.uid()));

-- Admins can update ALL profiles (role changes go through service role API route)
create policy "Admins can update all profiles"
  on public.profiles
  for update
  using (public.is_admin(auth.uid()));

-- ----------------------------------------------------------------
-- 3. TRIGGER: auto-insert profile on new user signup
-- ----------------------------------------------------------------
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer set search_path = public
as $$
declare
  _role text;
begin
  -- Promote specific email to admin
  if new.email = 'laisimchhoy7777@gmail.com' then
    _role := 'admin';
  else
    _role := 'user';
  end if;

  insert into public.profiles (id, email, full_name, avatar_url, role)
  values (
    new.id,
    coalesce(new.email, ''),
    coalesce(new.raw_user_meta_data->>'full_name', new.raw_user_meta_data->>'name', ''),
    coalesce(new.raw_user_meta_data->>'avatar_url', new.raw_user_meta_data->>'picture', ''),
    _role
  );

  return new;
end;
$$;

-- Drop and recreate trigger to avoid duplicates
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();

-- ----------------------------------------------------------------
-- 4. STORAGE BUCKET for avatars
-- ----------------------------------------------------------------
insert into storage.buckets (id, name, public)
values ('avatars', 'avatars', true)
on conflict (id) do nothing;

-- Allow authenticated users to upload/update their own avatar
create policy "Users can upload own avatar"
  on storage.objects
  for insert
  with check (
    bucket_id = 'avatars'
    and auth.role() = 'authenticated'
  );

create policy "Users can update own avatar"
  on storage.objects
  for update
  using (
    bucket_id = 'avatars'
    and auth.role() = 'authenticated'
  );

-- Anyone can view avatars (they're public)
create policy "Public avatar read"
  on storage.objects
  for select
  using (bucket_id = 'avatars');
