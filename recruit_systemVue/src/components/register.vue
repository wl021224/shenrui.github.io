<template>
  <div id="app">
    <div class="register-container">
      <div class="register-header">
        <h2>创建新账号</h2>
        <p class="subtitle">请填写以下信息完成注册</p>
      </div>
      
      <form @submit.prevent="submit" class="register-form">
        <div class="form-group">
          <label for="username">
            <i class="fas fa-user"></i>
            用户名
          </label>
          <input 
            type="text" 
            id="username" 
            v-model="user.username" 
            :class="{ 'error-input': errors.username }"
            placeholder="请输入用户名"
            required
          >
          <span v-if="errors.username" class="error">{{ errors.username }}</span>
        </div>

        <div class="form-group">
          <label for="password">
            <i class="fas fa-lock"></i>
            密码
          </label>
          <div class="password-input">
            <input 
              :type="showPassword ? 'text' : 'password'"
              id="password" 
              v-model="user.password" 
              :class="{ 'error-input': errors.password }"
              placeholder="请输入密码"
              required
            >
            <i 
              :class="['fas', showPassword ? 'fa-eye-slash' : 'fa-eye', 'toggle-password']"
              @click="showPassword = !showPassword"
            ></i>
          </div>
          <span v-if="errors.password" class="error">{{ errors.password }}</span>
          <div class="password-strength" v-if="user.password">
            <div class="strength-bar">
              <div :class="['strength-level', passwordStrength]"></div>
            </div>
            <span class="strength-text">密码强度: {{ strengthText }}</span>
          </div>
        </div>

        <div class="form-group">
          <label for="email">
            <i class="fas fa-envelope"></i>
            邮箱
          </label>
          <input 
            type="email" 
            id="email" 
            v-model="user.email" 
            :class="{ 'error-input': errors.email }"
            placeholder="请输入邮箱地址"
            required
          >
          <span v-if="errors.email" class="error">{{ errors.email }}</span>
        </div>

        <div class="form-group radio-group">
          <label>
            <i class="fas fa-venus-mars"></i>
            性别
          </label>
          <div class="radio-options">
            <label class="radio-label">
              <input type="radio" value="1" v-model="user.gender">
              <span class="radio-text">男</span>
            </label>
            <label class="radio-label">
              <input type="radio" value="0" v-model="user.gender">
              <span class="radio-text">女</span>
            </label>
          </div>
          <span v-if="errors.gender" class="error">{{ errors.gender }}</span>
        </div>

        <div class="form-group radio-group">
          <label>
            <i class="fas fa-user-tag"></i>
            用户类型
          </label>
          <div class="radio-options">
            <label class="radio-label">
              <input type="radio" value="1" v-model="user.roleId">
              <span class="radio-text">求职者</span>
            </label>
            <label class="radio-label">
              <input type="radio" value="2" v-model="user.roleId">
              <span class="radio-text">招聘者</span>
            </label>
          </div>
          <span v-if="errors.roleId" class="error">{{ errors.roleId }}</span>
        </div>

        <div class="form-group">
          <label for="phone">
            <i class="fas fa-phone"></i>
            手机号
          </label>
          <input 
            type="tel" 
            id="phone" 
            v-model="user.phone" 
            :class="{ 'error-input': errors.phone }"
            placeholder="请输入手机号"
            required
          >
          <span v-if="errors.phone" class="error">{{ errors.phone }}</span>
        </div>

        <div class="form-group checkbox-group">
          <label class="checkbox-label">
            <input type="checkbox" v-model="user.agree">
            <span class="checkbox-text">
              我已阅读并同意
              <a href="#" @click.prevent="showTerms">用户协议</a>
              和
              <a href="#" @click.prevent="showPrivacy">隐私政策</a>
            </span>
          </label>
          <span v-if="errors.agree" class="error">{{ errors.agree }}</span>
        </div>

        <button type="submit" :disabled="isSubmitting">
          {{ isSubmitting ? '注册中...' : '立即注册' }}
        </button>
      </form>

      <div class="form-footer">
        <router-link to="/login" class="login-link">
          已有账号？立即登录
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios'
import { userTokenStore } from '@/store/token'  // 确保路径正确
import { ElMessage } from 'element-plus';

interface User {
  username: string;
  password: string;
  email: string;
  gender: string | number;
  phone: string;
  agree: boolean;
  roleId: string | number;
}

const user = reactive<User>({
  username: '',
  password: '',
  email: '',
  gender: '',
  phone: '',
  agree: false,
  roleId: '',
});

const errors = ref<{ [key: string]: string }>({});

const router = useRouter();

const showPassword = ref(false);
const isSubmitting = ref(false);

// 密码强度计算
const passwordStrength = computed(() => {
  const password = user.password;
  if (!password) return '';
  
  const hasLetter = /[a-zA-Z]/.test(password);
  const hasNumber = /[0-9]/.test(password);
  const hasSpecial = /[!@#$%^&*]/.test(password);
  
  if (password.length < 6) return 'weak';
  if (hasLetter && hasNumber && hasSpecial && password.length >= 8) return 'strong';
  if ((hasLetter && hasNumber) || (hasLetter && hasSpecial) || (hasNumber && hasSpecial)) return 'medium';
  return 'weak';
});

const strengthText = computed(() => {
  switch (passwordStrength.value) {
    case 'weak': return '弱';
    case 'medium': return '中';
    case 'strong': return '强';
    default: return '';
  }
});

const validate = () => {
  errors.value = {};

  if (!user.username) {
    errors.value.username = '用户名不能为空';
  }
  if (!user.password) {
    errors.value.password = '密码不能为空';
  }
  if (!user.email) {
    errors.value.email = '邮箱不能为空';
  }
  if (user.gender === 0) {
    errors.value.gender = '请选择性别';
  }
  if (!user.phone) {
    errors.value.phone = '手机号不能为空';
  }
  if (!user.agree) {
    errors.value.agree = '请同意注册条款';
  }
  if (!user.roleId) {
    errors.value.roleId = '请选择用户类型';
  }

  return Object.keys(errors.value).length === 0;
};

const submit = async () => {
  if (isSubmitting.value) return;

  if (validate()) {
    try {
      isSubmitting.value = true;

      // 确定注册接口路径
      let registerPath = '';
      console.log('user.roleId:',typeof user.roleId);
      switch (user.roleId) {
        case '1':
          registerPath = '/api/user/register';
          break;
        case '2':
          registerPath = '/api/hr/register';
          break;
        default:
          errors.value.error = '无效的用户类型';
          return;
      }

      // 设置请求头和配置
      const config = {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      };

      // 准备请求参数
      const formData = new URLSearchParams({
        'username': user.username,
        'password': user.password,
        'email': user.email,
        'gender': String(user.gender),  // 确保转换为字符串
        'phone': user.phone,
        'roleId': String(user.roleId)  // 使用用户选择的 roleId
      });

      console.log('发送的请求数据:', formData);

      // 发送请求时包含配置
      const response = await axios.post(registerPath, formData, config);

      if (response.data.code === 1) {
        // 注册成功
        userTokenStore().setToken(response.data.data);
        ElMessage.success(response.data.msg);
        router.push("/login");
      }else if(response.data.code === 0){
        ElMessage.error(response.data.msg);
      } else {
        errors.value.error = response.data.msg || '注册失败';
      }

      console.log(response.data);
    } catch (error) {
      console.error('注册错误：', error);
      errors.value.error = '注册失败，请稍后重试';
    } finally {
      isSubmitting.value = false;
    }
  }
};

const showTerms = () => {
  // 显示用户协议
  alert('用户协议内容');
};

const showPrivacy = () => {
  // 显示隐私政策
  alert('隐私政策内容');
};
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

.register-container {
  width: 100%;
  max-width: 580px;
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
  text-align: center;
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

.form-group input[type="text"],
.form-group input[type="password"],
.form-group input[type="email"],
.form-group select {
  width: 90%;
  padding: 12px 15px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 16px;
  transition: all 0.3s ease;
  background-color: white;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #4CAF50;
  outline: none;
  box-shadow: 0 0 0 3px rgba(76, 175, 80, 0.1);
}

/* 单选按钮组样式 */
.form-group.radio-group {
  flex-direction: row;
  align-items: center;
  gap: 20px;
}
.radio-group {
  position: relative;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.radio-group label {
  display: flex;
  align-items: center;
  font-size: 15px;
  color: #18191c;
  margin-bottom: 12px;
}

.radio-group label i {
  color: #00a6ff;
  font-size: 16px;
  margin-right: 8px;
}


.radio-option {
  display: flex;
  align-items: center;
  gap: 6px;
}

.form-group input[type="radio"] {
  width: 18px;
  height: 18px;
  margin: 0;
  cursor: pointer;
}

/* 下拉框样式 */
select {
  appearance: none;
  background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3e%3cpolyline points='6 9 12 15 18 9'%3e%3c/polyline%3e%3c/svg%3e");
  background-repeat: no-repeat;
  background-position: right 15px center;
  background-size: 15px;
  padding-right: 45px;
}

/* 复选框容器 */
.checkbox-container {
  display: flex;
  align-items: center;
  gap: 8px;
}

.checkbox-container input[type="checkbox"] {
  width: 18px;
  height: 18px;
  margin: 0;
  cursor: pointer;
}

/* 错误消息样式 */
.error {
  display: block;
  margin-top: 6px;
  font-size: 12px;
  color: #ff5b5b;
  padding-left: 28px;
}

/* 按钮样式 */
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
  margin-top: 20px;
}

button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(76, 175, 80, 0.2);
}

button:active {
  transform: translateY(0);
}

/* 链接样式 */
a {
  display: block;
  text-align: center;
  margin-top: 20px;
  color: #4CAF50;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
}

a:hover {
  color: #45a049;
  transform: translateY(-1px);
}

@media (max-width: 480px) {
  .register-container {
    margin: 10px;
    padding: 30px 20px;
  }
  
  h2 {
    font-size: 24px;
  }
  
  .form-group input,
  .form-group select {
    padding: 10px 12px;
  }
  
  .form-group.radio-group {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}

/* 新增和优化的样式 */
.register-header {
  text-align: center;
  margin-bottom: 40px;
}

.subtitle {
  color: #666;
  font-size: 14px;
  margin-top: 8px;
}

.password-input {
  position: relative;
  width: 100%;
}

.toggle-password {
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  cursor: pointer;
  color: #666;
}

.password-strength {
  margin-top: 8px;
}

.strength-bar {
  height: 4px;
  background: #e0e0e0;
  border-radius: 2px;
  overflow: hidden;
}

.strength-level {
  height: 100%;
  width: 0;
  transition: all 0.3s ease;
}

.strength-level.weak {
  width: 33.33%;
  background: #ff4444;
}

.strength-level.medium {
  width: 66.66%;
  background: #ffa700;
}

.strength-level.strong {
  width: 100%;
  background: #4CAF50;
}

.strength-text {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
  display: block;
}

.radio-options {
  display: flex;
  gap: 20px;
  margin-left: 28px;
}

.radio-label {
  position: relative;
  display: flex;
  align-items: center;
}
.radio-label input {
  position: absolute;
  opacity: 0;
}
.radio-text {
  display: inline-block;
  padding: 8px 20px;
  border: 1px solid #e5e6eb;
  border-radius: 4px;
  font-size: 14px;
  color: #646a73;
  transition: all 0.2s;
}

.radio-label input:checked + .radio-text {
  border-color: #00a6ff;
  background: #e8f7ff;
  color: #00a6ff;
  font-weight: 500;
}

/* 手机号输入框特别样式 */
#phone {
  border: 1px solid #e5e6eb;
  border-radius: 4px;
  padding: 12px 15px;
  font-size: 14px;
}

#phone:focus {
  border-color: #00a6ff;
  box-shadow: 0 0 0 2px rgba(0, 166, 255, 0.1);
}
/* 协议条款样式 */
.checkbox-group {
  display: flex;
  align-items: flex-start;
  margin: 16px 0;
  padding: 0 8px;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  line-height: 1.5;
}
.checkbox-label input {
  position: relative;
  width: 16px;
  height: 16px;
  margin-right: 8px;
  border: 1px solid #e5e6eb;
  border-radius: 2px;
  appearance: none;
  cursor: pointer;
}
.checkbox-label input:checked {
  background: #00a6ff url("data:image/svg+xml,%3Csvg viewBox='0 0 12 12' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M10 3L4.5 8.5L2 6' stroke='white' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center no-repeat;
  border-color: #00a6ff;
}

.checkbox-label input:checked::after {
  content: "✓";
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  color: white;
  font-size: 12px;
}

.checkbox-text {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #646a73;
  white-space: nowrap;
}

.checkbox-text a {
  color: #00a6ff;
  text-decoration: none;
  padding: 0 4px;
  transition: opacity 0.2s;
}

.checkbox-text a:hover {
  opacity: 0.8;
  text-decoration: underline;
}

.error-input {
  border-color: #ff4444 !important;
}

button:disabled {
  background: #cccccc;
  cursor: not-allowed;
  transform: none !important;
}

/* 添加图标样式 */
.form-group label i {
  margin-right: 8px;
  color: #4CAF50;
}

/* 响应式优化 */
@media (max-width: 480px) {
  .register-container {
    padding: 20px;
  }
  
  .radio-options {
    flex-direction: column;
    gap: 10px;
  }
  
  .checkbox-text {
    font-size: 13px;
  }
}

.user-type-options {
  margin-top: 10px;
}

.user-type-label {
  margin-right: 20px;
}
</style>