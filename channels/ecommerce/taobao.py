"""
淘宝/天猫客服渠道
"""
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime
from loguru import logger

from models.message import Message, Channel, MessageType, MessageStatus
from skills.playwright_adapter import playwright_adapter
from core.router import message_router
from services.customer_service import customer_service


class TaobaoChannel:
    """淘宝/天猫渠道"""
    
    def __init__(self):
        self.channel = Channel.TAOBAO
        self.adapter = playwright_adapter
        self.platform = "taobao"
        self.is_running = False
        self.monitor_task: Optional[asyncio.Task] = None
        
    async def start(self):
        """启动渠道监听"""
        if self.is_running:
            logger.warning("淘宝渠道已在运行")
            return
        
        self.is_running = True
        logger.info("启动淘宝渠道监听")
        
        # 打开浏览器
        success = await self.adapter.open_browser(self.platform)
        if not success:
            logger.error("打开淘宝浏览器失败")
            self.is_running = False
            return
        
        # 加载登录状态
        await self.adapter.load_auth(self.platform)
        
        # 导航到千牛工作台
        await self.adapter.goto_url(
            self.platform, 
            "https://work.taobao.com"
        )
        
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
        
        # 关闭浏览器
        await self.adapter.close_browser(self.platform)
        
        logger.info("停止淘宝渠道监听")
    
    async def _monitor_messages(self):
        """监听消息循环"""
        logger.info("开始监听淘宝消息")
        
        while self.is_running:
            try:
                # 获取页面快照
                snapshot_path = await self.adapter.get_page_snapshot(
                    self.platform,
                    "taobao_messages.yml"
                )
                
                # 解析消息（实际应解析 YAML 文件）
                messages = await self._parse_messages_from_snapshot(snapshot_path)
                
                for msg in messages:
                    await self._handle_message(msg)
                
                # 间隔 5 秒检查一次
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"消息监听异常: {e}")
                await asyncio.sleep(10)
    
    async def _parse_messages_from_snapshot(self, snapshot_path: str) -> List[Message]:
        """
        从快照解析消息
        
        Args:
            snapshot_path: 快照文件路径
            
        Returns:
            List[Message]: 消息列表
        """
        # 实际应解析 YAML 文件内容
        # 这里简化处理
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
            user_id: 用户ID
            content: 消息内容
            
        Returns:
            bool: 是否成功
        """
        try:
            # 获取页面快照找到输入框
            snapshot_path = await self.adapter.get_page_snapshot(
                self.platform,
                "taobao_chat.yml"
            )
            
            # 找到输入框元素（实际应解析 YAML）
            input_ref = "e22"  # 示例引用
            
            # 填写消息
            await self.adapter.fill_input(self.platform, input_ref, content)
            
            # 发送
            await self.adapter.press_key(self.platform, "Enter")
            
            logger.info(f"消息已发送给 {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"发送消息异常: {e}")
            return False
    
    async def get_order_list(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取订单列表
        
        Args:
            status: 订单状态筛选
            
        Returns:
            List[Dict]: 订单列表
        """
        try:
            # 导航到订单页面
            await self.adapter.goto_url(
                self.platform,
                "https://trade.taobao.com/trade/itemlist/list_sold_items.htm"
            )
            
            # 获取页面快照
            snapshot_path = await self.adapter.get_page_snapshot(
                self.platform,
                "taobao_orders.yml"
            )
            
            # 解析订单列表（实际应解析 YAML）
            return []
            
        except Exception as e:
            logger.error(f"获取订单列表失败: {e}")
            return []
    
    async def process_refund(self, order_id: str, action: str) -> bool:
        """
        处理退款
        
        Args:
            order_id: 订单号
            action: 操作（同意/拒绝）
            
        Returns:
            bool: 是否成功
        """
        try:
            # 导航到退款页面
            await self.adapter.goto_url(
                self.platform,
                f"https://refund.taobao.com/refund_list.htm"
            )
            
            # 搜索订单
            # ...
            
            logger.info(f"处理退款 {order_id}: {action}")
            return True
            
        except Exception as e:
            logger.error(f"处理退款失败: {e}")
            return False


# 全局渠道实例
taobao_channel = TaobaoChannel()
