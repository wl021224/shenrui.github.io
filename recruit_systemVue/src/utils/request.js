import axios from 'axios'
import { ElMessage } from 'element-plus'
import { userTokenStore } from '@/store/token'
import router from '@/router'

// 创建 axios 实例
const request = axios.create({
  baseURL: '/api', // 基础URL
  timeout: 5000,    // 请求超时时间
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  },
  withCredentials: true // 允许携带cookie
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    const tokenStore = userTokenStore()
    const token = tokenStore.getToken
    
    if (token) {
      // token已包含Bearer前缀
      config.headers.Authorization = token
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response?.status === 401) {
      const tokenStore = userTokenStore()
      tokenStore.clearToken()
      router.push('/login')
    }
    const message = error.response?.data?.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default request 