-- When the last complete automatic sync started. The next one continues from here.
ALTER TABLE gmail_accounts ADD COLUMN synced_at TIMESTAMPTZ;
