"""
抖音小店客服渠道
"""
from typing import Optional, List
from loguru import logger

from models.message import Channel
from channels.ecommerce.taobao import TaobaoChannel


class DouyinChannel(TaobaoChannel):
    """抖音小店渠道"""
    
    def __init__(self):
        super().__init__()
        self.channel = Channel.DOUYIN
        self.platform = "douyin"
        
    async def start(self):
        """启动渠道监听"""
        logger.info("启动抖音小店渠道监听")
        
        if self.is_running:
            logger.warning("抖音小店渠道已在运行")
            return
        
        self.is_running = True
        
        # 打开浏览器
        success = await self.adapter.open_browser(self.platform)
        if not success:
            logger.error("打开抖音小店浏览器失败")
            self.is_running = False
            return
        
        # 加载登录状态
        await self.adapter.load_auth(self.platform)
        
        # 导航到抖店后台
        await self.adapter.goto_url(
            self.platform, 
            "https://fxg.jinritemai.com"
        )
        
        # 启动消息监听任务
        import asyncio
        self.monitor_task = asyncio.create_task(self._monitor_messages())
    
    async def stop(self):
        """停止渠道监听"""
        logger.info("停止抖音小店渠道监听")
        await super().stop()


# 全局渠道实例
douyin_channel = DouyinChannel()
