"""
微信小店客服渠道
"""
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime
from loguru import logger

from models.message import Message, Channel, MessageType, MessageStatus
from skills.wechat_adapter import wechat_adapter
from core.router import message_router
from services.customer_service import customer_service


class MiniShopChannel:
    """微信小店渠道"""
    
    def __init__(self):
        self.channel = Channel.WECHAT_MINI_SHOP
        self.adapter = wechat_adapter
        self.is_running = False
        self.monitor_task: Optional[asyncio.Task] = None
        
    async def start(self):
        """启动渠道监听"""
        if self.is_running:
            logger.warning("微信小店渠道已在运行")
            return
        
        self.is_running = True
        logger.info("启动微信小店渠道监听")
        
        # 聚焦微信窗口
        await self.adapter.focus_window()
        
        # 启动消息监听任务
        self.monitor_task = asyncio.create_task(self._monitor_messages())
    
    async def stop(self):
        """停止渠道监听"""
        self.is_running = False
        
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        
        logger.info("停止微信小店渠道监听")
    
    async def _monitor_messages(self):
        """监听消息循环"""
        logger.info("开始监听微信小店消息")
        
        while self.is_running:
            try:
                # 获取新消息（通过截图+视觉理解）
                messages = await self._fetch_new_messages()
                
                for msg in messages:
                    await self._handle_message(msg)
                
                # 间隔 3 秒检查一次
                await asyncio.sleep(3)
                
            except Exception as e:
                logger.error(f"消息监听异常: {e}")
                await asyncio.sleep(5)
    
    async def _fetch_new_messages(self) -> List[Message]:
        """
        获取新消息
        
        Returns:
            List[Message]: 新消息列表
        """
        # 实际应通过 Agent-Eye 截图 + 视觉理解获取
        # 这里简化处理，返回空列表
        return []
    
    async def _handle_message(self, message: Message):
        """
        处理消息
        
        Args:
            message: 消息对象
        """
        try:
            logger.info(f"收到消息 [{message.user_id}]: {message.content[:50]}...")
            
            # 更新客户信息
            await customer_service.create_or_update_customer(
                user_id=message.user_id,
                channel=self.channel.value
            )
            
            # 路由消息
            reply = await message_router.route_message(message)
            
            # 发送回复
            if reply:
                await self.send_message(message.user_id, reply)
            
        except Exception as e:
            logger.error(f"处理消息失败: {e}")
    
    async def send_message(self, user_id: str, content: str) -> bool:
        """
        发送消息
        
        Args:
            user_id: 用户ID（联系人名称）
            content: 消息内容
            
        Returns:
            bool: 是否成功
        """
        try:
            success = await self.adapter.send_message(user_id, content)
            
            if success:
                logger.info(f"消息已发送给 {user_id}")
            else:
                logger.error(f"发送消息给 {user_id} 失败")
            
            return success
            
        except Exception as e:
            logger.error(f"发送消息异常: {e}")
            return False
    
    async def reply_to_message(self, message: Message, reply_content: str) -> bool:
        """
        回复指定消息
        
        Args:
            message: 原消息
            reply_content: 回复内容
            
        Returns:
            bool: 是否成功
        """
        return await self.send_message(message.user_id, reply_content)
    
    async def get_contact_list(self) -> List[str]:
        """
        获取联系人列表
        
        Returns:
            List[str]: 联系人名称列表
        """
        # 实际应通过视觉理解获取
        return []
    
    async def switch_to_contact(self, contact_name: str) -> bool:
        """
        切换到指定联系人
        
        Args:
            contact_name: 联系人名称
            
        Returns:
            bool: 是否成功
        """
        return await self.adapter.search_contact(contact_name)


# 全局渠道实例
mini_shop_channel = MiniShopChannel()
