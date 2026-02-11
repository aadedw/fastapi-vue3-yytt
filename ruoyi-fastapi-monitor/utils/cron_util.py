"""
Cron表达式工具类
"""
import re


class CronUtil:
    """
    Cron表达式工具类
    """

    @classmethod
    def validate_cron_expression(cls, cron_expression: str) -> bool:
        """
        验证Cron表达式格式是否正确

        :param cron_expression: Cron表达式
        :return: 验证结果
        """
        # 6位Cron表达式格式: 秒 分 时 日 月 周
        pattern = r'^\s*([0-9,\-*/]+)\s+([0-9,\-*/]+)\s+([0-9,\-*/]+)\s+([0-9,\-*/L#W?]+)\s+([0-9A-Za-z,\-*/]+)\s+([0-9A-Za-z,\-*/L#?]+)\s*$'
        
        # 7位Cron表达式格式: 秒 分 时 日 月 周 年
        pattern7 = r'^\s*([0-9,\-*/]+)\s+([0-9,\-*/]+)\s+([0-9,\-*/]+)\s+([0-9,\-*/L#W?]+)\s+([0-9A-Za-z,\-*/]+)\s+([0-9A-Za-z,\-*/L#?]+)\s+([0-9,\-*/]+)\s*$'
        
        return bool(re.match(pattern, cron_expression) or re.match(pattern7, cron_expression))
