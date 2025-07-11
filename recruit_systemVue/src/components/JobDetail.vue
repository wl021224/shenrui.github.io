<template>
  <div class="job-detail-container">
    <!-- 返回按钮 -->
    <div class="back-header">
      <button class="back-button" @click="goBack">
        <i class="fas fa-arrow-left"></i>
        <span>返回</span>
      </button>
      <h2 class="header-title">{{ job.title || '职位详情' }}</h2>
    </div>

    <!-- 职位信息展示 -->
    <div v-if="job" class="job-content">
      <!-- 职位基本信息卡片 -->
      <div class="job-header card">
        <div class="job-title-section">
          <h1 class="job-title">{{ job.title }}</h1>
          <div class="salary">{{ job.salary }}</div>
        </div>
        
        <!-- 公司信息 -->
        <div class="company-info">
          <h3 class="company-name">{{ job.company }}</h3>
          <div class="company-meta">
            <span>招聘负责人：{{ hrInfo.nickname || '暂无' }}</span>
            <span>最近活跃：{{ job.lastActive || '未知' }}</span>
          </div>
        </div>

        <!-- 职位要求标签 -->
        <div class="job-requirements">
          <div class="requirement-tag">
            <i class="fas fa-map-marker-alt"></i>
            <span>{{ job.address || '地点待定' }}</span>
          </div>
          <div class="requirement-tag">
            <i class="fas fa-graduation-cap"></i>
            <span>{{ job.education || '学历不限' }}</span>
          </div>
          <div class="requirement-tag">
            <i class="fas fa-briefcase"></i>
            <span>{{ job.experience || '经验不限' }}</span>
          </div>
          <div class="requirement-tag">
            <i class="fas fa-users"></i>
            <span>{{ job.headcount || '若干' }}人</span>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <button 
            class="btn-interest" 
            :class="{ 'favorited': isFavorited }" 
            @click="toggleFavorite"
          >
            <i :class="isFavorited ? 'fas fa-heart' : 'far fa-heart'"></i> 
            {{ isFavorited ? '已收藏' : '收藏' }}
          </button>
          <button class="btn-apply" @click="handleApply">立即投递</button>
        </div>
      </div>

      <!-- 职位详细描述 -->
      <div class="job-description card">
        <h2 class="section-title">职位描述</h2>
        <div class="description-content" v-html="formattedDescription"></div>
      </div>

      <!-- 工作地址 -->
      <div class="job-location card" v-if="job.address">
        <h2 class="section-title">工作地点</h2>
        <div class="location-content">
          <i class="fas fa-map-marker-alt"></i>
          <span>{{ job.address }}</span>
        </div>
      </div>

      <!-- 公司详细信息 -->
      <div class="company-detail card">
        <h2 class="section-title">公司信息</h2>
        <div class="company-content">
          <div class="company-header">
            <h3>{{ job.company }}</h3>
          </div>
          <div class="company-contact">
            <p><i class="fas fa-user"></i> 联系人：{{ hrInfo.nickname || '暂无' }}</p>
            <p><i class="fas fa-phone"></i> 联系电话：{{ hrInfo.phone || '暂无' }}</p>
            <p><i class="fas fa-envelope"></i> 联系邮箱：{{ hrInfo.email || '暂无' }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 添加简历选择对话框 -->
    <el-dialog
      v-model="showResumeDialog"
      title="选择投递简历"
      width="600px"
      :before-close="handleCloseDialog"
    >
      <template v-if="userResumes">
        <div v-if="userResumes.length === 0" class="no-resume-tip">
          <el-empty description="您还没有创建简历">
            <el-button type="primary" @click="goToCreateResume">创建简历</el-button>
          </el-empty>
        </div>
        
        <div v-else class="resume-list">
          <div 
            v-for="resume in userResumes" 
            :key="resume.resumeId"
            class="resume-item"
            :class="{ 'selected': selectedResumeId === resume.resumeId }"
            @click="selectResume(resume.resumeId)"
          >
            <div class="resume-info">
              <h3>{{ resume.title || '我的简历' }}</h3>
              <p class="update-time">更新时间：{{ formatDate(resume.updateTime) }}</p>
            </div>
            <div class="resume-actions">
              <el-button type="text" @click.stop="previewResume(resume)">
                预览
              </el-button>
            </div>
          </div>
        </div>
      </template>

      <div v-else class="loading-state">
        <el-skeleton :rows="3" animated />
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleCloseDialog">取消</el-button>
          <el-button 
            type="primary" 
            :disabled="!selectedResumeId || submitting"
            @click="submitApplication"
          >
            确认投递
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 简历预览对话框 -->
    <el-dialog
      v-model="showPreviewDialog"
      title="简历预览"
      width="800px"
      append-to-body
    >
      <resume-preview 
        v-if="previewResumeData"
        :resume-data="previewResumeData"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { userTokenStore } from '@/store/token';
import ResumePreview from './ResumePreview.vue';
import axios from 'axios';
import { ChatDotRound } from '@element-plus/icons-vue';
import ChatDialog from './ChatDialog.vue';

const router = useRouter();
const route = useRoute();
const job = ref({});
const hrInfo = ref({});

// 收藏相关状态
const isFavorited = ref(false);
const userId = ref(null);

// 其他状态保持不变
const showResumeDialog = ref(false);
const showPreviewDialog = ref(false);
const userResumes = ref(null);
const selectedResumeId = ref(null);
const previewResumeData = ref(null);
const submitting = ref(false);
const showChat = ref(false);

// 格式化职位描述
const formattedDescription = computed(() => {
  if (!job.value.description) return '';
  return job.value.description.replace(/\n/g, '<br>');
});

// 组件挂载时的数据获取
onMounted(async () => {
  // 从 query 参数中获取数据
  const queryData = route.query;
  
  if (queryData && queryData.id) {
    try {
       const hrId = parseInt(queryData.hrId);
       console.log('HR ID===:', typeof hrId, hrId);
       if (!hrId) {
         console.error('HR ID 为空');
       }else{console.log('HR ID:', typeof hrId, hrId);
        const response = await axios.get('/api/hr/hrInfoById', {
            params: {
              hrId: hrId
            },
            headers: {
              'Authorization': localStorage.getItem('token')
            }
          })
         console.log('HR 信息:', response.data) 
        if (response.data.code === 1) {
          hrInfo.value = response.data.data;
          console.log('HR 信息:', hrInfo);
        } else {
          console.error('获取 HR 信息失败:', response.data.msg);
          ElMessage.error(response.data.msg || '获取 HR 信息失败');
        }}
      } catch (error) {
        console.error('获取 HR 信息失败:', error);
        ElMessage.error('获取 HR 信息失败，请稍后重试');
      }
    // 使用 query 参数构建职位数据
    job.value = {
      id: queryData.id,
      title: queryData.title,
      company: queryData.company,
      companyId: queryData.companyId,
      salary: queryData.salary,
      address: queryData.address,
      education: queryData.education,
      description: queryData.description,
      hiringManager: queryData.hiringManager,
      lastActive: queryData.lastActive,
      hrId: queryData.hrId
    };
    // 设置页面标题
    document.title = `${job.value.title} - ${job.value.company}`;
    console.log('Job data:', job.value);
    
    // 获取当前用户ID
    await getUserIdFromToken();
    
    // 检查是否已收藏
    checkFavoriteStatus();
  } else {
    console.error('没有职位数据');
    router.push('/');
  }
});

// 从token获取用户ID
const getUserIdFromToken = async () => {
  try {
    // 从pinia-token中获取token
    let token = null;
    const piniaTokenStr = localStorage.getItem('pinia-token');
    
    if (piniaTokenStr) {
      try {
        const piniaToken = JSON.parse(piniaTokenStr);
        token = piniaToken.token;
      } catch (e) {
        console.error('解析pinia-token失败:', e);
        return;
      }
    }

    if (!token) {
      console.log('用户未登录');
      return;
    }

    // 从token中获取用户ID
    try {
      const tokenParts = token.split('.');
      if (tokenParts.length >= 2) {
        const payload = JSON.parse(atob(tokenParts[1]));
        console.log('Token payload:', payload);
        userId.value = payload.claims?.userId || payload.claims?.id;
        console.log('获取到用户ID:', userId.value);
      }
    } catch (e) {
      console.error('从token解析用户ID失败:', e);
    }
  } catch (error) {
    console.error('获取用户ID失败:', error);
  }
};

// 检查职位是否已被收藏
const checkFavoriteStatus = async () => {
  try {
    if (!job.value.id || !userId.value) return;

    const response = await axios.get('/api/favorite-jobs/isFavorite', {
      params: {
        userId: parseInt(userId.value, 10),
        jobId: parseInt(job.value.id, 10)
      }
    });

    isFavorited.value = response.data;
    console.log('收藏状态:', isFavorited.value);
  } catch (error) {
    console.error('检查收藏状态失败:', error);
    isFavorited.value = false;
  }
};

// 切换收藏状态
const toggleFavorite = async () => {
  try {
    if (!job.value.id || !userId.value) {
      ElMessage.warning('职位信息不完整，无法收藏');
      return;
    }
    // 设置 action 参数
    const action = isFavorited.value ? 'not_interested' : 'interested';
    console.log('切换收藏状态:', action);
    // 记录用户兴趣
    const requestData = {
        user_id: parseInt(userId.value, 10), // 确保 user_id 是字符串类型
        job_id: parseInt(job.value.id, 10),   // 确保 job_id 是字符串类型
        action: action
      };
      console.log('发送的请求数据:', requestData);
    if (isFavorited.value) {
      // 取消收藏
      await axios.delete('/api/favorite-jobs/removeFavorite-jobs', {
        params: {
          userId: parseInt(userId.value, 10),
          jobId: parseInt(job.value.id, 10)
        }
      });
      isFavorited.value = false;
      ElMessage.success('已取消收藏');
    } else {
      // 添加收藏
      await axios.post('/api/favorite-jobs/addFavorite-jobs', {
        userId: parseInt(userId.value, 10),
        jobId: parseInt(job.value.id, 10)
      }, {
        headers: {
          'Content-Type': 'application/json' // 确保请求头中包含Content-Type
        }
      });
      isFavorited.value = true;
      ElMessage.success('收藏成功');
    }
    // 调用 /update_interest 接口
    const response = await axios.post('/pY-api/update_interest', requestData, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('token')}` // 确保请求头中包含Authorization
        }
      });
      if (response.status === 200) {
        console.log('记录兴趣成功:', response.data.message); // 打印后端返回的消息
      } else {
        console.error('记录兴趣失败:', response.data.message);
        ElMessage.error('操作失败，请稍后重试');
      }
  } catch (error) {
    console.error('操作收藏失败:', error);
    ElMessage.error('操作失败，请稍后重试');
  }
};

// 返回方法
const goBack = () => {
  router.back(); // 返回上一页
};

// 选择简历
const selectResume = (resumeId) => {
  selectedResumeId.value = resumeId;
  console.log('选择简历:',resumeId);
};

// 预览简历
const previewResume = async (resume) => {
  previewResumeData.value = resume;
  showPreviewDialog.value = true;
};

// 获取用户简历列表 - 新增token参数
const getUserResumes = async (token) => {
  try {
    if (!token) {
      throw new Error('无法获取授权信息');
    }

    // 从token中获取用户ID
    let userId = null;
    try {
      const tokenParts = token.split('.');
      if (tokenParts.length >= 2) {
        const payload = JSON.parse(atob(tokenParts[1]));
        console.log('Token payload:', payload);
        userId = payload.claims?.userId || payload.claims?.id;
      }
    } catch (e) {
      console.error('从token解析用户ID失败:', e);
    }

    console.log('解析到的用户ID:', userId);
    
    if (!userId) {
      console.error('无法获取用户ID');
      ElMessage.error('无法获取用户信息，请重新登录');
      return false;
    }

    console.log('准备调用简历API获取用户简历列表');

    // 尝试获取所有简历，然后在前端过滤当前用户的简历
    try {
      // 调用getAllResume API获取所有简历
      const response = await axios.get('/api/administrator/getAllResume', {
        headers: {
          'Authorization': token
        }
      });

      console.log('API响应状态:', response.status);
      console.log('获取简历响应数据:', response.data);

      // 检查响应是否成功
      if (response.data.code === 200 || response.data.code === 1) {
        let allResumes = response.data.data || [];
        
        if (!Array.isArray(allResumes)) {
          console.log('响应数据不是数组，尝试转换');
          if (allResumes && typeof allResumes === 'object') {
            allResumes = [allResumes]; // 转换为数组
          } else {
            allResumes = [];
          }
        }
        
        // 筛选当前用户的简历
        const currentUserResumes = allResumes.filter(resume => {
          // 根据实际的字段名可能需要调整
          return resume.userId == userId || resume.user_id == userId;
        });
        
        console.log('当前用户的简历:', currentUserResumes);
        
        // 检查是否有简历
        if (currentUserResumes.length > 0) {
          userResumes.value = currentUserResumes;
          // 注意这里使用resumeId或者resume_id
          selectedResumeId.value = currentUserResumes[0].resumeId || currentUserResumes[0].resume_id; 
          return true;
        } else {
          console.log('用户暂无简历');
          userResumes.value = [];
          return false;
        }
      } else {
        console.error('API响应错误:', response.data.msg);
        // 即使API返回错误，也视为"无简历"
        userResumes.value = [];
        return false;
      }
    } catch (error) {
      console.error('获取简历列表失败:', error);
      
      // 显示详细错误信息
      if (error.response) {
        console.error('错误响应:', error.response.data);
        console.error('状态码:', error.response.status);
      }
      
      // 视为"无简历"情况处理
      userResumes.value = [];
      return false;
    }
  } catch (error) {
    console.error('获取简历列表失败:', error);
    userResumes.value = [];
    return false;
  }
};

// 处理投递简历按钮点击
const handleApply = async () => {
  console.log('点击投递按钮');
  
  // 打印所有localStorage键值，帮助调试
  console.log('localStorage中的所有键:');
  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    console.log(`- ${key}: ${localStorage.getItem(key)?.substring(0, 20)}...`);
  }
  
  // 从pinia-token中获取token
  let token = null;
  const piniaTokenStr = localStorage.getItem('pinia-token');
  
  if (piniaTokenStr) {
    try {
      const piniaToken = JSON.parse(piniaTokenStr);
      token = piniaToken.token;
      console.log('从pinia-token解析到的token:', token ? token.substring(0, 20) + '...' : '不存在');
    } catch (e) {
      console.error('解析pinia-token失败:', e);
    }
  }
  
  // 检查登录状态 - 确保token存在
  if (!token) {
    ElMessage.warning('请先登录');
    router.push('/login');
    return;
  }

  try {
    // 获取用户简历列表
    const hasResumes = await getUserResumes(token);
    console.log('获取简历结果:', hasResumes);
    
    if (!hasResumes) {
      // 如果没有简历，提示创建
      userResumes.value = []; // 确保用户简历列表为空
      showResumeDialog.value = true; // 显示对话框，里面会显示"您还没有创建简历"的提示
      return;
    }

    // 有简历，显示简历选择对话框
    showResumeDialog.value = true;
    
  } catch (error) {
    console.error('处理投递请求失败:', error);
    ElMessage.error(error.message || '操作失败，请稍后重试');
  }
};

// 提交投递申请
const submitApplication = async () => {
  if (!selectedResumeId.value || !job.value.id) {
    ElMessage.error('请选择要投递的简历');
    return;
  }

  submitting.value = true;
  try {
    // 从pinia-token中获取token
    let token = null;
    const piniaTokenStr = localStorage.getItem('pinia-token');
    
    if (piniaTokenStr) {
      try {
        const piniaToken = JSON.parse(piniaTokenStr);
        token = piniaToken.token;
      } catch (e) {
        console.error('获取token失败:', e);
      }
    }

    if (!token) {
      throw new Error('登录信息已失效，请重新登录');
    }

    // 从token中获取用户ID
    let userId = null;
    try {
      const tokenParts = token.split('.');
      if (tokenParts.length >= 2) {
        const payload = JSON.parse(atob(tokenParts[1]));
        userId = payload.claims?.userId || payload.claims?.id;
      }
    } catch (e) {
      console.error('从token解析用户ID失败:', e);
    }

    if (!userId) {
      throw new Error('无法获取用户ID');
    }
    console.log(job.value)
    console.log('准备投递简历:', {
      userId: userId,
      resumeId: selectedResumeId.value,
      positionId: job.value.id,
      companyId: job.value.companyId,
      content: job.value.title || '职位申请',
      type: '1', // 根据接口文档，type值为1
      isRead: 0, // 未读状态
      checking: 0, // 待审核状态
      isAgree: 0 // 初始未同意状态
    });

    // 构建请求数据，确保字段名与接口文档完全匹配
    const examineData = {
      userId: parseInt(userId), // 用户ID
      hrId: job.value.hrId ? parseInt(job.value.hrId) : null, // HR ID，如果存在则转换为整数
      positionId: parseInt(job.value.id), // 职位ID
      resumeId: parseInt(selectedResumeId.value), // 简历ID
      companyId: job.value.companyId ? parseInt(job.value.companyId) : null,
      content: job.value.title || '职位申请', // 审核内容
      type: '1', // 审核类型
      isRead: 0, // 是否已读
      checking: 0, // 审核状态
      isAgree: 0 // 是否同意
    };

    console.log('投递数据:', examineData);

    // 发送请求
    const response = await axios.post('/api/examine/addExamine', examineData, {
      headers: {
        'Content-Type': 'application/json', // 确保请求头中包含Content-Type
        'Authorization': token // 添加Authorization头
      }
    });

    console.log('投递响应:', response.data);

    if (response.data.code === 1) {
      ElMessage.success('简历投递成功！');
      showResumeDialog.value = false;
    } else {
      throw new Error(response.data.msg || '投递失败');
    }
  } catch (error) {
    console.error('投递失败:', error);
    ElMessage.error(error.message || '投递失败，请稍后重试');
  } finally {
    submitting.value = false;
  }
};

// 跳转到创建简历页面
const goToCreateResume = () => {
  router.push('/assessment');
  showResumeDialog.value = false;
};

// 格式化日期
const formatDate = (date) => {
  return new Date(date).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// 关闭对话框
const handleCloseDialog = () => {
  showResumeDialog.value = false;
  selectedResumeId.value = null;
  userResumes.value = null; // 重置为 null
};

// 处理聊天窗口关闭
const handleChatClose = () => {
  showChat.value = false;
};
</script>

<style scoped>
/* 修改返回按钮头部样式 */
.back-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 0;
  margin-bottom: 24px;
}

.back-button {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border: 1px solid #e0e0e0;
  background: white;
  color: #333;
  font-size: 15px;
  cursor: pointer;
  border-radius: 8px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.back-button:hover {
  background: #00b38a;
  color: white;
  border-color: #00b38a;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 179, 138, 0.2);
}

.back-button i {
  font-size: 16px;
  transition: transform 0.3s ease;
}

.back-button:hover i {
  transform: translateX(-2px);
}

.header-title {
  font-size: 20px;
  color: #333;
  margin: 0;
  font-weight: 600;
}

/* 修改容器顶部边距 */
.job-detail-container {
  max-width: 1200px;
  margin: 20px auto; /* 修改边距 */
  padding: 0 40px; /* 增加左右内边距 */
  background: #f5f7fa;
  min-height: calc(100vh - 90px);
}

.job-header {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.job-title-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.job-title {
  font-size: 24px;
  color: #333;
  margin: 0;
}

.salary {
  color: #00b38a;
  font-size: 20px;
  font-weight: bold;
}

.job-tags {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.tag {
  color: #666;
  font-size: 14px;
}

.tag i {
  margin-right: 4px;
  color: #999;
}

.action-buttons {
  display: flex;
  gap: 16px;
}

.btn-interest, .btn-apply {
  padding: 10px 24px;
  border-radius: 6px;
  border: none;
  cursor: pointer;
  font-size: 16px;
  transition: all 0.3s;
}

.btn-interest {
  background: #f5f7fa;
  color: #666;
}

.btn-apply {
  background: #00b38a;
  color: white;
}

.section {
  background: white;
  padding: 24px;
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.section-title {
  font-size: 18px;
  color: #333;
  margin-bottom: 16px;
  font-weight: 600;
}

.description ul {
  padding-left: 20px;
  margin: 12px 0;
}

.description li {
  color: #666;
  line-height: 1.8;
  margin-bottom: 8px;
}

.company-header {
  display: flex;
  gap: 16px;
}

.company-logo {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  object-fit: cover;
}

.company-basic h2 {
  margin: 0 0 8px 0;
  font-size: 18px;
}

.company-tags {
  display: flex;
  gap: 12px;
  color: #666;
  font-size: 14px;
}

@media (max-width: 768px) {
  .job-detail-container {
    padding: 0 20px;
    margin: 10px auto;
  }

  .back-header {
    padding: 15px 0;
    margin-bottom: 16px;
  }

  .back-button {
    padding: 8px 16px;
    font-size: 14px;
  }

  .header-title {
    font-size: 18px;
  }
}

/* 新增样式 */
.card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.company-info {
  margin: 20px 0;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.company-name {
  font-size: 18px;
  color: #333;
  margin-bottom: 8px;
}

.company-meta {
  display: flex;
  gap: 20px;
  color: #666;
  font-size: 14px;
}

.job-requirements {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin: 20px 0;
}

.requirement-tag {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  color: #666;
  font-size: 14px;
}

.requirement-tag i {
  color: #00b38a;
}

.description-content {
  color: #666;
  line-height: 1.8;
  white-space: pre-line;
}

.location-content {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #666;
  margin-top: 12px;
}

.location-content i {
  color: #00b38a;
}

.company-detail .company-header {
  margin-bottom: 20px;
}

.company-type {
  color: #666;
  font-size: 14px;
  margin-top: 4px;
}

.company-contact {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.company-contact p {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #666;
}

.company-contact i {
  color: #00b38a;
  width: 16px;
}

.section-title {
  font-size: 18px;
  color: #333;
  margin-bottom: 16px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-title::before {
  content: '';
  width: 4px;
  height: 18px;
  background: #00b38a;
  border-radius: 2px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .job-requirements {
    gap: 8px;
  }
  
  .requirement-tag {
    padding: 6px 12px;
    font-size: 12px;
  }
  
  .company-meta {
    flex-direction: column;
    gap: 8px;
  }
}

.resume-list {
  max-height: 400px;
  overflow-y: auto;
}

.resume-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.resume-item:hover {
  border-color: var(--el-color-primary);
  transform: translateY(-2px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.resume-item.selected {
  border-color: var(--el-color-primary);
  background-color: var(--el-color-primary-light-9);
}

.resume-info h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

.update-time {
  margin: 0;
  font-size: 13px;
  color: #999;
}

.resume-actions {
  display: flex;
  gap: 12px;
}

.no-resume-tip {
  text-align: center;
  padding: 40px 0;
}

.loading-state {
  padding: 20px;
}

/* 添加新的收藏按钮样式 */
.btn-interest {
  padding: 10px 24px;
  border-radius: 6px;
  border: 1px solid #e0e0e0;
  background: #f5f7fa;
  color: #666;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-interest:hover {
  border-color: #ff6b6b;
  color: #ff6b6b;
  background: #fff0f0;
}

.btn-interest.favorited {
  background: #fff0f0;
  color: #ff6b6b;
  border-color: #ff6b6b;
}

.btn-interest i {
  font-size: 18px;
}
</style>
