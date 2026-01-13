-- ===============================
-- Production improvements for users table
-- ===============================

-- 1. Ensure email is case-insensitive
ALTER TABLE users
ALTER COLUMN email TYPE citext;

-- 2. Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

-- 3. Add soft delete support
ALTER TABLE users
ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMPTZ;

-- 4. Add index on role_id
CREATE INDEX IF NOT EXISTS idx_users_role_id ON users(role_id);
