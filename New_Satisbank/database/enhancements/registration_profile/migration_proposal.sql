-- REVIEW ONLY: execution requires explicit user approval.
-- Existing users retain NULL addresses; no account/password/preference update.
ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL AFTER full_name;
