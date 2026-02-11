from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config.get_db import get_db


async def DBSessionDependency() -> AsyncGenerator[AsyncSession, None]:
    """
    数据库会话依赖注入

    :return: 异步会话生成器
    """
    async for session in get_db():
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()