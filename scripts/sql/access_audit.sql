/*
Azure SQL access audit.
Use results as evidence for access provisioning and review.
*/

SELECT
    dp.name AS principal_name,
    dp.type_desc AS principal_type,
    rp.name AS role_name,
    dp.create_date,
    dp.modify_date
FROM sys.database_role_members drm
JOIN sys.database_principals rp
    ON drm.role_principal_id = rp.principal_id
JOIN sys.database_principals dp
    ON drm.member_principal_id = dp.principal_id
ORDER BY role_name, principal_name;

SELECT
    class_desc,
    OBJECT_NAME(major_id) AS object_name,
    USER_NAME(grantee_principal_id) AS grantee,
    permission_name,
    state_desc
FROM sys.database_permissions
ORDER BY grantee, permission_name;
