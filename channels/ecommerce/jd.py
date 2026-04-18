"""
京东客服渠道
"""
from typing import Optional, List
from loguru import logger

from models.message import Channel
from channels.ecommerce.taobao import TaobaoChannel


class JDChannel(TaobaoChannel):
    """京东渠道"""
    
    def __init__(self):
        super().__init__()
        self.channel = Channel.JD
        self.platform = "jd"
        
    async def start(self):
        """启动渠道监听"""
        logger.info("启动京东渠道监听")
        
        if self.is_running:
            logger.warning("京东渠道已在运行")
            return
        
        self.is_running = True
        
        # 打开浏览器
        success = await self.adapter.open_browser(self.platform)
        if not success:
            logger.error("打开京东浏览器失败")
            self.is_running = False
            return
        
        # 加载登录状态
        await self.adapter.load_auth(self.platform)
        
        # 导航到京麦工作台
        await self.adapter.goto_url(
            self.platform, 
            "https://shop.jd.com"
        )
        
        # 启动消息监听任务
        import asyncio
        self.monitor_task = asyncio.create_task(self._monitor_messages())
    
    async def stop(self):
        """停止渠道监听"""
        logger.info("停止京东渠道监听")
        await super().stop()


# 全局渠道实例
jd_channel = JDChannel()
