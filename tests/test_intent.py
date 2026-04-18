"""
意图识别测试
"""
import asyncio
import sys
sys.path.insert(0, '/Users/hemingwang/WorkBuddy/20260418115043/omniservice')

from skills.cloudq_adapter import cloudq_adapter
from models.message import IntentType


async def test_intent_recognition():
    """测试意图识别"""
    test_cases = [
        ("我的订单在哪？", IntentType.ORDER_QUERY),
        ("查一下物流", IntentType.LOGISTICS_TRACK),
        ("我要退款", IntentType.REFUND_REQUEST),
        ("这个多少钱？", IntentType.PRICE_INQUIRY),
        ("有货吗？", IntentType.PRODUCT_INQUIRY),
        ("我要投诉", IntentType.COMPLAINT),
        ("你好", IntentType.GREETING),
        ("找人工客服", IntentType.HUMAN_TRANSFER),
    ]
    
    print("="*60)
    print("意图识别测试")
    print("="*60)
    
    for message, expected_intent in test_cases:
        intent = await cloudq_adapter.recognize_intent(message)
        status = "✓" if intent.type == expected_intent else "✗"
        print(f"{status} 消息: {message}")
        print(f"  预期: {expected_intent.value}")
        print(f"  实际: {intent.type.value} (置信度: {intent.confidence:.2f})")
        print()


async def test_reply_generation():
    """测试回复生成"""
    print("="*60)
    print("回复生成测试")
    print("="*60)
    
    test_cases = [
        ("我的订单在哪？", {}),
        ("你好", {}),
        ("我要退款", {}),
    ]
    
    for message, context in test_cases:
        intent = await cloudq_adapter.recognize_intent(message)
        reply = await cloudq_adapter.generate_reply(intent, context)
        print(f"消息: {message}")
        print(f"意图: {intent.type.value}")
        print(f"回复: {reply}")
        print()


if __name__ == "__main__":
    asyncio.run(test_intent_recognition())
    print("\n")
    asyncio.run(test_reply_generation())
