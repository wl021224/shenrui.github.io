<template>
  <nav class="navbar">
    <div class="left-section">
      <img src="../images/logo.png" alt="Logo" class="logo">
      <router-link to="/" class="brand">大学生就业能力评价与职位推荐系统</router-link>
    </div>
    
    <div class="center-section">
      <router-link 
        v-for="item in navItems" 
        :key="item.path"
        :to="item.path"
        class="nav-item"
        :class="{ active: $route.path === item.path }"
      >
        {{ item.name }}
      </router-link>
    </div>

    <div class="right-section">
      <!-- 未登录显示登录注册按钮 -->
      <template v-if="!userToken">
        <router-link to="/login" class="login-btn">登录</router-link>
        <router-link to="/register" class="register-btn">注册</router-link>
      </template>
      
      <!-- 登录后显示用户信息 -->
      <template v-else>
        <el-dropdown trigger="click">
          <div class="user-info">
            <el-avatar 
              :size="32" 
              :src="avatarUrl"
            />
            <span class="username">{{ username }}</span>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="goToProfile">个人中心</el-dropdown-item>
              <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { userTokenStore } from '@/store/token'

const router = useRouter()
const store = userTokenStore()

// 导航项配置
const navItems = [
  { name: '首页', path: '/' },
  { name: '推荐', path: '/recommend' },
  { name: '能力评估', path: '/assessment' },
  { name: '聊天广场', path: '/chatsquare' },
];

const userToken = computed(() => store.token)
const username = ref('')
const avatarUrl = ref('')

// 添加初始化函数
onMounted(() => {
  // 检查 token 是否有效
  if (!store.token) {
    clearUserInfo()
  } else {
    username.value = localStorage.getItem('username')
    avatarUrl.value = localStorage.getItem('avatar') || 
      `https://api.dicebear.com/7.x/avataaars/svg?seed=${username.value}`
  }
})

// 添加清除用户信息的函数
const clearUserInfo = () => {
  localStorage.removeItem('username')
  localStorage.removeItem('avatar')
  username.value = ''
  avatarUrl.value = ''
}

const handleLogout = () => {
  try {
    store.removeToken()
    clearUserInfo()
    router.push('/login')
  } catch (error) {
    console.error('登出错误:', error)
  }
}
 // 判断导航项是否激活
const isActive = (path) => {
  const source = route.meta.source;
  if (source === 'jobDetail') {
    return path === '/' || path === '/recommend';
  }
  return route.path === path;
}

const goToProfile = () => {
  router.push('/profile');
};
</script>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 180px;
  height: 100px;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.left-section {
  display: flex;
  align-items: center;
  margin-left: 60px;
}

.logo {
  height: 48px;
  margin-right: 18px;
}

.brand {
  text-decoration: none;
  font-size: 24px;
  font-weight: bold;
  color: #00b96b;
}

.center-section {
  display: flex;
  gap: 50px;
  margin-left: 80px;
}

.nav-item {
  text-decoration: none;
  color: #333;
  font-size: 16px;
  padding: 8px 12px;
  border-radius: 4px;
  transition: all 0.3s;
}

.nav-item:hover, .nav-item.active {
  color: #00b96b;
  background-color: rgba(0, 185, 107, 0.1);
}

.right-section {
  display: flex;
  align-items: center;
  gap: 16px;
}

.login-btn, .register-btn {
  text-decoration: none;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 14px;
  transition: all 0.3s;
}

.login-btn {
  color: #333;
}

.register-btn {
  background-color: #00b96b;
  color: white;
}

.login-btn:hover {
  background-color: #f5f5f5;
}

.register-btn:hover {
  background-color: #00a65a;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.3s;
}

.user-info:hover {
  background-color: #f5f5f5;
}

.username {
  font-size: 14px;
  color: #333;
}

:deep(.el-dropdown-menu) {
  min-width: 100px;
}

:deep(.el-dropdown-menu__item) {
  text-align: center;
  color: #333;
}

:deep(.el-dropdown-menu__item:hover) {
  color: #00b96b;
  background-color: rgba(0, 185, 107, 0.1);
}

/* 添加响应式设计 */
@media (max-width: 1400px) {
  .navbar {
    padding: 0 120px;
  }
  
  .left-section {
    margin-left: 40px;
  }
  
  .center-section {
    gap: 30px;
    margin-left: 40px;
  }
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 20px;
  }
  
  .left-section {
    margin-left: 10px;
  }
  
  .center-section {
    gap: 20px;
    margin-left: 20px;
  }
}
</style>