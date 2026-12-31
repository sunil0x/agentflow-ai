CREATE TABLE gmail_accounts (
    id             INTEGER PRIMARY KEY DEFAULT 1 CHECK (id = 1),  -- allows only one account
    email          TEXT NOT NULL,
    refresh_token  BYTEA NOT NULL,  -- encrypted
    connected_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
