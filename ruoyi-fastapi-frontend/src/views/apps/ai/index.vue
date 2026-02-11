<template>
  <div class="ai-chat-container">
    <el-card class="chat-card">
      <template #header>
        <div class="chat-header">
          <el-tag type="success">{{ modelInfo.model_name || 'DeepSeek' }}</el-tag>
          <div class="header-actions">
            <el-button type="primary" @click="showSettings = true">
              <el-icon><Setting /></el-icon> 模型设置
            </el-button>
            <el-button @click="clearChat">
              <el-icon><Delete /></el-icon> 清空对话
            </el-button>
          </div>
        </div>
      </template>

      <div class="chat-content" ref="chatContentRef">
        <div v-if="messages.length === 0" class="empty-state">
          <el-icon class="empty-icon"><ChatDotRound /></el-icon>
          <p>您好！我是AI助手，有什么可以帮助您的？</p>
          <div class="quick-prompts">
            <el-tag
              v-for="(prompt, index) in quickPrompts"
              :key="index"
              class="prompt-tag"
              @click="sendQuickPrompt(prompt)"
            >
              {{ prompt }}
            </el-tag>
          </div>
        </div>

        <div v-else class="message-list">
          <div
            v-for="(msg, index) in messages"
            :key="index"
            :class="['message-item', msg.role === 'user' ? 'user-message' : 'ai-message']"
          >
            <div class="message-avatar">
              <el-avatar :style="{ backgroundColor: msg.role === 'user' ? '#409EFF' : '#67C23A' }">
                <el-icon v-if="msg.role === 'user'"><User /></el-icon>
                <el-icon v-else><ChatDotRound /></el-icon>
              </el-avatar>
            </div>
            <div class="message-content">
              <div class="message-text" v-html="formatMessage(msg.content)"></div>
              <div class="message-time">{{ msg.time }}</div>
            </div>
          </div>

          <div v-if="loading" class="message-item ai-message">
            <div class="message-avatar">
              <el-avatar style="backgroundColor: #67C23A">
                <el-icon><ChatDotRound /></el-icon>
              </el-avatar>
            </div>
            <div class="message-content">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input-area">
        <el-input
          v-model="userInput"
          type="textarea"
          placeholder="请输入您的问题..."
          :rows="3"
          :maxlength="2000"
          show-word-limit
          @keydown.enter.exact="handleEnter"
        />
        <div class="input-actions">
          <el-switch
            v-model="useStream"
            active-text="流式"
            inactive-text="普通"
          />
          <el-button type="primary" :loading="loading" :disabled="!userInput.trim()" @click="sendMessage">
            <el-icon><Position /></el-icon> 发送
          </el-button>
        </div>
      </div>
    </el-card>

    <el-dialog v-model="showSettings" title="模型设置" width="500px">
      <el-form :model="settingsForm" :label-width="100">
        <el-form-item label="模型名称">
          <el-select v-model="settingsForm.model_name" placeholder="选择模型">
            <el-option label="Qwen-Turbo" value="qwen-turbo" />
            <el-option label="Qwen-Plus" value="qwen-plus" />
            <el-option label="Qwen-Max" value="qwen-max" />
            <el-option label="DeepSeek-V3.2" value="deepseek-v3.2" />
          </el-select>
        </el-form-item>
        <el-form-item label="温度参数">
          <el-slider
            v-model="settingsForm.temperature"
            :min="0"
            :max="2"
            :step="0.1"
            :marks="{ 0: '0', 1: '1', 2: '2' }"
          />
        </el-form-item>
        <el-form-item label="最大Token">
          <el-input-number v-model="settingsForm.max_tokens" :min="1" :max="8192" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showSettings = false">取消</el-button>
          <el-button type="primary" @click="saveSettings">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { Setting, ChatDotRound, User, Delete, Position } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getToken } from '@/utils/auth'
import request from '@/utils/request'
import { AI_BASE_URL, chat, streamChat as streamChatApi, getChatHistory, saveChatHistory, deleteChatHistory } from '@/api/apps/ai'

const messages = ref([])
const userInput = ref('')
const loading = ref(false)
const useStream = ref(true)
const showSettings = ref(false)
const chatContentRef = ref(null)

const quickPrompts = ['帮我写一段Python代码', '解释一下什么是微服务', '推荐几本好书', '今天天气怎么样']
const modelInfo = ref({ model_name: '', api_status: 'disconnected' })
const settingsForm = ref({
  model_name: 'deepseek-v3.2',
  temperature: 0.7,
  max_tokens: 2000
})
const chatHistory = ref([])

onMounted(() => {
  loadSettings()
  loadModelInfo()
  loadChatHistory()
})

// 加载对话历史
async function loadChatHistory() {
  try {
    const res = await getChatHistory()
    if (res.code === 200 && res.data?.history) {
      // 转换为前端需要的消息格式
      const history = res.data.history
      messages.value = []
      chatHistory.value = []
      
      for (let i = 0; i < history.length; i++) {
        const msg = history[i]
        messages.value.push({
          role: msg.role,
          content: msg.content,
          time: formatTime(new Date()) // 使用当前时间作为临时时间
        })
        chatHistory.value.push(msg)
      }
      
      if (messages.value.length > 0) {
        nextTick(() => {
          scrollToBottom()
        })
      }
    }
  } catch (error) {
    console.error('加载对话历史失败:', error)
  }
}

function loadSettings() {
  const saved = localStorage.getItem('ai_settings')
  if (saved) {
    try {
      settingsForm.value = JSON.parse(saved)
    } catch (e) {
      console.error('加载设置失败:', e)
    }
  }
}

async function loadModelInfo() {
  try {
    const res = await request({
      url: `${AI_BASE_URL}/ai/info`,
      method: 'get'
    })
    modelInfo.value = res.data || {}
    if (res.data?.model_name) {
      settingsForm.value.model_name = res.data.model_name
    }
  } catch (error) {
    console.error('获取模型信息失败:', error)
  }
}

function handleEnter(e) {
  if (e.shiftKey) return
  e.preventDefault()
  sendMessage()
}

async function sendMessage() {
  if (!userInput.value.trim() || loading.value) return

  const userMessage = {
    role: 'user',
    content: userInput.value.trim(),
    time: formatTime(new Date())
  }

  messages.value.push(userMessage)
  chatHistory.value.push({ role: 'user', content: userMessage.content })

  userInput.value = ''
  loading.value = true
  scrollToBottom()

  try {
    if (useStream.value) {
      loading.value = false
      await handleStreamChat()
    } else {
      await normalChat()
    }
  } catch (error) {
    ElMessage.error(error.message || 'AI响应失败，请稍后重试')
    messages.value.push({
      role: 'ai',
      content: '抱歉，我遇到了一些问题，请稍后重试。',
      time: formatTime(new Date())
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

async function normalChat() {
  const userMessage = messages.value[messages.value.length - 1]
  
  try {
    const res = await chat({
      message: userMessage.content,
      history: chatHistory.value.slice(0, -1),
      model_name: settingsForm.value.model_name,
      temperature: settingsForm.value.temperature,
      max_tokens: settingsForm.value.max_tokens
    })

    const aiMessage = {
      role: 'ai',
      content: res.data?.response || '抱歉，我没有理解您的问题。',
      time: formatTime(new Date())
    }

    messages.value.push(aiMessage)
    chatHistory.value.push({ role: 'assistant', content: aiMessage.content })
    
    // 保存对话历史到后端
    await saveChatHistoryToBackend(userMessage.content, aiMessage.content)
  } catch (error) {
    console.error('普通聊天请求失败:', error)
    throw error
  }
}

// 保存对话历史到后端
async function saveChatHistoryToBackend(userMessage, aiResponse) {
  try {
    await saveChatHistory({
      message: userMessage,
      response: aiResponse,
      model_name: settingsForm.value.model_name,
      temperature: settingsForm.value.temperature,
      max_tokens: settingsForm.value.max_tokens
    })
  } catch (error) {
    console.error('保存对话历史失败:', error)
    // 保存失败不影响用户体验，仅记录日志
  }
}

async function handleStreamChat() {
  const userMessage = messages.value[messages.value.length - 1]
  
  try {
    // 使用streamChat API函数，注意这是一个流式请求
    const response = await streamChatApi({
      message: userMessage.content,
      history: chatHistory.value.slice(0, -1),
      model_name: settingsForm.value.model_name,
      temperature: settingsForm.value.temperature,
      max_tokens: settingsForm.value.max_tokens
    })

    // 调试：检查response对象结构
    console.log('Response object:', response)
    console.log('Response config:', response.config)
    console.log('Response data:', response.data)
    console.log('Response body:', response.body)
    
    // 尝试获取流的各种可能方式
    let reader;
    if (response.data && typeof response.data.getReader === 'function') {
      // Node.js环境或特定配置
      reader = response.data.getReader();
      console.log('使用response.data.getReader()')
    } else if (response.body && typeof response.body.getReader === 'function') {
      // 现代浏览器环境
      reader = response.body.getReader();
      console.log('使用response.body.getReader()')
    } else if (response.data && response.data instanceof Blob) {
      // 处理Axios可能返回的Blob对象
      if (typeof response.data.stream === 'function') {
        reader = response.data.stream().getReader();
        console.log('使用response.data.stream().getReader() (Blob转换)')
      } else {
        console.error('Blob对象没有stream()方法:', response.data);
        throw new Error('无法获取流读取器：Blob对象不支持stream()方法');
      }
    } else if (response.data && typeof response.data === 'object') {
      // 尝试查找可能的流属性
      const streamProps = ['stream', 'readableStream', 'body'];
      for (const prop of streamProps) {
        if (response.data[prop] && typeof response.data[prop].getReader === 'function') {
          reader = response.data[prop].getReader();
          console.log(`使用response.data.${prop}.getReader()`);
          break;
        }
      }
      if (!reader) {
        console.error('无法获取流读取器，检查到的响应数据结构:', response.data);
        throw new Error('无法获取流读取器：未找到有效的ReadableStream');
      }
    } else if (response.data && typeof response.data === 'string') {
      // 处理字符串类型的SSE响应
      console.log('响应数据为字符串，直接解析SSE格式');
      // 将字符串按行分割并模拟流处理
      const sseLines = response.data.split('\n');
      let lineIndex = 0;
      // 创建模拟的ReadableStream
      const stream = new ReadableStream({
        pull(controller) {
          if (lineIndex < sseLines.length) {
            controller.enqueue(new TextEncoder().encode(sseLines[lineIndex] + '\n'));
            lineIndex++;
          } else {
            controller.close();
          }
        }
      });
      reader = stream.getReader();
      console.log('使用字符串模拟流处理');
    } else {
      console.error('无法获取流读取器，响应数据类型:', typeof response.data, '，数据内容:', response.data);
      throw new Error('无法获取流读取器：响应数据不是有效的流对象');
    }
    const decoder = new TextDecoder()

    const aiMessage = {
      role: 'ai',
      content: '',
      time: formatTime(new Date())
    }
    messages.value.push(aiMessage)

    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const lines = decoder.decode(value).split('\n')
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') continue
            try {
              const parsed = JSON.parse(data)
              const content = parsed.choices?.[0]?.delta?.content || ''
              if (content) {
                messages.value[messages.value.length - 1].content += content
                scrollToBottom()
              }
            } catch (e) {
            }
          }
        }
      }
    } finally {
      const finalAiMessage = messages.value[messages.value.length - 1]
      chatHistory.value.push({ role: 'assistant', content: finalAiMessage.content })
      loading.value = false
      
      // 保存对话历史到后端
      await saveChatHistoryToBackend(userMessage.content, finalAiMessage.content)
    }
  } catch (error) {
    console.error('流式聊天请求失败:', error)
    throw error
  }
}

function sendQuickPrompt(prompt) {
  userInput.value = prompt
  sendMessage()
}

async function clearChat() {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有对话记录吗？',
      '确认清空',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 调用后端接口删除对话历史
    await deleteChatHistory()
    
    // 清空本地对话记录
    messages.value = []
    chatHistory.value = []
    
    ElMessage.success('对话已清空')
  } catch (error) {
    // 如果是用户取消，则不处理
    if (error !== 'cancel') {
      console.error('清空对话失败:', error)
      ElMessage.error('清空对话失败，请稍后重试')
    }
  }
}

function saveSettings() {
  localStorage.setItem('ai_settings', JSON.stringify(settingsForm.value))
  showSettings.value = false
  ElMessage.success('设置已保存')
}

function formatMessage(content) {
  return content
    .replace(/```(\w*)\n([\s\S]*?)```/g, '<pre><code class="language-$1">$2</code></pre>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br>')
}

function formatTime(date) {
  return date.toLocaleString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContentRef.value) {
      chatContentRef.value.scrollTop = chatContentRef.value.scrollHeight
    }
  })
}
</script>

<style scoped lang="scss">
.ai-chat-container {
  height: 100%;
  padding: 20px;
}

.chat-card {
  height: calc(100vh - 140px);
  display: flex;
  flex-direction: column;

  :deep(.el-card__body) {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    padding: 0;
  }
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;

  .header-actions {
    display: flex;
    gap: 10px;
  }
}

.chat-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f5f5;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #999;

  .empty-icon {
    font-size: 80px;
    margin-bottom: 20px;
    color: #409EFF;
  }

  .quick-prompts {
    margin-top: 30px;

    .el-tag {
      margin: 5px;
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        transform: scale(1.05);
        color: #409EFF;
        border-color: #409EFF;
      }
    }
  }
}

.message-list {
  .message-item {
    display: flex;
    margin-bottom: 20px;

    &.user-message {
      flex-direction: row-reverse;

      .message-content {
        align-items: flex-end;

        .message-text {
          background: #409EFF;
          color: #fff;
          border-radius: 8px 8px 0 8px;
        }
      }
    }

    &.ai-message {
      .message-content {
        align-items: flex-start;

        .message-text {
          background: #fff;
          border-radius: 8px 8px 8px 0;
        }
      }
    }
  }

  .message-avatar {
    flex-shrink: 0;
    margin: 0 10px;
  }

  .message-content {
    display: flex;
    flex-direction: column;
    max-width: 70%;
  }

  .message-text {
    padding: 12px 16px;
    line-height: 1.6;
    white-space: pre-wrap;
    word-break: break-word;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    :deep(pre) {
      background: #282c34;
      padding: 12px;
      border-radius: 4px;
      overflow-x: auto;

      code {
        color: #abb2bf;
        font-family: 'Fira Code', monospace;
      }
    }

    :deep(code) {
      background: rgba(0, 0, 0, 0.06);
      padding: 2px 6px;
      border-radius: 3px;
      font-family: 'Fira Code', monospace;
    }
  }

  .message-time {
    margin-top: 4px;
    font-size: 12px;
    color: #999;
  }
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;

  span {
    width: 8px;
    height: 8px;
    background: #999;
    border-radius: 50%;
    animation: typing 1.4s infinite ease-in-out;

    &:nth-child(1) {
      animation-delay: 0s;
    }

    &:nth-child(2) {
      animation-delay: 0.2s;
    }

    &:nth-child(3) {
      animation-delay: 0.4s;
    }
  }
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }

  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

.chat-input-area {
  padding: 16px 20px;
  background: #fff;
  border-top: 1px solid #e8e8e8;

  .el-textarea {
    :deep(.el-textarea__inner) {
      resize: none;
    }
  }

  .input-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 12px;
  }
}
</style>
