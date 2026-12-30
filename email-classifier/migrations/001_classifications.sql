CREATE TABLE IF NOT EXISTS classifications (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),

    sender          TEXT NOT NULL,
    recipient       TEXT NOT NULL,
    subject         TEXT NOT NULL,
    date            TEXT NOT NULL,
    body            TEXT NOT NULL,

    category        TEXT NOT NULL
        CHECK (category IN ('work', 'personal', 'promotional', 'spam')),
    priority        TEXT NOT NULL
        CHECK (priority IN ('high', 'medium', 'low')),
    confidence      REAL NOT NULL
        CHECK (confidence BETWEEN 0 AND 1),
    summary         TEXT NOT NULL,
    suggested_reply TEXT NOT NULL,

    review_status   TEXT NOT NULL
        CHECK (review_status IN ('accepted', 'need_review')),

    provider        TEXT NOT NULL,
    model           TEXT NOT NULL
);
