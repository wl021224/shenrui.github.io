import { defineStore } from 'pinia'

export const useChatStore = defineStore('chat', {
  state: () => ({
    chats: new Map(), // 存储聊天会话
  }),

  actions: {
    createOrGetChat(hrId) {
      if (!this.chats.has(hrId)) {
        this.chats.set(hrId, {
          hrId,
          messages: []
        })
      }
      return this.chats.get(hrId)
    }
  }
}) 