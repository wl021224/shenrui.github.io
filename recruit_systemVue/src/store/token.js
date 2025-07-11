import { defineStore } from 'pinia'

export const userTokenStore = defineStore('token', {
  state: () => ({
    token: null
  }),
  
  actions: {
    setToken(token) {
      this.token = token
    },
    
    removeToken() {
      this.token = null
    },
    
    getToken() {
      if (!this.token) {
        this.token = localStorage.getItem('token')
      }
      return this.token
    }
  }

},
{  presist:true}
)

