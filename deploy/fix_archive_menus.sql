-- 修复档案管理相关菜单路径
-- 问题：数据库菜单路径与前端实际路由不匹配

-- 1. 修复批次列表路径: /data-governance/archive/batches -> /data-governance/archive-batch
UPDATE bdc_menu
SET path = '/data-governance/archive-batch',
    component = '/systems/data_governance/archive-batch/pages/ArchiveBatchListPage'
WHERE code = 'archive-batch-list';

-- 2. 删除新建批次菜单（对应的页面不存在，新建功能在批次列表页面内）
DELETE FROM bdc_menu WHERE code = 'archive-batch-create';

-- 3. 修复数据源管理路径: /system/datasources -> /data-governance/data-source
UPDATE bdc_menu
SET path = '/data-governance/data-source',
    component = '/systems/data_governance/data-source/pages/DataSourceListPage'
WHERE code = 'system-datasource';

-- 4. 验证修复结果
SELECT code, name, path, component FROM bdc_menu WHERE code IN (
    'archive-batch-list',
    'archive-batch-create',
    'system-datasource'
);
