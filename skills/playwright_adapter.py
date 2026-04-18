"""
playwright-cli Skill 适配器
负责电商平台的后台自动化操作
"""
import os
import json
import asyncio
import subprocess
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from loguru import logger

from config.settings import settings
from models.order import Order, OrderStatus


@dataclass
class BrowserSession:
    """浏览器会话"""
    session_name: str
    platform: str
    is_logged_in: bool = False
    cookies_path: Optional[str] = None


class PlaywrightAdapter:
    """playwright-cli 适配器"""
    
    # 平台配置
    PLATFORM_CONFIG = {
        "taobao": {
            "login_url": "https://login.taobao.com",
            "seller_url": "https://seller.taobao.com",
            "auth_file": "taobao_auth.json"
        },
        "jd": {
            "login_url": "https://passport.jd.com",
            "seller_url": "https://shop.jd.com",
            "auth_file": "jd_auth.json"
        },
        "pdd": {
            "login_url": "https://mms.pinduoduo.com",
            "seller_url": "https://mms.pinduoduo.com",
            "auth_file": "pdd_auth.json"
        },
        "douyin": {
            "login_url": "https://fxg.jinritemai.com",
            "seller_url": "https://fxg.jinritemai.com",
            "auth_file": "douyin_auth.json"
        }
    }
    
    def __init__(self):
        self.cli_path = settings.PLAYWRIGHT_CLI_PATH
        self.sessions: Dict[str, BrowserSession] = {}
        self.data_dir = os.path.expanduser("~/.omniservice/playwright")
        os.makedirs(self.data_dir, exist_ok=True)
    
    async def open_browser(self, platform: str, headless: bool = False) -> bool:
        """
        打开浏览器
        
        Args:
            platform: 平台名称
            headless: 是否无头模式
            
        Returns:
            bool: 是否成功
        """
        try:
            config = self.PLATFORM_CONFIG.get(platform)
            if not config:
                logger.error(f"不支持的平台: {platform}")
                return False
            
            session_name = f"{platform}_session"
            auth_file = os.path.join(self.data_dir, config["auth_file"])
            
            # 检查是否有保存的登录状态
            if os.path.exists(auth_file):
                # 使用持久化会话
                cmd = [
                    self.cli_path, "-s", session_name,
                    "open", config["seller_url"],
                    "--persistent"
                ]
            else:
                # 新开浏览器
                cmd = [
                    self.cli_path, "-s", session_name,
                    "open", config["seller_url"]
                ]
            
            await self._run_command(cmd, timeout=30)
            
            # 保存会话信息
            self.sessions[platform] = BrowserSession(
                session_name=session_name,
                platform=platform,
                is_logged_in=os.path.exists(auth_file),
                cookies_path=auth_file
            )
            
            logger.info(f"已打开 {platform} 浏览器")
            return True
            
        except Exception as e:
            logger.error(f"打开浏览器失败: {e}")
            return False
    
    async def save_auth(self, platform: str) -> bool:
        """
        保存登录状态
        
        Args:
            platform: 平台名称
            
        Returns:
            bool: 是否成功
        """
        try:
            config = self.PLATFORM_CONFIG.get(platform)
            if not config:
                return False
            
            session = self.sessions.get(platform)
            if not session:
                logger.error(f"未找到 {platform} 会话")
                return False
            
            auth_file = os.path.join(self.data_dir, config["auth_file"])
            cmd = [
                self.cli_path, "-s", session.session_name,
                "state-save", auth_file
            ]
            
            await self._run_command(cmd)
            logger.info(f"已保存 {platform} 登录状态")
            return True
            
        except Exception as e:
            logger.error(f"保存登录状态失败: {e}")
            return False
    
    async def load_auth(self, platform: str) -> bool:
        """
        加载登录状态
        
        Args:
            platform: 平台名称
            
        Returns:
            bool: 是否成功
        """
        try:
            config = self.PLATFORM_CONFIG.get(platform)
            if not config:
                return False
            
            auth_file = os.path.join(self.data_dir, config["auth_file"])
            if not os.path.exists(auth_file):
                logger.warning(f"未找到 {platform} 登录状态文件")
                return False
            
            session = self.sessions.get(platform)
            if not session:
                logger.error(f"未找到 {platform} 会话")
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "state-load", auth_file
            ]
            
            await self._run_command(cmd)
            logger.info(f"已加载 {platform} 登录状态")
            return True
            
        except Exception as e:
            logger.error(f"加载登录状态失败: {e}")
            return False
    
    async def get_page_snapshot(self, platform: str, filename: Optional[str] = None) -> str:
        """
        获取页面快照
        
        Args:
            platform: 平台名称
            filename: 文件名
            
        Returns:
            str: 快照文件路径
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                raise Exception(f"未找到 {platform} 会话")
            
            if filename:
                cmd = [
                    self.cli_path, "-s", session.session_name,
                    "snapshot", "--filename", filename
                ]
            else:
                cmd = [
                    self.cli_path, "-s", session.session_name,
                    "snapshot"
                ]
            
            await self._run_command(cmd)
            
            # 返回快照文件路径
            snapshot_file = filename or "page.yml"
            snapshot_path = os.path.join(".playwright-cli", snapshot_file)
            
            logger.info(f"已获取 {platform} 页面快照")
            return snapshot_path
            
        except Exception as e:
            logger.error(f"获取页面快照失败: {e}")
            return ""
    
    async def click_element(self, platform: str, ref: str) -> bool:
        """
        点击元素
        
        Args:
            platform: 平台名称
            ref: 元素引用
            
        Returns:
            bool: 是否成功
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "click", ref
            ]
            
            await self._run_command(cmd)
            await asyncio.sleep(0.5)
            return True
            
        except Exception as e:
            logger.error(f"点击元素失败: {e}")
            return False
    
    async def fill_input(self, platform: str, ref: str, text: str) -> bool:
        """
        填写输入框
        
        Args:
            platform: 平台名称
            ref: 元素引用
            text: 输入内容
            
        Returns:
            bool: 是否成功
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "fill", ref, text
            ]
            
            await self._run_command(cmd)
            await asyncio.sleep(0.3)
            return True
            
        except Exception as e:
            logger.error(f"填写输入框失败: {e}")
            return False
    
    async def press_key(self, platform: str, key: str) -> bool:
        """
        按键
        
        Args:
            platform: 平台名称
            key: 按键名称
            
        Returns:
            bool: 是否成功
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "press", key
            ]
            
            await self._run_command(cmd)
            await asyncio.sleep(0.3)
            return True
            
        except Exception as e:
            logger.error(f"按键失败: {e}")
            return False
    
    async def goto_url(self, platform: str, url: str) -> bool:
        """
        导航到指定 URL
        
        Args:
            platform: 平台名称
            url: 目标 URL
            
        Returns:
            bool: 是否成功
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "goto", url
            ]
            
            await self._run_command(cmd, timeout=30)
            await asyncio.sleep(1)
            return True
            
        except Exception as e:
            logger.error(f"导航失败: {e}")
            return False
    
    async def close_browser(self, platform: str) -> bool:
        """
        关闭浏览器
        
        Args:
            platform: 平台名称
            
        Returns:
            bool: 是否成功
        """
        try:
            session = self.sessions.get(platform)
            if not session:
                return False
            
            cmd = [
                self.cli_path, "-s", session.session_name,
                "close"
            ]
            
            await self._run_command(cmd)
            
            # 移除会话
            del self.sessions[platform]
            
            logger.info(f"已关闭 {platform} 浏览器")
            return True
            
        except Exception as e:
            logger.error(f"关闭浏览器失败: {e}")
            return False
    
    async def _run_command(self, cmd: List[str], timeout: int = 10) -> str:
        """
        执行命令
        
        Args:
            cmd: 命令列表
            timeout: 超时时间
            
        Returns:
            str: 命令输出
        """
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            process.kill()
            raise Exception(f"命令执行超时: {cmd}")
        
        if process.returncode != 0:
            error_msg = stderr.decode().strip()
            raise Exception(f"命令执行失败: {error_msg}")
        
        return stdout.decode().strip()


# 全局适配器实例
playwright_adapter = PlaywrightAdapter()
