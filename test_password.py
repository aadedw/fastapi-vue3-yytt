import bcrypt

# 数据库中的密码哈希
hashed_password = "$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2"

# 要测试的密码
password = "admin123"

# 验证密码
if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
    print(f"密码验证成功！'{password}' 匹配哈希 '{hashed_password}'")
else:
    print(f"密码验证失败！'{password}' 不匹配哈希 '{hashed_password}'")