import { defineStore } from 'pinia'
import axios from 'axios'
import { ElMessage } from 'element-plus'

export const useChatStore = defineStore('chat', {
  state: () => ({
    chats: {}, // 改用普通对象而不是Map
    messages: {}, // 存储各会话的消息
    activeChat: null, // 当前活动的聊天
    offlineMode: false // 关闭离线模式，使用后端API
  }),
  
  actions: {
    // 创建或获取聊天会话
    async createOrGetChat({ hrId, jobId, userId }) {
      try {
        // 生成唯一聊天ID (格式: userId_hrId)
        const chatId = `${userId}_${hrId}`
        
        if (!this.chats[chatId]) { // 使用对象检查属性
          // 调用后端API创建聊天会话
          const chatSession = new URLSearchParams()
          chatSession.append('userId', userId)
          chatSession.append('targetId', hrId)
          chatSession.append('lastMessage', '')
          
          // 添加/api前缀
          const response = await axios.post('/api/chatSession/addChatSession', chatSession)
          
          if (response.data.code === 1) {
            this.chats[chatId] = { // 使用对象赋值
              id: chatId,
              hrId,
              jobId,
              userId,
              lastMessage: null
            }
          } else {
            throw new Error(response.data.msg || '创建聊天失败')
          }
        }
        
        this.activeChat = chatId
        
        // 加载聊天消息
        await this.loadMessages(chatId)
        
        return chatId
      } catch (error) {
        console.error('创建聊天失败:', error)
        throw error
      }
    },
    
    // 加载聊天消息
    async loadMessages(chatId) {
      try {
        // 从chatId中提取userId和hrId
        const [userId, hrId] = chatId.split('_')
        
        // 调用API获取消息历史 - 添加/api前缀
        const response = await axios.get('/api/chatMessage/getChatMessage', {
          params: {
            senderId: userId,
            receiverId: hrId
          }
        })
        
        if (response.data.code === 1) {
          // 保存消息到本地
          this.messages[chatId] = response.data.data || []
          
          // 按时间排序
          if (this.messages[chatId].length > 0) {
            this.messages[chatId].sort((a, b) => 
              new Date(a.createTime) - new Date(b.createTime)
            )
          }
          
          return this.messages[chatId]
        } else {
          throw new Error(response.data.msg || '获取消息失败')
        }
      } catch (error) {
        console.error('加载消息失败:', error)
        return []
      }
    },
    
    // 保存消息
    async saveMessage(message) {
      try {
        const [userId, hrId] = this.activeChat.split('_')
        
        // 创建消息对象
        const chatMessage = new URLSearchParams()
        chatMessage.append('senderId', message.senderId)
        chatMessage.append('receiverId', message.receiveId || hrId)
        chatMessage.append('content', message.content)
        
        // 发送消息到后端 - 添加/api前缀
        const response = await axios.post('/api/chatMessage/addChatMessage', chatMessage)
        
        if (response.data.code === 1) {
          // 如果消息发送成功，更新本地消息列表
          if (!this.messages[this.activeChat]) {
            this.messages[this.activeChat] = []
          }
          
          // 添加时间戳等信息
          const savedMessage = {
            ...message,
            createTime: new Date().toISOString(),
            status: 'sent'
          }
          
          this.messages[this.activeChat].push(savedMessage)
          
          // 更新最近消息
          const chat = this.chats[this.activeChat] // 使用对象获取
          if (chat) {
            chat.lastMessage = message.content
          }
          
          return savedMessage
        } else {
          throw new Error(response.data.msg || '发送消息失败')
        }
      } catch (error) {
        console.error('发送消息失败:', error)
        throw error
      }
    },
    
    // 获取所有聊天会话
    async getAllChatSessions() {
      try {
        // 添加/api前缀
        const response = await axios.get('/api/chatSession/getAllChatSession')
        
        if (response.data.code === 1) {
          const sessions = response.data.data || []
          
          // 处理会话数据
          sessions.forEach(session => {
            const chatId = `${session.userId}_${session.targetId}`
            this.chats[chatId] = { // 使用对象赋值
              id: chatId,
              hrId: session.targetId,
              userId: session.userId,
              lastMessage: session.lastMessage,
              lastTime: session.lastTime
            }
          })
          
          return Object.values(this.chats) // 返回对象的值数组
        } else {
          throw new Error(response.data.msg || '获取聊天会话失败')
        }
      } catch (error) {
        console.error('获取聊天会话失败:', error)
        return []
      }
    }
  }
}) 