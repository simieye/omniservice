"""
渠道适配层
"""
from .wechat.mini_shop import MiniShopChannel
from .ecommerce.taobao import TaobaoChannel

__all__ = ["MiniShopChannel", "TaobaoChannel"]
