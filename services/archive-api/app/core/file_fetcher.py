"""
档案文件获取器 - 插件式架构

设计目标：
1. 插件式文件获取器：各区县可自定义扩展，无需修改核心代码
2. 统一降级策略：主数据源获取失败后自动尝试 1100 兜底
3. 支持多种数据源类型：1100/2020/1910/FTP/自定义扩展

参考 V1.7 ImageSourceService 实现
"""

import asyncio
import logging
import re
from abc import ABC, abstractmethod
from typing import Optional, Dict, Type, Any

import httpx
from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.external_db import external_db_manager

logger = logging.getLogger(__name__)

# 默认重试配置
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY = 2
DEFAULT_TIMEOUT = 60.0


class FileFetchError(Exception):
    """文件获取错误"""

    def __init__(self, message: str, datasource: str, imgno: int | None = None):
        self.message = message
        self.datasource = datasource
        self.imgno = imgno
        super().__init__(message)


class BaseFileFetcher(ABC):
    """
    档案文件获取器抽象基类

    所有文件获取器必须继承此类并实现标准接口。
    支持插件式扩展，各区县可实现自己的获取器。
    """

    @property
    @abstractmethod
    def fetcher_type(self) -> str:
        """获取器类型标识，如 '1100', '2020', 'ftp', 'custom'"""
        pass

    @abstractmethod
    async def fetch(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """
        获取档案文件二进制流

        参数:
            business_id: 业务ID
            imgno: 图片编号（可选，某些类型需要）
            **kwargs: 其他参数（如 instid, img_urls 等）

        返回:
            文件二进制流，失败返回 None
        """
        pass

    async def exists(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> bool:
        """
        检查档案文件是否存在（默认实现：尝试获取，成功则存在）

        子类可覆盖实现更高效的检查逻辑
        """
        result = await self.fetch(business_id, imgno, **kwargs)
        return result is not None

    async def fetch_with_fallback(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """
        带降级的获取：如果主获取器失败，尝试 1100 兜底

        所有获取器都继承此方法，实现统一的降级策略
        """
        # 1. 尝试主获取器
        result = await self.fetch(business_id, imgno, **kwargs)
        if result is not None:
            return result

        # 2. 降级到 1100（如果当前不是 1100）
        if self.fetcher_type != "1100":
            fetcher_1100 = FileFetcherRegistry.get_fetcher("1100")
            if fetcher_1100:
                logger.info(f"主获取器 {self.fetcher_type} 失败，尝试 1100 兜底")
                return await fetcher_1100.fetch(business_id, imgno, **kwargs)

        return None


class FileFetcherRegistry:
    """
    文件获取器注册表

    管理所有已注册的文件获取器，支持插件式扩展
    """

    _fetchers: Dict[str, Type[BaseFileFetcher]] = {}
    _instances: Dict[str, BaseFileFetcher] = {}
    _configs: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def register(
        cls,
        fetcher_type: str,
        fetcher_class: Type[BaseFileFetcher],
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        注册获取器

        参数:
            fetcher_type: 获取器类型标识
            fetcher_class: 获取器类
            config: 获取器配置
        """
        cls._fetchers[fetcher_type] = fetcher_class
        if config is not None:
            cls._configs[fetcher_type] = config
        # 清除已有实例，确保持续更新
        if fetcher_type in cls._instances:
            del cls._instances[fetcher_type]
        logger.info(f"注册文件获取器: {fetcher_type} ({fetcher_class.__name__})")

    @classmethod
    def get_fetcher(cls, fetcher_type: str) -> Optional[BaseFileFetcher]:
        """
        获取获取器实例

        参数:
            fetcher_type: 获取器类型标识

        返回:
            获取器实例，不存在返回 None
        """
        if fetcher_type not in cls._fetchers:
            logger.warning(f"未注册的文件获取器类型: {fetcher_type}")
            return None

        if fetcher_type not in cls._instances:
            try:
                config = cls._configs.get(fetcher_type, {})
                cls._instances[fetcher_type] = cls._fetchers[fetcher_type](config)
            except Exception as e:
                logger.error(f"创建获取器实例失败 {fetcher_type}: {e}")
                return None

        return cls._instances.get(fetcher_type)

    @classmethod
    def get_fetcher_types(cls) -> list[str]:
        """获取所有已注册的获取器类型"""
        return list(cls._fetchers.keys())

    @classmethod
    def configure(cls, fetcher_type: str, config: Dict[str, Any]) -> None:
        """
        配置获取器

        参数:
            fetcher_type: 获取器类型标识
            config: 配置字典
        """
        cls._configs[fetcher_type] = config
        # 清除已有实例，强制重新创建
        if fetcher_type in cls._instances:
            del cls._instances[fetcher_type]

    @classmethod
    def clear(cls) -> None:
        """清除所有注册和实例（主要用于测试）"""
        cls._fetchers.clear()
        cls._instances.clear()
        cls._configs.clear()


def _resolve_img_urls(img_urls: Optional[str], imgno: int) -> Optional[str]:
    """
    解析 img_urls 中的占位符，替换为实际 imgno

    支持的格式：
    - {imgno}
    - ~id~
    - imgno=参数
    - 追加 ?imgno= 参数
    """
    if not (img_urls and str(img_urls).strip()):
        return None
    url = str(img_urls).strip()
    url = url.replace("{imgno}", str(imgno)).replace("~id~", str(imgno))
    if re.search(r"imgno\s*=\s*[^&\s]+", url, re.I):
        url = re.sub(r"(imgno\s*=\s*)([^&\s]+)", rf"\g<1>{imgno}", url, flags=re.I)
    elif "?" in url and "imgno=" not in url.lower():
        url = f"{url}&imgno={imgno}"
    elif "?" not in url:
        url = f"{url}?imgno={imgno}"
    return url


class Fetcher1100(BaseFileFetcher):
    """
    datasource=1100：调用接口获取文件流
    """

    def __init__(self, config: Dict[str, Any]):
        self.target_url = config.get("target_url", "")
        self.max_retries = config.get("max_retries", DEFAULT_MAX_RETRIES)
        self.retry_delay = config.get("retry_delay", DEFAULT_RETRY_DELAY)
        self.timeout = config.get("timeout", DEFAULT_TIMEOUT)
        self.headers = config.get("headers", {})
        self.cookies = config.get("cookies")

    @property
    def fetcher_type(self) -> str:
        return "1100"

    async def fetch(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """从 1100 数据源获取文件"""
        if not imgno:
            logger.warning("1100 获取器缺少 imgno 参数")
            return None

        if not self.target_url:
            logger.warning("1100 数据源文件获取接口URL未配置")
            return None

        request_headers = dict(self.headers)
        if self.cookies:
            request_headers["Cookie"] = self.cookies

        last_error = None

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout,
                    follow_redirects=True,
                ) as client:
                    response = await client.get(
                        self.target_url,
                        params={"imgno": imgno},
                        headers=request_headers,
                    )
                    if response.status_code == 200:
                        return response.content
                    last_error = f"HTTP {response.status_code}"
                    logger.debug(
                        "调用文件获取接口失败 imgno=%s status=%s",
                        imgno,
                        response.status_code,
                    )
            except httpx.TimeoutException:
                last_error = "请求超时"
                logger.debug("调用文件获取接口超时 imgno=%s", imgno)
            except Exception as e:
                last_error = str(e)
                logger.debug("调用文件获取接口异常 imgno=%s: %s", imgno, e)

            if attempt < self.max_retries - 1:
                await asyncio.sleep(self.retry_delay)

        logger.warning(f"1100 获取器失败 imgno={imgno}: {last_error}")
        return None


class Fetcher2020(BaseFileFetcher):
    """
    datasource=2020：从 Oracle A/B 表查 CONTENT

    根据 instid 计算表后缀，表名为 HD_TTDIGITALSCANIMG.DSIMAGE{suffix}
    和 HD_YTTDIGITALSCANIMG.DSIMAGE{suffix}
    """

    def __init__(self, config: Dict[str, Any]):
        self.engine_a: Optional[Engine] = None
        self.engine_b: Optional[Engine] = None

        # 从配置创建引擎
        ds_a_config = config.get("ds_a")
        ds_b_config = config.get("ds_b")

        if ds_a_config:
            try:
                self.engine_a = external_db_manager.get_engine(ds_a_config)
            except Exception as e:
                logger.warning(f"创建 2020 A库引擎失败: {e}")

        if ds_b_config:
            try:
                self.engine_b = external_db_manager.get_engine(ds_b_config)
            except Exception as e:
                logger.warning(f"创建 2020 B库引擎失败: {e}")

        self.max_retries = config.get("max_retries", DEFAULT_MAX_RETRIES)
        self.retry_delay = config.get("retry_delay", DEFAULT_RETRY_DELAY)
        self.timeout = config.get("timeout", DEFAULT_TIMEOUT)

    @property
    def fetcher_type(self) -> str:
        return "2020"

    def _get_table_suffix(self, instid: int) -> int:
        """根据 instid 计算表后缀"""
        return int(instid // 10000)

    def _get_table_names(self, suffix: int) -> tuple[str, str]:
        """获取 A/B 表名"""
        table_a = f"HD_TTDIGITALSCANIMG.DSIMAGE{suffix}"
        table_b = f"HD_YTTDIGITALSCANIMG.DSIMAGE{suffix}"
        return table_a, table_b

    def _read_content_lob(self, conn, sql: str, params: dict) -> Optional[bytes]:
        """读取 CONTENT LOB 字段"""
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            if not row:
                return None
            content = row[0]
            if content is None:
                return None
            if isinstance(content, bytes):
                return content
            if hasattr(content, "read"):
                return content.read()
            if hasattr(content, "getvalue"):
                return content.getvalue()
            return None
        finally:
            cursor.close()

    async def fetch(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """从 2020 数据源获取文件"""
        instid = kwargs.get("instid", 0)

        if not imgno:
            logger.warning("2020 获取器缺少 imgno 参数")
            return None

        suffix = self._get_table_suffix(instid)
        table_a, table_b = self._get_table_names(suffix)
        sql_a = f"SELECT content FROM {table_a} WHERE imgno = :imgno"
        sql_b = f"SELECT content FROM {table_b} WHERE imgno = :imgno"
        query_params = {"imgno": imgno}

        last_error = None

        for attempt in range(self.max_retries):
            # 尝试从 A 表获取
            if self.engine_a:
                try:
                    with self.engine_a.connect() as conn:
                        content = await asyncio.to_thread(
                            self._read_content_lob, conn, sql_a, query_params
                        )
                        if content is not None:
                            return content
                except Exception as e:
                    logger.debug("从 A 表查图片失败 imgno=%s instid=%s: %s", imgno, instid, e)
                    last_error = e

            # 尝试从 B 表获取
            if self.engine_b:
                try:
                    with self.engine_b.connect() as conn:
                        content = await asyncio.to_thread(
                            self._read_content_lob, conn, sql_b, query_params
                        )
                        if content is not None:
                            return content
                except Exception as e:
                    logger.debug("从 B 表查图片失败 imgno=%s instid=%s: %s", imgno, instid, e)
                    last_error = e

            if attempt < self.max_retries - 1:
                await asyncio.sleep(self.retry_delay)

        logger.warning(f"2020 获取器失败 imgno={imgno}, instid={instid}: {last_error}")
        return None


class Fetcher1910(BaseFileFetcher):
    """
    datasource=1910：通过 HTTP GET img_urls 获取文件
    """

    def __init__(self, config: Dict[str, Any]):
        self.max_retries = config.get("max_retries", DEFAULT_MAX_RETRIES)
        self.retry_delay = config.get("retry_delay", DEFAULT_RETRY_DELAY)
        self.timeout = config.get("timeout", DEFAULT_TIMEOUT)
        self.headers = config.get("headers", {})
        self.cookies = config.get("cookies")

    @property
    def fetcher_type(self) -> str:
        return "1910"

    async def fetch(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """从 1910 数据源获取文件"""
        img_urls = kwargs.get("img_urls", "")

        if not imgno:
            logger.warning("1910 获取器缺少 imgno 参数")
            return None

        url = _resolve_img_urls(img_urls, int(imgno))
        if not url:
            logger.warning("1910 数据源未提供 img_urls，无法获取图片")
            return None

        request_headers = dict(self.headers)
        if self.cookies:
            request_headers["Cookie"] = self.cookies

        last_error = None

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout,
                    follow_redirects=True,
                ) as client:
                    response = await client.get(url, headers=request_headers)
                    if response.status_code == 200:
                        return response.content
                    last_error = f"HTTP {response.status_code}"
                    logger.debug(
                        "GET img_urls 失败 imgno=%s url=%s: %s",
                        imgno,
                        url[:80],
                        last_error,
                    )
            except httpx.TimeoutException:
                last_error = "请求超时"
                logger.debug("GET img_urls 超时 imgno=%s url=%s", imgno, url[:80])
            except Exception as e:
                last_error = str(e)
                logger.debug("GET img_urls 异常 imgno=%s url=%s: %s", imgno, url[:80], e)

            if attempt < self.max_retries - 1:
                await asyncio.sleep(self.retry_delay)

        logger.warning(f"1910 获取器失败 imgno={imgno}: {last_error}")
        return None


class FetcherFTP(BaseFileFetcher):
    """
    datasource=ftp：从 FTP 服务器获取文件

    配置参数:
        - host: FTP 服务器地址
        - port: FTP 端口（默认 21）
        - username: 用户名
        - password: 密码
        - base_path: 基础路径
        - file_pattern: 文件名模式（支持 {business_id}, {imgno} 占位符）
        - passive_mode: 是否被动模式（默认 True）
    """

    def __init__(self, config: Dict[str, Any]):
        self.host = config.get("host", "")
        self.port = config.get("port", 21)
        self.username = config.get("username", "")
        self.password = config.get("password", "")
        self.base_path = config.get("base_path", "/")
        self.file_pattern = config.get("file_pattern", "{business_id}")
        self.passive_mode = config.get("passive_mode", True)
        self.timeout = config.get("timeout", DEFAULT_TIMEOUT)
        self.max_retries = config.get("max_retries", DEFAULT_MAX_RETRIES)
        self.retry_delay = config.get("retry_delay", DEFAULT_RETRY_DELAY)

    @property
    def fetcher_type(self) -> str:
        return "ftp"

    def _build_file_path(self, business_id: str, imgno: Optional[str] = None) -> str:
        """构建文件路径"""
        path = self.file_pattern
        path = path.replace("{business_id}", business_id or "")
        path = path.replace("{imgno}", imgno or "")
        # 清理多余斜杠
        while "//" in path:
            path = path.replace("//", "/")
        return f"{self.base_path.rstrip('/')}/{path.lstrip('/')}"

    async def fetch(
        self,
        business_id: str,
        imgno: Optional[str] = None,
        **kwargs: Any,
    ) -> Optional[bytes]:
        """从 FTP 获取文件"""
        import ftplib

        file_path = self._build_file_path(business_id, imgno)

        last_error = None

        for attempt in range(self.max_retries):
            try:
                ftp = ftplib.FTP()
                ftp.connect(self.host, self.port, timeout=self.timeout)
                ftp.login(self.username, self.password)
                ftp.set_pasv(self.passive_mode)

                with io.BytesIO() as bio:
                    ftp.retrbinary(f"RETR {file_path}", bio.write)
                    bio.seek(0)
                    return bio.getvalue()

            except ftplib.all_errors as e:
                last_error = str(e)
                logger.debug(f"FTP 获取失败 {file_path}: {e}")
                try:
                    ftp.close()
                except Exception:
                    pass

            except Exception as e:
                last_error = str(e)
                logger.debug(f"FTP 获取异常 {file_path}: {e}")

            if attempt < self.max_retries - 1:
                await asyncio.sleep(self.retry_delay)

        logger.warning(f"FTP 获取器失败 business_id={business_id}, path={file_path}: {last_error}")
        return None


# 导入 io 用于 FetcherFTP
import io


# 注册内置获取器
def register_default_fetchers() -> None:
    """注册内置获取器"""
    FileFetcherRegistry.register("1100", Fetcher1100, {})
    FileFetcherRegistry.register("2020", Fetcher2020, {})
    FileFetcherRegistry.register("1910", Fetcher1910, {})
    FileFetcherRegistry.register("ftp", FetcherFTP, {})


# 导出
__all__ = [
    "BaseFileFetcher",
    "FileFetcherRegistry",
    "Fetcher1100",
    "Fetcher2020",
    "Fetcher1910",
    "FetcherFTP",
    "FileFetchError",
    "register_default_fetchers",
]