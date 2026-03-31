"""
数据库连接管理
"""
import asyncpg
from typing import Optional


class Database:
    """异步数据库连接池"""

    _pool: Optional[asyncpg.Pool] = None

    async def connect(self) -> None:
        """建立数据库连接池"""
        if self._pool is None:
            from worker.core.config import settings
            self._pool = await asyncpg.create_pool(
                host=settings.POSTGRES_SERVER,
                port=settings.POSTGRES_PORT,
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD,
                database=settings.POSTGRES_DB,
                min_size=5,
                max_size=20,
            )

    async def disconnect(self) -> None:
        """关闭数据库连接池"""
        if self._pool:
            await self._pool.close()
            self._pool = None

    def acquire(self):
        """获取数据库连接"""
        if self._pool is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._pool.acquire()

    async def release(self, conn) -> None:
        """释放数据库连接"""
        if self._pool:
            await self._pool.release(conn)

    async def execute(self, query: str, *args) -> str:
        """执行 SQL"""
        async with self.acquire() as conn:
            return await conn.execute(query, *args)

    async def fetch(self, query: str, *args) -> list:
        """查询多条记录"""
        async with self.acquire() as conn:
            return await conn.fetch(query, *args)

    async def fetchrow(self, query: str, *args) -> Optional[asyncpg.Record]:
        """查询单条记录"""
        async with self.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def fetchval(self, query: str, *args):
        """查询单个值"""
        async with self.acquire() as conn:
            return await conn.fetchval(query, *args)


# 全局数据库实例
db = Database()
