import re

from utils.log_util import logger


class SmsService:
    """
    短信服务类
    """

    @classmethod
    async def send_sms_code(cls, phone_number: str, sms_code: str) -> bool:
        """
        发送短信验证码

        :param phone_number: 手机号码
        :param sms_code: 验证码
        :return: 发送结果
        """
        # 验证手机号格式
        if not cls.validate_phone_number(phone_number):
            raise ValueError('手机号格式不正确')

        try:
            # 这里集成实际的短信服务提供商，如阿里云、腾讯云、华为云等
            # 以下是一个示例实现，实际使用时需要替换为真实的短信服务

            # 示例：阿里云短信服务
            # from alibabacloud_dysmsapi20170525 import models as Dysmsapi20170525Models
            # from alibabacloud_tea_openapi import models as OpenApiModels
            # from alibabacloud_dysmsapi20170525.client import Client as Dysmsapi20170525Client
            # from alibabacloud_tea_util import models as UtilModels
            # from alibabacloud_tea_util.client import Client as UtilClient

            # 配置短信参数

            # 调用短信服务API发送短信
            # response = await cls._send_aliyun_sms(phone_number, template_params)

            # 模拟发送成功（在实际环境中应该调用真实的短信服务）
            await cls._mock_send_sms(phone_number, sms_code)

            logger.info(f'短信验证码发送成功：{phone_number}')
            return True

        except Exception as e:
            logger.error(f'短信验证码发送失败：{e}')
            raise Exception(f'短信发送失败：{e!s}')

    @classmethod
    def validate_phone_number(cls, phone_number: str) -> bool:
        """
        验证手机号格式

        :param phone_number: 手机号
        :return: 验证结果
        """
        # 中国大陆手机号格式验证
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone_number))

    @classmethod
    async def _mock_send_sms(cls, phone_number: str, sms_code: str) -> None:
        """
        模拟发送短信（在开发环境中使用）

        :param phone_number: 手机号
        :param sms_code: 验证码
        """
        # 在开发环境中，可以将验证码打印到控制台或日志中
        logger.info(f'开发环境 - 模拟短信发送：{phone_number}，验证码：{sms_code}')

        # 或者发送到指定邮箱进行测试
        # await cls._send_test_email(phone_number, sms_code)

        # 模拟异步延迟
        import asyncio
        await asyncio.sleep(0.1)

    @classmethod
    async def _send_aliyun_sms(cls, phone_number: str, template_params: dict) -> dict:
        """
        阿里云短信服务实际发送方法（需要配置相关参数）

        :param phone_number: 手机号
        :param template_params: 模板参数
        :return: 发送结果
        """
        # 这里需要配置阿里云的AccessKey、SecretKey等参数
        # 请根据实际需求配置短信模板和签名

        # 阿里云短信服务配置示例
        # config = OpenApi.Config(
        #     access_key_id=os.environ.get('ALIYUN_ACCESS_KEY_ID'),
        #     access_key_secret=os.environ.get('ALIYUN_ACCESS_KEY_SECRET')
        # )
        # client = Dysmsapi20170525Client(config)

        # send_sms_request = Dysmsapi20170525Models.SendSmsRequest(
        #     phone_numbers=phone_number,
        #     sign_name='your_sign_name',  # 短信签名
        #     template_code='SMS_123456789',  # 短信模板ID
        #     template_param=template_params
        # )

        # response = await client.send_sms(send_sms_request)
        # return response.body

        # 目前返回模拟结果
        return {'code': 'OK', 'message': '发送成功'}

    @classmethod
    async def verify_sms_code(cls, request, phone_number: str, sms_code: str) -> bool:
        """
        验证短信验证码

        :param request: Request对象
        :param phone_number: 手机号
        :param sms_code: 验证码
        :return: 验证结果
        """
        try:
            # 使用手机号作为Redis键，查找对应的验证码
            redis_key = f'{cls._get_sms_redis_key()}:{phone_number}'
            stored_value = await request.app.state.redis.get(redis_key)

            if not stored_value:
                logger.warning(f'短信验证码已过期：{phone_number}')
                return False

            # 解析存储的值 (格式: sms_code)
            stored_code = stored_value.strip()

            # 验证验证码是否匹配
            if stored_code != sms_code:
                logger.warning(f'短信验证码不匹配：{phone_number}')
                return False

            # 验证成功后删除验证码
            await request.app.state.redis.delete(redis_key)
            logger.info(f'短信验证码验证成功：{phone_number}')
            return True
        except Exception as e:
            logger.error(f'短信验证码验证失败：{e}')
            return False

    @classmethod
    def _get_sms_redis_key(cls) -> str:
        """
        获取短信验证码的Redis键名

        :return: Redis键名
        """
        from common.enums import RedisInitKeyConfig
        return RedisInitKeyConfig.SMS_CODE.key
