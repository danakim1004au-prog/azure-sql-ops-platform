/*
Index maintenance template.
Review in a change request before production execution.
*/

DECLARE @fragmentation_threshold_reorganize float = 10.0;
DECLARE @fragmentation_threshold_rebuild float = 30.0;

SELECT
    OBJECT_SCHEMA_NAME(ips.object_id) AS schema_name,
    OBJECT_NAME(ips.object_id) AS table_name,
    i.name AS index_name,
    ips.avg_fragmentation_in_percent,
    CASE
        WHEN ips.avg_fragmentation_in_percent >= @fragmentation_threshold_rebuild THEN 'REBUILD'
        WHEN ips.avg_fragmentation_in_percent >= @fragmentation_threshold_reorganize THEN 'REORGANIZE'
        ELSE 'NO_ACTION'
    END AS recommended_action
FROM sys.dm_db_index_physical_stats(DB_ID(), NULL, NULL, NULL, 'LIMITED') ips
JOIN sys.indexes i
    ON ips.object_id = i.object_id
   AND ips.index_id = i.index_id
WHERE ips.page_count > 100
ORDER BY ips.avg_fragmentation_in_percent DESC;
