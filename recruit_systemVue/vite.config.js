import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [
    vue(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '127.0.0.1',
    port: 5173,
    proxy: {
      // Java 后端 (默认)
      '/api': {
        target: 'http://localhost:8088',  // Java 服务地址
        changeOrigin: true,
        rewrite: path => path.replace(/^\/api/, '') // 去掉 /api 前缀
      },
      // Python 能力评估后端
      '/py-api': {
        target: 'http://127.0.0.1:5000',  // Python 服务地址
        changeOrigin: true,
        rewrite: path => path.replace(/^\/py-api/, '') // 去掉 /py-api 前缀
      },
      // Python 职位推荐后端
      '/pY-api': {
        target: 'http://127.0.0.1:5001',  // Python 服务地址
        changeOrigin: true,
        rewrite: path => path.replace(/^\/pY-api/, '') // 去掉 /py-apiR 前缀
      }
    }
  }
})
