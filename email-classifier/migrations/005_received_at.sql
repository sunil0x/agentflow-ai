-- When Gmail received the email. Empty for emails typed into /classify.
ALTER TABLE classifications ADD COLUMN received_at TIMESTAMPTZ;
