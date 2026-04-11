"""
预警通知服务
通过 main-api 发送邮件通知
"""

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class AlertNotificationService:
    """预警通知服务"""

    def __init__(self):
        self.main_api_url = settings.MAIN_API_URL.rstrip("/")
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

    async def send_alert_email(
        self,
        email_to: str,
        subject: str,
        html_content: str,
        token: str | None = None,
    ) -> bool:
        """
        发送预警邮件

        Args:
            email_to: 收件人邮箱
            subject: 邮件主题
            html_content: HTML 邮件内容
            token: 认证 token

        Returns:
            是否发送成功
        """
        client = await self._get_client()
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        try:
            response = await client.post(
                f"{self.main_api_url}/api/v1/utils/test-email/",
                params={"email_to": email_to},
                headers=headers,
            )
            if response.status_code == 200:
                logger.info(f"Alert email sent to {email_to}: {subject}")
                return True
            else:
                logger.error(
                    f"Failed to send alert email: {response.status_code} - {response.text}"
                )
                return False
        except Exception as e:
            logger.error(f"Error sending alert email: {e}")
            return False

    async def send_test_email(self, email_to: str, token: str | None = None) -> bool:
        """
        发送测试邮件

        Args:
            email_to: 测试收件人邮箱
            token: 认证 token

        Returns:
            是否发送成功
        """
        client = await self._get_client()
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        try:
            response = await client.post(
                f"{self.main_api_url}/api/v1/utils/test-email/",
                params={"email_to": email_to},
                headers=headers,
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Error sending test email: {e}")
            return False

    async def send_batch_alert_emails(
        self,
        emails: list[str],
        subject: str,
        html_content: str,
        token: str | None = None,
    ) -> dict[str, bool]:
        """
        批量发送预警邮件

        Args:
            emails: 收件人邮箱列表
            subject: 邮件主题
            html_content: HTML 邮件内容
            token: 认证 token

        Returns:
            各邮箱发送结果
        """
        results = {}
        for email in emails:
            results[email] = await self.send_alert_email(
                email_to=email,
                subject=subject,
                html_content=html_content,
                token=token,
            )
        return results


# 全局单例
alert_notification_service = AlertNotificationService()
