"""
字符串工具类
"""


class StringUtil:
    """
    字符串工具类
    """

    @classmethod
    def contains_ignore_case(cls, source: str, target: str) -> bool:
        """
        忽略大小写检查字符串是否包含指定子串

        :param source: 源字符串
        :param target: 目标子串
        :return: 包含结果
        """
        if not source or not target:
            return False
        return target.lower() in source.lower()

    @classmethod
    def contains_any_ignore_case(cls, source: str, targets: list[str]) -> bool:
        """
        忽略大小写检查字符串是否包含指定列表中的任何子串

        :param source: 源字符串
        :param targets: 目标子串列表
        :return: 包含结果
        """
        if not source or not targets:
            return False
        source_lower = source.lower()
        return any(target.lower() in source_lower for target in targets)

    @classmethod
    def startswith_any_case(cls, source: str, prefixes: list[str]) -> bool:
        """
        忽略大小写检查字符串是否以指定列表中的任何前缀开头

        :param source: 源字符串
        :param prefixes: 前缀列表
        :return: 检查结果
        """
        if not source or not prefixes:
            return False
        source_lower = source.lower()
        return any(source_lower.startswith(prefix.lower()) for prefix in prefixes)
