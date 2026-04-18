"""
客户模型定义
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class CustomerType(str, Enum):
    """客户类型"""
    NEW = "new"           # 新客户
    REGULAR = "regular"   # 普通客户
    VIP = "vip"           # VIP客户
    BLACKLIST = "blacklist"  # 黑名单


class Customer(BaseModel):
    """客户模型"""
    user_id: str
    platform: str
    channel: str
    
    # 基本信息
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    phone: Optional[str] = None
    
    # 客户类型
    customer_type: CustomerType = CustomerType.NEW
    tags: List[str] = Field(default_factory=list)
    
    # 统计信息
    total_orders: int = 0
    total_spent: float = 0.0
    last_order_at: Optional[datetime] = None
    
    # 会话信息
    last_message_at: Optional[datetime] = None
    message_count: int = 0
    
    # 扩展信息
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CustomerSession(BaseModel):
    """客户会话"""
    session_id: str
    user_id: str
    channel: str
    
    # 会话状态
    is_active: bool = True
    ai_enabled: bool = True
    human_agent_id: Optional[str] = None
    
    # 消息统计
    message_count: int = 0
    start_at: datetime = Field(default_factory=datetime.now)
    last_active_at: datetime = Field(default_factory=datetime.now)
    end_at: Optional[datetime] = None
