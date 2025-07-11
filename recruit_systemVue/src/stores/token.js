// 简单的token管理模块
class TokenStore {
    constructor() {
        this.token = localStorage.getItem('token') || ''
        this.userInfo = null
    }

    setToken(token) {
        this.token = token
        localStorage.setItem('token', token)
    }

    clearToken() {
        this.token = ''
        localStorage.removeItem('token')
    }

    setUserInfo(userInfo) {
        this.userInfo = userInfo
    }

    get isLoggedIn() {
        return !!this.token
    }
}

// 创建单例实例
const tokenStoreInstance = new TokenStore()

// 模拟Pinia的useStore钩子
export const useTokenStore = () => tokenStoreInstance 