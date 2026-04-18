"""
意图识别引擎
"""
from typing import Dict, Any, Optional
from loguru import logger

from models.message import Intent, IntentType
from skills.cloudq_adapter import cloudq_adapter


class IntentEngine:
    """意图识别引擎"""
    
    def __init__(self):
        self.confidence_threshold = 0.8
        
    async def recognize(self, message: str, context: Optional[Dict[str, Any]] = None) -> Intent:
        """
        识别用户意图
        
        Args:
            message: 用户消息
            context: 上下文信息
            
        Returns:
            Intent: 意图识别结果
        """
        try:
            # 调用 CloudQ 进行意图识别
            intent = await cloudq_adapter.recognize_intent(message)
            
            logger.info(
                f"意图识别: {intent.type.value}, "
                f"置信度: {intent.confidence:.2f}"
            )
            
            return intent
            
        except Exception as e:
            logger.error(f"意图识别失败: {e}")
            return Intent(
                type=IntentType.UNKNOWN,
                confidence=0.0,
                raw_intent=str(e)
            )
    
    def should_auto_reply(self, intent: Intent) -> bool:
        """
        判断是否应该自动回复
        
        Args:
            intent: 意图识别结果
            
        Returns:
            bool: 是否自动回复
        """
        # 转人工和投诉不自动回复
        if intent.type in [IntentType.HUMAN_TRANSFER, IntentType.COMPLAINT]:
            return False
        
        # 置信度高于阈值才自动回复
        return intent.confidence >= self.confidence_threshold


# 全局引擎实例
intent_engine = IntentEngine()
