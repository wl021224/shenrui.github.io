<template>
  <div class="chat-dialog">
    <!-- 对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="与HR沟通"
      width="600px"
      :before-close="handleClose"
    >
      <!-- 聊天消息区域 -->
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="loading" class="loading-messages">
          <el-skeleton :rows="3" animated />
        </div>
        
        <template v-else-if="messages.length > 0">
          <div
            v-for="(msg, index) in messages"
            :key="index"
            :class="['message-item', isSelfMessage(msg) ? 'my-message' : 'hr-message']"
          >
            <div class="message-content">
              {{ msg.content }}
              <div class="message-time">{{ formatTime(msg.createTime || msg.timestamp) }}</div>
            </div>
          </div>
        </template>
        
        <div v-else class="no-messages">
          <p>暂无消息，发送一条消息开始对话吧！</p>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input">
        <div class="input-wrapper">
          <el-input
            v-model="inputMessage"
            placeholder="输入消息..."
            @keyup.enter="sendMessage"
          />
          <el-button 
            type="primary" 
            @click="sendMessage"
            :disabled="!inputMessage.trim()"
          >
            发送
          </el-button>
        </div>
        
        <!-- 文件上传 -->
        <el-upload
          class="resume-upload"
          action="/api/upload"
          :show-file-list="false"
          :before-upload="beforeUpload"
          :on-success="handleUploadSuccess"
          :on-error="handleUploadError"
        >
          <el-button type="primary">
            发送简历
          </el-button>
        </el-upload>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useChatStore } from '@/stores/chat'
import { userTokenStore } from '@/store/token'

export default {
  name: 'ChatDialog',
  
  props: {
    hrId: {
      type: String,
      required: true
    },
    jobId: {
      type: String,
      required: true
    },
    visible: {
      type: Boolean,
      default: false
    }
  },

  emits: ['update:visible', 'close'],

  setup(props, { emit }) {
    const dialogVisible = ref(false)
    const inputMessage = ref('')
    const messagesContainer = ref(null)
    const loading = ref(false)
    
    const chatStore = useChatStore()
    const tokenStore = userTokenStore()
    
    // 获取当前用户ID
    const userId = computed(() => {
      console.log('TokenStore in ChatDialog:', tokenStore)
      const id = tokenStore.getUserInfo?.id || tokenStore.userInfo?.id
      console.log('User ID in ChatDialog:', id)
      return id
    })
    
    // 从store获取消息
    const messages = computed(() => {
      const chatId = `${userId.value}_${props.hrId}`
      return chatStore.messages[chatId] || []
    })
    
    // 判断消息是否为自己发送的
    const isSelfMessage = (msg) => {
      return msg.senderId.toString() === userId.value.toString()
    }

    // 加载聊天消息
    const loadMessages = async () => {
      try {
        loading.value = true
        
        if (!userId.value) {
          ElMessage.warning('无法获取用户信息，请重新登录')
          loading.value = false
          return
        }
        
        // 创建或获取聊天会话
        await chatStore.createOrGetChat({
          hrId: props.hrId,
          jobId: props.jobId,
          userId: userId.value // 使用计算属性
        })
        
        loading.value = false
        scrollToBottom()
      } catch (error) {
        console.error('加载消息失败:', error)
        loading.value = false
        ElMessage.error('加载聊天记录失败')
      }
    }
    
    // 发送消息
    const sendMessage = async () => {
      if (!inputMessage.value.trim()) return
      
      if (!userId.value) {
        ElMessage.warning('无法获取用户信息，请重新登录')
        return
      }
      
      const message = {
        content: inputMessage.value,
        senderId: userId.value, // 使用计算属性
        receiverId: props.hrId,
        timestamp: new Date().getTime(),
        status: 'sending'
      }
      
      inputMessage.value = ''
      scrollToBottom()
      
      try {
        await chatStore.saveMessage(message)
      } catch (error) {
        console.error('发送消息失败:', error)
        ElMessage.error('发送消息失败')
      }
    }
    
    // 滚动到底部
    const scrollToBottom = () => {
      nextTick(() => {
        if (messagesContainer.value) {
          messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
        }
      })
    }
    
    // 文件上传前检查
    const beforeUpload = (file) => {
      const isValidType = file.type === 'application/pdf' || file.name.endsWith('.doc') || file.name.endsWith('.docx')
      const isLt10M = file.size / 1024 / 1024 < 10
      
      if (!isValidType) {
        ElMessage.error('请上传PDF或Word格式的简历')
      }
      
      if (!isLt10M) {
        ElMessage.error('文件大小不能超过10MB!')
      }
      
      return isValidType && isLt10M
    }
    
    // 上传成功处理
    const handleUploadSuccess = (response) => {
      if (response.code === 1) {
        // 发送简历消息
        const message = {
          content: `[简历] ${response.data.filename || '我的简历'}`,
          senderId: userId.value,
          receiverId: props.hrId,
          fileUrl: response.data.url,
          messageType: 'file'
        }
        
        chatStore.saveMessage(message)
        ElMessage.success('简历发送成功')
      } else {
        ElMessage.error(response.msg || '上传失败')
      }
    }
    
    // 上传失败处理
    const handleUploadError = () => {
      ElMessage.error('上传失败，请重试')
    }
    
    // 格式化时间
    const formatTime = (timestamp) => {
      if (!timestamp) return ''
      
      const date = new Date(timestamp)
      return date.toLocaleString()
    }

    // 监听visible属性变化
    watch(() => props.visible, (newVal) => {
      dialogVisible.value = newVal
      if (newVal) {
        loadMessages()
      }
    })

    // 修改handleClose方法
    const handleClose = () => {
      emit('update:visible', false)
      emit('close')
    }

    onMounted(() => {
      if (dialogVisible.value) {
        loadMessages()
      }
    })

    return {
      dialogVisible,
      inputMessage,
      messagesContainer,
      messages,
      loading,
      userId, // 暴露计算属性
      sendMessage,
      beforeUpload,
      handleUploadSuccess,
      handleUploadError,
      handleClose,
      formatTime,
      isSelfMessage,
      scrollToBottom
    }
  }
}
</script>

<style scoped>
.chat-messages {
  height: 400px;
  overflow-y: auto;
  padding: 20px;
  background: #f7f7f7;
  border-radius: 8px;
  margin-bottom: 20px;
}

.loading-messages {
  padding: 20px;
}

.no-messages {
  text-align: center;
  color: #999;
  padding: 40px 0;
}

.message-item {
  margin: 10px 0;
  display: flex;
}

.my-message {
  justify-content: flex-end;
}

.hr-message {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  word-break: break-word;
}

.my-message .message-content {
  background: #409EFF;
  color: white;
}

.message-time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
  text-align: right;
}

.my-message .message-time {
  color: rgba(255, 255, 255, 0.8);
}

.chat-input {
  display: flex;
  gap: 10px;
  align-items: center;
}

.input-wrapper {
  flex: 1;
  display: flex;
  gap: 10px;
}

.file-message {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-message a {
  color: inherit;
  text-decoration: none;
}

.resume-upload {
  margin-left: 10px;
}
</style> 