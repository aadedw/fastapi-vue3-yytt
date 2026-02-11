import jwt
import time

# 使用APISIX配置中的secret
secret = "b01c66dc2c58dc6a0aabfe2144256be36226de378bf87f72c0c795dda67f4d55"

# 创建JWT payload
payload = {
    "sub": "1",  # user_id
    "user_name": "admin",
    "key": "b01c66dc2c58dc6a0aabfe2144256be36226de378bf87f72c0c795dda67f4d55",
    "exp": int(time.time()) + 86400  # 过期时间：24小时后
}

# 生成JWT token
token = jwt.encode(payload, secret, algorithm="HS256")
print(f"Generated JWT token: {token}")

# 验证token
try:
    decoded = jwt.decode(token, secret, algorithms=["HS256"])
    print(f"Decoded token: {decoded}")
except jwt.ExpiredSignatureError:
    print("Token has expired")
except jwt.InvalidTokenError:
    print("Invalid token")
