<template>
  <div class="reset-container">
    <div class="reset-header">
      <button class="back-btn" @click="goBack">
        <i class="el-icon-arrow-left"></i> 返回
      </button>
      <h2>重置密码</h2>
    </div>

    <form @submit.prevent="verifyPhone" class="reset-form" v-if="!phoneVerified">
      <div class="form-group">
        <label for="username">用户名:</label>
        <input 
          type="text" 
          id="username" 
          v-model="username"
          required
          :disabled="isLoading"
          placeholder="请输入用户名"
        >
      </div>

      <div class="form-group">
        <label for="phone">手机号:</label>
        <input 
          type="text" 
          id="phone" 
          v-model="phone"
          required
          :disabled="isLoading"
          placeholder="请输入手机号"
        >
      </div>

      <div class="error-message" v-if="errorMsg">{{ errorMsg }}</div>

      <button 
        type="submit" 
        class="submit-btn" 
        :disabled="isLoading"
      >
        {{ isLoading ? '验证中...' : '验证手机号' }}
      </button>
    </form>

    <form @submit.prevent="resetPassword" class="reset-form" v-else>
      <div class="form-group">
        <label for="newPassword">新密码:</label>
        <div class="password-input">
          <input 
            :type="showPassword ? 'text' : 'password'"
            id="newPassword" 
            v-model="newPassword"
            required
            :disabled="isLoading"
            placeholder="请输入新密码"
          >
          <i 
            class="el-icon-view"
            @click="showPassword = !showPassword"
          ></i>
        </div>
      </div>

      <div class="form-group">
        <label for="confirmPassword">确认新密码:</label>
        <div class="password-input">
          <input 
            :type="showConfirmPassword ? 'text' : 'password'"
            id="confirmPassword" 
            v-model="confirmPassword"
            required
            :disabled="isLoading"
            placeholder="请再次输入新密码"
          >
          <i 
            class="el-icon-view"
            @click="showConfirmPassword = !showConfirmPassword"
          ></i>
        </div>
      </div>

      <div class="error-message" v-if="errorMsg">{{ errorMsg }}</div>

      <button 
        type="submit" 
        class="submit-btn" 
        :disabled="!isPasswordValid || isLoading"
      >
        {{ isLoading ? '提交中...' : '确认修改' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import { ElMessage } from 'element-plus';

const router = useRouter();
const isLoading = ref(false);
const errorMsg = ref('');
const phoneVerified = ref(false);
let failedAttempts = ref(0);

// 表单数据
const username = ref('');
const phone = ref('');
const newPassword = ref('');
const confirmPassword = ref('');
const showPassword = ref(false);
const showConfirmPassword = ref(false);

// 密码验证逻辑
const isPasswordValid = computed(() => {
  return newPassword.value.trim() !== '' && 
         confirmPassword.value.trim() !== '' &&
         newPassword.value === confirmPassword.value;
});

// 返回登录页
const goBack = () => {
  router.push('/login');
};

// 验证手机号
async function verifyPhone() {
  if (!username.value.trim()) {
    ElMessage.warning('请输入用户名');
    return;
  }

  if (!phone.value.trim()) {
    ElMessage.warning('请输入手机号');
    return;
  }

  try {
    isLoading.value = true;
    errorMsg.value = '';
    const response = await axios({
      method: 'GET',
      url: '/api/user/userInfoByname',
      params: {
        username: username.value
      },
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });
    console.log('用户信息响应：', response.data);
    if (response.data.code === 1) {
      const user = response.data.data;
      if (user.phone === phone.value) {
        ElMessage.success('手机号验证成功！');
        phoneVerified.value = true; 
        failedAttempts.value = 0; // 重置失败次数
      } else {
        failedAttempts.value++;
        if (failedAttempts.value >= 3) {
          ElMessage.error('超过三次验证失败，账户已封锁');
          // 这里可以添加封锁账户的逻辑
        } else {
          errorMsg.value = '手机号验证失败';
          ElMessage.error(errorMsg.value);
        }
      }
    } else {
      failedAttempts.value++;
      if (failedAttempts.value >= 3) {
        ElMessage.error('超过三次验证失败，账户已封锁');
        // 这里可以添加封锁账户的逻辑
      } else {
        errorMsg.value = response.data.msg || '手机号验证失败';
        ElMessage.error(errorMsg.value);
      }
    }
  } catch (error) {
    console.error('手机号验证失败：', error);
    errorMsg.value = error.response?.data?.msg || '手机号验证失败，请重试';
    ElMessage.error(errorMsg.value);
  } finally {
    isLoading.value = false;
  }
}

// 重置密码方法
async function resetPassword() {
  if (!isPasswordValid.value) {
    ElMessage.warning('请填写完整信息');
    return;
  }

  if (newPassword.value !== confirmPassword.value) {
    ElMessage.error('两次输入的新密码不一致');
    return;
  }
  
  try {
    console.log('用户名：', username.value);
    isLoading.value = true;
    errorMsg.value = '';

    const response = await axios({
      method: 'PATCH',
      url: '/api/user/resetPassword',
      data: {
        username: username.value,
        newPassword: newPassword.value
      },
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });

    console.log('密码重置响应：', response);

    if (response.data.code === 1) {
      ElMessage.success('密码重置成功！');
      router.push('/login');
    } else {
      errorMsg.value = response.data.msg || '密码重置失败';
      ElMessage.error(errorMsg.value);
    }
  } catch (error) {
    console.error('密码重置失败：', error);
    errorMsg.value = error.response?.data?.msg || '密码重置失败，请重试';
    ElMessage.error(errorMsg.value);
  } finally {
    isLoading.value = false;
  }
}
</script>

<style scoped>
.reset-container {
  max-width: 400px;
  margin: 80px auto;
  padding: 40px 36px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 6px 30px rgba(0, 0, 0, 0.08);
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', STHeiti, sans-serif;
}

.reset-header {
  position: relative;
  margin-bottom: 36px;
  text-align: center;
}

.reset-header h2 {
  font-size: 24px;
  color: #18191c;
  font-weight: 600;
  margin: 0;
}

.back-btn {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: #00a2ff;
  font-size: 14px;
  padding: 0;
  cursor: pointer;
  display: flex;
  align-items: center;
  font-weight: 500;
}

.back-btn i {
  margin-right: 4px;
  font-size: 16px;
}

.back-btn:hover {
  color: #008cff;
}

.form-group {
  margin-bottom: 24px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #61666d;
  font-size: 14px;
  font-weight: 500;
}

input {
  width: 100%;
  height: 48px;
  padding: 0 16px;
  border: 1px solid #e4e6eb;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s;
  background: #f7f8fa;
}

input:focus {
  border-color: #00a2ff;
  background: #fff;
  box-shadow: 0 0 0 2px rgba(0, 162, 255, 0.1);
}

input::placeholder {
  color: #999;
}

.password-input {
  position: relative;
}

.password-input i {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  color: #999;
  cursor: pointer;
  font-size: 18px;
}

.password-input i:hover {
  color: #666;
}

.error-message {
  color: #ff5842;
  background: #fff1f0;
  padding: 12px;
  border-radius: 6px;
  margin: 16px 0;
  font-size: 13px;
  border: 1px solid #ffd5d0;
}

.submit-btn {
  width: 100%;
  height: 48px;
  background: linear-gradient(135deg, #00a2ff, #0066ff);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s;
  margin-top: 8px;
}

.submit-btn:hover {
  opacity: 0.9;
}

.submit-btn:disabled {
  background: #e4e6eb;
  cursor: not-allowed;
  opacity: 0.7;
}

@media (max-width: 480px) {
  .reset-container {
    margin: 40px 16px;
    padding: 32px 24px;
  }
}
</style>