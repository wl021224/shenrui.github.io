<template>
  <div class="profile-settings">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <span>个人资料</span>
          <el-button type="primary" @click="toggleEdit">
            {{ isEditing ? '保存' : '编辑' }}
          </el-button>
        </div>
      </template>

      <el-form 
        ref="formRef"
        :model="form" 
        :rules="rules"
        label-width="100px">
        <div class="avatar-container">
          <el-upload
            class="avatar-uploader"
            :show-file-list="false"
            :disabled="!isEditing"
            action="/api/upload/avatar"
            :before-upload="beforeAvatarUpload"
            :on-success="handleAvatarSuccess">
            <img v-if="form.avatar" :src="form.avatar" class="avatar" />
            <el-icon v-else><Plus /></el-icon>
          </el-upload>
          <p>点击更换头像</p>
        </div>

        <el-form-item label="姓名" prop="name">
          <el-input 
            v-model="form.name" 
            :disabled="!isEditing" />
        </el-form-item>

        <el-form-item label="职位" prop="position">
          <el-input 
            v-model="form.position" 
            :disabled="!isEditing" />
        </el-form-item>

        <el-form-item label="公司" prop="company">
          <el-input 
            v-model="form.company" 
            :disabled="!isEditing" />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input 
            v-model="form.email" 
            :disabled="!isEditing" />
        </el-form-item>

        <el-form-item label="手机号" prop="phone">
          <el-input 
            v-model="form.phone" 
            :disabled="!isEditing" />
        </el-form-item>

        <el-form-item label="个人简介" prop="bio">
          <el-input 
            type="textarea" 
            v-model="form.bio" 
            :rows="4"
            :disabled="!isEditing" />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 修改密码卡片 -->
    <el-card class="password-card">
      <template #header>
        <div class="card-header">
          <span>修改密码</span>
        </div>
      </template>

      <el-form 
        ref="passwordFormRef"
        :model="passwordForm"
        :rules="passwordRules"
        label-width="100px">
        <el-form-item label="原密码" prop="oldPassword">
          <el-input 
            v-model="passwordForm.oldPassword" 
            type="password" 
            show-password />
        </el-form-item>

        <el-form-item label="新密码" prop="newPassword">
          <el-input 
            v-model="passwordForm.newPassword" 
            type="password" 
            show-password />
        </el-form-item>

        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input 
            v-model="passwordForm.confirmPassword" 
            type="password" 
            show-password />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handlePasswordChange">
            修改密码
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { Plus } from '@element-plus/icons-vue'

export default {
  name: 'ProfileSettings',
  components: {
    Plus
  },
  props: {
    hrInfo: {
      type: Object,
      required: true
    }
  },
  data() {
    const validatePass = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请输入密码'))
      } else {
        if (this.passwordForm.confirmPassword !== '') {
          this.$refs.passwordFormRef.validateField('confirmPassword')
        }
        callback()
      }
    }
    const validatePass2 = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再次输入密码'))
      } else if (value !== this.passwordForm.newPassword) {
        callback(new Error('两次输入密码不一致!'))
      } else {
        callback()
      }
    }

    return {
      isEditing: false,
      form: { ...this.hrInfo },
      passwordForm: {
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入姓名', trigger: 'blur' }
        ],
        email: [
          { required: true, message: '请输入邮箱', trigger: 'blur' },
          { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
        ],
        phone: [
          { required: true, message: '请输入手机号', trigger: 'blur' },
          { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
        ]
      },
      passwordRules: {
        oldPassword: [
          { required: true, message: '请输入原密码', trigger: 'blur' }
        ],
        newPassword: [
          { validator: validatePass, trigger: 'blur' }
        ],
        confirmPassword: [
          { validator: validatePass2, trigger: 'blur' }
        ]
      }
    }
  },
  methods: {
    toggleEdit() {
      if (this.isEditing) {
        this.saveProfile()
      }
      this.isEditing = !this.isEditing
    },
    async saveProfile() {
      try {
        await this.$refs.formRef.validate()
        await this.$emit('update', this.form)
        this.$message.success('保存成功')
      } catch (error) {
        this.$message.error('表单验证失败')
      }
    },
    async handlePasswordChange() {
      try {
        await this.$refs.passwordFormRef.validate()
        await this.$api.updatePassword(this.passwordForm)
        this.$message.success('密码修改成功')
        this.passwordForm = {
          oldPassword: '',
          newPassword: '',
          confirmPassword: ''
        }
      } catch (error) {
        this.$message.error('密码修改失败：' + error.message)
      }
    },
    beforeAvatarUpload(file) {
      const isJPG = file.type === 'image/jpeg' || file.type === 'image/png'
      const isLt2M = file.size / 1024 / 1024 < 2

      if (!isJPG) {
        this.$message.error('上传头像图片只能是 JPG/PNG 格式!')
      }
      if (!isLt2M) {
        this.$message.error('上传头像图片大小不能超过 2MB!')
      }
      return isJPG && isLt2M
    },
    handleAvatarSuccess(response) {
      this.form.avatar = response.url
      this.$emit('update', { avatar: response.url })
    }
  }
}
</script>

<style scoped>
.profile-settings {
  padding: 20px;
  display: flex;
  gap: 20px;
  flex-direction: column;
}

.profile-card, .password-card {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.avatar-container {
  text-align: center;
  margin-bottom: 20px;
}

.avatar-uploader {
  width: 120px;
  height: 120px;
  border: 1px dashed #d9d9d9;
  border-radius: 50%;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  margin: 0 auto;
}

.avatar-uploader:hover {
  border-color: #409EFF;
}

.avatar {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-container p {
  margin-top: 10px;
  color: #666;
  font-size: 14px;
}
</style> 