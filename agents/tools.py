import toml
import os
from core.path_conf import AGENTS_DIR
from utils.prompt_manager import prompt_manager

def discover_agents():
    agents = {}
    for agent_name in os.listdir(AGENTS_DIR):
        agent_dir = os.path.join(AGENTS_DIR, agent_name)
        if os.path.isdir(agent_dir):
            for sub_dir_name in os.listdir(agent_dir):
                sub_dir_path = os.path.join(agent_dir, sub_dir_name)
                if os.path.isdir(sub_dir_path):
                    config_path = os.path.join(sub_dir_path, 'agent.toml')
                    if os.path.exists(config_path):
                        try:
                            with open(config_path, 'r', encoding='utf-8') as f:
                                config = toml.load(f)
                            
                            agent_config = config.get('agent', {})
                            if not agent_config:
                                continue

                            # The agent name is the key in the [agent] table
                            agent_key = next(iter(agent_config.keys()))
                            agent_info = agent_config[agent_key]
                            agent_info['name'] = agent_key

                            module_path = f"agents.{agent_name}.{sub_dir_name}"
                            agent_info['module'] = module_path
                            
                            # 添加 LLM 配置
                            if 'llm' in config:
                                agent_info['llm'] = config['llm']
                            
                            agents[agent_key] = agent_info

                            if 'prompt' in config:
                                for prompt_key, prompt_value in config['prompt'].items():
                                    prompt_name = f"{agent_key}.{prompt_key}"
                                    prompt_file_name = prompt_value.get('path')
                                    if prompt_file_name:
                                        prompt_file_path = os.path.join(sub_dir_path, 'prompts', prompt_file_name)
                                        if os.path.exists(prompt_file_path):
                                            with open(prompt_file_path, 'r', encoding='utf-8') as pf:
                                                prompt_content = pf.read()
                                                prompt_manager.add(prompt_content, prompt_name)
                                        else:
                                            print(f"Warning: Prompt file not found at {prompt_file_path}")
                        except Exception as e:
                            print(f"Error loading agent from {config_path}: {e}")
    return agents
