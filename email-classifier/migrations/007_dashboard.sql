-- The user's category is kept beside the model's, so mistakes stay visible.
ALTER TABLE classifications
    ADD COLUMN corrected_category TEXT
        CHECK (corrected_category IN ('work', 'personal', 'promotional', 'spam')),
    ADD COLUMN reclassified_at TIMESTAMPTZ,
    ADD COLUMN latency_ms INTEGER;  -- empty for rows saved before this was measured
