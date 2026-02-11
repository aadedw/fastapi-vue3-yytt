def to_camel_case(snake_str: str) -> str:
    """
    将下划线命名转换为驼峰命名

    :param snake_str: 下划线命名的字符串
    :return: 驼峰命名的字符串
    """
    components = snake_str.split('_')
    # 第一个单词小写，其余单词首字母大写
    return components[0] + ''.join(x.title() for x in components[1:])


def to_snake_case(camel_str: str) -> str:
    """
    将驼峰命名转换为下划线命名

    :param camel_str: 驼峰命名的字符串
    :return: 下划线命名的字符串
    """
    snake_case = ''
    for char in camel_str:
        if char.isupper():
            snake_case += '_' + char.lower()
        else:
            snake_case += char
    # 去除开头的下划线
    return snake_case.lstrip('_')


def convert_dict_keys_to_camel_case(snake_dict: dict) -> dict:
    """
    将字典的键从下划线命名转换为驼峰命名

    :param snake_dict: 键为下划线命名的字典
    :return: 键为驼峰命名的字典
    """
    camel_dict = {}
    for key, value in snake_dict.items():
        camel_key = to_camel_case(key)
        if isinstance(value, dict):
            # 递归处理嵌套字典
            camel_dict[camel_key] = convert_dict_keys_to_camel_case(value)
        elif isinstance(value, list):
            # 处理列表中的字典
            camel_dict[camel_key] = [
                convert_dict_keys_to_camel_case(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            camel_dict[camel_key] = value
    return camel_dict


def convert_dict_keys_to_snake_case(camel_dict: dict) -> dict:
    """
    将字典的键从驼峰命名转换为下划线命名

    :param camel_dict: 键为驼峰命名的字典
    :return: 键为下划线命名的字典
    """
    snake_dict = {}
    for key, value in camel_dict.items():
        snake_key = to_snake_case(key)
        if isinstance(value, dict):
            # 递归处理嵌套字典
            snake_dict[snake_key] = convert_dict_keys_to_snake_case(value)
        elif isinstance(value, list):
            # 处理列表中的字典
            snake_dict[snake_key] = [
                convert_dict_keys_to_snake_case(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            snake_dict[snake_key] = value
    return snake_dict


class CamelCaseUtil:
    """
    驼峰命名工具类
    """
    
    @staticmethod
    def to_camel_case(snake_str: str) -> str:
        """
        将下划线命名转换为驼峰命名

        :param snake_str: 下划线命名的字符串
        :return: 驼峰命名的字符串
        """
        return to_camel_case(snake_str)
    
    @staticmethod
    def to_snake_case(camel_str: str) -> str:
        """
        将驼峰命名转换为下划线命名

        :param camel_str: 驼峰命名的字符串
        :return: 下划线命名的字符串
        """
        return to_snake_case(camel_str)
    
    @staticmethod
    def convert_dict_keys_to_camel_case(snake_dict: dict) -> dict:
        """
        将字典的键从下划线命名转换为驼峰命名

        :param snake_dict: 键为下划线命名的字典
        :return: 键为驼峰命名的字典
        """
        return convert_dict_keys_to_camel_case(snake_dict)
    
    @staticmethod
    def convert_dict_keys_to_snake_case(camel_dict: dict) -> dict:
        """
        将字典的键从驼峰命名转换为下划线命名

        :param camel_dict: 键为驼峰命名的字典
        :return: 键为下划线命名的字典
        """
        return convert_dict_keys_to_snake_case(camel_dict)
    
    @staticmethod
    def transform_result(obj) -> dict:
        """
        将SQLAlchemy模型对象转换为字典并将键名从下划线命名转换为驼峰命名

        :param obj: SQLAlchemy模型对象或其他可转换为字典的对象
        :return: 键为驼峰命名的字典
        """
        if obj is None:
            return {}
        
        # 如果是列表，递归处理每个元素
        if isinstance(obj, list):
            return [CamelCaseUtil.transform_result(item) for item in obj]
        
        # 将对象转换为字典
        if hasattr(obj, '__dict__'):
            # 对于SQLAlchemy模型对象，使用__dict__
            snake_dict = {k: v for k, v in obj.__dict__.items() if not k.startswith('_')}
        elif hasattr(obj, 'dict'):
            # 对于Pydantic模型对象，使用dict()方法
            snake_dict = obj.dict()
        else:
            # 尝试直接转换为字典
            snake_dict = dict(obj)
        
        # 将字典的键从下划线命名转换为驼峰命名
        return CamelCaseUtil.convert_dict_keys_to_camel_case(snake_dict)