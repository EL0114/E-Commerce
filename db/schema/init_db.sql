-- Master script to initialize the e_commerce database
-- Run this using: psql -d e_commerce -f init_db.sql

BEGIN;

-- 1. Infrastructure (UUIDs, etc.)
\i 01_extensions.sql

-- 2. Identity (Users and Roles)
\i 02_users_roles.sql

-- 3. Business Logic (Products and Orders)
\i 03_ecommerce.sql

COMMIT;

-- Print confirmation
SELECT 'Database structure initialized successfully!' AS Status;