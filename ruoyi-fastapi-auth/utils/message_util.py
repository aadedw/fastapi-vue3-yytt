from utils.log_util import logger


def message_service(code: str) -> None:
    """
    发送消息服务

    :param code: 验证码
    :return:
    """
    # 这里只是模拟发送短信，实际项目中应该调用真实的短信服务API
    logger.info(f"正在发送短信验证码: {code} (模拟发送，实际项目中应该调用真实的短信服务API)")
    # 示例：调用第三方短信服务API
    # import requests
    # response = requests.post(
    #     "https://api.sms.com/send",
    #     json={"code": code, "phone": "13800138000"}
    # )
    # if response.status_code != 200:
    #     logger.error(f"短信发送失败: {response.text}")
    #     raise Exception("短信发送失败")