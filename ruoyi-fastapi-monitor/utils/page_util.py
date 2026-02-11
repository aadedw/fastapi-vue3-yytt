import math
from typing import Any, Union

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from common.vo import PageModel
from utils.common_util import CamelCaseUtil


class PageUtil:
    """
    分页工具类
    """

    @classmethod
    def get_page_obj(cls, data_list: list, page_num: int, page_size: int) -> PageModel:
        """
        输入数据列表data_list和分页信息，返回分页数据列表结果

        :param data_list: 原始数据列表
        :param page_num: 当前页码
        :param page_size: 当前页面数据量
        :return: 分页数据对象
        """
        # 计算起始索引和结束索引
        start = (page_num - 1) * page_size
        end = page_num * page_size

        # 根据计算得到的起始索引和结束索引对数据列表进行切片
        paginated_data = data_list[start:end]
        has_next = math.ceil(len(data_list) / page_size) > page_num

        result = PageModel[Any](
            rows=paginated_data, page_num=page_num, page_size=page_size, total=len(data_list), has_next=has_next
        )

        return result

    @classmethod
    async def paginate(
        cls, db: AsyncSession, query: Select, page_num: int, page_size: int, is_page: bool = False
    ) -> Union[PageModel, list[Any]]:
        """
        输入查询语句和分页信息，返回分页数据列表结果

        :param db: orm对象
        :param query: sqlalchemy查询语句
        :param page_num: 当前页码
        :param page_size: 当前页面数据量
        :param is_page: 是否开启分页
        :return: 分页数据对象
        """
        if not is_page:
            result_list = (await db.execute(query)).scalars().all()
            return result_list
        
        # 计算总数
        count_query = select(func.count()).select_from(query.subquery())
        total = (await db.execute(count_query)).scalar()
        
        # 执行分页查询
        offset = (page_num - 1) * page_size
        page_query = query.offset(offset).limit(page_size)
        result_list = (await db.execute(page_query)).scalars().all()
        
        # 转换结果为字典，只转换rows中的数据
        rows = []
        for item in result_list:
            # 将ORM对象转换为字典
            item_dict = item.__dict__.copy()
            # 移除SQLAlchemy内部的_orm_instance_state属性
            if '_sa_instance_state' in item_dict:
                del item_dict['_sa_instance_state']
            # 转换字典中的键名（小驼峰）
            transformed_item = CamelCaseUtil.transform_result(item_dict)
            rows.append(transformed_item)
        
        # 计算是否有下一页
        has_next = math.ceil(total / page_size) > page_num
        
        # 组装分页结果，返回原始字段名的字典
        result_dict = {
            "rows": rows,
            "page_num": page_num,
            "page_size": page_size,
            "total": total,
            "has_next": has_next
        }
        
        return result_dict
