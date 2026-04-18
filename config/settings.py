"""
OmniService 配置管理
"""
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用信息
    APP_NAME: str = "OmniService"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    
    # CloudQ 配置
    TENCENTCLOUD_SECRET_ID: Optional[str] = None
    TENCENTCLOUD_SECRET_KEY: Optional[str] = None
    TENCENTCLOUD_ROLE_NAME: str = "advisor"
    CLOUDQ_BASE_DIR: str = "/Users/hemingwang/.workbuddy/skills/CloudQ"
    
    # Wechat Sender 配置
    AGENT_EYE_URL: str = "http://localhost:8080"
    PEEKABOO_PATH: str = "/usr/local/bin/peekaboo"
    WECHAT_SKILL_DIR: str = "/Users/hemingwang/.workbuddy/skills/wechat-sender"
    
    # playwright-cli 配置
    PLAYWRIGHT_CLI_PATH: str = "playwright-cli"
    PLAYWRIGHT_SKILL_DIR: str = "/Users/hemingwang/.workbuddy/plugins/marketplaces/codebuddy-plugins-official/plugins/playwright-cli/skills/playwright-cli"
    
    # 数据库配置
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "omniservice"
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_POOL_SIZE: int = 10
    
    # Redis 配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # 消息队列配置
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    
    # 客服配置
    AUTO_REPLY_CONFIDENCE_THRESHOLD: float = 0.8
    MAX_MESSAGE_LENGTH: int = 2000
    SESSION_TIMEOUT: int = 3600  # 1小时
    
    # 渠道配置
    ENABLED_CHANNELS: List[str] = [
        "wechat_mini_shop",
        "wechat_video",
        "wechat_official",
        "wecom",
        "taobao",
        "jd",
        "pdd",
        "douyin"
    ]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局配置实例
settings = Settings()
