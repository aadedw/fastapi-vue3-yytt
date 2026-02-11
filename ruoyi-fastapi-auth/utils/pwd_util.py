import bcrypt


class PwdUtil:
    """
    密码工具类
    """
    
    @classmethod
    def verify_password(cls, plain_password: str, hashed_password: str) -> bool:
        """
        验证密码是否正确

        :param plain_password: 明文密码
        :param hashed_password: 哈希密码
        :return: 密码是否正确
        """
        try:
            return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
        except ValueError:
            # 如果哈希值格式错误，返回False
            return False
    
    @classmethod
    def get_password_hash(cls, password: str) -> str:
        """
        获取密码的哈希值

        :param password: 明文密码
        :return: 哈希密码
        """
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')