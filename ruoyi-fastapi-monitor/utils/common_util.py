class CamelCaseUtil:
    """
    下划线形式(snake_case)转小驼峰形式(camelCase)工具方法
    """

    @classmethod
    def snake_to_camel(cls, snake_str: str) -> str:
        """
        下划线形式字符串(snake_case)转换为小驼峰形式字符串(camelCase)

        :param snake_str: 下划线形式字符串
        :return: 小驼峰形式字符串
        """
        # 分割字符串
        words = snake_str.split('_')
        # 小驼峰命名，第一个词首字母小写，其余词首字母大写
        return words[0] + ''.join(word.capitalize() for word in words[1:])

    @classmethod
    def transform_result(cls, result: any) -> any:
        """
        将结果中的下划线形式键名转换为小驼峰形式

        :param result: 输入数据，可以是字典或字典列表
        :return: 转换后的数据
        """
        from datetime import datetime, date
        
        if isinstance(result, (datetime, date)):
            # 将日期时间类型转换为字符串
            return result.strftime('%Y-%m-%d %H:%M:%S')
        elif isinstance(result, list):
            return [cls.transform_result(item) for item in result]
        elif isinstance(result, dict):
            return {
                cls.snake_to_camel(key): cls.transform_result(value)
                for key, value in result.items()
            }
        else:
            return result
