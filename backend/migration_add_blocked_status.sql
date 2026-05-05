-- migration_add_blocked_status.sql
-- Run this script to add BLOCKED status to existing customers

-- Update the status constraint if it exists
ALTER TABLE customers DROP CONSTRAINT IF EXISTS customers_status_check;

-- Re-add constraint with BLOCKED status
ALTER TABLE customers ADD CONSTRAINT customers_status_check 
    CHECK (status IN ('ACTIVE', 'INACTIVE', 'BLOCKED'));

-- Optionally, update any specific customers to BLOCKED status
-- UPDATE customers SET status = 'BLOCKED' WHERE customer_id = 'some-uuid';

-- Verify the changes
SELECT DISTINCT status FROM customers;
