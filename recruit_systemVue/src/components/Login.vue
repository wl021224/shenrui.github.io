<template>
  <div id="app">
    <div class="login-container">
      <h2>登录</h2>
      
      <!-- 用户类型选择 -->
      <div class="user-type-selector">
        <button 
          class="type-btn" 
          :class="{ active: roleId === '1' }"
          @click="roleId = '1'"
          :disabled="isLoading"
        >
          <i class="fas fa-user"></i>
          求职者
        </button>
        <button 
          class="type-btn" 
          :class="{ active: roleId === '2' }"
          @click="roleId = '2'"
          :disabled="isLoading"
        >
          <i class="fas fa-building"></i>
          企业
        </button>
        <button 
          class="type-btn" 
          :class="{ active: roleId === '0' }"
          @click="roleId = '0'"
          :disabled="isLoading"
        >
          <i class="fas fa-user-shield"></i>
          管理员
        </button>
      </div>

      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="username">
            {{ usernameLabel }}:
          </label>
          <input 
            type="text" 
            id="username" 
            v-model="username" 
            required
            :disabled="isLoading"
            :placeholder="usernamePlaceholder"
          >
        </div>
        <div class="form-group">
          <label for="password">密码:</label>
          <input 
            type="password" 
            id="password" 
            v-model="password" 
            required
            :disabled="isLoading"
            placeholder="请输入密码"
          >
        </div>
        <div class="error-message" v-if="errorMsg">
          {{ errorMsg }}
        </div>
        <div class="button-group">
          <button 
            type="submit" 
            :disabled="isLoading"
          >
            {{ isLoading ? '登录中...' : '登录' }}
          </button>
        </div>
        <div class="links">
          <a href="#" @click.prevent="resetPassword" :class="{ disabled: isLoading }">忘记密码?</a>
          <a href="#" @click.prevent="goToRegister" :class="{ disabled: isLoading }">
            {{ roleId === '1' ? '个人注册' : roleId === '2' ? '企业注册' : '管理员注册' }}
          </a>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import axios from "axios";
import {userTokenStore} from '@/store/token';
import { ElMessage } from 'element-plus';

const router = useRouter();
const username = ref('');
const password = ref('');
const isLoading = ref(false);
const errorMsg = ref('');
const roleId = ref('1'); // 默认为个人用户，改为 '1'

// 添加计算属性获取对应的提示语
const usernamePlaceholder = computed(() => {
  switch(roleId.value) {
    case '1': return '请输入用户账号';
    case '2': return '请输入企业账号';
    case '0': return '请输入管理员账号';
    default: return '请输入账号';
  }
});

const usernameLabel = computed(() => {
  switch(roleId.value) {
    case '1': return '用户账号';
    case '2': return '企业账号';
    case '0': return '管理员账号';
    default: return '账号';
  }
});

async function handleLogin() {
  if (isLoading.value) return;
  
  errorMsg.value = '';
  isLoading.value = true;
  
  try {
    let loginPath = '';
    switch(roleId.value) {
      case '1':
        loginPath = '/api/user/login';
        break;
      case '2':
        loginPath = '/api/hr/login';
        break;
      case '0':
        loginPath = '/api/administrator/login';
        break;
    }

    // 设置请求头和配置
    const config = {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    };

    // 准备请求参数
    const params = new URLSearchParams();
    if (roleId.value === '0') {
      params.append('administratorname', username.value);
    } else {
      params.append('username', username.value);
    }
    params.append('password', password.value);

    // 发送请求时包含配置
    const response = await axios.post(loginPath, params, config);

    if (response.data.code === 1) {
      // 登录成功，保存token
      const token = response.data.data;
      console.log('登录成功，token:', token);

      // 解析 JWT 获取 userId
      const tokenParts = token.split('.');
      if (tokenParts.length === 3) {
        const payload = JSON.parse(atob(tokenParts[1])); // 解码负载部分
        const userId = payload.claims?.userId || payload.claims?.id; // 根据实际情况调整字段名
        console.log('解析到的 userId:', userId);

        // 保存token到store
        userTokenStore().setToken(token);
        
        // 设置全局请求头 - 不需要添加Bearer前缀，后端直接使用token值
        axios.defaults.headers.common['Authorization'] = token;
        
        // 保存其他信息到localStorage
        localStorage.setItem('token', token); // 显式存储到localStorage
        localStorage.setItem('username', username.value);
        localStorage.setItem('roleId', roleId.value);
        localStorage.setItem('userId', userId); // 存储 userId
        const avatarUrl = `https://api.dicebear.com/7.x/avataaars/svg?seed=${username.value}`;
        localStorage.setItem('avatar', avatarUrl);
        
        // 根据角色跳转
        switch(roleId.value) {
          case '1':
            router.push("/");
            break;
          case '2':
            router.push("/personalhr");
            break;
          case '0':
            router.push("/Admin");
            break;
        }
        
        ElMessage.success('登录成功');
      } else {
        throw new Error('无效的 JWT 格式');
      }
    } else {
      errorMsg.value = response.data.msg || '登录失败';
      ElMessage.error(errorMsg.value);
    }
  } catch (error) {
    console.error('错误：', error);
    if (error.response) {
      console.error('错误响应：', error.response.data);
      errorMsg.value = error.response.data.msg || '登录失败，服务器错误';
    } else {
      errorMsg.value = '登录失败，请检查网络连接';
    }
    ElMessage.error(errorMsg.value);
  } finally {
    isLoading.value = false;
  }
}

function resetPassword() {
  if (!isLoading.value) {
    router.push('/reset-password');
  }
}

function goToRegister() {
  if (!isLoading.value) {
    router.push({
      path: '/register',
      query: { type: roleId.value } // 传递用户类型到注册页面
    });
  }
}
</script>

<style scoped>
#app {
  font-family: 'Helvetica Neue', Arial, sans-serif;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(120deg, #a1c4fd 0%, #c2e9fb 100%);
  margin: 0;
  padding: 20px;
}

.login-container {
  width: 100%;
  max-width: 480px;
  margin: 20px;
  padding: 40px 30px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
}

h2 {
  color: #2c3e50;
  margin-bottom: 30px;
  font-size: 28px;
  font-weight: 600;
}

.form-group {
  margin-bottom: 25px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.form-group label {
  width: 100%;
  margin-bottom: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #666;
}

.form-group input {
  width: 100%;
  padding: 12px 15px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 16px;
  transition: all 0.3s ease;
}

.form-group input:focus {
  border-color: #4CAF50;
  outline: none;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
}

.button-group {
  margin: 30px 0 20px;
}

button {
  width: 100%;
  padding: 14px;
  background: linear-gradient(45deg, #4CAF50, #45a049);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 6px rgba(76, 175, 80, 0.1);
}

button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(76, 175, 80, 0.2);
}

button:active:not(:disabled) {
  transform: translateY(0);
}

button:disabled {
  background: linear-gradient(45deg, #cccccc, #bbbbbb);
  box-shadow: none;
}

.links {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
  padding: 0 5px;
}

.links a {
  color: #4CAF50;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.links a:hover:not(.disabled) {
  color: #45a049;
  text-decoration: none;
  transform: translateY(-1px);
}

.links a.disabled {
  color: #cccccc;
  pointer-events: none;
}

.error-message {
  color: #ff4444;
  margin: -15px 0 15px;
  font-size: 13px;
  font-weight: 500;
  padding: 0 5px;
}

input:disabled {
  background-color: #f8f8f8;
  border-color: #e0e0e0;
  color: #999;
}

@media (max-width: 480px) {
  .login-container {
    margin: 10px;
    padding: 30px 20px;
  }
  
  h2 {
    font-size: 24px;
  }
  
  .form-group input {
    padding: 10px 12px;
  }
}

/* 添加用户类型选择器样式 */
.user-type-selector {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
}

.type-btn {
  flex: 1;
  padding: 12px;
  background: #f5f5f5;
  color: #666;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.type-btn i {
  font-size: 16px;
}

.type-btn.active {
  background: #4CAF50;
  color: white;
  border-color: #4CAF50;
}

.type-btn:hover:not(:disabled):not(.active) {
  background: #e0e0e0;
}

.type-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 响应式调整 */
@media (max-width: 480px) {
  .type-btn {
    padding: 10px;
    font-size: 13px;
  }
  
  .type-btn i {
    font-size: 14px;
  }
}
</style>