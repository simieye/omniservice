"""
通知服务
负责消息通知和提醒
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
from loguru import logger


class NotificationType(str, Enum):
    """通知类型"""
    ORDER_STATUS = "order_status"       # 订单状态变更
    LOGISTICS_UPDATE = "logistics_update"  # 物流更新
    REFUND_STATUS = "refund_status"     # 退款状态
    PROMOTION = "promotion"             # 促销活动
    SYSTEM = "system"                   # 系统通知


class NotificationChannel(str, Enum):
    """通知渠道"""
    WECHAT = "wechat"
    SMS = "sms"
    PUSH = "push"
    EMAIL = "email"


class NotificationService:
    """通知服务"""
    
    def __init__(self):
        self._notifications: List[Dict[str, Any]] = []
    
    async def send_notification(
        self,
        user_id: str,
        notification_type: NotificationType,
        title: str,
        content: str,
        channels: List[NotificationChannel] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        发送通知
        
        Args:
            user_id: 用户ID
            notification_type: 通知类型
            title: 标题
            content: 内容
            channels: 通知渠道列表
            data: 附加数据
            
        Returns:
            bool: 是否成功
        """
        if channels is None:
            channels = [NotificationChannel.WECHAT]
        
        notification = {
            "id": f"NOT{datetime.now().strftime('%Y%m%d%H%M%S%f')[:16]}",
            "user_id": user_id,
            "type": notification_type.value,
            "title": title,
            "content": content,
            "channels": [c.value for c in channels],
            "data": data or {},
            "created_at": datetime.now(),
            "sent_at": None,
            "status": "pending"
        }
        
        self._notifications.append(notification)
        
        # 实际应调用各渠道 API 发送
        for channel in channels:
            await self._send_to_channel(channel, user_id, title, content, data)
        
        notification["status"] = "sent"
        notification["sent_at"] = datetime.now()
        
        logger.info(f"发送通知给用户 {user_id}: {title}")
        return True
    
    async def _send_to_channel(
        self,
        channel: NotificationChannel,
        user_id: str,
        title: str,
        content: str,
        data: Optional[Dict[str, Any]]
    ) -> bool:
        """
        发送到指定渠道
        
        Args:
            channel: 渠道
            user_id: 用户ID
            title: 标题
            content: 内容
            data: 数据
            
        Returns:
            bool: 是否成功
        """
        # 实际应调用各渠道 SDK
        logger.debug(f"发送到 {channel.value}: {user_id}")
        return True
    
    async def notify_order_shipped(
        self,
        user_id: str,
        order_id: str,
        logistics_company: str,
        tracking_number: str
    ) -> bool:
        """
        通知订单已发货
        
        Args:
            user_id: 用户ID
            order_id: 订单号
            logistics_company: 物流公司
            tracking_number: 物流单号
            
        Returns:
            bool: 是否成功
        """
        title = "您的订单已发货"
        content = (
            f"订单号：{order_id}\n"
            f"物流公司：{logistics_company}\n"
            f"物流单号：{tracking_number}\n"
            f"您可以在订单详情页查看物流进度。"
        )
        
        return await self.send_notification(
            user_id=user_id,
            notification_type=NotificationType.ORDER_STATUS,
            title=title,
            content=content,
            data={
                "order_id": order_id,
                "logistics_company": logistics_company,
                "tracking_number": tracking_number
            }
        )
    
    async def notify_refund_status(
        self,
        user_id: str,
        order_id: str,
        refund_status: str,
        amount: str
    ) -> bool:
        """
        通知退款状态
        
        Args:
            user_id: 用户ID
            order_id: 订单号
            refund_status: 退款状态
            amount: 退款金额
            
        Returns:
            bool: 是否成功
        """
        title = "退款进度更新"
        content = (
            f"订单号：{order_id}\n"
            f"退款状态：{refund_status}\n"
            f"退款金额：{amount}\n"
        )
        
        return await self.send_notification(
            user_id=user_id,
            notification_type=NotificationType.REFUND_STATUS,
            title=title,
            content=content,
            data={
                "order_id": order_id,
                "refund_status": refund_status,
                "amount": amount
            }
        )
    
    async def get_user_notifications(
        self,
        user_id: str,
        limit: int = 20,
        unread_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        获取用户通知列表
        
        Args:
            user_id: 用户ID
            limit: 返回数量
            unread_only: 仅返回未读
            
        Returns:
            List[Dict]: 通知列表
        """
        notifications = [
            n for n in self._notifications
            if n["user_id"] == user_id
        ]
        
        if unread_only:
            notifications = [n for n in notifications if n["status"] == "pending"]
        
        # 按时间倒序
        notifications.sort(key=lambda x: x["created_at"], reverse=True)
        
        return notifications[:limit]


# 全局服务实例
notification_service = NotificationService()
