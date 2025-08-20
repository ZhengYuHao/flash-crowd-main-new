import importlib
from typing import Dict, Any, Optional, Type, Union
from datetime import datetime
from pydantic import BaseModel, ValidationError


from llms.chat_llm import ChatLLM
from app.schema.chat_schema import ChatIn
from app.schema.agent_schema import ValidationResult


class AgentManager:
    def __init__(self):
        self._agents = {}
        self._schema_cache = {}

    def register_agents(self, agents: dict):
        self._agents = agents
        # 预加载所有智能体的 schema
        self._load_agent_schemas()

    def _load_agent_schemas(self):
        """预加载所有智能体的 schema"""
        for agent_name, agent_info in self._agents.items():
            try:
                self._load_agent_schema(agent_name, agent_info)
            except Exception as e:
                print(f"Warning: Could not load schema for agent '{agent_name}': {e}")

    def _load_agent_schema(self, agent_name: str, agent_info: dict):
        """加载单个智能体的 schema"""
        module_path = agent_info.get('module')
        if not module_path:
            return

        try:
            schema_module = importlib.import_module(f"{module_path}.schema")
            
            # 查找输入和输出 schema 类
            input_schema = None
            output_schema = None
            
            for attr_name in dir(schema_module):
                attr = getattr(schema_module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, BaseModel) and 
                    attr != BaseModel):
                    
                    if attr_name.endswith('AgentIn') and hasattr(attr, '__bases__'):
                        # 检查是否继承自 ChatIn 或 BaseAgentIn
                        input_schema = attr

                    elif attr_name.endswith('AgentOut'):
                        output_schema = attr
            
            self._schema_cache[agent_name] = {
                'input_schema': input_schema,
                'output_schema': output_schema,
                'module': schema_module
            }
            
        except ImportError:
            # 如果没有 schema 文件，使用默认的 ChatIn
            self._schema_cache[agent_name] = {
                'input_schema': ChatIn,
                'output_schema': None,
                'module': None
            }

    def get_agent(self, agent_name: str):
        return self._agents.get(agent_name)

    def get_agent_schema(self, agent_name: str) -> Dict[str, Optional[Type[BaseModel]]]:
        """获取智能体的 schema 信息"""
        return self._schema_cache.get(agent_name, {
            'input_schema': ChatIn,
            'output_schema': None,
            'module': None
        })

    def validate_input(self, agent_name: str, input_data: Dict[str, Any]) -> ValidationResult:
        """验证智能体输入数据"""
        schema_info = self.get_agent_schema(agent_name)
        input_schema = schema_info.get('input_schema')
        
        if not input_schema:
            return ValidationResult(is_valid=True)
        
        try:
            input_schema(**input_data)
            return ValidationResult(is_valid=True)
        except ValidationError as e:
            errors = [f"{err['loc'][0] if err['loc'] else 'root'}: {err['msg']}" for err in e.errors()]
            return ValidationResult(is_valid=False, errors=errors)

    def list_agents(self):
        # 返回一个包含智能体信息的列表，用于前端展示
        agents_list = []
        for agent_name, agent_info in self._agents.items():
            schema_info = self.get_agent_schema(agent_name)
            agent_data = agent_info.copy()
            agent_data['has_schema'] = schema_info.get('input_schema') is not None
            agent_data['schema_info'] = {
                'input_schema': schema_info.get('input_schema').__name__ if schema_info.get('input_schema') else None,
                'output_schema': schema_info.get('output_schema').__name__ if schema_info.get('output_schema') else None
            }
            agents_list.append(agent_data)
        return agents_list

    async def execute_agent(self, agent_name: str, messages: list, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据 agent_name 执行对应的智能体

        参数:
            agent_name (str): 要执行的智能体名称
            input_data: 输入数据，可以是字典或 ChatIn 对象

        返回:
            智能体执行后返回的结果
        """
        start_time = datetime.now()
        
        try:
            agent_info = self.get_agent(agent_name)
            if not agent_info:
                raise ValueError(f"Agent '{agent_name}' not found.")

            # 验证输入数据
            if isinstance(input_data, dict):
                validation_result = self.validate_input(agent_name, input_data)

                if not validation_result.is_valid:
                    return {
                        'status': 'error',
                        'error_message': f"Input validation failed: {'; '.join(validation_result.errors)}",
                        'error_type': 'validation'
                    }

            # 获取模块路径
            module_path = agent_info.get('module')
            if not module_path:
                raise ValueError(f"Module path for agent '{agent_name}' not configured.")

            # 获取 LLM 配置并实例化 ChatLLM
            llm_config = agent_info.get('llm', {})
            chat_llm = ChatLLM(llm_config)

            # 导入智能体模块
            try:
                agent_module = importlib.import_module(f"{module_path}.app")
            except ImportError as e:
                raise ValueError(f"Could not import module for agent '{agent_name}' at path '{module_path}.app': {e}")

            # 执行智能体
            if hasattr(agent_module, 'run') and callable(getattr(agent_module, 'run')):
                # 调用智能体的 run 方法
                result = await agent_module.run(chat_llm, messages, input_data)
                
                # 计算处理时间
                processing_time = (datetime.now() - start_time).total_seconds()
                
                # 格式化输出
                if isinstance(result, str):
                    return {
                        'status': 'success',
                        'content': result,
                        'processing_time': processing_time,
                        'timestamp': datetime.now().isoformat()
                    }
                elif isinstance(result, dict):
                    result.update({
                        'processing_time': processing_time,
                        'timestamp': datetime.now().isoformat()
                    })
                    return result
                else:
                    return {
                        'status': 'success',
                        'content': str(result),
                        'processing_time': processing_time,
                        'timestamp': datetime.now().isoformat()
                    }
            else:
                raise NotImplementedError(f"Agent '{agent_name}' module does not have a 'run' function.")

        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            return {
                'status': 'error',
                'error_message': str(e),
                'error_type': type(e).__name__,
                'processing_time': processing_time,
                'timestamp': datetime.now().isoformat()
            }

    def get_agent_capabilities(self, agent_name: str) -> Dict[str, Any]:
        """获取智能体的能力描述"""
        agent_info = self.get_agent(agent_name)
        schema_info = self.get_agent_schema(agent_name)
        
        if not agent_info:
            return {}
        
        return {
            'name': agent_info.get('name', agent_name),
            'description': agent_info.get('description', ''),
            'version': agent_info.get('version', '1.0.0'),
            'author': agent_info.get('author', ''),
            'input_schema': schema_info.get('input_schema').__name__ if schema_info.get('input_schema') else 'ChatIn',
            'output_schema': schema_info.get('output_schema').__name__ if schema_info.get('output_schema') else 'BaseAgentOut',
            'llm_config': agent_info.get('llm', {}),
            'has_custom_schema': schema_info.get('input_schema') != ChatIn
        }

    @property
    def agents(self):
        return self._agents

agent_manager = AgentManager()
