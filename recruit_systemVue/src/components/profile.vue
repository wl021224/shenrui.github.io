<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <div class="profile-header">
        <div class="avatar-container">
          <el-avatar 
            :size="100" 
            :src="avatarUrl"
            class="profile-avatar"
          />
          <div class="avatar-upload">
            <el-upload
              class="avatar-uploader"
              action="/api/upload/avatar"
              :show-file-list="false"
              :on-success="handleAvatarSuccess"
              :before-upload="beforeAvatarUpload"
              :headers="uploadHeaders"
            >
              <el-button size="small" type="primary">更换头像</el-button>
            </el-upload>
          </div>
        </div>
        <h2 class="username">{{ userInfo.nickname }}</h2>
      </div>

      <el-tabs v-model="activeTab" class="profile-tabs">
        <el-tab-pane label="基本信息" name="basic">
          <el-form :model="userInfo" label-width="100px">
            <el-form-item label="用户名">
              <el-input v-model="userInfo.username" disabled />
            </el-form-item>
            <el-form-item label="名字">
              <el-input v-model="userInfo.nickname" />
            </el-form-item>
            <el-form-item label="性别">
              <el-select v-model="userInfo.gender" placeholder="请选择性别">
                <el-option label="男" value="1" />
                <el-option label="女" value="0" />
              </el-select>
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="userInfo.phone" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="userInfo.email" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveProfile">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="修改密码" name="password">
          <el-form 
            :model="passwordForm" 
            :rules="passwordRules" 
            ref="passwordFormRef"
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
        </el-tab-pane>

         <el-tab-pane label="消息中心" name="messages">
            <div class="message-center">
              <div class="message-header">
                <h3>简历审核状态</h3>
                <el-button type="primary" size="small" @click="refreshMessages">
                  <el-icon><Refresh /></el-icon> 刷新
                </el-button>
              </div>
              
              <div class="message-filter">
                <el-radio-group v-model="messageFilter" @change="filterMessages">
                  <el-radio-button label="all">全部</el-radio-button>
                  <el-radio-button label="pending">待审核</el-radio-button>
                  <el-radio-button label="approved">已通过</el-radio-button>
                  <el-radio-button label="rejected">未通过</el-radio-button>
                </el-radio-group>
              </div>
              
              <div class="message-list" v-loading="messagesLoading">
                <el-empty v-if="filteredMessages.length === 0" description="暂无消息" />
                
                <el-card v-for="message in filteredMessages" :key="message.id" class="message-item" 
                  :class="{ 
                    'message-pending': Number(message.is_agree) === 0,
                    'message-approved': Number(message.is_agree) === 1,
                    'message-rejected': Number(message.is_agree) === 2
                  }">
                  <div class="message-content">
                    <h4>
                      {{ message.content || '岗位申请' }}
                      <el-tag 
                        :type="getStatusType(Number(message.is_agree))" 
                        size="small"
                        class="status-tag">
                        {{ getStatusText(Number(message.is_agree)) }}
                      </el-tag>
                    </h4>
                    <p class="message-info">
                      <span>岗位ID: {{ message.position_id || '未知' }}</span>
                      <span>投递时间: {{ formatDate(message.create_time) }}</span>
                    </p>
                    
                    <div v-if="Number(message.is_agree) === 2 && message.image" class="reject-reason">
                      <p class="reason-title">拒绝原因:</p>
                      <p class="reason-content">{{ message.image }}</p>
                    </div>
                    
                    <div class="message-actions">
                      <el-button 
                        type="primary" 
                        link 
                        @click="viewJobDetails(message.position_id)"
                        :disabled="!message.position_id">
                        查看岗位
                      </el-button>
                      
                      <el-button 
                        v-if="Number(message.is_agree) === 2"
                        type="danger" 
                        link 
                        @click="reapplyJob(message)">
                        重新投递
                      </el-button>
                    </div>
                  </div>
                </el-card>
              </div>
              
              <div class="pagination-container" v-if="totalMessages > pageSize">
                <el-pagination
                  v-model:current-page="currentPage"
                  v-model:page-size="pageSize"
                  :page-sizes="[10, 20, 50]"
                  layout="total, sizes, prev, pager, next, jumper"
                  :total="totalMessages"
                  @size-change="handleSizeChange"
                  @current-change="handleCurrentChange"
                />
              </div>
            </div>
          </el-tab-pane>

        <el-tab-pane label="我的收藏" name="favorites">
          <div class="favorites-list">
            <el-empty v-if="favoriteJobs.length === 0" description="暂无收藏职位" />
            <el-card v-for="job in favoriteJobs" :key="job.id" class="favorite-item">
              <div class="favorite-content">
                <h4>{{ job.title }}</h4>
                <p class="favorite-info">
                  <span>公司: {{ job.company }}</span>
                  <span>地点: {{ job.address }}</span>
                </p>
                <div class="favorite-actions">
                  <el-button 
                    @click="selectJob(job)">
                    查看详情
                  </el-button>
                </div>
              </div>
            </el-card>
          </div>
       </el-tab-pane>

        <el-tab-pane label="历史记录" name="history">
          <div class="history-list">
            <el-empty v-if="browsingHistory.length === 0" description="暂无浏览记录" />
            <el-table v-else :data="paginatedBrowsingHistory" style="width: 100%">
              <el-table-column prop="title" label="职位名称" width="180" />
              <el-table-column prop="company" label="公司" width="180" />
              <el-table-column prop="viewTime" label="浏览时间" />
              <el-table-column label="操作">
                <template #default="scope">
                  <el-button 
                    size="small" 
                    @click="viewJobDetail(scope.row.id)"
                  >查看详情</el-button>
                  <el-button
                    size="small"
                    type="danger"
                    @click="deleteHistory(scope.row.id)"
                  >删除记录</el-button>
                </template>
              </el-table-column>
            </el-table>
            
            <!-- 分页组件 -->
            <el-pagination
              v-if="browsingHistory.length > 0"
              @current-change="handlePageChange"
              :current-page="currentPage"
              :page-size="pageSize"
              layout="prev, pager, next"
              :total="browsingHistory.length"
              style="margin-top: 20px; text-align: center;"
            />
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed,watch} from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userTokenStore } from '@/store/token'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const activeTab = ref('basic')
const username = ref(localStorage.getItem('username'))
const avatarUrl = ref(
  localStorage.getItem('avatar') || 
  `https://api.dicebear.com/7.x/avataaars/svg?seed=${username.value}`
)

const userInfo = ref({
  username: username.value,
  gender: '',
  nickname: '',
  email: '',
  phone: ''
})

const tokenStore = userTokenStore()
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${tokenStore.getToken()}`
}))

// 收藏职位相关状态
const favoriteJobs = ref([])
// 获取收藏职位
const fetchFavoriteJobs = async () => {
  try {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      ElMessage.warning('请先登录')
      return
    }

    const response = await axios.get('/api/favorite-jobs/serFavorite-jobs', {
      params: { userId: userId },
      headers: {
        Authorization: `Bearer ${tokenStore.getToken()}`
      }
    })

    if (response.status === 200) {
      favoriteJobs.value = response.data
    } else {
      throw new Error(response.data?.msg || '获取收藏职位失败')
    }
  } catch (error) {
    console.error('获取收藏职位失败:', error)
    ElMessage.error('获取收藏职位失败: ' + (error.message || '未知错误'))
    favoriteJobs.value = []
  }
}

// 消息中心相关状态
const messagesLoading = ref(false)
const allMessages = ref([])
const filteredMessages = ref([])
const messageFilter = ref('all')
const totalMessages = ref(0)


// 获取消息列表
const fetchMessages = async () => {
  messagesLoading.value = true
  try {
    const token = tokenStore.getToken()
    const response = await axios.get('/api/examine', {
      headers: {
            'Authorization': token
          }
    })
    
    if (response.data && response.data.code === 1) {
      console.log(response.data.data)
      const examineData = response.data.data || []
      allMessages.value = examineData.map(item => ({
        id: item.id,
        position_id: item.positionId || item.position_id || 0,
        user_id: item.userId || item.user_id,
        content: item.content,
        image: item.image,
        is_agree: Number(item.isAgree ?? item.is_agree ?? 0),
        create_time: item.createTime || item.create_time || new Date().toISOString(),
        admin_id: item.adminId || item.admin_id,
        hr_id: item.hrId || item.hr_id,
        type: item.type,
        is_read: item.isRead || item.is_read || 0,
        checking: item.checking || 0
      }))
      totalMessages.value = allMessages.value.length
      filterMessages()
    } else {
      throw new Error(response.data?.msg || '获取消息失败')
    }
  } catch (error) {
    console.error('获取消息失败:', error)
    ElMessage.error('获取消息失败: ' + (error.message || '未知错误'))
    allMessages.value = []
    filteredMessages.value = []
  } finally {
    messagesLoading.value = false
  }
}

// 过滤消息
const filterMessages = () => {
  let filtered = [...allMessages.value]
  
  // 根据状态过滤
  if (messageFilter.value === 'pending') {
    filtered = filtered.filter(msg => msg.is_agree === 0)
  } else if (messageFilter.value === 'approved') {
    filtered = filtered.filter(msg => msg.is_agree === 1)
  } else if (messageFilter.value === 'rejected') {
    filtered = filtered.filter(msg => msg.is_agree === 2)
  }
  
  // 计算分页
  const startIndex = (currentPage.value - 1) * pageSize.value
  const endIndex = startIndex + pageSize.value
  filteredMessages.value = filtered.slice(startIndex, endIndex)
}

// 刷新消息
const refreshMessages = () => {
  fetchMessages()
}

// 获取状态标签类型
const getStatusType = (status) => {
  switch (status) {
    case 0: return 'info'    // 待审核
    case 1: return 'success' // 已通过
    case 2: return 'danger'  // 未通过
    default: return 'info'
  }
}

// 获取状态文本
const getStatusText = (status) => {
  const statusNumber = Number(status)
  switch (statusNumber) {
    case 0: return '待审核'
    case 1: return '已通过'
    case 2: return '未通过'
    default: return '未知状态'
  }
}

// 查看岗位详情
const viewJobDetails = async (positionId) => {
  if (!positionId) {
    ElMessage.warning('职位信息不完整，无法查看详情')
    return
  }

  try {
    const response = await axios.get('/api/position/getPositionById', {
      params: { id: positionId },
      headers: {
        Authorization: `Bearer ${tokenStore.getToken()}`
      }
    })
    console.log(response.data)

    if (response.data.code === 1 && response.data.data) {
      const job = response.data.data
      // 使用路由参数传递职位信息
      router.push({
        path: '/job/detail',
        query: {
          id: job.id,
          title: job.title || '',
          company: job.company || '',
          salary: job.salary || '',
          address: job.address || '',
          education: job.education || '',
          description: job.description || '',
          hiringManager: job.hiringManager || '',
          lastActive: job.lastActive || job.last_active || ''
        }
      })
    } else {
      ElMessage.error('未找到对应的职位信息')
    }
  } catch (error) {
    console.error('获取职位信息失败:', error)
    ElMessage.error('获取职位信息失败: ' + (error.message || '未知错误'))
  }
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  filterMessages()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  filterMessages()
}

// 添加重新投递方法
const reapplyJob = async (message) => {
  if (!message.position_id) {
    ElMessage.warning('职位信息不完整，无法重新投递')
    return
  }
  
  try {
    const jobResponse = await axios.get('/api/position/getPositionById', {
      params: { id: message.position_id },
      headers: {
        Authorization: `Bearer ${tokenStore.getToken()}`
      }
    })
    
    if (jobResponse.data && jobResponse.data.code === 1) {
      const jobData = jobResponse.data.data
      if (!jobData) {
        ElMessage.warning('该职位不存在或已下线')
        return
      }
      ElMessage.success('即将跳转到职位申请页面')
      router.push({
        path: '/job/detail',
        query: {
          id: jobData.id,
          title: jobData.title || '',
          company: jobData.company || '',
          salary: jobData.salary || '',
          address: jobData.address || '',
          education: jobData.education || '',
          description: jobData.description || '',
          hiringManager: jobData.hiringManager || '',
          lastActive: jobData.lastActive || job.last_active || ''
        }
      })
    } else {
      throw new Error(jobResponse.data?.msg || '获取职位信息失败')
    }
  } catch (error) {
    console.error('重新投递失败:', error)
    ElMessage.error('重新投递失败: ' + (error.message || '未知错误'))
  }
}

// 浏览历史相关
const browsingHistory = ref([])
const currentPage = ref(1) // 当前页码
const pageSize = ref(10) // 每页显示的条数

const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('上传头像图片只能是图片格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('上传头像图片大小不能超过 2MB!')
    return false
  }
  return true
}

const handleAvatarSuccess = (response) => {
  if (response.code === 1) {
    avatarUrl.value = response.data.url
    localStorage.setItem('avatar', response.data.url)
    ElMessage.success('头像更新成功')
  } else {
    ElMessage.error(response.message || '头像上传失败')
  }
}

// 获取浏览历史
const fetchBrowsingHistory = async () => {
  try {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      ElMessage.warning('请先登录')
      return
    }

    const response = await axios.get('/api/Hjobs/serH-jobs', {
      params: {
        userId: userId
      },
      headers: {
        Authorization: `Bearer ${tokenStore.getToken()}`
      }
    })
    console.log('Generated SQL:', response.config.url)
    if (response.status === 200) {
      console.log('获取浏览历史成功:', response.data)
      if(response.data.code === 0){
        browsingHistory.value = []
      }else{
        browsingHistory.value = response.data.map(item => ({
        ...item,
        viewTime: formatTime(item.viewTime)
      }))
      }
    }
  } catch (error) {
    console.error('获取浏览历史失败:', error)
    ElMessage.error('获取浏览历史失败')
  }
}

// 删除浏览记录
const deleteHistory = async (jobId) => {
  try {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      ElMessage.warning('请先登录')
      return
    }

    await axios.delete(`/api/Hjobs/removeH-jobs`, {
      params: {
        userId: userId,
        jobId: jobId
      },
      headers: {
        Authorization: `Bearer ${tokenStore.getToken()}`
      }
    })
    ElMessage.success('删除成功')
    fetchBrowsingHistory() // 重新获取浏览历史
  } catch (error) {
    console.error('删除浏览记录失败:', error)
    ElMessage.error('删除浏览记录失败')
  }
}

//选择职位
const selectJob=(job) =>{
  console.log('selectJob called with job:', job);
  // 使用 query 方式传递参数
  router.push({
    path: '/job/detail',
    query: {
      id: job.id,
      title: job.title || '',
      company: job.company || '',
      salary: job.salary || '',
      address: job.address || '',
      education: job.education || '',
      description: job.description || '',
      hiringManager: job.hiringManager || '',
      lastActive: job.lastActive || job.last_active || ''
    }
  });
}

// 查看职位详情
const viewJobDetail = (jobId) => {
  // 获取职位信息
  const job = browsingHistory.value.find(item => item.id === jobId);
  if (job) {
    // 使用路由参数传递职位信息
    router.push({
      path: '/job/detail',
      query: {
        id: job.id,
        title: job.title,
        company: job.company,
        salary: job.salary,
        address: job.address,
        education: job.education,
        description: job.description,
        hiringManager: job.hiringManager,
        lastActive: job.viewTime,
        sourcePath: router.currentRoute.value.path
      }
    });
  } else {
    ElMessage.error('职位信息获取失败');
  }
}

// 格式化时间
const formatTime = (timestamp) => {
  const date = new Date(timestamp);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0'); // 月份从0开始，需要加1
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');

  return `${year}年${month}月${day}日 ${hours}:${minutes}`;
}
// 格式化日期
const formatDate = (timestamp) => {
  const date = new Date(timestamp);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0'); // 月份从0开始，需要加1
  const day = String(date.getDate()).padStart(2, '0');

  return `${year}-${month}-${day}`;
}
onMounted(async () => {
  await getUserInfo()
  if (activeTab.value === 'messages') {
    fetchMessages()
  } else if (activeTab.value === 'favorites') {
    fetchFavoriteJobs()
  } else if (activeTab.value === 'history') {
    fetchBrowsingHistory()
  }
})

const saveProfile = async () => {
  try {
    // 构建需要更新的用户信息对象
    const userData = {
      userId: localStorage.getItem('userId'),
      nickname: userInfo.value.nickname,
      phone: userInfo.value.phone,
      email: userInfo.value.email,
      gender: userInfo.value.gender
    }

    // 调用 updateUserProfile 方法
    await updateUserProfile(userData)
  } catch (error) {
    console.error('保存失败:', error)
    ElMessage.error('保存失败')
  }
}
const updateUserProfile = async (userData) => {
  try {
    const token = tokenStore.getToken()
    const response = await axios.put('/api/user/userUpdate', userData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    if (response.data && response.data.code === 1) {
      ElMessage.success('更新成功')
    } else {
      throw new Error(response.data?.message || '更新用户信息失败')
    }
  } catch (error) {
    console.error('更新用户信息失败:', error)
    ElMessage.error('更新用户信息失败: ' + (error.message || '未知错误'))
  }
}

const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入原密码', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.value.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}
// 定义 passwordFormRef
const passwordFormRef = ref(null)

const handlePasswordChange = async () => {
  try {
    await passwordFormRef.value.validate();
    // 调用 updatePassword 方法
    const response = await updatePassword(passwordForm.value);
    if (response.data.code === 1) {
      ElMessage.success('密码修改成功');
      // 清空表单
      passwordForm.value = {
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      };
      // 提示用户重新登录
      ElMessageBox.alert('密码修改成功，请重新登录', '提示', {
        confirmButtonText: '确定',
        callback: () => {
          // 清除token和其他存储的数据
          localStorage.removeItem('token');
          localStorage.removeItem('userInfo');
          // 跳转到登录页面
          router.push('/login');
        }
      });
    } else {
      ElMessage.error(response.data.message || '密码修改失败,原密码错误');
    }
  } catch (error) {
    console.error('密码修改失败:', error);
    ElMessage.error('密码修改失败: ' + (error.response?.data?.message || error.message));
  }
};

// 添加 updatePassword 方法
const updatePassword = async (formData) => {
  try {
    const token = tokenStore.getToken();
    const response = await axios.patch('/api/user/updatePassword', null, {
      params: {
        oldPassword: formData.oldPassword,
        newPassword: formData.newPassword,
        repeatPassword: formData.confirmPassword
      },
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    return response;
  } catch (error) {
    console.error('修改密码请求失败:', error);
    throw error;
  }
};
const getUserInfo = async () => {
  try {
    const token = tokenStore.getToken()
    const response = await axios.get('/api/user/userInfo', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    if (response.data && response.data.code === 1) {
      const userData = response.data.data
      userInfo.value = {
        username: userData.username,
        email: userData.email,
        nickname: userData.nickname,
        gender: userData.gender,
        phone: userData.phone
      }
      // 更新 avatarUrl
      avatarUrl.value = userData.picture || `https://api.dicebear.com/7.x/avataaars/svg?seed=${userData.username}`
    } else {
      throw new Error(response.data?.message || '获取用户信息失败')
    }
  } catch (error) {
    console.error('获取用户信息失败:', error)
    ElMessage.error('获取用户信息失败: ' + (error.message || '未知错误'))
  }
}

const paginatedBrowsingHistory = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  const end = start + pageSize.value;
  return browsingHistory.value.slice(start, end);
})

// 处理分页事件
const handlePageChange = (newPage) => {
  currentPage.value = newPage
}

watch(activeTab, (newTab) => {
  if (newTab === 'messages') {
    fetchMessages()
  } else if (newTab === 'favorites') {
    fetchFavoriteJobs()
  } else if (newTab === 'history') {
    fetchBrowsingHistory()
  }
})
</script>

<style scoped>
.profile-container {
  max-width: 1000px;
  margin: 40px auto;
  padding: 0 20px;
}

.profile-card {
  background-color: #fff;
  border-radius: 8px;
}

.profile-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 0;
  border-bottom: 1px solid #eee;
}

.avatar-container {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.avatar-upload {
  margin-top: 10px;
}

.profile-avatar {
  border: 2px solid #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.profile-avatar:hover {
  transform: scale(1.05);
}

.username {
  margin: 0;
  color: #333;
}

.profile-tabs {
  margin-top: 20px;
}

.favorites-list,
.history-list {
  min-height: 200px;
  padding: 20px 0;
}

.history-list {
  padding: 20px;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}

:deep(.el-tabs__nav-wrap::after) {
  height: 1px;
}

:deep(.el-form-item__label) {
  font-weight: 500;
}

/* 消息中心样式 */
.message-center {
    padding: 10px 0;
  }
  
  .message-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .message-header h3 {
    margin: 0;
    font-size: 18px;
    color: #303133;
  }
  
  .message-filter {
    margin-bottom: 20px;
  }
  
  .message-list {
    min-height: 300px;
  }
  
  .message-item {
    margin-bottom: 16px;
    border-radius: 8px;
    transition: all 0.3s;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  }
  
  .message-item:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
  }
  
  .message-pending {
    border-left: 4px solid #909399;
  }
  
  .message-approved {
    border-left: 4px solid #67c23a;
  }
  
  .message-rejected {
    border-left: 4px solid #f56c6c;
  }
  
  .message-content h4 {
    margin-top: 0;
    margin-bottom: 10px;
    font-size: 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .status-tag {
    margin-left: 10px;
  }
  
  .message-info {
    color: #909399;
    font-size: 14px;
    display: flex;
    gap: 20px;
    margin-bottom: 10px;
  }
  
  .reject-reason {
    background-color: #fef0f0;
    padding: 12px;
    border-radius: 6px;
    margin: 12px 0;
    border-left: 3px solid #f56c6c;
  }
  
  .reason-title {
    color: #f56c6c;
    font-weight: bold;
    margin: 0 0 8px 0;
    font-size: 14px;
  }
  
  .reason-content {
    margin: 0;
    color: #606266;
    white-space: pre-wrap;
    line-height: 1.5;
  }
  
  .message-actions {
    display: flex;
    gap: 12px;
    justify-content: flex-end;
    margin-top: 12px;
  }
  
  .pagination-container {
    display: flex;
    justify-content: center;
    margin-top: 20px;
  }
  
  /* 为未知职位ID的按钮添加特殊样式 */
  .message-actions .el-button[disabled] {
    opacity: 0.6;
    cursor: not-allowed;
  }

  /* 收藏职位样式 */
.favorites-list {
  min-height: 300px;
}

.favorite-item {
  margin-bottom: 16px;
  border-radius: 8px;
  transition: all 0.3s;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}

.favorite-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
}

.favorite-content h4 {
  margin-top: 0;
  margin-bottom: 10px;
  font-size: 16px;
}

.favorite-info {
  color: #909399;
  font-size: 14px;
  display: flex;
  gap: 20px;
  margin-bottom: 10px;
}

.favorite-description {
  color: #606266;
  white-space: pre-wrap;
  line-height: 1.5;
}

.favorite-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}
</style>