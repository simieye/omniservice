"""
视频号客服渠道
"""
from typing import Optional, List
from loguru import logger

from models.message import Channel
from channels.wechat.mini_shop import MiniShopChannel


class VideoChannel(MiniShopChannel):
    """视频号渠道"""
    
    def __init__(self):
        super().__init__()
        self.channel = Channel.WECHAT_VIDEO
        
    async def start(self):
        """启动渠道监听"""
        logger.info("启动视频号渠道监听")
        await super().start()
    
    async def stop(self):
        """停止渠道监听"""
        logger.info("停止视频号渠道监听")
        await super().stop()


# 全局渠道实例
video_channel = VideoChannel()
