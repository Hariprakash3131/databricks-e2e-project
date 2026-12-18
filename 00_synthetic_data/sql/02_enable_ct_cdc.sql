-- 02_enable_ct_cdc.sql
-- Run AFTER 00_lakeflow_utility_script.sql has finished.
-- @User is 'dbo' because the server admin login is the user dbo inside this database.
-- This keeps the real login name out of the repo. If Lakeflow Connect will log in with
-- a different (non-admin) user, put that user name here and re-run.

-- 1) Change Tracking: database level + all 5 tables, keep changes 14 days
EXEC dbo.lakeflowSetupChangeTracking
    @Tables    = 'dbo.customers,dbo.restaurants,dbo.menu_items,dbo.historical_orders,dbo.reviews',
    @User      = 'dbo',
    @Retention = '14 DAYS';
GO

-- 2) Change Data Capture: database level + all 5 tables
EXEC dbo.lakeflowSetupChangeDataCapture
    @Tables = 'dbo.customers,dbo.restaurants,dbo.menu_items,dbo.historical_orders,dbo.reviews',
    @User   = 'dbo';
GO
