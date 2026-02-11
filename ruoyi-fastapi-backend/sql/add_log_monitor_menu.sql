-- ----------------------------
-- 添加日志监控菜单
-- ----------------------------
-- 添加日志监控二级菜单（系统监控下）
insert into sys_menu values('118',  '日志监控', '2',   '7', 'log',        'monitor/log/index',        '', '', 1, 0, 'C', '0', '0', 'monitor:log:list',      'log',           'admin', sysdate(), '', null, '日志监控菜单');

-- 添加日志监控的按钮权限
insert into sys_menu values('1180', '日志查询', '118', '1',  '', '', '', '', 1, 0, 'F', '0', '0', 'monitor:log:query',          '#', 'admin', sysdate(), '', null, '');
insert into sys_menu values('1181', '日志导出', '118', '2',  '', '', '', '', 1, 0, 'F', '0', '0', 'monitor:log:export',         '#', 'admin', sysdate(), '', null, '');
insert into sys_menu values('1182', '日志告警', '118', '3',  '', '', '', '', 1, 0, 'F', '0', '0', 'monitor:log:alert',         '#', 'admin', sysdate(), '', null, '');
