"""
订单服务
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from decimal import Decimal
from loguru import logger

from models.order import Order, OrderStatus, OrderItem


class OrderService:
    """订单服务"""
    
    def __init__(self):
        # 内存存储，实际应使用数据库
        self._orders: Dict[str, Order] = {}
        self._user_orders: Dict[str, List[str]] = {}
        self._refund_tickets: List[Dict[str, Any]] = []
    
    async def get_order(self, order_id: str) -> Optional[Order]:
        """
        获取订单详情
        
        Args:
            order_id: 订单号
            
        Returns:
            Optional[Order]: 订单信息
        """
        return self._orders.get(order_id)
    
    async def get_user_orders(
        self, 
        user_id: str, 
        channel: str,
        limit: int = 10,
        status: Optional[OrderStatus] = None
    ) -> List[Order]:
        """
        获取用户订单列表
        
        Args:
            user_id: 用户ID
            channel: 渠道
            limit: 返回数量
            status: 订单状态筛选
            
        Returns:
            List[Order]: 订单列表
        """
        order_ids = self._user_orders.get(user_id, [])
        orders = []
        
        for order_id in order_ids[:limit]:
            order = self._orders.get(order_id)
            if order:
                if status is None or order.status == status:
                    orders.append(order)
        
        return orders
    
    async def create_order(self, order_data: Dict[str, Any]) -> Order:
        """
        创建订单
        
        Args:
            order_data: 订单数据
            
        Returns:
            Order: 创建的订单
        """
        order = Order(**order_data)
        self._orders[order.order_id] = order
        
        # 关联到用户
        if order.user_id not in self._user_orders:
            self._user_orders[order.user_id] = []
        self._user_orders[order.user_id].insert(0, order.order_id)
        
        logger.info(f"创建订单: {order.order_id}")
        return order
    
    async def update_order_status(
        self, 
        order_id: str, 
        status: OrderStatus,
        **kwargs
    ) -> bool:
        """
        更新订单状态
        
        Args:
            order_id: 订单号
            status: 新状态
            **kwargs: 其他更新字段
            
        Returns:
            bool: 是否成功
        """
        order = self._orders.get(order_id)
        if not order:
            return False
        
        order.status = status
        order.updated_at = datetime.now()
        
        # 更新其他字段
        for key, value in kwargs.items():
            if hasattr(order, key):
                setattr(order, key, value)
        
        logger.info(f"更新订单 {order_id} 状态: {status.value}")
        return True
    
    async def get_logistics_info(self, order_id: str) -> Optional[Dict[str, Any]]:
        """
        获取物流信息
        
        Args:
            order_id: 订单号
            
        Returns:
            Optional[Dict]: 物流信息
        """
        order = self._orders.get(order_id)
        if not order:
            return None
        
        return {
            "order_id": order_id,
            "logistics_company": order.logistics_company,
            "tracking_number": order.tracking_number,
            "shipped_at": order.shipped_at,
            "delivered_at": order.delivered_at,
            "status": order.status.value
        }
    
    async def create_refund_ticket(
        self,
        user_id: str,
        channel: str,
        order_id: Optional[str] = None,
        reason: str = "",
        amount: Optional[Decimal] = None
    ) -> str:
        """
        创建退款工单
        
        Args:
            user_id: 用户ID
            channel: 渠道
            order_id: 订单号
            reason: 退款原因
            amount: 退款金额
            
        Returns:
            str: 工单号
        """
        ticket_id = f"REF{datetime.now().strftime('%Y%m%d%H%M%S%f')[:16]}"
        
        ticket = {
            "ticket_id": ticket_id,
            "user_id": user_id,
            "channel": channel,
            "order_id": order_id,
            "reason": reason,
            "amount": str(amount) if amount else None,
            "status": "pending",
            "created_at": datetime.now(),
            "handled_by": None,
            "handled_at": None
        }
        
        self._refund_tickets.append(ticket)
        
        logger.info(f"创建退款工单: {ticket_id}")
        return ticket_id
    
    async def get_refund_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """
        获取退款工单
        
        Args:
            ticket_id: 工单号
            
        Returns:
            Optional[Dict]: 工单信息
        """
        for ticket in self._refund_tickets:
            if ticket["ticket_id"] == ticket_id:
                return ticket
        return None
    
    # ============ 模拟数据 ============
    
    def seed_demo_data(self):
        """生成演示数据"""
        demo_orders = [
            {
                "order_id": "TB202404180001",
                "platform": "taobao",
                "channel": "taobao",
                "status": OrderStatus.SHIPPED,
                "user_id": "user_001",
                "user_name": "张三",
                "items": [
                    {
                        "product_id": "SKU001",
                        "product_name": "无线蓝牙耳机",
                        "sku_name": "黑色",
                        "quantity": 1,
                        "unit_price": Decimal("199.00"),
                        "total_price": Decimal("199.00")
                    }
                ],
                "subtotal": Decimal("199.00"),
                "shipping_fee": Decimal("0.00"),
                "discount": Decimal("20.00"),
                "total_amount": Decimal("179.00"),
                "receiver_name": "张三",
                "receiver_phone": "138****8888",
                "receiver_address": "北京市朝阳区xxx街道xxx号",
                "logistics_company": "顺丰速运",
                "tracking_number": "SF1234567890",
                "shipped_at": datetime.now() - timedelta(days=1),
                "created_at": datetime.now() - timedelta(days=2),
                "paid_at": datetime.now() - timedelta(days=2)
            },
            {
                "order_id": "WX202404180002",
                "platform": "wechat",
                "channel": "wechat_mini_shop",
                "status": OrderStatus.PAID,
                "user_id": "user_002",
                "user_name": "李四",
                "items": [
                    {
                        "product_id": "SKU002",
                        "product_name": "智能手环",
                        "sku_name": "白色",
                        "quantity": 1,
                        "unit_price": Decimal("299.00"),
                        "total_price": Decimal("299.00")
                    }
                ],
                "subtotal": Decimal("299.00"),
                "shipping_fee": Decimal("10.00"),
                "discount": Decimal("0.00"),
                "total_amount": Decimal("309.00"),
                "receiver_name": "李四",
                "receiver_phone": "139****9999",
                "receiver_address": "上海市浦东新区xxx路xxx号",
                "created_at": datetime.now() - timedelta(hours=5),
                "paid_at": datetime.now() - timedelta(hours=5)
            }
        ]
        
        for order_data in demo_orders:
            order = Order(**order_data)
            self._orders[order.order_id] = order
            
            if order.user_id not in self._user_orders:
                self._user_orders[order.user_id] = []
            self._user_orders[order.user_id].append(order.order_id)
        
        logger.info(f"已生成 {len(demo_orders)} 条演示订单数据")


# 全局服务实例
order_service = OrderService()
