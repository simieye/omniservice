"""
Wechat Sender Skill 适配器
负责微信生态的消息收发
"""
import os
import re
import asyncio
import subprocess
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from loguru import logger

from config.settings import settings


@dataclass
class WechatContact:
    """微信联系人"""
    name: str
    remark: Optional[str] = None
    is_group: bool = False


class WechatAdapter:
    """微信适配器"""
    
    def __init__(self):
        self.peekaboo_path = settings.PEEKABOO_PATH
        self.agent_eye_url = settings.AGENT_EYE_URL
        self.current_contact: Optional[str] = None
        
    async def focus_window(self) -> bool:
        """
        聚焦微信窗口
        
        Returns:
            bool: 是否成功
        """
        try:
            # 聚焦窗口
            cmd = [self.peekaboo_path, "window", "focus", "--app", "微信"]
            result = await self._run_command(cmd)
            
            # 调整窗口大小
            cmd = [
                self.peekaboo_path, "window", "set-bounds",
                "--app", "微信",
                "--x", "0", "--y", "0",
                "--width", "1200", "--height", "900"
            ]
            await self._run_command(cmd)
            
            logger.info("微信窗口已聚焦")
            return True
            
        except Exception as e:
            logger.error(f"聚焦微信窗口失败: {e}")
            return False
    
    async def search_contact(self, name: str) -> bool:
        """
        搜索联系人
        
        Args:
            name: 联系人名称
            
        Returns:
            bool: 是否找到
        """
        try:
            # 聚焦窗口
            await self.focus_window()
            
            # 激活搜索框 Cmd+F
            cmd = [self.peekaboo_path, "hotkey", "--keys", "cmd,f", "--app", "微信"]
            await self._run_command(cmd)
            await asyncio.sleep(0.5)
            
            # 输入搜索词
            cmd = [self.peekaboo_path, "paste", "--text", name, "--app", "微信"]
            await self._run_command(cmd)
            await asyncio.sleep(0.5)
            
            # 按回车选择第一个结果
            cmd = [self.peekaboo_path, "press", "--key", "return", "--app", "微信"]
            await self._run_command(cmd)
            await asyncio.sleep(0.3)
            
            self.current_contact = name
            logger.info(f"已切换到联系人: {name}")
            return True
            
        except Exception as e:
            logger.error(f"搜索联系人失败: {e}")
            return False
    
    async def send_message(self, contact: str, message: str) -> bool:
        """
        发送消息
        
        Args:
            contact: 联系人名称
            message: 消息内容
            
        Returns:
            bool: 是否成功
        """
        try:
            # 如果当前联系人不是目标联系人，先搜索
            if self.current_contact != contact:
                if not await self.search_contact(contact):
                    return False
            
            # 粘贴消息
            cmd = [self.peekaboo_path, "paste", "--text", message, "--app", "微信"]
            await self._run_command(cmd)
            await asyncio.sleep(0.3)
            
            # 发送 Cmd+Return
            cmd = [self.peekaboo_path, "hotkey", "--keys", "cmd,return", "--app", "微信"]
            await self._run_command(cmd)
            await asyncio.sleep(0.3)
            
            logger.info(f"消息已发送给 {contact}")
            return True
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False
    
    async def get_messages(self, contact: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取消息列表（通过截图+视觉理解）
        
        Args:
            contact: 联系人名称
            limit: 获取条数
            
        Returns:
            List[Dict]: 消息列表
        """
        try:
            # 切换到联系人
            if self.current_contact != contact:
                await self.search_contact(contact)
            
            # 截图
            screenshot_path = "/tmp/wechat_chat.png"
            cmd = ["curl", "-s", f"{self.agent_eye_url}/snapshot.png", "-o", screenshot_path]
            await self._run_command(cmd)
            
            # TODO: 使用视觉理解分析截图内容
            # 这里简化处理，实际应调用图像理解 API
            
            logger.info(f"已获取 {contact} 的聊天截图")
            return []
            
        except Exception as e:
            logger.error(f"获取消息失败: {e}")
            return []
    
    async def switch_contact_by_index(self, index: int) -> bool:
        """
        通过索引切换联系人（Shift+方向键）
        
        Args:
            index: 索引位置（正数向下，负数向上）
            
        Returns:
            bool: 是否成功
        """
        try:
            await self.focus_window()
            
            direction = "down" if index > 0 else "up"
            count = abs(index)
            
            for _ in range(count):
                cmd = [
                    self.peekaboo_path, "hotkey",
                    "--keys", f"shift,{direction}",
                    "--app", "微信"
                ]
                await self._run_command(cmd)
                await asyncio.sleep(0.2)
            
            logger.info(f"已切换联系人索引: {index}")
            return True
            
        except Exception as e:
            logger.error(f"切换联系人失败: {e}")
            return False
    
    async def _run_command(self, cmd: List[str]) -> str:
        """
        执行命令
        
        Args:
            cmd: 命令列表
            
        Returns:
            str: 命令输出
        """
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            error_msg = stderr.decode().strip()
            logger.warning(f"命令执行警告: {cmd}, 错误: {error_msg}")
            # 不抛出异常，因为 peekaboo 有时会返回非0但成功
        
        return stdout.decode().strip()


# 全局适配器实例
wechat_adapter = WechatAdapter()
