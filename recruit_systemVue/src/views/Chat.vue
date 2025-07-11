<template>
  <div class="chat-container">
    <!-- 左侧联系人列表 -->
    <div class="contact-list">
      <div class="contact-header">
        <h3>消息列表</h3>
      </div>
      <div 
        v-for="contact in contacts" 
        :key="contact.userId"
        :class="['contact-item', selectedContact?.userId === contact.userId ? 'active' : '']"
        @click="selectContact(contact)"
      >
        <div class="contact-avatar">
          <img :src="contact.avatar || '/default-avatar.png'" alt="avatar">
        </div>
        <div class="contact-info">
          <div class="contact-name">{{ contact.name }}</div>
          <div class="contact-role">{{ contact.role === 'hr' ? 'HR' : '求职者' }}</div>
          <div class="last-message">
            {{ contact.lastMessage || '暂无消息' }}
            <span v-if="contact.unreadCount" class="unread-badge">
              {{ contact.unreadCount }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧聊天窗口 -->
    <div class="chat-window" v-if="selectedContact">
      <div class="chat-header">
        <div class="contact-info">
          <h3>{{ selectedContact.name }}</h3>
          <span class="online-status" :class="{ online: selectedContact.online }">
            {{ selectedContact.online ? '在线' : '离线' }}
          </span>
        </div>
      </div>
      
      <div class="message-list" ref="messageList">
        <div 
          v-for="(message, index) in messages" 
          :key="index"
          :class="['message', message.senderId === currentUserId ? 'sent' : 'received']"
        >
          <div class="message-content">
            <template v-if="message.type === 'resume'">
              <div class="resume-message">
                <i class="el-icon-document"></i>
                <span>简历投递</span>
                <el-button size="small" @click="viewResume(message.resumeData)">
                  查看简历
                </el-button>
              </div>
            </template>
            <template v-else>
              {{ message.content }}
            </template>
          </div>
          <div class="message-time">{{ formatTime(message.timestamp) }}</div>
        </div>
      </div>

      <div class="message-input">
        <el-input
          v-model="messageContent"
          type="textarea"
          :rows="3"
          placeholder="输入消息..."
          @keyup.enter="sendMessage"
        />
        <div class="input-actions">
          <el-button type="primary" @click="sendMessage">发送</el-button>
        </div>
      </div>
    </div>

    <div v-else class="no-chat">
      <el-empty description="请选择联系人开始聊天" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { useChatStore } from '@/stores/chat'
import { userTokenStore } from '@/store/token'
import { ElMessage } from 'element-plus'
import * as chatApi from '@/api/chat'
import router from '@/router'

const chatStore = useChatStore()
const tokenStore = userTokenStore()
const ws = ref(null)
const messageList = ref(null)
const messageContent = ref('')
const selectedContact = ref(null)
const contacts = ref([])
const messages = ref([])

const currentUserId = computed(() => tokenStore.getUserInfo?.id)

// 连接WebSocket
const connectWebSocket = () => {
  const token = userTokenStore().getToken
  if (!token) {
    ElMessage.error('未登录或登录已过期')
    router.push('/login')
    return
  }

  const wsUrl = `ws://localhost:8088/ws?token=${token}`
  ws.value = new WebSocket(wsUrl)

  ws.value.onopen = () => {
    console.log('WebSocket连接成功')
    // 发送登录消息
    ws.value.send(JSON.stringify({
      type: 'login',
      userId: currentUserId.value
    }))
  }

  ws.value.onclose = (event) => {
    console.log('WebSocket连接关闭:', event)
    // 如果是因为token过期导致的关闭，跳转到登录页
    if (event.code === 1001) {
      const tokenStore = userTokenStore()
      tokenStore.clearToken()
      ElMessage.error('登录已过期，请重新登录')
      router.push('/login')
    } else {
      // 其他原因导致的断开，尝试重连
      setTimeout(() => {
        if (!ws.value || ws.value.readyState === WebSocket.CLOSED) {
          connectWebSocket()
        }
      }, 3000)
    }
  }

  ws.value.onerror = (error) => {
    console.error('WebSocket错误:', error)
    ElMessage.error('聊天连接失败，请刷新页面重试')
  }

  ws.value.onmessage = (event) => {
    const data = JSON.parse(event.data)
    if (data.messageType === 'chat') {
      messages.value.push({
        content: data.content,
        senderId: data.senderId,
        receiverId: data.receiverId,
        timestamp: new Date()
      })
      scrollToBottom()
    }
  }
}

// 加载联系人列表
const loadContacts = async () => {
  try {
    const res = await chatApi.getAllChatSession()
    contacts.value = res.data
  } catch (error) {
    console.error('加载联系人失败:', error)
  }
}

// 选择联系人
const selectContact = async (contact) => {
  selectedContact.value = contact
  messages.value = []
  
  try {
    const res = await chatApi.getChatMessage(currentUserId.value, contact.userId)
    messages.value = res.data
    scrollToBottom()
  } catch (error) {
    console.error('加载消息失败:', error)
  }
}

// 发送消息
const sendMessage = async () => {
  if (!messageContent.value.trim()) return
  
  const message = {
    content: messageContent.value.trim(),
    senderId: currentUserId.value,
    receiverId: selectedContact.value.userId,
    createTime: new Date().toISOString()
  }

  try {
    await chatApi.addChatMessage(message)
    messages.value.push(message)
    messageContent.value = ''
    scrollToBottom()
    
    // 通过WebSocket发送消息
    if (ws.value?.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify({
        messageType: 'chat',
        content: message.content,
        senderId: message.senderId.toString(),
        receiverId: message.receiverId.toString()
      }))
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送消息失败')
  }
}

// 滚动到底部
const scrollToBottom = () => {
  setTimeout(() => {
    if (messageList.value) {
      messageList.value.scrollTop = messageList.value.scrollHeight
    }
  }, 50)
}

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return `${date.getHours()}:${date.getMinutes()}`
}

onMounted(() => {
  loadContacts()
  connectWebSocket()
})

onUnmounted(() => {
  if (ws.value) {
    ws.value.close()
  }
})
</script>

<style scoped>
.chat-container {
  display: flex;
  height: 100vh;
  background: #f0f2f5;
}

.contact-list {
  width: 300px;
  background: white;
  border-right: 1px solid #e8e8e8;
  overflow-y: auto;
}

.contact-header {
  padding: 20px;
  border-bottom: 1px solid #e8e8e8;
}

.contact-item {
  display: flex;
  padding: 15px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.contact-item:hover {
  background: #f5f5f5;
}

.contact-item.active {
  background: #e6f7ff;
}

.contact-avatar img {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  margin-right: 12px;
}

.contact-info {
  flex: 1;
}

.contact-name {
  font-weight: 500;
  margin-bottom: 4px;
}

.contact-role {
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.last-message {
  font-size: 13px;
  color: #999;
  display: flex;
  justify-content: space-between;
}

.unread-badge {
  background: #ff4d4f;
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
}

.chat-window {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chat-header {
  padding: 20px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.online-status {
  font-size: 12px;
  color: #999;
  margin-left: 8px;
}

.online-status.online {
  color: #52c41a;
}

.message-list {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #f5f5f5;
}

.message {
  margin-bottom: 20px;
  max-width: 70%;
}

.message.sent {
  margin-left: auto;
}

.message-content {
  padding: 12px 16px;
  border-radius: 8px;
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.message.sent .message-content {
  background: #95de64;
  color: white;
}

.message-time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
  text-align: right;
}

.message-input {
  padding: 20px;
  background: white;
  border-top: 1px solid #e8e8e8;
}

.input-actions {
  margin-top: 12px;
  text-align: right;
}

.resume-message {
  display: flex;
  align-items: center;
  gap: 8px;
}

.no-chat {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
}
</style> 