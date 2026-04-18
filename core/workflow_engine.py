"""
工作流引擎
负责复杂业务流程的编排
"""
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from loguru import logger


class WorkflowStatus(str, Enum):
    """工作流状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StepStatus(str, Enum):
    """步骤状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowStep:
    """工作流步骤"""
    name: str
    action: Callable
    args: Dict[str, Any] = field(default_factory=dict)
    status: StepStatus = StepStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    retries: int = 0
    max_retries: int = 3


@dataclass
class Workflow:
    """工作流定义"""
    name: str
    steps: List[WorkflowStep]
    status: WorkflowStatus = WorkflowStatus.PENDING
    context: Dict[str, Any] = field(default_factory=dict)
    current_step_index: int = 0


class WorkflowEngine:
    """工作流引擎"""
    
    def __init__(self):
        self.workflows: Dict[str, Workflow] = {}
        
    def create_workflow(self, name: str, steps: List[WorkflowStep]) -> Workflow:
        """
        创建工作流
        
        Args:
            name: 工作流名称
            steps: 步骤列表
            
        Returns:
            Workflow: 工作流实例
        """
        workflow = Workflow(name=name, steps=steps)
        self.workflows[name] = workflow
        return workflow
    
    async def execute_workflow(self, workflow: Workflow) -> bool:
        """
        执行工作流
        
        Args:
            workflow: 工作流实例
            
        Returns:
            bool: 是否成功
        """
        workflow.status = WorkflowStatus.RUNNING
        logger.info(f"开始执行工作流: {workflow.name}")
        
        try:
            for i, step in enumerate(workflow.steps):
                workflow.current_step_index = i
                
                success = await self._execute_step(step, workflow.context)
                
                if not success:
                    if step.retries < step.max_retries:
                        step.retries += 1
                        logger.warning(f"步骤 {step.name} 失败，重试 {step.retries}/{step.max_retries}")
                        # 简单重试，实际应实现更复杂的重试逻辑
                        continue
                    else:
                        workflow.status = WorkflowStatus.FAILED
                        logger.error(f"工作流 {workflow.name} 失败于步骤: {step.name}")
                        return False
            
            workflow.status = WorkflowStatus.COMPLETED
            logger.info(f"工作流 {workflow.name} 执行完成")
            return True
            
        except Exception as e:
            workflow.status = WorkflowStatus.FAILED
            logger.error(f"工作流 {workflow.name} 执行异常: {e}")
            return False
    
    async def _execute_step(self, step: WorkflowStep, context: Dict[str, Any]) -> bool:
        """
        执行单个步骤
        
        Args:
            step: 步骤实例
            context: 上下文
            
        Returns:
            bool: 是否成功
        """
        step.status = StepStatus.RUNNING
        
        try:
            # 合并上下文和步骤参数
            args = {**context, **step.args}
            
            # 执行步骤
            if asyncio.iscoroutinefunction(step.action):
                result = await step.action(**args)
            else:
                result = step.action(**args)
            
            step.result = result
            step.status = StepStatus.COMPLETED
            
            logger.info(f"步骤 {step.name} 执行完成")
            return True
            
        except Exception as e:
            step.error = str(e)
            step.status = StepStatus.FAILED
            logger.error(f"步骤 {step.name} 执行失败: {e}")
            return False


# 导入 asyncio
import asyncio

# 全局引擎实例
workflow_engine = WorkflowEngine()
