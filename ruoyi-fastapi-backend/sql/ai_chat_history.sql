-- ----------------------------
-- AI对话历史记录表
-- ----------------------------
drop table if exists ai_chat_history;
create table ai_chat_history (
  history_id         bigint(20)      not null auto_increment    comment '历史记录ID',
  user_id            bigint(20)      not null                   comment '用户ID',
  session_id         varchar(64)     not null                   comment '会话ID',
  message            text            not null                   comment '用户消息',
  response           text            not null                   comment 'AI回复',
  model_name         varchar(50)     not null                   comment '使用的模型名称',
  temperature        varchar(10)     default null               comment '温度参数',
  max_tokens         varchar(10)     default null               comment '最大token数',
  `usage`            json            default null               comment 'token使用情况',
  create_time        datetime        default null               comment '创建时间',
  update_time        datetime        default null               comment '更新时间',
  remark             varchar(500)    default null               comment '备注',
  primary key (history_id)
) engine=innodb auto_increment=1 comment = 'AI对话历史记录表';

-- ----------------------------
-- AI对话历史记录表索引
-- ----------------------------
create index idx_ai_chat_history_user_id on ai_chat_history(user_id);
create index idx_ai_chat_history_session_id on ai_chat_history(session_id);
create index idx_ai_chat_history_create_time on ai_chat_history(create_time);

-- 更新菜单
INSERT INTO sys_menu
(menu_id, menu_name, parent_id, order_num, `path`, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES(2000, '应用模块', 0, 5, 'apps', NULL, NULL, '', 1, 0, 'M', '0', '0', NULL, 'build', 'admin', '2026-01-06 15:14:49', 'admin', '2026-01-06 15:17:02', '');

INSERT INTO sys_menu
(menu_id, menu_name, parent_id, order_num, `path`, component, query, route_name, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, update_by, update_time, remark)
VALUES(2001, 'AI对话助手', 2000, 1, 'ai', 'views/apps/ai/index', NULL, '', 1, 0, 'C', '0', '0', 'ai:chat:list', 'message', 'admin', '2026-01-06 15:16:07', 'admin', '2026-01-06 17:14:28', '');
-- 添加授权
INSERT INTO sys_role_menu
(role_id, menu_id)
VALUES(100, 2000);

INSERT INTO sys_role_menu
(role_id, menu_id)
VALUES(100, 2001);