"""
Elasticsearch客户端工具类
提供统一的Elasticsearch操作接口
"""
import asyncio
import logging
from typing import List, Dict, Any, Optional
from shared.config import es_config

# 尝试导入Elasticsearch模块，处理导入失败的情况
try:
    from elasticsearch import AsyncElasticsearch, NotFoundError
    ES_AVAILABLE = True
except ImportError:
    # 当Elasticsearch模块不可用时，创建模拟类
    ES_AVAILABLE = False
    
    class MockAsyncElasticsearch:
        async def ping(self):
            return False
        
        async def index(self, **kwargs):
            raise Exception("Elasticsearch模块未安装")
        
        async def search(self, **kwargs):
            raise Exception("Elasticsearch模块未安装")
        
        async def count(self, **kwargs):
            raise Exception("Elasticsearch模块未安装")
        
        async def indices(self):
            return type('Indices', (), {"exists": lambda self, **kwargs: False})()
    
    AsyncElasticsearch = MockAsyncElasticsearch
    NotFoundError = Exception

logger = logging.getLogger(__name__)


class ESClient:
    """
    Elasticsearch客户端单例 - 提供统一的Elasticsearch操作接口
    """

    _client: Optional[AsyncElasticsearch] = None
    _instance: Optional['ESClient'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def get_client(self) -> AsyncElasticsearch:
        """
        获取Elasticsearch客户端实例
        
        :return: Elasticsearch客户端实例
        """
        if self._client is None:
            try:
                # 构建Elasticsearch连接配置
                config = {
                    'hosts': [
                        {
                            'scheme': 'http',
                            'host': es_config.host,
                            'port': es_config.port,
                        }
                    ]
                }
                
                # 添加认证信息（如果有）
                if es_config.username and es_config.password:
                    config['basic_auth'] = (
                        es_config.username,
                        es_config.password
                    )
                
                self._client = AsyncElasticsearch(**config)
                
                # 测试连接
                await self._client.ping()
                logger.info(f'Elasticsearch连接成功: {es_config.host}:{es_config.port}')
            except Exception as e:
                logger.error(f'Elasticsearch连接失败: {e}')
                raise
        return self._client

    async def index_document(self, index: str, document: Dict[str, Any], doc_id: Optional[str] = None) -> Dict[str, Any]:
        """
        索引文档到Elasticsearch
        
        :param index: 索引名称
        :param document: 文档内容
        :param doc_id: 文档ID（可选）
        :return: 索引结果
        """
        try:
            client = await self.get_client()
            if doc_id:
                response = await client.index(index=index, document=document, id=doc_id)
            else:
                response = await client.index(index=index, document=document)
            return response
        except Exception as e:
            logger.error(f'索引文档失败: {e}')
            raise

    async def search_documents(
        self, 
        index: str, 
        query: Dict[str, Any], 
        sort: Optional[List[Dict[str, Any]]] = None,
        size: int = 10,
        from_: int = 0,
        aggs: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        搜索文档
        
        :param index: 索引名称
        :param query: 查询条件
        :param sort: 排序条件
        :param size: 返回结果数量
        :param from_: 分页起始位置
        :param aggs: 聚合条件
        :return: 搜索结果
        """
        try:
            client = await self.get_client()
            search_params = {
                'index': index,
                'query': query,
                'size': size,
                'from_': from_
            }
            
            if sort:
                search_params['sort'] = sort
            
            if aggs:
                search_params['aggs'] = aggs
            
            response = await client.search(**search_params)
            return response
        except Exception as e:
            logger.error(f'搜索文档失败: {e}')
            raise

    async def get_document(self, index: str, doc_id: str) -> Dict[str, Any]:
        """
        获取单个文档
        
        :param index: 索引名称
        :param doc_id: 文档ID
        :return: 文档内容
        """
        try:
            client = await self.get_client()
            response = await client.get(index=index, id=doc_id)
            return response
        except NotFoundError:
            logger.warning(f'文档不存在: {index}/{doc_id}')
            return {}
        except Exception as e:
            logger.error(f'获取文档失败: {e}')
            raise

    async def delete_document(self, index: str, doc_id: str) -> Dict[str, Any]:
        """
        删除文档
        
        :param index: 索引名称
        :param doc_id: 文档ID
        :return: 删除结果
        """
        try:
            client = await self.get_client()
            response = await client.delete(index=index, id=doc_id)
            return response
        except Exception as e:
            logger.error(f'删除文档失败: {e}')
            raise

    async def get_indices(self, pattern: str = '*') -> List[str]:
        """
        获取所有索引
        
        :param pattern: 索引名称模式
        :return: 索引列表
        """
        try:
            client = await self.get_client()
            indices = await client.indices.get_alias(pattern=pattern)
            return list(indices.keys())
        except Exception as e:
            logger.error(f'获取索引列表失败: {e}')
            raise

    async def create_index(self, index: str, mappings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        创建索引
        
        :param index: 索引名称
        :param mappings: 索引映射（可选）
        :return: 创建结果
        """
        try:
            client = await self.get_client()
            
            # 检查索引是否已存在
            if await client.indices.exists(index=index):
                logger.warning(f'索引已存在: {index}')
                return {'acknowledged': False, 'index': index}
            
            # 创建索引
            if mappings:
                response = await client.indices.create(index=index, mappings=mappings)
            else:
                response = await client.indices.create(index=index)
            
            logger.info(f'索引创建成功: {index}')
            return response
        except Exception as e:
            logger.error(f'创建索引失败: {e}')
            raise

    async def close(self) -> None:
        """
        关闭Elasticsearch连接
        """
        if self._client:
            try:
                await self._client.close()
                self._client = None
                logger.info('Elasticsearch连接已关闭')
            except Exception as e:
                logger.error(f'关闭Elasticsearch连接失败: {e}')

    async def put_lifecycle(self, name: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建或更新索引生命周期策略
        
        :param name: 策略名称
        :param body: 策略配置
        :return: 操作结果
        """
        try:
            client = await self.get_client()
            response = await client.ilm.put_lifecycle(name=name, body=body)
            logger.info(f'索引生命周期策略创建/更新成功: {name}')
            return response
        except Exception as e:
            logger.error(f'索引生命周期策略创建/更新失败: {e}')
            raise

    async def get_lifecycle(self, name: Optional[str] = None) -> Dict[str, Any]:
        """
        获取索引生命周期策略
        
        :param name: 策略名称（可选，不提供则获取所有策略）
        :return: 策略配置
        """
        try:
            client = await self.get_client()
            if name:
                response = await client.ilm.get_lifecycle(name=name)
            else:
                response = await client.ilm.get_lifecycle()
            return response
        except Exception as e:
            logger.error(f'获取索引生命周期策略失败: {e}')
            raise

    async def delete_lifecycle(self, name: str) -> Dict[str, Any]:
        """
        删除索引生命周期策略
        
        :param name: 策略名称
        :return: 操作结果
        """
        try:
            client = await self.get_client()
            response = await client.ilm.delete_lifecycle(name=name)
            logger.info(f'索引生命周期策略删除成功: {name}')
            return response
        except Exception as e:
            logger.error(f'索引生命周期策略删除失败: {e}')
            raise

    async def put_index_template(self, name: str, body: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建或更新索引模板
        
        :param name: 模板名称
        :param body: 模板配置
        :return: 操作结果
        """
        try:
            client = await self.get_client()
            response = await client.indices.put_template(name=name, body=body)
            logger.info(f'索引模板创建/更新成功: {name}')
            return response
        except Exception as e:
            logger.error(f'索引模板创建/更新失败: {e}')
            raise

# 创建全局Elasticsearch客户端实例
es_client = ESClient()
