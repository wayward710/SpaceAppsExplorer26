CREATE TABLE IF NOT EXISTS project_outcomes (
    project_id TEXT NOT NULL,
    stage TEXT NOT NULL,
    award_name TEXT,
    announced_at TEXT,
    observed_at TEXT NOT NULL,
    source_url TEXT,
    PRIMARY KEY (project_id, stage),
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE INDEX IF NOT EXISTS idx_project_outcomes_stage
ON project_outcomes(stage, project_id);
