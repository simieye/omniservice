"""
消息路由核心
负责消息分发和渠道管理
"""
from typing import Dict, Callable, Optional, Any
from loguru import logger

from models.message import Message, Channel, MessageStatus, Intent, IntentType
from skills.cloudq_adapter import cloudq_adapter
from services.order_service import order_service
from services.customer_service import customer_service


class MessageRouter:
    """消息路由器"""
    
    def __init__(self):
        self.handlers: Dict[IntentType, Callable] = {}
        self.channel_adapters: Dict[Channel, Any] = {}
        self._register_default_handlers()
    
    def _register_default_handlers(self):
        """注册默认处理器"""
        self.handlers = {
            IntentType.ORDER_QUERY: self._handle_order_query,
            IntentType.LOGISTICS_TRACK: self._handle_logistics_track,
            IntentType.REFUND_REQUEST: self._handle_refund_request,
            IntentType.PRODUCT_INQUIRY: self._handle_product_inquiry,
            IntentType.PRICE_INQUIRY: self._handle_price_inquiry,
            IntentType.COMPLAINT: self._handle_complaint,
            IntentType.GREETING: self._handle_greeting,
            IntentType.HUMAN_TRANSFER: self._handle_human_transfer,
            IntentType.UNKNOWN: self._handle_unknown
        }
    
    def register_channel_adapter(self, channel: Channel, adapter: Any):
        """
        注册渠道适配器
        
        Args:
            channel: 渠道类型
            adapter: 适配器实例
        """
        self.channel_adapters[channel] = adapter
        logger.info(f"已注册渠道适配器: {channel}")
    
    def get_handler(self, intent_type: IntentType) -> Callable:
        """
        获取意图处理器
        
        Args:
            intent_type: 意图类型
            
        Returns:
            Callable: 处理器函数
        """
        return self.handlers.get(intent_type, self._handle_unknown)
    
    async def route_message(self, message: Message) -> str:
        """
        路由消息
        
        Args:
            message: 消息对象
            
        Returns:
            str: 回复内容
        """
        try:
            # 更新消息状态
            message.status = MessageStatus.PROCESSING
            
            # 1. 意图识别
            logger.info(f"处理消息 [{message.channel.value}]: {message.content[:50]}...")
            intent = await cloudq_adapter.recognize_intent(message.content)
            
            # 2. 获取处理器
            handler = self.get_handler(intent.type)
            
            # 3. 执行处理
            context = await self._build_context(message, intent)
            reply = await handler(intent, message, context)
            
            # 4. 更新消息状态
            message.status = MessageStatus.COMPLETED
            message.reply_content = reply
            
            logger.info(f"消息处理完成: {intent.type.value}")
            return reply
            
        except Exception as e:
            logger.error(f"消息路由失败: {e}")
            message.status = MessageStatus.FAILED
            return "抱歉，系统处理出错，请稍后重试或联系人工客服。"
    
    async def _build_context(self, message: Message, intent: Intent) -> Dict[str, Any]:
        """
        构建处理上下文
        
        Args:
            message: 消息对象
            intent: 意图识别结果
            
        Returns:
            Dict: 上下文信息
        """
        context = {
            "message": message,
            "intent": intent,
            "user_id": message.user_id,
            "channel": message.channel
        }
        
        # 查询用户信息
        customer = await customer_service.get_customer(
            message.user_id, 
            message.channel.value
        )
        context["customer"] = customer
        
        # 如果是订单相关意图，查询订单信息
        if intent.type in [IntentType.ORDER_QUERY, IntentType.LOGISTICS_TRACK]:
            # 从消息中提取订单号
            order_id = self._extract_order_id(message.content)
            if order_id:
                order = await order_service.get_order(order_id)
                context["order"] = order
        
        return context
    
    def _extract_order_id(self, content: str) -> Optional[str]:
        """
        从消息内容中提取订单号
        
        Args:
            content: 消息内容
            
        Returns:
            Optional[str]: 订单号
        """
        import re
        
        # 匹配常见的订单号格式
        patterns = [
            r"订单[号ID]*[：:]?\s*([A-Za-z0-9_-]+)",
            r"([A-Za-z0-9]{10,20})",  # 10-20位字母数字组合
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(1)
        
        return None
    
    # ============ 意图处理器 ============
    
    async def _handle_order_query(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理订单查询"""
        order = context.get("order")
        if order:
            return f"您的订单 {order.order_id} 当前状态：{order.status.value}，预计发货时间：24小时内"
        else:
            # 查询用户最近的订单
            orders = await order_service.get_user_orders(
                message.user_id, 
                message.channel.value,
                limit=1
            )
            if orders:
                order = orders[0]
                return f"您最近的订单 {order.order_id} 状态：{order.status.value}"
            else:
                return "未找到您的订单信息，请确认是否已下单或提供订单号。"
    
    async def _handle_logistics_track(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理物流跟踪"""
        order = context.get("order")
        if order:
            if order.tracking_number:
                return (
                    f"您的订单已发货\n"
                    f"物流公司：{order.logistics_company or '未知'}\n"
                    f"物流单号：{order.tracking_number}\n"
                    f"您可以在快递公司官网查询最新物流信息。"
                )
            else:
                return "您的订单尚未发货，发货后会第一时间通知您。"
        else:
            return "请提供订单号以便查询物流信息。"
    
    async def _handle_refund_request(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理退款申请"""
        # 标记需要人工处理
        message.status = MessageStatus.TRANSFERRED
        
        # 创建退款工单
        await order_service.create_refund_ticket(
            user_id=message.user_id,
            channel=message.channel.value,
            reason=message.content
        )
        
        return (
            "已收到您的退款申请，已为您创建工单并转接人工客服处理。\n"
            "客服将在24小时内与您联系，请保持电话畅通。"
        )
    
    async def _handle_product_inquiry(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理商品咨询"""
        # 查询知识库
        reply = await cloudq_adapter.search_knowledge(message.content)
        return reply or "请问您想了解哪款商品的详细信息？可以提供商品名称或链接。"
    
    async def _handle_price_inquiry(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理价格咨询"""
        return (
            "目前我们的商品正在参加优惠活动：\n"
            "• 新用户首单立减10元\n"
            "• 满199减20，满299减50\n"
            "• 会员专享额外9.5折\n"
            "具体商品价格请查看商品详情页或咨询人工客服。"
        )
    
    async def _handle_complaint(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理投诉建议"""
        # 标记需要人工处理
        message.status = MessageStatus.TRANSFERRED
        
        # 创建投诉工单
        await customer_service.create_complaint_ticket(
            user_id=message.user_id,
            channel=message.channel.value,
            content=message.content
        )
        
        return (
            "非常抱歉给您带来不好的体验，您的投诉已记录。\n"
            "我们的客服主管将在2小时内与您联系处理，请保持电话畅通。"
        )
    
    async def _handle_greeting(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理问候语"""
        customer = context.get("customer")
        
        if customer and customer.nickname:
            greeting = f"您好 {customer.nickname}！"
        else:
            greeting = "您好！"
        
        return (
            f"{greeting} 很高兴为您服务\n"
            "我可以帮您：\n"
            "• 查询订单状态\n"
            "• 跟踪物流信息\n"
            "• 咨询商品信息\n"
            "• 处理售后问题\n"
            "请问有什么可以帮您？"
        )
    
    async def _handle_human_transfer(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理转人工"""
        message.status = MessageStatus.TRANSFERRED
        
        return (
            "正在为您转接人工客服，请稍候...\n"
            "当前排队人数：3人，预计等待时间：2分钟\n"
            "您也可以留下联系方式，我们会尽快回电。"
        )
    
    async def _handle_unknown(self, intent: Intent, message: Message, context: Dict) -> str:
        """处理未知意图"""
        # 尝试从知识库获取答案
        reply = await cloudq_adapter.search_knowledge(message.content)
        
        if reply:
            return reply
        else:
            return (
                "抱歉，我没有完全理解您的问题。\n"
                "您可以尝试询问：\n"
                "• "我的订单在哪里？\"\n"
                "• \"查一下物流\"\n"
                "• \"怎么退款？\"\n"
                "或输入\"人工\"转接人工客服。"
            )


# 全局路由器实例
message_router = MessageRouter()
