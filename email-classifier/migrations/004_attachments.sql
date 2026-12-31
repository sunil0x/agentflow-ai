-- Name, type and size of each attachment. The files themselves stay in Gmail.
ALTER TABLE classifications ADD COLUMN attachments JSONB NOT NULL DEFAULT '[]';
