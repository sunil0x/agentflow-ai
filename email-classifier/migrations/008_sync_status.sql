-- One row per Gmail message the model could not classify. Later attempts update it.
CREATE TABLE classification_failures (
    gmail_message_id TEXT PRIMARY KEY,
    provider         TEXT NOT NULL,
    reason           TEXT NOT NULL,
    attempts         INTEGER NOT NULL DEFAULT 1,
    last_failed_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- For display only. synced_at still decides where automatic sync continues.
ALTER TABLE gmail_accounts
    ADD COLUMN last_sync_at TIMESTAMPTZ,
    ADD COLUMN last_sync_error TEXT;

UPDATE gmail_accounts SET last_sync_at = synced_at;
