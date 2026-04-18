"""
电商平台渠道
"""
from .taobao import TaobaoChannel
from .jd import JDChannel
from .pdd import PDDChannel
from .douyin import DouyinChannel

__all__ = ["TaobaoChannel", "JDChannel", "PDDChannel", "DouyinChannel"]
