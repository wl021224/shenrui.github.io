import { defineStore } from "pinia";

export const useHrStore = defineStore('hr', {
  state: () => ({
    hrInfo: {
      hrId: null,
      companyId: null,
      checking: 0,
      username: '',
      nickname: '',
    }
  }),

  actions: {
    updateHrInfo(info) {
      console.log('Updating HR store with:', info) // 调试日志
      
      // 确保数据类型正确
      const checking = info.checking != null ? Number(info.checking) : 0
      const companyId = info.companyId || null
      
      this.hrInfo = {
        ...this.hrInfo,
        ...info,
        checking,
        companyId
      }
      
      console.log('Updated store state:', this.hrInfo) // 调试日志
    },

    clearHrInfo() {
      this.hrInfo = {
        hrId: null,
        companyId: null,
        checking: 0,
        username: '',
        nickname: '',
      }
    }
  },

  persist: {
    enabled: true,
    strategies: [
      {
        key: 'hr_info',
        storage: localStorage,
        paths: ['hrInfo'] // 指定要持久化的路径
      }
    ]
  }
}) 