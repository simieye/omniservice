"""
订单模型定义
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


class OrderStatus(str, Enum):
    """订单状态"""
    PENDING_PAYMENT = "pending_payment"     # 待付款
    PAID = "paid"                           # 已付款
    SHIPPED = "shipped"                     # 已发货
    DELIVERED = "delivered"                 # 已送达
    COMPLETED = "completed"                 # 已完成
    REFUNDING = "refunding"                 # 退款中
    REFUNDED = "refunded"                   # 已退款
    CANCELLED = "cancelled"                 # 已取消


class OrderItem(BaseModel):
    """订单商品项"""
    product_id: str
    product_name: str
    sku_id: Optional[str] = None
    sku_name: Optional[str] = None
    quantity: int = Field(ge=1)
    unit_price: Decimal
    total_price: Decimal
    image_url: Optional[str] = None


class Order(BaseModel):
    """订单模型"""
    order_id: str
    platform: str                           # 来源平台
    channel: str                            # 具体渠道
    status: OrderStatus
    
    # 用户信息
    user_id: str
    user_name: Optional[str] = None
    
    # 商品信息
    items: List[OrderItem]
    
    # 金额信息
    subtotal: Decimal                       # 商品小计
    shipping_fee: Decimal = Decimal("0")    # 运费
    discount: Decimal = Decimal("0")        # 优惠金额
    total_amount: Decimal                   # 实付金额
    
    # 地址信息
    receiver_name: Optional[str] = None
    receiver_phone: Optional[str] = None
    receiver_address: Optional[str] = None
    
    # 物流信息
    logistics_company: Optional[str] = None
    tracking_number: Optional[str] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    
    # 时间戳
    created_at: datetime
    paid_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # 备注
    buyer_note: Optional[str] = None
    seller_note: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: str(v)
        }


class LogisticsEvent(BaseModel):
    """物流事件"""
    time: datetime
    description: str
    location: Optional[str] = None
