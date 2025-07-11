import { defineStore } from 'pinia'

export const useHrStore = defineStore('hr', {
  state: () => ({
    hrInfo: {
      hrId: null,
      companyId: null,
      checking: 0
    }
  }),
  
  actions: {
    updateHrInfo(info) {
      this.hrInfo = info
    },
    
    updateChecking(checking) {
      this.hrInfo.checking = checking
    }
  }
}) 