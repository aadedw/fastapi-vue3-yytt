import requests
import json

# 测试apps模块的API调用
try:
    # 测试获取对话历史
    print('测试获取对话历史...')
    response = requests.get('http://localhost:19098/ai/chat/history', headers={'X-User-Id': '1'})
    print(f'状态码: {response.status_code}')
    print(f'响应内容: {response.text}')
    
    # 测试保存对话历史
    print('\n测试保存对话历史...')
    test_data = {
        'user_id': 1,
        'session_id': 'test-session-123',
        'message': 'Hello, AI!',
        'response': 'Hello, User!',
        'model_name': 'test-model',
        'temperature': 0.7,
        'max_tokens': 1000
    }
    response = requests.post('http://localhost:19098/ai/chat/history', json=test_data, headers={'X-User-Id': '1'})
    print(f'状态码: {response.status_code}')
    print(f'响应内容: {response.text}')
    
    # 再次测试获取对话历史，确认数据已保存
    print('\n再次测试获取对话历史...')
    response = requests.get('http://localhost:19098/ai/chat/history', headers={'X-User-Id': '1'})
    print(f'状态码: {response.status_code}')
    print(f'响应内容: {response.text}')
    
except Exception as e:
    print(f'错误: {e}')