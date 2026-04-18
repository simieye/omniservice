"""
客户服务
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from models.customer import Customer, CustomerType, CustomerSession


class CustomerService:
    """客户服务"""
    
    def __init__(self):
        # 内存存储，实际应使用数据库
        self._customers: Dict[str, Customer] = {}
        self._sessions: Dict[str, CustomerSession] = {}
        self._complaint_tickets: List[Dict[str, Any]] = []
    
    async def get_customer(self, user_id: str, channel: str) -> Optional[Customer]:
        """
        获取客户信息
        
        Args:
            user_id: 用户ID
            channel: 渠道
            
        Returns:
            Optional[Customer]: 客户信息
        """
        key = f"{channel}:{user_id}"
        return self._customers.get(key)
    
    async def create_or_update_customer(
        self,
        user_id: str,
        channel: str,
        **kwargs
    ) -> Customer:
        """
        创建或更新客户
        
        Args:
            user_id: 用户ID
            channel: 渠道
            **kwargs: 客户信息
            
        Returns:
            Customer: 客户信息
        """
        key = f"{channel}:{user_id}"
        
        customer = self._customers.get(key)
        
        if customer:
            # 更新现有客户
            for k, v in kwargs.items():
                if hasattr(customer, k):
                    setattr(customer, k, v)
            customer.updated_at = datetime.now()
            customer.message_count += 1
            customer.last_message_at = datetime.now()
        else:
            # 创建新客户
            customer_data = {
                "user_id": user_id,
                "platform": channel.split("_")[0] if "_" in channel else channel,
                "channel": channel,
                "message_count": 1,
                "last_message_at": datetime.now(),
                **kwargs
            }
            customer = Customer(**customer_data)
            self._customers[key] = customer
        
        return customer
    
    async def update_customer_type(
        self,
        user_id: str,
        channel: str,
        customer_type: CustomerType
    ) -> bool:
        """
        更新客户类型
        
        Args:
            user_id: 用户ID
            channel: 渠道
            customer_type: 客户类型
            
        Returns:
            bool: 是否成功
        """
        key = f"{channel}:{user_id}"
        customer = self._customers.get(key)
        
        if not customer:
            return False
        
        customer.customer_type = customer_type
        customer.updated_at = datetime.now()
        
        logger.info(f"更新客户 {user_id} 类型: {customer_type.value}")
        return True
    
    async def add_customer_tag(
        self,
        user_id: str,
        channel: str,
        tag: str
    ) -> bool:
        """
        添加客户标签
        
        Args:
            user_id: 用户ID
            channel: 渠道
            tag: 标签
            
        Returns:
            bool: 是否成功
        """
        key = f"{channel}:{user_id}"
        customer = self._customers.get(key)
        
        if not customer:
            return False
        
        if tag not in customer.tags:
            customer.tags.append(tag)
            customer.updated_at = datetime.now()
        
        return True
    
    async def create_session(
        self,
        user_id: str,
        channel: str,
        ai_enabled: bool = True
    ) -> CustomerSession:
        """
        创建会话
        
        Args:
            user_id: 用户ID
            channel: 渠道
            ai_enabled: 是否启用AI
            
        Returns:
            CustomerSession: 会话信息
        """
        session_id = f"{channel}:{user_id}:{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        session = CustomerSession(
            session_id=session_id,
            user_id=user_id,
            channel=channel,
            ai_enabled=ai_enabled
        )
        
        self._sessions[session_id] = session
        
        logger.info(f"创建会话: {session_id}")
        return session
    
    async def get_session(self, session_id: str) -> Optional[CustomerSession]:
        """
        获取会话
        
        Args:
            session_id: 会话ID
            
        Returns:
            Optional[CustomerSession]: 会话信息
        """
        return self._sessions.get(session_id)
    
    async def close_session(self, session_id: str) -> bool:
        """
        关闭会话
        
        Args:
            session_id: 会话ID
            
        Returns:
            bool: 是否成功
        """
        session = self._sessions.get(session_id)
        if not session:
            return False
        
        session.is_active = False
        session.end_at = datetime.now()
        
        logger.info(f"关闭会话: {session_id}")
        return True
    
    async def transfer_to_human(
        self,
        session_id: str,
        agent_id: str
    ) -> bool:
        """
        转接人工客服
        
        Args:
            session_id: 会话ID
            agent_id: 客服ID
            
        Returns:
            bool: 是否成功
        """
        session = self._sessions.get(session_id)
        if not session:
            return False
        
        session.ai_enabled = False
        session.human_agent_id = agent_id
        
        logger.info(f"会话 {session_id} 转接人工客服: {agent_id}")
        return True
    
    async def create_complaint_ticket(
        self,
        user_id: str,
        channel: str,
        content: str,
        order_id: Optional[str] = None,
        priority: str = "normal"
    ) -> str:
        """
        创建投诉工单
        
        Args:
            user_id: 用户ID
            channel: 渠道
            content: 投诉内容
            order_id: 订单号
            priority: 优先级
            
        Returns:
            str: 工单号
        """
        ticket_id = f"CMP{datetime.now().strftime('%Y%m%d%H%M%S%f')[:16]}"
        
        ticket = {
            "ticket_id": ticket_id,
            "user_id": user_id,
            "channel": channel,
            "order_id": order_id,
            "content": content,
            "priority": priority,
            "status": "pending",
            "created_at": datetime.now(),
            "handled_by": None,
            "handled_at": None,
            "resolution": None
        }
        
        self._complaint_tickets.append(ticket)
        
        logger.info(f"创建投诉工单: {ticket_id}")
        return ticket_id
    
    async def get_customer_stats(self, user_id: str, channel: str) -> Dict[str, Any]:
        """
        获取客户统计
        
        Args:
            user_id: 用户ID
            channel: 渠道
            
        Returns:
            Dict: 统计数据
        """
        key = f"{channel}:{user_id}"
        customer = self._customers.get(key)
        
        if not customer:
            return {
                "user_id": user_id,
                "channel": channel,
                "is_new": True,
                "total_orders": 0,
                "total_spent": 0.0,
                "customer_type": CustomerType.NEW.value
            }
        
        return {
            "user_id": customer.user_id,
            "channel": customer.channel,
            "nickname": customer.nickname,
            "is_new": False,
            "customer_type": customer.customer_type.value,
            "tags": customer.tags,
            "total_orders": customer.total_orders,
            "total_spent": customer.total_spent,
            "last_order_at": customer.last_order_at,
            "message_count": customer.message_count
        }
    
    # ============ 模拟数据 ============
    
    def seed_demo_data(self):
        """生成演示数据"""
        demo_customers = [
            {
                "user_id": "user_001",
                "platform": "taobao",
                "channel": "taobao",
                "nickname": "张三",
                "customer_type": CustomerType.REGULAR,
                "tags": ["高价值", "复购率高"],
                "total_orders": 15,
                "total_spent": 3500.0
            },
            {
                "user_id": "user_002",
                "platform": "wechat",
                "channel": "wechat_mini_shop",
                "nickname": "李四",
                "customer_type": CustomerType.NEW,
                "tags": [],
                "total_orders": 1,
                "total_spent": 309.0
            },
            {
                "user_id": "user_003",
                "platform": "jd",
                "channel": "jd",
                "nickname": "王五",
                "customer_type": CustomerType.VIP,
                "tags": ["VIP", "企业采购"],
                "total_orders": 50,
                "total_spent": 25000.0
            }
        ]
        
        for customer_data in demo_customers:
            key = f"{customer_data['channel']}:{customer_data['user_id']}"
            customer = Customer(**customer_data)
            self._customers[key] = customer
        
        logger.info(f"已生成 {len(demo_customers)} 条演示客户数据")


# 全局服务实例
customer_service = CustomerService()
