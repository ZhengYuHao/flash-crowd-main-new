from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from typing import Dict, Any


router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/")
async def get(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "agents": request.app.state.agents})

from app.schema.chat_schema import ChatIn
from utils.agent_manager import agent_manager


@router.get("/agents")
async def get_agents():
    agents = agent_manager.list_agents()
    return {"agents": agents}


@router.get("/agents/{agent_name}/schema")
async def get_agent_schema(agent_name: str):
    """获取指定智能体的 schema 信息"""
    try:
        schema_info = agent_manager.get_agent_schema(agent_name)
        capabilities = agent_manager.get_agent_capabilities(agent_name)
        
        if not schema_info:
            return {"status": "error", "message": f"Agent '{agent_name}' not found"}
        
        return {
            "status": "success",
            "agent_name": agent_name,
            "schema_info": {
                "input_schema": schema_info.get('input_schema').__name__ if schema_info.get('input_schema') else None,
                "output_schema": schema_info.get('output_schema').__name__ if schema_info.get('output_schema') else None,
                "has_custom_schema": schema_info.get('input_schema').__name__ != 'ChatIn' if schema_info.get('input_schema') else False
            },
            "capabilities": capabilities
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/agents/{agent_name}/capabilities")
async def get_agent_capabilities_endpoint(agent_name: str):
    """获取指定智能体的能力描述"""
    try:
        capabilities = agent_manager.get_agent_capabilities(agent_name)
        
        if not capabilities:
            return {"status": "error", "message": f"Agent '{agent_name}' not found"}
        
        return {"status": "success", "capabilities": capabilities}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/agents/{agent_name}/input_fields")
async def get_agent_input_fields(agent_name: str):
    """获取指定智能体的输入字段信息"""
    try:
        schema_info = agent_manager.get_agent_schema(agent_name)
        input_schema = schema_info.get('input_schema')
        
        if not input_schema:
            return {"status": "error", "message": f"Agent '{agent_name}' not found"}
        
        # 获取所有字段信息
        fields_info = {}

        model_fields = None
        if hasattr(input_schema, 'model_fields'):
            model_fields = input_schema.model_fields
        elif hasattr(input_schema, '__fields__'):
            model_fields = input_schema.__fields__
        
        if model_fields:
            for field_name, field_info in model_fields.items():
                try:
                    # 获取字段类型
                    field_type = "string"  # 默认类型
                    
                    # 尝试不同的方式获取类型信息
                    type_info = None
                    if hasattr(field_info, 'annotation'):
                        type_info = field_info.annotation
                    elif hasattr(field_info, 'type_'):
                        type_info = field_info.type_
                    elif hasattr(field_info, 'outer_type_'):
                        type_info = field_info.outer_type_
                    
                    if type_info:
                        type_str = str(type_info).lower()
                        if 'bool' in type_str:
                            field_type = "boolean"
                        elif 'int' in type_str:
                            field_type = "integer"
                        elif 'float' in type_str:
                            field_type = "number"
                        else:
                            field_type = "string"
                    
                    # 获取默认值
                    field_default = None
                    if hasattr(field_info, 'default'):
                        field_default = field_info.default if field_info.default is not ... else None
                    
                    # 获取是否必需
                    field_required = True
                    if hasattr(field_info, 'is_required'):
                        field_required = field_info.is_required()
                    elif hasattr(field_info, 'required'):
                        field_required = field_info.required
                    elif field_default is not None:
                        field_required = False
                    
                    # 获取字段描述
                    field_description = None
                    if hasattr(field_info, 'description'):
                        field_description = field_info.description
                    elif hasattr(field_info, 'field_info') and hasattr(field_info.field_info, 'description'):
                        field_description = field_info.field_info.description
                    
                    fields_info[field_name] = {
                        "type": field_type,
                        "required": field_required,
                        "default": field_default,
                        "description": field_description
                    }
                except Exception as e:
                    # 如果获取字段信息失败，使用默认值
                    print(f"Warning: Failed to get info for field {field_name}: {e}")
                    fields_info[field_name] = {
                        "type": "string",
                        "required": True,
                        "default": None,
                        "description": None
                    }
        
        return {
            "status": "success",
            "agent_name": agent_name,
            "schema_name": input_schema.__name__,
            "fields": fields_info
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/chat")
async def chat(request: Dict[str, Any]):
    try:
        # 提取基本字段
        messages = request.get("messages", [])
        agent_name = request.get("agent")
        
        if not agent_name:
            return {"status": "error", "message": "Agent name is required"}
        
        if not messages:
            return {"status": "error", "message": "Messages are required"}
        
        # 获取智能体的 schema 信息
        schema_info = agent_manager.get_agent_schema(agent_name)
        input_schema = schema_info.get('input_schema')
        
        # 构建完整的输入数据
        input_data = {}
        
        # 如果智能体有自定义 schema，添加所有额外字段
        if input_schema and input_schema.__name__ != 'ChatIn':
            # 获取 schema 中定义的所有字段
            schema_fields = input_schema.__fields__.keys()
            
            # 添加请求中包含的所有自定义字段
            for field_name, field_value in request.items():
                if field_name not in ['messages', 'agent'] and field_name in schema_fields:
                    input_data[field_name] = field_value
        
        # 也添加任何额外的字段（即使不在 schema 中定义）
        # for field_name, field_value in request.items():
        #     if field_name not in ['messages', 'agent'] and field_name not in input_data:
        #         input_data[field_name] = field_value
        #         print(f"添加额外字段: {field_name} = {field_value}")
        
        print(f"最终输入数据: {input_data}")
        
        # 调用智能体管理器执行智能体
        result = await agent_manager.execute_agent(agent_name, messages, input_data)
        
        # 如果结果已经包含状态信息，直接返回
        if isinstance(result, dict) and 'status' in result:
            return result
        
        # 否则包装为成功响应
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.post("/chat_typed")
async def chat_typed(request: ChatIn):
    """类型化的聊天接口，仅支持基本的 ChatIn 格式"""
    try:
        # 将 ChatIn 对象转换为字典格式
        input_data = {
            "messages": [{"role": msg.role, "content": msg.content} for msg in request.messages],
            "agent": request.agent
        }
        
        # 调用智能体管理器执行智能体
        result = await agent_manager.execute_agent(request.agent, input_data)
        
        # 如果结果已经包含状态信息，直接返回
        if isinstance(result, dict) and 'status' in result:
            return result
        
        # 否则包装为成功响应
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}