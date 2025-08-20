class PromptManager:
    def __init__(self):
        """
        初始化Prompt管理器
        """
        self.prompts = {}
        self.next_id = 1

    def add(self, prompt_content, prompt_name=None):
        """
        添加一个新的prompt

        参数:
            prompt_content (str): prompt的内容
            prompt_name (str, optional): prompt的名称。如果未提供，将自动生成

        返回:
            str: 添加的prompt的名称/ID
        """
        if prompt_name is None:
            prompt_name = f"prompt_{self.next_id}"
            self.next_id += 1

        self.prompts[prompt_name] = prompt_content
        return prompt_name

    def delete(self, prompt_name):
        """
        删除指定的prompt

        参数:
            prompt_name (str): 要删除的prompt名称

        返回:
            bool: 如果删除成功返回True，如果prompt不存在返回False
        """
        if prompt_name in self.prompts:
            del self.prompts[prompt_name]
            return True
        return False

    def get(self, prompt_name):
        """
        获取指定的prompt内容

        参数:
            prompt_name (str): 要获取的prompt名称

        返回:
            str: prompt的内容，如果不存在则返回None
        """
        return self.prompts.get(prompt_name, None)

    def get_all(self):
        """
        获取所有prompt的列表

        返回:
            dict: 包含所有prompt的字典
        """
        return self.prompts.copy()

    def clear(self):
        """
        清除所有prompt
        """
        self.prompts.clear()
        self.next_id = 1

prompt_manager = PromptManager()
