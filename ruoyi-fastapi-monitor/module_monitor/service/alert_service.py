"""
日志告警服务
实现日志告警规则的管理和告警的触发逻辑
"""
import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from module_monitor.entity.vo.alert_vo import (
    AlertRuleCreate, AlertRuleUpdate, AlertRuleResponse, AlertRecordResponse,
    AlertRuleQuery, AlertRecordQuery, AlertRuleCondition
)
from extensions.redis_client import redis_client
from extensions.es_client import es_client
from shared.config import es_config

logger = logging.getLogger(__name__)


class AlertService:
    """
    日志告警服务
    """
    # Redis键前缀
    ALERT_RULE_KEY_PREFIX = "alert_rule:"
    ALERT_RECORD_KEY_PREFIX = "alert_record:"
    ALERT_LAST_CHECK_KEY_PREFIX = "alert_last_check:"
    
    @staticmethod
    async def create_alert_rule(rule_data: AlertRuleCreate) -> AlertRuleResponse:
        """
        创建告警规则
        
        :param rule_data: 告警规则数据
        :return: 创建的告警规则
        """
        try:
            # 生成规则ID
            rule_id = str(uuid.uuid4())
            
            # 创建告警规则
            rule = AlertRuleResponse(
                id=rule_id,
                name=rule_data.name,
                description=rule_data.description or "",
                level=rule_data.level,
                enabled=rule_data.enabled,
                check_interval=rule_data.check_interval,
                conditions=rule_data.conditions,
                notifications=rule_data.notifications,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            # 存储到Redis
            rule_dict = rule.dict()
            rule_dict['created_at'] = rule.created_at.isoformat()
            rule_dict['updated_at'] = rule.updated_at.isoformat()
            await redis_client.hset(f"{AlertService.ALERT_RULE_KEY_PREFIX}{rule_id}", mapping=rule_dict)
            
            # 如果规则启用，初始化最后检查时间
            if rule.enabled:
                await redis_client.set(
                    f"{AlertService.ALERT_LAST_CHECK_KEY_PREFIX}{rule_id}",
                    datetime.now().isoformat()
                )
            
            logger.info(f"创建告警规则成功: {rule_id}")
            return rule
        except Exception as e:
            logger.error(f"创建告警规则失败: {e}")
            raise
    
    @staticmethod
    async def update_alert_rule(rule_id: str, rule_data: AlertRuleUpdate) -> AlertRuleResponse:
        """
        更新告警规则
        
        :param rule_id: 规则ID
        :param rule_data: 更新的告警规则数据
        :return: 更新后的告警规则
        """
        try:
            # 获取现有规则
            rule_dict = await redis_client.hgetall(f"{AlertService.ALERT_RULE_KEY_PREFIX}{rule_id}")
            if not rule_dict:
                raise ValueError(f"告警规则不存在: {rule_id}")
            
            # 更新规则数据
            update_data = rule_data.dict(exclude_unset=True)
            for key, value in update_data.items():
                if key in ['created_at', 'updated_at']:
                    continue
                
                if key in ['conditions', 'notifications']:
                    # 处理嵌套结构
                    from pydantic.json import pydantic_encoder
                    import json
                    rule_dict[key] = json.dumps(value, default=pydantic_encoder)
                else:
                    rule_dict[key] = value
            
            # 更新时间
            rule_dict['updated_at'] = datetime.now().isoformat()
            
            # 保存更新后的规则
            await redis_client.hset(f"{AlertService.ALERT_RULE_KEY_PREFIX}{rule_id}", mapping=rule_dict)
            
            # 如果规则启用，初始化最后检查时间
            if rule_dict.get('enabled') and rule_dict.get('enabled') != 'False':
                await redis_client.set(
                    f"{AlertService.ALERT_LAST_CHECK_KEY_PREFIX}{rule_id}",
                    datetime.now().isoformat()
                )
            
            logger.info(f"更新告警规则成功: {rule_id}")
            return await AlertService._dict_to_alert_rule_response(rule_dict)
        except Exception as e:
            logger.error(f"更新告警规则失败: {e}")
            raise
    
    @staticmethod
    async def delete_alert_rule(rule_id: str) -> bool:
        """
        删除告警规则
        
        :param rule_id: 规则ID
        :return: 删除结果
        """
        try:
            # 删除规则
            await redis_client.delete(f"{AlertService.ALERT_RULE_KEY_PREFIX}{rule_id}")
            # 删除最后检查时间
            await redis_client.delete(f"{AlertService.ALERT_LAST_CHECK_KEY_PREFIX}{rule_id}")
            
            logger.info(f"删除告警规则成功: {rule_id}")
            return True
        except Exception as e:
            logger.error(f"删除告警规则失败: {e}")
            raise
    
    @staticmethod
    async def get_alert_rule(rule_id: str) -> Optional[AlertRuleResponse]:
        """
        获取告警规则
        
        :param rule_id: 规则ID
        :return: 告警规则
        """
        try:
            rule_dict = await redis_client.hgetall(f"{AlertService.ALERT_RULE_KEY_PREFIX}{rule_id}")
            if not rule_dict:
                return None
            
            return await AlertService._dict_to_alert_rule_response(rule_dict)
        except Exception as e:
            logger.error(f"获取告警规则失败: {e}")
            raise
    
    @staticmethod
    async def list_alert_rules(query: AlertRuleQuery) -> Dict[str, Any]:
        """
        获取告警规则列表
        
        :param query: 查询参数
        :return: 告警规则列表和总数
        """
        try:
            # 从Redis获取所有规则
            rule_keys = await redis_client.keys(f"{AlertService.ALERT_RULE_KEY_PREFIX}*")
            rules = []
            
            for key in rule_keys:
                rule_dict = await redis_client.hgetall(key)
                if rule_dict:
                    rule = await AlertService._dict_to_alert_rule_response(rule_dict)
                    rules.append(rule)
            
            # 应用过滤条件
            filtered_rules = AlertService._filter_alert_rules(rules, query)
            
            # 计算总数
            total = len(filtered_rules)
            
            # 分页
            from_ = (query.page - 1) * query.page_size
            to_ = from_ + query.page_size
            paginated_rules = filtered_rules[from_:to_]
            
            return {
                "total": total,
                "page": query.page,
                "page_size": query.page_size,
                "total_pages": (total + query.page_size - 1) // query.page_size,
                "rules": paginated_rules
            }
        except Exception as e:
            logger.error(f"获取告警规则列表失败: {e}")
            raise
    
    @staticmethod
    async def trigger_alert(rule_id: str, rule_name: str, level: str, message: str) -> AlertRecordResponse:
        """
        触发告警
        
        :param rule_id: 规则ID
        :param rule_name: 规则名称
        :param level: 告警级别
        :param message: 告警消息
        :return: 告警记录
        """
        try:
            # 生成告警记录ID
            record_id = str(uuid.uuid4())
            
            # 创建告警记录
            record = AlertRecordResponse(
                id=record_id,
                rule_id=rule_id,
                rule_name=rule_name,
                level=level,
                message=message,
                status="triggered",
                triggered_at=datetime.now(),
                resolved_at=None
            )
            
            # 存储到Redis
            record_dict = record.dict()
            record_dict['triggered_at'] = record.triggered_at.isoformat()
            if record.resolved_at:
                record_dict['resolved_at'] = record.resolved_at.isoformat()
            
            await redis_client.hset(f"{AlertService.ALERT_RECORD_KEY_PREFIX}{record_id}", mapping=record_dict)
            
            # 添加到有序集合，用于按时间排序
            await redis_client.zadd(
                f"{AlertService.ALERT_RECORD_KEY_PREFIX}all",
                {record_id: record.triggered_at.timestamp()}
            )
            
            # 发送告警通知
            await AlertService._send_alert_notification(record)
            
            logger.info(f"触发告警成功: {record_id}, 规则: {rule_name}")
            return record
        except Exception as e:
            logger.error(f"触发告警失败: {e}")
            raise
    
    @staticmethod
    async def resolve_alert(record_id: str) -> AlertRecordResponse:
        """
        解决告警
        
        :param record_id: 告警记录ID
        :return: 更新后的告警记录
        """
        try:
            # 获取告警记录
            record_dict = await redis_client.hgetall(f"{AlertService.ALERT_RECORD_KEY_PREFIX}{record_id}")
            if not record_dict:
                raise ValueError(f"告警记录不存在: {record_id}")
            
            # 更新告警记录状态
            record_dict['status'] = "resolved"
            record_dict['resolved_at'] = datetime.now().isoformat()
            
            await redis_client.hset(f"{AlertService.ALERT_RECORD_KEY_PREFIX}{record_id}", mapping=record_dict)
            
            logger.info(f"解决告警成功: {record_id}")
            return await AlertService._dict_to_alert_record_response(record_dict)
        except Exception as e:
            logger.error(f"解决告警失败: {e}")
            raise
    
    @staticmethod
    async def list_alert_records(query: AlertRecordQuery) -> Dict[str, Any]:
        """
        获取告警记录列表
        
        :param query: 查询参数
        :return: 告警记录列表和总数
        """
        try:
            # 从Redis获取所有告警记录ID（按时间排序）
            record_ids = await redis_client.zrevrange(
                f"{AlertService.ALERT_RECORD_KEY_PREFIX}all",
                0, -1
            )
            
            records = []
            for record_id in record_ids:
                record_dict = await redis_client.hgetall(f"{AlertService.ALERT_RECORD_KEY_PREFIX}{record_id}")
                if record_dict:
                    record = await AlertService._dict_to_alert_record_response(record_dict)
                    records.append(record)
            
            # 应用过滤条件
            filtered_records = AlertService._filter_alert_records(records, query)
            
            # 计算总数
            total = len(filtered_records)
            
            # 分页
            from_ = (query.page - 1) * query.page_size
            to_ = from_ + query.page_size
            paginated_records = filtered_records[from_:to_]
            
            return {
                "total": total,
                "page": query.page,
                "page_size": query.page_size,
                "total_pages": (total + query.page_size - 1) // query.page_size,
                "records": paginated_records
            }
        except Exception as e:
            logger.error(f"获取告警记录列表失败: {e}")
            raise
    
    @staticmethod
    async def check_alerts() -> None:
        """
        检查所有启用的告警规则
        
        :return: None
        """
        try:
            logger.info("开始检查告警规则")
            
            # 获取所有告警规则
            query = AlertRuleQuery(page=1, page_size=1000, enabled=True)
            rules_result = await AlertService.list_alert_rules(query)
            
            for rule in rules_result['rules']:
                # 检查规则是否需要执行
                await AlertService._check_single_rule(rule)
            
            logger.info("告警规则检查完成")
        except Exception as e:
            logger.error(f"检查告警规则失败: {e}")
    
    @staticmethod
    async def _check_single_rule(rule: AlertRuleResponse) -> None:
        """
        检查单个告警规则
        
        :param rule: 告警规则
        :return: None
        """
        try:
            # 获取最后检查时间
            last_check_key = f"{AlertService.ALERT_LAST_CHECK_KEY_PREFIX}{rule.id}"
            last_check_str = await redis_client.get(last_check_key)
            
            if last_check_str:
                last_check = datetime.fromisoformat(last_check_str)
                # 检查是否到达检查间隔
                if (datetime.now() - last_check).total_seconds() < rule.check_interval:
                    return
            else:
                # 首次检查
                last_check = datetime.now() - timedelta(seconds=rule.check_interval)
            
            # 构建Elasticsearch查询
            query = await AlertService._build_es_query(rule.conditions, last_check, datetime.now())
            
            # 执行查询
            indices = await AlertService._get_indices_by_date_range(last_check, datetime.now())
            
            if indices:
                response = await es_client.search_documents(
                    index=indices,
                    query=query,
                    size=1000
                )
                
                # 检查是否有匹配的日志
                if response['hits']['total']['value'] > 0:
                    # 触发告警
                    message = f"告警规则 '{rule.name}' 触发，匹配到 {response['hits']['total']['value']} 条日志"
                    await AlertService.trigger_alert(rule.id, rule.name, rule.level, message)
            
            # 更新最后检查时间
            await redis_client.set(last_check_key, datetime.now().isoformat())
        except Exception as e:
            logger.error(f"检查告警规则 {rule.name} 失败: {e}")
    
    @staticmethod
    async def _build_es_query(conditions: List[AlertRuleCondition], start_time: datetime, end_time: datetime) -> Dict[str, Any]:
        """
        构建Elasticsearch查询
        
        :param conditions: 告警条件
        :param start_time: 开始时间
        :param end_time: 结束时间
        :return: Elasticsearch查询
        """
        must_clauses = []
        
        # 添加时间范围条件
        must_clauses.append({
            'range': {
                'time': {
                    'gte': start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                    'lte': end_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                }
            }
        })
        
        # 添加告警条件
        for condition in conditions:
            if condition.operator == 'equals':
                must_clauses.append({
                    'term': {
                        condition.field: condition.value
                    }
                })
            elif condition.operator == 'contains':
                must_clauses.append({
                    'wildcard': {
                        condition.field: f"*{condition.value}*"
                    }
                })
            elif condition.operator == 'greater_than':
                must_clauses.append({
                    'range': {
                        condition.field: {
                            'gt': condition.value
                        }
                    }
                })
            elif condition.operator == 'less_than':
                must_clauses.append({
                    'range': {
                        condition.field: {
                            'lt': condition.value
                        }
                    }
                })
            elif condition.operator == 'in':
                values = condition.value.split(',')
                must_clauses.append({
                    'terms': {
                        condition.field: values
                    }
                })
        
        return {
            'bool': {
                'must': must_clauses
            }
        }
    
    @staticmethod
    async def _get_indices_by_date_range(start_date: datetime, end_date: datetime) -> List[str]:
        """
        根据日期范围获取索引列表
        
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 索引列表
        """
        indices = []
        current_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        while current_date <= end_date:
            index_name = f"{es_config.index_prefix}{current_date.strftime('%Y.%m.%d')}"
            indices.append(index_name)
            current_date += timedelta(days=1)
        
        return indices
    
    @staticmethod
    async def _send_alert_notification(record: AlertRecordResponse) -> None:
        """
        发送告警通知
        
        :param record: 告警记录
        :return: None
        """
        try:
            # 这里实现告警通知的发送逻辑
            # 可以根据告警规则配置的通知类型发送不同类型的通知
            logger.info(f"发送告警通知: {record.id}, 级别: {record.level}, 消息: {record.message}")
            
            # 示例：打印通知（实际项目中可以集成邮件、短信、Webhook等）
            print(f"告警通知: [{record.level}] {record.message} (规则: {record.rule_name})")
        except Exception as e:
            logger.error(f"发送告警通知失败: {e}")
    
    @staticmethod
    async def _dict_to_alert_rule_response(rule_dict: Dict[str, Any]) -> AlertRuleResponse:
        """
        将Redis字典转换为AlertRuleResponse对象
        
        :param rule_dict: Redis中的规则字典
        :return: AlertRuleResponse对象
        """
        from pydantic.json import loads
        
        # 处理日期字段
        rule_dict['created_at'] = datetime.fromisoformat(rule_dict['created_at'])
        rule_dict['updated_at'] = datetime.fromisoformat(rule_dict['updated_at'])
        
        # 处理布尔字段
        rule_dict['enabled'] = rule_dict['enabled'] == 'True' if isinstance(rule_dict['enabled'], str) else rule_dict['enabled']
        
        # 处理嵌套字段
        if isinstance(rule_dict['conditions'], str):
            rule_dict['conditions'] = loads(rule_dict['conditions'])
        
        if isinstance(rule_dict['notifications'], str):
            rule_dict['notifications'] = loads(rule_dict['notifications'])
        
        return AlertRuleResponse(**rule_dict)
    
    @staticmethod
    async def _dict_to_alert_record_response(record_dict: Dict[str, Any]) -> AlertRecordResponse:
        """
        将Redis字典转换为AlertRecordResponse对象
        
        :param record_dict: Redis中的记录字典
        :return: AlertRecordResponse对象
        """
        # 处理日期字段
        record_dict['triggered_at'] = datetime.fromisoformat(record_dict['triggered_at'])
        
        if record_dict.get('resolved_at'):
            record_dict['resolved_at'] = datetime.fromisoformat(record_dict['resolved_at'])
        
        return AlertRecordResponse(**record_dict)
    
    @staticmethod
    def _filter_alert_rules(rules: List[AlertRuleResponse], query: AlertRuleQuery) -> List[AlertRuleResponse]:
        """
        过滤告警规则
        
        :param rules: 告警规则列表
        :param query: 查询参数
        :return: 过滤后的告警规则列表
        """
        filtered = []
        
        for rule in rules:
            # 应用过滤条件
            if query.name and query.name not in rule.name:
                continue
                
            if query.level and rule.level != query.level:
                continue
                
            if query.enabled is not None and rule.enabled != query.enabled:
                continue
                
            if query.create_time_start and rule.created_at < query.create_time_start:
                continue
                
            if query.create_time_end and rule.created_at > query.create_time_end:
                continue
                
            filtered.append(rule)
        
        return filtered
    
    @staticmethod
    def _filter_alert_records(records: List[AlertRecordResponse], query: AlertRecordQuery) -> List[AlertRecordResponse]:
        """
        过滤告警记录
        
        :param records: 告警记录列表
        :param query: 查询参数
        :return: 过滤后的告警记录列表
        """
        filtered = []
        
        for record in records:
            # 应用过滤条件
            if query.rule_id and record.rule_id != query.rule_id:
                continue
                
            if query.rule_name and query.rule_name not in record.rule_name:
                continue
                
            if query.level and record.level != query.level:
                continue
                
            if query.status and record.status != query.status:
                continue
                
            if query.trigger_time_start and record.triggered_at < query.trigger_time_start:
                continue
                
            if query.trigger_time_end and record.triggered_at > query.trigger_time_end:
                continue
                
            filtered.append(record)
        
        return filtered
