"""
CloudQ Skill 适配器
负责意图识别、知识库查询、云资源调用
"""
import os
import json
import asyncio
import subprocess
from typing import Optional, Dict, Any, List
from loguru import logger

from config.settings import settings
from models.message import Intent, IntentType


class CloudQAdapter:
    """CloudQ 适配器"""
    
    def __init__(self):
        self.base_dir = settings.CLOUDQ_BASE_DIR
        self.script_path = os.path.join(self.base_dir, "scripts", "tcloud_sse_api.py")
        self.session_id: Optional[str] = None
        
    async def recognize_intent(self, message: str) -> Intent:
        """
        识别用户意图
        
        Args:
            message: 用户消息内容
            
        Returns:
            Intent: 意图识别结果
        """
        try:
            # 构建意图识别提示
            prompt = f"""分析以下用户消息，判断意图类型：

消息内容："{message}"

可选意图类型：
- order_query: 订单查询（如"我的订单在哪"、"查一下订单"）
- logistics_track: 物流跟踪（如"快递到哪了"、"物流信息"）
- refund_request: 退款申请（如"我要退款"、"怎么退货"）
- product_inquiry: 商品咨询（如"这个有货吗"、"多少钱"）
- price_inquiry: 价格咨询（如"有优惠吗"、"便宜点"）
- complaint: 投诉建议（如"我要投诉"、"服务态度差"）
- greeting: 问候语（如"你好"、"在吗"）
- human_transfer: 转人工（如"找人工"、"我要客服"）
- unknown: 其他

请返回 JSON 格式：{{"intent": "意图类型", "confidence": 0.95, "entities": {{}}}}"""

            # 调用 CloudQ
            result = await self._call_cloudq(prompt)
            
            # 解析结果
            intent_data = self._parse_intent_result(result, message)
            
            logger.info(f"意图识别结果: {intent_data}")
            return intent_data
            
        except Exception as e:
            logger.error(f"意图识别失败: {e}")
            return Intent(
                type=IntentType.UNKNOWN,
                confidence=0.0,
                raw_intent=str(e)
            )
    
    async def search_knowledge(self, query: str) -> str:
        """
        搜索知识库
        
        Args:
            query: 查询内容
            
        Returns:
            str: 知识库答案
        """
        try:
            prompt = f"""请回答以下客服问题：

问题：{query}

请给出专业、友好的回答。"""

            result = await self._call_cloudq(prompt)
            return result
            
        except Exception as e:
            logger.error(f"知识库查询失败: {e}")
            return "抱歉，暂时无法回答您的问题，已为您转接人工客服。"
    
    async def generate_reply(self, intent: Intent, context: Dict[str, Any]) -> str:
        """
        生成回复内容
        
        Args:
            intent: 意图识别结果
            context: 上下文信息
            
        Returns:
            str: 回复内容
        """
        reply_templates = {
            IntentType.ORDER_QUERY: "正在为您查询订单信息，请稍候...",
            IntentType.LOGISTICS_TRACK: "正在查询物流信息，请稍候...",
            IntentType.REFUND_REQUEST: "已收到您的退款申请，正在为您处理...",
            IntentType.PRODUCT_INQUIRY: "请问您想了解哪款商品的详细信息？",
            IntentType.PRICE_INQUIRY: "目前该商品正在参加优惠活动，具体价格请查看商品详情页。",
            IntentType.COMPLAINT: "非常抱歉给您带来不好的体验，已为您记录投诉并转接人工客服处理。",
            IntentType.GREETING: "您好！很高兴为您服务，请问有什么可以帮您？",
            IntentType.HUMAN_TRANSFER: "正在为您转接人工客服，请稍候...",
            IntentType.UNKNOWN: "抱歉，我没有理解您的问题，请换一种方式描述或联系人工客服。"
        }
        
        template = reply_templates.get(intent.type, reply_templates[IntentType.UNKNOWN])
        
        # 如果有具体数据，生成个性化回复
        if "order" in context:
            order = context["order"]
            if intent.type == IntentType.ORDER_QUERY:
                template = f"您的订单 {order['order_id']} 当前状态：{order['status']}，预计发货时间：24小时内"
            elif intent.type == IntentType.LOGISTICS_TRACK:
                if order.get("tracking_number"):
                    template = f"您的订单已发货，物流单号：{order['tracking_number']}，物流公司：{order.get('logistics_company', '未知')}"
                else:
                    template = "您的订单尚未发货，发货后会第一时间通知您"
        
        return template
    
    async def _call_cloudq(self, question: str) -> str:
        """
        调用 CloudQ API
        
        Args:
            question: 问题内容
            
        Returns:
            str: CloudQ 返回内容
        """
        cmd = ["python3", self.script_path, question]
        
        if self.session_id:
            cmd.append(self.session_id)
        
        logger.debug(f"调用 CloudQ: {cmd}")
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=self.base_dir
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error(f"CloudQ 调用失败: {stderr.decode()}")
            raise Exception(f"CloudQ API 错误: {stderr.decode()}")
        
        result = stdout.decode().strip()
        
        # 提取 session_id（首次调用）
        if not self.session_id:
            # 从输出中提取 session_id
            self.session_id = self._extract_session_id(result)
        
        return result
    
    def _extract_session_id(self, output: str) -> Optional[str]:
        """从输出中提取 session_id"""
        # 简化处理，实际应根据 CloudQ 输出格式解析
        return None
    
    def _parse_intent_result(self, result: str, original_message: str) -> Intent:
        """解析意图识别结果"""
        # 简单的规则匹配（实际应使用 NLP 模型）
        message = original_message.lower()
        
        # 关键词匹配
        if any(kw in message for kw in ["订单", "买的东西", "下单", "订单号"]):
            return Intent(
                type=IntentType.ORDER_QUERY,
                confidence=0.9,
                entities={"keywords": ["订单"]}
            )
        elif any(kw in message for kw in ["物流", "快递", "到哪了", "发货", "送到"]):
            return Intent(
                type=IntentType.LOGISTICS_TRACK,
                confidence=0.9,
                entities={"keywords": ["物流"]}
            )
        elif any(kw in message for kw in ["退款", "退货", "退钱", "不要了"]):
            return Intent(
                type=IntentType.REFUND_REQUEST,
                confidence=0.9,
                entities={"keywords": ["退款"]}
            )
        elif any(kw in message for kw in ["多少钱", "价格", "优惠", "便宜", "折扣"]):
            return Intent(
                type=IntentType.PRICE_INQUIRY,
                confidence=0.85,
                entities={"keywords": ["价格"]}
            )
        elif any(kw in message for kw in ["有货吗", "库存", "还有吗", "能不能买"]):
            return Intent(
                type=IntentType.PRODUCT_INQUIRY,
                confidence=0.85,
                entities={"keywords": ["库存"]}
            )
        elif any(kw in message for kw in ["投诉", "差评", "举报", "不满意"]):
            return Intent(
                type=IntentType.COMPLAINT,
                confidence=0.9,
                entities={"keywords": ["投诉"]}
            )
        elif any(kw in message for kw in ["人工", "客服", "找个人", "转人工"]):
            return Intent(
                type=IntentType.HUMAN_TRANSFER,
                confidence=0.95,
                entities={}
            )
        elif any(kw in message for kw in ["你好", "在吗", "hi", "hello", "您好"]):
            return Intent(
                type=IntentType.GREETING,
                confidence=0.95,
                entities={}
            )
        else:
            return Intent(
                type=IntentType.UNKNOWN,
                confidence=0.5,
                entities={}
            )


# 全局适配器实例
cloudq_adapter = CloudQAdapter()
