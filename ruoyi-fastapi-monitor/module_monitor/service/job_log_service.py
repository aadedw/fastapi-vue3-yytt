from typing import Any, Union

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from common.vo import CrudResponseModel, PageModel
from module_monitor.dao.job_log_dao import JobLogDao
from module_monitor.entity.vo.job_vo import DeleteJobLogModel, JobLogModel, JobLogPageQueryModel


class JobLogService:
    """
    定时任务日志管理模块服务层
    """

    @classmethod
    async def get_job_log_list_services(
        cls, query_db: AsyncSession, query_object: JobLogPageQueryModel, is_page: bool = False
    ) -> Union[PageModel, list[dict[str, Any]]]:
        """
        获取定时任务日志列表信息service

        :param query_db: orm对象
        :param query_object: 查询参数对象
        :param is_page: 是否开启分页
        :return: 定时任务日志列表信息对象
        """
        job_log_list_result = await JobLogDao.get_job_log_list(query_db, query_object, is_page)

        return job_log_list_result

    @classmethod
    async def add_job_log_services(cls, query_db: AsyncSession, page_object: JobLogModel) -> CrudResponseModel:
        """
        新增定时任务日志信息service

        :param query_db: orm对象
        :param page_object: 新增定时任务日志对象
        :return: 新增定时任务日志校验结果
        """
        try:
            await JobLogDao.add_job_log_dao(query_db, page_object)
            await query_db.commit()
            result = {'is_success': True, 'message': '新增成功'}
        except Exception as e:
            await query_db.rollback()
            result = {'is_success': False, 'message': str(e)}

        return CrudResponseModel(**result)

    @classmethod
    async def delete_job_log_services(cls, query_db: AsyncSession, page_object: DeleteJobLogModel) -> CrudResponseModel:
        """
        删除定时任务日志信息service

        :param query_db: orm对象
        :param page_object: 删除定时任务日志对象
        :return: 删除定时任务日志校验结果
        """
        if page_object.job_log_ids:
            job_log_id_list = [int(id) for id in page_object.job_log_ids.split(',')]
            try:
                await JobLogDao.delete_job_log_dao(query_db, job_log_id_list)
                await query_db.commit()
                result = {'is_success': True, 'message': '删除成功'}
            except Exception as e:
                await query_db.rollback()
                raise e
        else:
            result = {'is_success': False, 'message': '传入定时任务日志id为空'}
        return CrudResponseModel(**result)

    @classmethod
    async def clear_job_log_services(cls, query_db: AsyncSession) -> CrudResponseModel:
        """
        清除定时任务日志信息service

        :param query_db: orm对象
        :return: 清除定时任务日志校验结果
        """
        try:
            await JobLogDao.clear_job_log_dao(query_db)
            await query_db.commit()
            result = {'is_success': True, 'message': '清除成功'}
        except Exception as e:
            await query_db.rollback()
            raise e

        return CrudResponseModel(**result)
