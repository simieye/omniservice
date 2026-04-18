"""
OmniService 主入口
多渠道 AI 客服系统
"""
import asyncio
import signal
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from loguru import logger

from config.settings import settings
from models.message import Message, Channel
from core.router import message_router
from services.order_service import order_service
from services.customer_service import customer_service
from channels.wechat.mini_shop import mini_shop_channel
from channels.ecommerce.taobao import taobao_channel

# 配置日志
logger.add(
    "logs/omniservice.log",
    rotation="500 MB",
    retention="10 days",
    level="INFO"
)

# 全局状态
app_state = {
    "is_running": False,
    "channels": {}
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # 初始化演示数据
    order_service.seed_demo_data()
    customer_service.seed_demo_data()
    
    app_state["is_running"] = True
    
    yield
    
    # 关闭
    logger.info(f"Shutting down {settings.APP_NAME}")
    app_state["is_running"] = False
    
    # 停止所有渠道
    for channel in app_state["channels"].values():
        await channel.stop()


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="多渠道 AI 客服系统",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running" if app_state["is_running"] else "stopped"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "channels": list(app_state["channels"].keys()),
        "timestamp": asyncio.get_event_loop().time()
    }


@app.post("/message")
async def receive_message(message: Message):
    """
    接收消息
    
    用于外部系统推送消息到 OmniService
    """
    try:
        # 路由消息
        reply = await message_router.route_message(message)
        
        return {
            "success": True,
            "message_id": message.id,
            "reply": reply,
            "intent": message.metadata.get("intent")
        }
        
    except Exception as e:
        logger.error(f"处理消息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/channel/{channel_name}/start")
async def start_channel(channel_name: str):
    """启动渠道"""
    try:
        channel_map = {
            "wechat_mini_shop": mini_shop_channel,
            "taobao": taobao_channel,
        }
        
        channel = channel_map.get(channel_name)
        if not channel:
            raise HTTPException(status_code=404, detail=f"未知渠道: {channel_name}")
        
        await channel.start()
        app_state["channels"][channel_name] = channel
        
        return {"success": True, "channel": channel_name, "status": "started"}
        
    except Exception as e:
        logger.error(f"启动渠道失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/channel/{channel_name}/stop")
async def stop_channel(channel_name: str):
    """停止渠道"""
    try:
        channel = app_state["channels"].get(channel_name)
        if not channel:
            raise HTTPException(status_code=404, detail=f"渠道未启动: {channel_name}")
        
        await channel.stop()
        del app_state["channels"][channel_name]
        
        return {"success": True, "channel": channel_name, "status": "stopped"}
        
    except Exception as e:
        logger.error(f"停止渠道失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/orders/{user_id}")
async def get_user_orders(user_id: str, channel: str = None, limit: int = 10):
    """获取用户订单"""
    try:
        orders = await order_service.get_user_orders(user_id, channel or "", limit)
        return {
            "success": True,
            "user_id": user_id,
            "orders": [order.model_dump() for order in orders]
        }
        
    except Exception as e:
        logger.error(f"获取订单失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/customers/{user_id}")
async def get_customer(user_id: str, channel: str):
    """获取客户信息"""
    try:
        stats = await customer_service.get_customer_stats(user_id, channel)
        return {
            "success": True,
            "customer": stats
        }
        
    except Exception as e:
        logger.error(f"获取客户信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/send")
async def send_message(channel: str, user_id: str, content: str):
    """
    发送消息
    
    用于主动向用户发送消息
    """
    try:
        channel_obj = app_state["channels"].get(channel)
        if not channel_obj:
            raise HTTPException(status_code=400, detail=f"渠道未启动: {channel}")
        
        success = await channel_obj.send_message(user_id, content)
        
        return {
            "success": success,
            "channel": channel,
            "user_id": user_id
        }
        
    except Exception as e:
        logger.error(f"发送消息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# CLI 模式
async def cli_mode():
    """命令行交互模式"""
    print(f"\n{'='*50}")
    print(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"  多渠道 AI 客服系统")
    print(f"{'='*50}\n")
    
    print("可用命令:")
    print("  1. test <消息>  - 测试意图识别")
    print("  2. start <渠道> - 启动渠道 (wechat_mini_shop/taobao)")
    print("  3. stop <渠道>  - 停止渠道")
    print("  4. status       - 查看状态")
    print("  5. quit         - 退出\n")
    
    while True:
        try:
            cmd = input("OmniService> ").strip()
            
            if not cmd:
                continue
            
            parts = cmd.split(maxsplit=1)
            action = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""
            
            if action == "quit" or action == "exit":
                print("再见!")
                break
                
            elif action == "test":
                if not arg:
                    print("请输入测试消息，例如: test 我的订单在哪")
                    continue
                
                from skills.cloudq_adapter import cloudq_adapter
                intent = await cloudq_adapter.recognize_intent(arg)
                print(f"\n消息: {arg}")
                print(f"意图: {intent.type.value}")
                print(f"置信度: {intent.confidence:.2f}")
                print(f"实体: {intent.entities}\n")
                
            elif action == "start":
                if arg == "wechat_mini_shop":
                    await mini_shop_channel.start()
                    app_state["channels"]["wechat_mini_shop"] = mini_shop_channel
                    print(f"已启动微信小店渠道")
                elif arg == "taobao":
                    await taobao_channel.start()
                    app_state["channels"]["taobao"] = taobao_channel
                    print(f"已启动淘宝渠道")
                else:
                    print(f"未知渠道: {arg}")
                    
            elif action == "stop":
                channel = app_state["channels"].get(arg)
                if channel:
                    await channel.stop()
                    del app_state["channels"][arg]
                    print(f"已停止 {arg} 渠道")
                else:
                    print(f"渠道未启动: {arg}")
                    
            elif action == "status":
                print(f"\n运行状态: {'运行中' if app_state['is_running'] else '已停止'}")
                print(f"活跃渠道: {list(app_state['channels'].keys())}")
                print(f"订单数量: {len(order_service._orders)}")
                print(f"客户数量: {len(customer_service._customers)}\n")
                
            else:
                print(f"未知命令: {action}")
                
        except KeyboardInterrupt:
            print("\n再见!")
            break
        except Exception as e:
            print(f"错误: {e}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="OmniService 多渠道 AI 客服系统")
    parser.add_argument("--mode", choices=["api", "cli"], default="api", help="运行模式")
    parser.add_argument("--host", default=settings.HOST, help="API 主机地址")
    parser.add_argument("--port", type=int, default=settings.PORT, help="API 端口")
    
    args = parser.parse_args()
    
    if args.mode == "cli":
        # CLI 模式
        asyncio.run(cli_mode())
    else:
        # API 模式
        import uvicorn
        uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
