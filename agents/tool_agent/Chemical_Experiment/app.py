from typing import List, Dict, Any
from utils.prompt_manager import prompt_manager

async def run(chat_llm, messages: List, input_data: Dict[str, Any]):
    system_prompt_template = prompt_manager.get('Chemical_Experiment.answer')
    print(input_data)
    system_prompt = system_prompt_template.format(input_data)

   # print(f'系统提示词: {system_prompt}')

    messages = [{"role": "system", "content": system_prompt}] + messages
    content = await chat_llm.process_message(messages)
    return f'{content}'
