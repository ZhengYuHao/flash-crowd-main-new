from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from .chat_schema import ChatIn, Message

class BaseAgentIn(ChatIn):
    """智能体输入基类"""
    # 继承 ChatIn 的 messages 和 agent 字段
    
    # 请求ID
    request_id: Optional[str] = Field(None, description="请求唯一标识")
    
    # 时间戳
    timestamp: Optional[datetime] = Field(None, description="请求时间戳")
    
    # 用户ID
    user_id: Optional[str] = Field(None, description="用户唯一标识")
    
    # 会话ID
    session_id: Optional[str] = Field(None, description="会话唯一标识")
    
    # 元数据
    metadata: Optional[Dict[str, Any]] = Field(None, description="额外的元数据信息")

class BaseAgentOut(BaseModel):
    """智能体输出基类"""
    
    # 响应内容
    content: str = Field(..., description="智能体响应内容")
    
    # 响应状态
    status: str = Field("success", description="响应状态：success, error, warning, partial")
    
    # 错误信息
    error_message: Optional[str] = Field(None, description="错误信息（如果有）")
    
    # 警告信息
    warnings: Optional[List[str]] = Field(None, description="警告信息列表")
    
    # 处理时间
    processing_time: Optional[float] = Field(None, description="处理时间（秒）")
    
    # 置信度
    confidence: Optional[float] = Field(None, description="响应置信度 (0-1)")
    
    # 建议后续操作
    suggested_actions: Optional[List[str]] = Field(None, description="建议的后续操作")
    
    # 元数据
    metadata: Optional[Dict[str, Any]] = Field(None, description="响应元数据")
    
    # 时间戳
    timestamp: Optional[datetime] = Field(None, description="响应时间戳")

class AgentError(BaseModel):
    """智能体错误信息"""
    
    error_code: str = Field(..., description="错误代码")
    error_message: str = Field(..., description="错误消息")
    error_type: str = Field(..., description="错误类型：validation, processing, system, timeout等")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详细信息")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误发生时间")

class AgentMetrics(BaseModel):
    """智能体性能指标"""
    
    response_time: float = Field(..., description="响应时间（毫秒）")
    token_usage: Optional[Dict[str, int]] = Field(None, description="Token使用情况")
    memory_usage: Optional[float] = Field(None, description="内存使用量（MB）")
    success_rate: Optional[float] = Field(None, description="成功率")
    
class ValidationResult(BaseModel):
    """验证结果"""
    
    is_valid: bool = Field(..., description="是否验证通过")
    errors: List[str] = Field(default_factory=list, description="验证错误列表")
    warnings: List[str] = Field(default_factory=list, description="验证警告列表")
    
class AgentCapability(BaseModel):
    """智能体能力描述"""
    
    name: str = Field(..., description="能力名称")
    description: str = Field(..., description="能力描述")
    input_schema: str = Field(..., description="输入Schema类名")
    output_schema: str = Field(..., description="输出Schema类名")
    supported_operations: List[str] = Field(..., description="支持的操作列表")
    limitations: Optional[List[str]] = Field(None, description="能力限制")