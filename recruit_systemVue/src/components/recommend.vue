<template>
  <div class="recommend-container">
    <!-- 为您推荐的职业 -->
    <section class="recommend-section">
      <h2 class="section-title">为您推荐的职业</h2>
      <div class="jobs-list">
        <!-- 使用 template 包裹 v-if 和 v-for -->
        <template v-if="isFetchingRecommendedJobs">
          <div class="job-item">
            <p>正在为你推荐职位...</p>
          </div>
        </template>
        <template v-else-if="recommendedJobs.length > 0 && !recommendedJobs[0].message">
          <div
            v-for="(job, index) in recommendedJobs"
            :key="'recommended-' + index"
            class="job-item"
            :class="{ selected: selectedJob === job }"
            @click="selectJob(job)"
          >
            <h3>{{ job.title || '暂无职位名称' }}</h3>
            <p><strong>公司:</strong> {{ job.company || '暂无公司名称' }}</p>
            <p><strong>地点:</strong> {{ job.location || '暂无地址信息' }}</p>
            <p><strong>薪资:</strong> {{ job.salary || '暂无薪资信息' }}</p>
            <p><strong>学历要求:</strong> {{ job.education || '暂无要求' }}</p>
            <p><strong>更新时间:</strong> {{ job.lastActive || '暂无' }}</p>
          </div>
        </template>
        <div v-else class="job-item">
          <p>{{ recommendedJobs[0]?.message || '暂无推荐信息' }}</p>
        </div>
      </div>
    </section>

    <!-- 你可能感兴趣的职业 -->
    <section class="recommend-section">
      <h2 class="section-title">你可能感兴趣的职业</h2>
      <div class="jobs-list">
        <div
          v-for="(job, index) in interestedJobs"
          :key="'interested-' + index"
          class="job-item"
          :class="{ selected: selectedJob === job }"
          @click="selectJob(job)"
        >
          <h3>{{ job.title || '暂无职位名称' }}</h3>
          <p><strong>公司:</strong> {{ job.company || '暂无公司名称' }}</p>
          <p><strong>地点:</strong> {{ job.location || '暂无地址信息' }}</p>
          <p><strong>薪资:</strong> {{ job.salary || '暂无薪资信息' }}</p>
          <p><strong>学历要求:</strong> {{ job.education || '暂无要求' }}</p>
          <p><strong>更新时间:</strong> {{ job.lastActive || '暂无' }}</p>
        </div>
        <div v-if="interestedJobs.length === 0" class="job-item">
          <p>暂无推荐信息</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router'; // 导入 useRouter
import axios from 'axios';

const router = useRouter(); // 初始化 router

// 为您推荐的职业 - 动态数据
const recommendedJobs = ref([]);

// 你可能感兴趣的职业 - 动态数据
const interestedJobs = ref([]);

// 选中的职位
const selectedJob = ref(null);

// 是否正在加载推荐职位
const isFetchingRecommendedJobs = ref(true);

// 选择职位的方法
const selectJob = (job) => {
  selectedJob.value = job;
  // 导航到 jobDetail.vue 并传递职位信息
  router.push({
    path: '/job/detail',
    query: {
      id: job.id,
      title: job.title || '',
      company: job.company || '',
      salary: job.salary || '',
      address: job.location || '',
      education: job.education || '',
      description: job.description || '',
      hiringManager: job.hiringManager || '',
      lastActive: job.lastActive || job.last_active || '',
      sourcePath: router.currentRoute.value.path
    }
  });
};

// 获取当前用户的ID
const getCurrentUserId = async () => {
  try {
    const userResponse = await axios.get('/api/user/userInfo', {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('token')}` // 使用存储的token来进行授权
      }
    });
    console.log('获取用户信息成功：', userResponse.data);
    if (userResponse.data && userResponse.data.data && userResponse.data.data.userId) {
      return userResponse.data.data.userId;
    } else {
      throw new Error('获取用户信息失败，数据格式错误');
    }
  } catch (error) {
    console.error('获取用户信息失败:', error);
    throw error;
  }
};

// 获取为您推荐的职业数据
const fetchRecommendedJobs = async () => {
  try {
    isFetchingRecommendedJobs.value = true; // 设置加载状态
    const userId = await getCurrentUserId();
    const response = await axios.post('/pY-api/get_rec', { user_id: userId }, {
      headers: {
        'Content-Type': 'application/json'
      },
      timeout:600000
    });
    console.log('获取到的职位数据：', response.data);
    if (response.data.code === 1) {
      recommendedJobs.value = response.data.positions.map(position => ({
        id: position.id, // 确保职位有 id 字段
        title: position.title,
        salary: position.salary,
        company: position.company,
        location: position.address,
        education: position.education,
        lastActive: position.last_active,
        description: position.description || '', // 确保职位有 description 字段
        hiringManager: position.hiringManager || '' // 确保职位有 hiringManager 字段
      }));
    } else if (response.data.code === 0) {
      recommendedJobs.value = [{ message: '还没推荐，请前往能力评估上传简历' }];
    } else {
      console.error('获取数据失败:', response.data.message);
    }
  } catch (error) {
    console.error('请求失败:', error);
  } finally {
    isFetchingRecommendedJobs.value = false; // 无论成功或失败，都设置为 false
  }
};

// 获取你可能感兴趣的职业数据
const fetchInterestedJobs = async () => {
  try {
    const userId = await getCurrentUserId();
    const response = await axios.post('/pY-api/get_job', { user_id: userId }, {
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    if (response.data.code === 1) {
      interestedJobs.value = response.data.positions.map(position => ({
        id: position.id, // 确保职位有 id 字段
        title: position.title,
        salary: position.salary,
        company: position.company,
        location: position.address,
        education: position.education,
        lastActive: position.last_active,
        description: position.description || '', // 确保职位有 description 字段
        hiringManager: position.hiringManager || '' // 确保职位有 hiringManager 字段
      }));
    } else {
      console.error('获取数据失败:', response.data.message);
    }
  } catch (error) {
    console.error('请求失败:', error);
  }
};

// 组件挂载时获取数据
onMounted(() => {
  fetchRecommendedJobs();
  fetchInterestedJobs();
});
</script>

<style scoped>
.recommend-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.recommend-section {
  margin-bottom: 40px;
}

.section-title {
  font-size: 26px;
  font-weight: 700;
  color: #333;
  margin: 0 0 10px;
}

.jobs-list {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-bottom: 40px;
}

.job-item {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.job-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  border-color: #00b38a;
}

.job-item h3 {
  color: #2c3e50;
  font-size: 18px;
  margin-bottom: 16px;
  font-weight: 600;
}

.job-item p {
  color: #666;
  margin: 8px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.job-item p strong {
  color: #00b38a;
  min-width: 65px;
  font-weight: 500;
}

.tag {
  background: #f8f9fc;
  color: #00b38a;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  margin-right: 5px;
  border: 1px solid #eaeef2;
}

@media (max-width: 1024px) {
  .jobs-list {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .jobs-list {
    grid-template-columns: 1fr;
  }
  
  .section-title {
    font-size: 24px;
  }
}
</style>