-- PA AI — Phase 1 schema
-- Run this in Supabase SQL editor. Requires pgvector extension.

create extension if not exists vector;

-- Raw conversation log
create table if not exists messages (
    id uuid primary key default gen_random_uuid(),
    role text not null check (role in ('user', 'assistant')),
    content text not null,
    created_at timestamptz not null default now()
);

-- Structured facts extracted from conversation (the "second brain" core)
create table if not exists facts (
    id uuid primary key default gen_random_uuid(),
    content text not null,
    category text,                -- e.g. 'work', 'personal', 'preference', 'goal'
    embedding vector(384),        -- for semantic recall, adjust dim to your embedding model
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

-- Episodic summaries — one per conversation session
create table if not exists episodes (
    id uuid primary key default gen_random_uuid(),
    summary text not null,
    embedding vector(384),
    started_at timestamptz not null,
    ended_at timestamptz not null default now()
);

-- General "in-progress activity" tracker — anime, shopping research,
-- job applications, courses, side projects, anything you're mid-way
-- through and might forget where you left off.
create table if not exists activity_tracker (
    id uuid primary key default gen_random_uuid(),
    title text not null,                     -- e.g. "One Piece", "Laptop shopping", "GATE prep"
    category text not null,                  -- e.g. 'anime', 'shopping', 'job_search', 'course', 'project', 'other'
    last_position text,                      -- e.g. "Episode 143", "Shortlisted 3 laptops, comparing RAM", "Applied to 5 companies"
    status text not null default 'in_progress' check (status in ('in_progress', 'paused', 'completed', 'dropped')),
    notes text,
    updated_at timestamptz not null default now()
);

-- Simple todo list
create table if not exists todos (
    id uuid primary key default gen_random_uuid(),
    task text not null,
    done boolean not null default false,
    created_at timestamptz not null default now()
);

-- Simple indexes for recall
create index if not exists idx_facts_category on facts(category);
create index if not exists idx_activity_status on activity_tracker(status);
create index if not exists idx_activity_category on activity_tracker(category);
create index if not exists idx_todos_done on todos(done);