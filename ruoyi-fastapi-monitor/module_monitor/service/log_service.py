"""
日志监控服务
实现日志的查询和统计功能
"""
import logging
import hashlib
import pickle
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from module_monitor.entity.vo.log_vo import (
    LogQueryParams, LogQueryResult, LogEntry, LogStats, LogLevelCount
)
from extensions.es_client import es_client
from extensions.redis_client import redis_client
from shared.config import es_config

logger = logging.getLogger(__name__)


class LogService:
    """
    日志监控服务
    """
    
    @staticmethod
    async def create_lifecycle_policy() -> bool:
        """
        创建索引生命周期策略
        
        :return: 创建结果
        """
        try:
            # 定义索引生命周期策略
            policy = {
                "policy": {
                    "phases": {
                        "hot": {
                            "actions": {
                                "rollover": {
                                    "max_age": "7d",
                                    "max_size": "50gb"
                                },
                                "set_priority": {
                                    "priority": 100
                                }
                            }
                        },
                        "warm": {
                            "min_age": "30d",
                            "actions": {
                                "forcemerge": {
                                    "max_num_segments": 1
                                },
                                "set_priority": {
                                    "priority": 50
                                },
                                "shrink": {
                                    "number_of_shards": 1
                                }
                            }
                        },
                        "cold": {
                            "min_age": "90d",
                            "actions": {
                                "freeze": {},
                                "set_priority": {
                                    "priority": 25
                                }
                            }
                        },
                        "delete": {
                            "min_age": "180d",
                            "actions": {
                                "delete": {}
                            }
                        }
                    }
                }
            }
            
            # 创建生命周期策略
            await es_client.put_lifecycle(name="application-logs-policy", body=policy)
            logger.info("索引生命周期策略创建成功")
            return True
        except Exception as e:
            logger.error(f'创建索引生命周期策略失败: {e}')
            return False
    
    @staticmethod
    async def create_index_template() -> bool:
        """
        创建索引模板
        
        :return: 创建结果
        """
        try:
            # 定义优化后的日志索引映射
            mappings = {
                'properties': {
                    'time': {
                        'type': 'date',
                        'format': 'yyyy-MM-dd HH:mm:ss.SSS',
                        'index': True
                    },
                    'level': {
                        'type': 'keyword',
                        'eager_global_ordinals': True
                    },
                    'category': {
                        'type': 'keyword',
                        'eager_global_ordinals': True
                    },
                    'app_name': {
                        'type': 'keyword',
                        'eager_global_ordinals': True
                    },
                    'environment': {
                        'type': 'keyword',
                        'eager_global_ordinals': True
                    },
                    'message': {
                        'type': 'text',
                        'analyzer': 'ik_max_word',
                        'fields': {
                            'keyword': {
                                'type': 'keyword',
                                'ignore_above': 256
                            }
                        }
                    },
                    'host': {
                        'type': 'keyword'
                    },
                    'ip': {
                        'type': 'keyword'
                    },
                    'exception': {
                        'type': 'text',
                        'analyzer': 'ik_max_word'
                    },
                    'stacktrace': {
                        'type': 'text',
                        'analyzer': 'ik_max_word',
                        'index': False  # 不索引堆栈信息，仅存储
                    },
                    'trace_id': {
                        'type': 'keyword'
                    },
                    'logger': {
                        'type': 'keyword'
                    },
                    'function': {
                        'type': 'keyword'
                    },
                    'line': {
                        'type': 'integer'
                    }
                }
            }
            
            # 定义索引模板
            template = {
                "index_patterns": ["application-logs-*"],
                "settings": {
                    "number_of_shards": 3,
                    "number_of_replicas": 1,
                    "index.lifecycle.name": "application-logs-policy",
                    "index.lifecycle.rollover_alias": "application-logs",
                    "index.refresh_interval": "5s",
                    "index.translog.durability": "async",
                    "index.translog.flush_threshold_size": "2gb"
                },
                "mappings": mappings
            }
            
            # 创建索引模板
            await es_client.put_index_template(name="application-logs-template", body=template)
            logger.info("索引模板创建成功")
            return True
        except Exception as e:
            logger.error(f'创建索引模板失败: {e}')
            return False
    
    @staticmethod
    async def create_log_index(index: str, is_rollover: bool = False) -> bool:
        """
        创建日志索引
        
        :param index: 索引名称
        :param is_rollover: 是否为滚动索引
        :return: 创建结果
        """
        try:
            # 如果是滚动索引，使用别名进行管理
            if is_rollover:
                # 检查索引是否已存在
                indices = await es_client.get_indices(pattern="application-logs-*")
                if not indices:
                    # 创建初始索引
                    await es_client.create_index(index=index)
                    # 设置索引别名
                    client = await es_client.get_client()
                    await client.indices.put_alias(index=index, name="application-logs")
                else:
                    # 使用rollover创建新索引
                    client = await es_client.get_client()
                    await client.indices.rollover(alias="application-logs", body={"conditions": {"max_age": "7d", "max_size": "50gb"}})
            else:
                # 创建普通索引
                await es_client.create_index(index=index)
            
            return True
        except Exception as e:
            logger.error(f'创建日志索引失败: {e}')
            return False
    
    @staticmethod
    async def init_lifecycle() -> bool:
        """
        初始化生命周期策略和索引模板
        
        :return: 初始化结果
        """
        try:
            # 创建生命周期策略
            await LogService.create_lifecycle_policy()
            # 创建索引模板
            await LogService.create_index_template()
            logger.info("索引生命周期管理初始化成功")
            return True
        except Exception as e:
            logger.error(f'索引生命周期管理初始化失败: {e}')
            return False
    
    @staticmethod
    async def build_es_query(params: LogQueryParams) -> Dict[str, Any]:
        """
        构建Elasticsearch查询
        
        :param params: 查询参数
        :return: Elasticsearch查询
        """
        must_clauses = []
        
        # 日志级别过滤
        if params.level:
            must_clauses.append({
                'terms': {
                    'level': params.level
                }
            })
        
        # 日志分类过滤（使用term查询代替match查询，提高性能）
        if params.category:
            must_clauses.append({
                'term': {
                    'category': params.category
                }
            })
        
        # 应用名称过滤（使用term查询代替match查询，提高性能）
        if params.app_name:
            must_clauses.append({
                'term': {
                    'app_name': params.app_name
                }
            })
        
        # 关键字搜索优化
        if params.keyword:
            # 使用更高效的查询方式，设置合理的boost
            must_clauses.append({
                'multi_match': {
                    'query': params.keyword,
                    'fields': [
                        'message^3',  # 消息字段权重最高
                        'exception^2',  # 异常字段权重次之
                        'message.keyword^5'  # 消息的精确匹配权重最高
                    ],
                    'type': 'best_fields',
                    'operator': 'and',  # 使用AND运算符提高查询精度
                    'minimum_should_match': '75%'  # 至少匹配75%的关键字
                }
            })
        
        # 时间范围过滤
        if params.start_time or params.end_time:
            time_range = {}
            
            if params.start_time:
                time_range['gte'] = params.start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
            
            if params.end_time:
                time_range['lte'] = params.end_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
            
            must_clauses.append({
                'range': {
                    'time': time_range
                }
            })
        
        # 构建最终查询
        query = {
            'bool': {
                'must': must_clauses
            }
        }
        
        return query
    
    @staticmethod
    async def build_es_sort(params: LogQueryParams) -> List[Dict[str, Any]]:
        """
        构建Elasticsearch排序
        
        :param params: 查询参数
        :return: Elasticsearch排序
        """
        return [{
            params.sort_field: {
                'order': params.sort_order
            }
        }]
    
    @staticmethod
    async def get_indices_by_date_range(start_date: datetime, end_date: datetime) -> List[str]:
        """
        根据日期范围获取索引列表
        
        :param start_date: 开始日期
        :param end_date: 结束日期
        :return: 索引列表
        """
        indices = []
        current_date = start_date
        
        while current_date <= end_date:
            index_name = f"{es_config.index_prefix}{current_date.strftime('%Y.%m.%d')}"
            indices.append(index_name)
            current_date += timedelta(days=1)
        
        return indices
    
    @staticmethod
    async def search_logs(params: LogQueryParams) -> LogQueryResult:
        """
        搜索日志
        
        :param params: 查询参数
        :return: 查询结果
        """
        try:
            # 生成查询缓存键
            cache_key = f"log_query:{LogService.get_query_cache_key(params)}"
            
            # 尝试从缓存获取结果
            cached_result = await redis_client.get(cache_key)
            if cached_result:
                return pickle.loads(cached_result.encode('latin1'))
            
            # 构建Elasticsearch查询
            query = await LogService.build_es_query(params)
            
            # 构建排序
            sort = await LogService.build_es_sort(params)
            
            # 计算分页参数
            from_ = (params.page - 1) * params.page_size
            size = params.page_size
            
            # 获取日期范围（默认为最近7天）
            end_date = params.end_time or datetime.now()
            start_date = params.start_time or end_date - timedelta(days=7)
            
            # 获取需要查询的索引
            indices = await LogService.get_indices_by_date_range(start_date, end_date)
            
            if not indices:
                result = LogQueryResult(
                    total=0,
                    page=params.page,
                    page_size=params.page_size,
                    total_pages=0,
                    logs=[]
                )
                # 缓存空结果，有效期1分钟
                await redis_client.set(cache_key, pickle.dumps(result).decode('latin1'), expire=60)
                return result
            
            # 执行搜索
            response = await es_client.search_documents(
                index=indices,
                query=query,
                sort=sort,
                size=size,
                from_=from_
            )
            
            # 处理搜索结果
            total = response['hits']['total']['value']
            logs = []
            
            for hit in response['hits']['hits']:
                # 解析日志条目
                log_data = hit['_source']
                log_entry = LogEntry(
                    id=hit['_id'],
                    time=datetime.strptime(log_data['time'], '%Y-%m-%d %H:%M:%S.%f'),
                    level=log_data.get('level', ''),
                    category=log_data.get('category', ''),
                    app_name=log_data.get('app_name', ''),
                    environment=log_data.get('environment', ''),
                    message=log_data.get('message', ''),
                    host=log_data.get('host', None),
                    ip=log_data.get('ip', None),
                    exception=log_data.get('exception', None),
                    stacktrace=log_data.get('stacktrace', None)
                )
                logs.append(log_entry)
            
            # 计算总页数
            total_pages = (total + params.page_size - 1) // params.page_size
            
            result = LogQueryResult(
                total=total,
                page=params.page,
                page_size=params.page_size,
                total_pages=total_pages,
                logs=logs
            )
            
            # 缓存查询结果，有效期5分钟
            await redis_client.set(cache_key, pickle.dumps(result).decode('latin1'), expire=300)
            
            return result
        except Exception as e:
            logger.error(f'搜索日志失败: {e}')
            return LogQueryResult(
                total=0,
                page=params.page,
                page_size=params.page_size,
                total_pages=0,
                logs=[]
            )
    
    @staticmethod
    async def get_log_stats(start_time: datetime, end_time: datetime) -> LogStats:
        """
        获取日志统计信息
        
        :param start_time: 开始时间
        :param end_time: 结束时间
        :return: 统计结果
        """
        try:
            # 生成统计缓存键
            cache_key = f"log_stats:{start_time.isoformat()}:{end_time.isoformat()}"
            
            # 尝试从缓存获取结果
            cached_result = await redis_client.get(cache_key)
            if cached_result:
                return pickle.loads(cached_result.encode('latin1'))
            
            # 获取需要查询的索引
            indices = await LogService.get_indices_by_date_range(start_time, end_time)
            
            if not indices:
                result = LogStats(
                    total=0,
                    by_level={},
                    by_category={},
                    by_app={},
                    time_range={}
                )
                # 缓存空结果，有效期1分钟
                await redis_client.set(cache_key, pickle.dumps(result).decode('latin1'), expire=60)
                return result
            
            # 构建聚合查询
            query = {
                'bool': {
                    'must': [
                        {
                            'range': {
                                'time': {
                                    'gte': start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                                    'lte': end_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                                }
                            }
                        }
                    ]
                }
            }
            
            aggs = {
                'by_level': {
                    'terms': {
                        'field': 'level',
                        'size': 10,
                        'eager_global_ordinals': True
                    }
                },
                'by_category': {
                    'terms': {
                        'field': 'category',
                        'size': 10,
                        'eager_global_ordinals': True
                    }
                },
                'by_app': {
                    'terms': {
                        'field': 'app_name',
                        'size': 10,
                        'eager_global_ordinals': True
                    }
                }
            }
            
            # 执行聚合查询
            response = await es_client.search_documents(
                index=indices,
                query=query,
                aggs=aggs,
                size=0,
                from_=0
            )
            
            # 处理聚合结果
            total = response['hits']['total']['value']
            
            # 按级别统计
            by_level = {}
            if 'by_level' in response['aggregations']:
                for bucket in response['aggregations']['by_level']['buckets']:
                    by_level[bucket['key']] = bucket['doc_count']
            
            # 按分类统计
            by_category = {}
            if 'by_category' in response['aggregations']:
                for bucket in response['aggregations']['by_category']['buckets']:
                    by_category[bucket['key']] = bucket['doc_count']
            
            # 按应用统计
            by_app = {}
            if 'by_app' in response['aggregations']:
                for bucket in response['aggregations']['by_app']['buckets']:
                    by_app[bucket['key']] = bucket['doc_count']
            
            # 时间范围统计
            time_range = {
                'start': start_time.strftime('%Y-%m-%d %H:%M:%S'),
                'end': end_time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            result = LogStats(
                total=total,
                by_level=by_level,
                by_category=by_category,
                by_app=by_app,
                time_range=time_range
            )
            
            # 缓存统计结果，有效期5分钟
            await redis_client.set(cache_key, pickle.dumps(result).decode('latin1'), expire=300)
            
            return result
        except Exception as e:
            logger.error(f'获取日志统计信息失败: {e}')
            return LogStats(
                total=0,
                by_level={},
                by_category={},
                by_app={},
                time_range={}
            )
    
    @staticmethod
    def get_query_cache_key(params: LogQueryParams) -> str:
        """
        生成查询缓存键
        
        :param params: 查询参数
        :return: 缓存键
        """
        # 序列化查询参数
        param_dict = params.dict()
        # 对时间对象进行格式化
        if param_dict['start_time']:
            param_dict['start_time'] = param_dict['start_time'].isoformat()
        if param_dict['end_time']:
            param_dict['end_time'] = param_dict['end_time'].isoformat()
        # 生成MD5哈希值作为缓存键
        param_str = str(param_dict)
        return hashlib.md5(param_str.encode('utf-8')).hexdigest()
    
    @staticmethod
    async def get_log_level_stats(start_time: datetime, end_time: datetime) -> List[LogLevelCount]:
        """
        获取日志级别统计
        
        :param start_time: 开始时间
        :param end_time: 结束时间
        :return: 统计结果
        """
        try:
            # 尝试使用预聚合结果
            pre_aggregated = await LogService.get_pre_aggregated_level_stats(start_time, end_time)
            if pre_aggregated:
                return pre_aggregated
            
            # 生成统计缓存键
            cache_key = f"log_stats:level:{start_time.isoformat()}:{end_time.isoformat()}"
            
            # 尝试从缓存获取结果
            cached_result = await redis_client.get(cache_key)
            if cached_result:
                return pickle.loads(cached_result.encode('latin1'))
            
            stats = await LogService.get_log_stats(start_time, end_time)
            
            # 计算总日志数
            total = stats.total
            
            # 计算每个级别的百分比
            result = []
            for level, count in stats.by_level.items():
                percentage = (count / total * 100) if total > 0 else 0
                result.append(LogLevelCount(
                    level=level,
                    count=count,
                    percentage=round(percentage, 2)
                ))
            
            # 缓存结果，有效期5分钟
            await redis_client.set(cache_key, pickle.dumps(result).decode('latin1'), expire=300)
            
            return result
        except Exception as e:
            logger.error(f'获取日志级别统计失败: {e}')
            return []
    
    @staticmethod
    async def export_logs(params: LogQueryParams, export_format: str = 'json') -> Dict[str, Any]:
        """
        导出日志
        
        :param params: 查询参数
        :param export_format: 导出格式 (json, csv)
        :return: 导出结果
        """
        try:
            # 修改查询参数，获取所有匹配的日志
            export_params = params.copy(deep=True)
            export_params.page = 1
            export_params.page_size = 10000  # 设置一个较大的值，获取所有匹配的日志
            
            # 获取日志数据
            result = await LogService.search_logs(export_params)
            logs = result.logs
            
            if export_format == 'csv':
                # 导出为CSV格式
                import csv
                from io import StringIO
                
                csv_buffer = StringIO()
                fieldnames = ['time', 'level', 'category', 'app_name', 'environment', 'message', 'host', 'ip']
                writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
                
                # 写入表头
                writer.writeheader()
                
                # 写入数据
                for log in logs:
                    log_dict = log.dict()
                    # 格式化时间
                    log_dict['time'] = log.time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                    # 只保留需要的字段
                    writer.writerow({k: log_dict[k] for k in fieldnames})
                
                return {
                    'format': 'csv',
                    'content': csv_buffer.getvalue(),
                    'filename': f'logs_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
                }
            else:
                # 默认导出为JSON格式
                import json
                
                # 转换日志数据为字典列表
                logs_dict = []
                for log in logs:
                    log_dict = log.dict()
                    # 格式化时间
                    log_dict['time'] = log.time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                    logs_dict.append(log_dict)
                
                return {
                    'format': 'json',
                    'content': json.dumps(logs_dict, ensure_ascii=False, indent=2),
                    'filename': f'logs_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
                }
        except Exception as e:
            logger.error(f'导出日志失败: {e}')
            raise
    
    @staticmethod
    async def get_pre_aggregated_level_stats(start_time: datetime, end_time: datetime) -> Optional[List[LogLevelCount]]:
        """
        获取预聚合的日志级别统计
        
        :param start_time: 开始时间
        :param end_time: 结束时间
        :return: 预聚合结果，不存在则返回None
        """
        try:
            # 检查时间范围是否完全包含在预聚合时间窗口内
            # 这里简化处理，假设预聚合是按小时进行的
            hour_start = start_time.replace(minute=0, second=0, microsecond=0)
            hour_end = end_time.replace(minute=0, second=0, microsecond=0)
            
            if hour_start != start_time or hour_end != end_time:
                return None
            
            # 获取时间范围内的所有小时
            hours = []
            current = hour_start
            while current <= hour_end:
                hours.append(current)
                current += timedelta(hours=1)
            
            # 从Redis获取每个小时的预聚合结果
            level_counts = {}
            for hour in hours:
                cache_key = f"log_pre_agg:level:{hour.strftime('%Y-%m-%d_%H')}"
                data = await redis_client.get(cache_key)
                if data:
                    hour_stats = pickle.loads(data.encode('latin1'))
                    for level, count in hour_stats.items():
                        if level not in level_counts:
                            level_counts[level] = 0
                        level_counts[level] += count
            
            if not level_counts:
                return None
            
            # 计算总日志数和百分比
            total = sum(level_counts.values())
            result = []
            for level, count in level_counts.items():
                percentage = (count / total * 100) if total > 0 else 0
                result.append(LogLevelCount(
                    level=level,
                    count=count,
                    percentage=round(percentage, 2)
                ))
            
            return result
        except Exception as e:
            logger.error(f'获取预聚合日志级别统计失败: {e}')
            return None
    
    @staticmethod
    async def run_pre_aggregation(hour: datetime):
        """
        运行预聚合任务
        
        :param hour: 预聚合的小时
        """
        try:
            # 计算时间范围（当前小时）
            start_time = hour.replace(minute=0, second=0, microsecond=0)
            end_time = start_time + timedelta(hours=1)
            
            logger.info(f'开始预聚合 {start_time} 到 {end_time} 的日志数据')
            
            # 获取需要查询的索引
            indices = await LogService.get_indices_by_date_range(start_time, end_time)
            
            if not indices:
                logger.info(f'没有找到 {start_time} 到 {end_time} 的日志索引')
                return
            
            # 构建聚合查询
            query = {
                'bool': {
                    'must': [
                        {
                            'range': {
                                'time': {
                                    'gte': start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
                                    'lt': end_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                                }
                            }
                        }
                    ]
                }
            }
            
            aggs = {
                'by_level': {
                    'terms': {
                        'field': 'level',
                        'size': 10
                    }
                }
            }
            
            # 执行聚合查询
            response = await es_client.search_documents(
                index=indices,
                query=query,
                size=0,
                from_=0
            )
            
            # 处理聚合结果
            level_counts = {}
            if 'by_level' in response['aggregations']:
                for bucket in response['aggregations']['by_level']['buckets']:
                    level_counts[bucket['key']] = bucket['doc_count']
            
            # 存储预聚合结果到Redis，有效期7天
            cache_key = f"log_pre_agg:level:{start_time.strftime('%Y-%m-%d_%H')}"
            await redis_client.set(cache_key, pickle.dumps(level_counts).decode('latin1'), expire=604800)
            
            logger.info(f'完成预聚合 {start_time} 到 {end_time} 的日志数据，结果: {level_counts}')
        except Exception as e:
            logger.error(f'预聚合任务失败: {e}')
    
    @staticmethod
    async def save_log(log_data: dict) -> bool:
        """
        保存日志到Elasticsearch
        
        :param log_data: 日志数据
        :return: 保存结果
        """
        try:
            # 获取当前日期
            current_date = datetime.now()
            
            # 构建索引名称
            index_name = f"{es_config.index_prefix}{current_date.strftime('%Y.%m.%d')}"
            
            # 创建索引（如果不存在）
            await LogService.create_log_index(index_name)
            
            # 保存日志到Elasticsearch
            await es_client.index_document(index=index_name, document=log_data)
            
            logger.info(f'日志保存成功到索引: {index_name}')
            return True
        except Exception as e:
            logger.error(f'保存日志失败: {e}')
            return False
