#!/bin/bash

echo "=== 测试AI历史记录隔离功能 ==="
echo

# 测试1：模拟用户1的请求
echo "1. 模拟用户1的请求："
# 这里需要替换为实际的token
token_user1="your_token_for_user_1"
curl -X GET "http://localhost:12580/docker-api/ai/chat/history?user_id=100" \
  -H "Authorization: Bearer $token_user1" \
  -H "Content-Type: application/json"

echo

# 测试2：模拟用户2的请求
echo "2. 模拟用户2的请求："
# 这里需要替换为实际的token
token_user2="your_token_for_user_2"
curl -X GET "http://localhost:12580/docker-api/ai/chat/history?user_id=1" \
  -H "Authorization: Bearer $token_user2" \
  -H "Content-Type: application/json"

echo

echo "=== 测试结束 ==="