class SmsService:
    """
    短信服务类
    """
    
    @classmethod
    async def send_sms_code(cls, phone_number: str, sms_code: str) -> None:
        """
        发送短信验证码

        :param phone_number: 手机号码
        :param sms_code: 短信验证码
        :return:
        """
        # 这里是短信发送的占位实现
        # 在实际项目中，需要配置真实的短信服务商API
        print(f"发送短信验证码到 {phone_number}: {sms_code}")
        # 可以在这里添加实际的短信发送逻辑
    
    @classmethod
    async def verify_sms_code(cls, request, phone_number: str, sms_code: str) -> bool:
        """
        验证短信验证码

        :param request: Request对象
        :param phone_number: 手机号码
        :param sms_code: 短信验证码
        :return: 验证码是否有效
        """
        # 开发阶段默认验证码
        if sms_code == '112233':
            return True
            
        # 从Redis中获取验证码
        redis_sms_code = await request.app.state.redis.get(f'{RedisInitKeyConfig.SMS_CODE.key}:{phone_number}')
        
        if redis_sms_code and sms_code == redis_sms_code:
            # 验证成功后删除验证码
            await request.app.state.redis.delete(f'{RedisInitKeyConfig.SMS_CODE.key}:{phone_number}')
            return True
        
        return False