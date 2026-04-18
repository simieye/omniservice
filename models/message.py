"""
消息模型定义
"""
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class Channel(str, Enum):
    """消息渠道"""
    WECHAT_MINI_SHOP = "wechat_mini_shop"  # 微信小店
    WECHAT_VIDEO = "wechat_video"          # 视频号
    WECHAT_OFFICIAL = "wechat_official"    # 公众号
    WECOM = "wecom"                        # 企业微信
    TAOBAO = "taobao"                      # 淘宝/天猫
    JD = "jd"                              # 京东
    PDD = "pdd"                            # 拼多多
    DOUYIN = "douyin"                      # 抖音小店


class MessageType(str, Enum):
    """消息类型"""
    TEXT = "text"           # 文字
    IMAGE = "image"         # 图片
    VOICE = "voice"         # 语音
    VIDEO = "video"         # 视频
    CARD = "card"           # 卡片
    ORDER = "order"         # 订单
    SYSTEM = "system"       # 系统消息


class MessageStatus(str, Enum):
    """消息状态"""
    PENDING = "pending"         # 待处理
    PROCESSING = "processing"   # 处理中
    COMPLETED = "completed"     # 已完成
    FAILED = "failed"           # 失败
    TRANSFERRED = "transferred" # 已转人工


class Message(BaseModel):
    """消息模型"""
    id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"))
    channel: Channel
    user_id: str
    content: str
    message_type: MessageType = MessageType.TEXT
    status: MessageStatus = MessageStatus.PENDING
    
    # 元数据
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    # 回复信息
    reply_content: Optional[str] = None
    reply_at: Optional[datetime] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class IntentType(str, Enum):
    """意图类型"""
    ORDER_QUERY = "order_query"         # 订单查询
    LOGISTICS_TRACK = "logistics_track" # 物流跟踪
    REFUND_REQUEST = "refund_request"   # 退款申请
    PRODUCT_INQUIRY = "product_inquiry" # 商品咨询
    PRICE_INQUIRY = "price_inquiry"     # 价格咨询
    COMPLAINT = "complaint"             # 投诉建议
    GREETING = "greeting"               # 问候语
    HUMAN_TRANSFER = "human_transfer"   # 转人工
    UNKNOWN = "unknown"                 # 未知


class Intent(BaseModel):
    """意图识别结果"""
    type: IntentType
    confidence: float = Field(ge=0.0, le=1.0)
    entities: Dict[str, Any] = Field(default_factory=dict)
    raw_intent: Optional[str] = None
