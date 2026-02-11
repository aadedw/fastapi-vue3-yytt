import bcrypt

# 从SQL文件中获取的admin用户密码哈希值
hashed_password = '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2'

# 尝试常见的密码
common_passwords = ['admin', 'admin123', 'password', '123456', '12345678', 'password123']

for password in common_passwords:
    if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
        print(f"找到正确的密码: {password}")
        break
else:
    print("没有找到常见的密码")
