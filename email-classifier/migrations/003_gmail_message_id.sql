-- Set for emails that came from Gmail, so a sync never classifies one twice.
ALTER TABLE classifications ADD COLUMN gmail_message_id TEXT UNIQUE;
