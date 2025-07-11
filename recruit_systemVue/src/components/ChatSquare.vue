<template>
  <div class="news-container">
    
    <!-- 顶部标题 -->
    <div class="news-header">
      <h1>Offer资讯</h1>
      <el-button type="primary" class="media-coop-btn">媒体合作</el-button>
    </div>

    <!-- 主要分类 -->
    <div class="category-section">
      <!-- 主分类按钮组 -->
      <div class="main-categories">
        <button 
          v-for="category in mainCategories" 
          :key="category.value"
          :class="['category-btn', { active: activeMainCategory === category.value }]"
          @click="handleMainCategoryChange(category.value)"
        >
          {{ category.label }}
        </button>
      </div>

      <!-- 子分类按钮组 -->
      <div class="sub-categories">
        <button 
          v-for="category in dynamicSubCategories" 
          :key="category.value"
          :class="['sub-category-btn', { active: activeSubCategory === category.value }]"
          @click="handleSubCategoryChange(category.value)"
        >
          {{ category.label }}
        </button>
      </div>
    </div>

    <!-- 内容区域 -->
    <div class="content-wrapper">
      <!-- 左侧新闻列表 -->
      <div class="news-list" v-loading="loading">
        <div v-if="filteredNews.length === 0" class="empty-state">
          <el-empty description="暂无相关咨询" />
        </div>
        <div 
          v-for="news in filteredNews" 
          :key="news.id" 
          class="news-item" 
          @click="showNewsDetail(news)"
        >
          <div class="news-content">
            <div class="news-title">
              <el-tag v-if="isHotNews(news)" size="small" type="danger" effect="dark">热门</el-tag>
              <h3>{{ news.title }}</h3>
            </div>
            <p class="news-summary">{{ news.context }}</p>
            <div class="news-meta">
              <span class="source" v-if="news.adminId">
                <el-icon><User /></el-icon>
                ID: {{ news.adminId }}
              </span>
              <span class="time" v-if="news.createTime">
                <el-icon><Clock /></el-icon>
                {{ formatDate(news.createTime) }}
              </span>
              <span class="views">
                <el-icon><View /></el-icon>
                {{ news.count || 0 }}阅读
              </span>
            </div>
          </div>
        </div>

        <!-- 分页器 -->
        <div class="pagination" v-if="filteredNews.length > 0">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
            background
            layout="prev, pager, next"
            @current-change="handlePageChange"
          />
        </div>
      </div>

      <!-- 右侧热门推荐 -->
      <div class="sidebar">
        <div class="hot-recommend">
          <h3 class="sidebar-title">
            <el-icon><Histogram /></el-icon>
            热门推荐
          </h3>
          <ul class="hot-list">
            <li v-for="(item, index) in hotRecommends" :key="item.id" @click="showNewsDetail(item)">
              <span class="hot-rank" :class="{ 'top3': index < 3 }">{{ index + 1 }}</span>
              <span class="hot-title">{{ item.title }}</span>
              <span class="hot-views">{{ item.count || 0 }}阅读</span>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <!-- 咨询详情对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="currentNews.title || '咨询详情'"
      width="60%"
      destroy-on-close
    >
      <div class="news-detail">
        <div v-if="currentNews.aaa" class="news-category">
          <el-tag>{{ currentNews.aaa }}</el-tag>
        </div>
        <div class="news-content">
          <p v-html="formatContent(currentNews.context || '')"></p>
        </div>
        <div class="news-footer">
          <div class="views">
            <el-icon><View /></el-icon>
            浏览量: {{ currentNews.count || 0 }}
          </div>
          <div class="time" v-if="currentNews.createTime">
            <el-icon><Clock /></el-icon>
            发布时间: {{ formatDate(currentNews.createTime) }}
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { View, Clock, Picture, House, Histogram, User } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 加载状态
const loading = ref(false)

// 对话框
const dialogVisible = ref(false)
const currentNews = ref({})

// 分页相关
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 活动标签
const activeMainCategory = ref('all')
const activeSubCategory = ref('all')

// 所有通知数据
const allNotices = ref([])

// 获取所有通知数据
const fetchAllNotices = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/notice/getAllNotice')
    if (response.data.code === 1) {
      allNotices.value = response.data.data || []
      console.log('获取到的通知数据:', allNotices.value)
    } else {
      ElMessage.error(response.data.msg || '获取通知失败')
    }
  } catch (error) {
    console.error('获取通知错误:', error)
    ElMessage.error('获取通知失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  try {
    const date = new Date(dateString)
    return date.toISOString().split('T')[0]
  } catch (error) {
    return dateString
  }
}

// 格式化内容，将换行符转换为<br>
const formatContent = (content) => {
  if (!content) return ''
  return content.replace(/\n/g, '<br>')
}

// 处理分类变化
const handleMainCategoryChange = (value) => {
  activeMainCategory.value = value
  currentPage.value = 1 // 重置页码
}

const handleSubCategoryChange = (value) => {
  activeSubCategory.value = value
  currentPage.value = 1 // 重置页码
}

// 判断是否为热门新闻（阅读量超过一定阈值）
const isHotNews = (news) => {
  return news.count && news.count > 10
}

// 显示新闻详情并增加阅读计数
const showNewsDetail = async (news) => {
  currentNews.value = { ...news }
  dialogVisible.value = true
  
  try {
    // 获取最新的通知数据，确保计数准确
    const response = await axios.get(`/api/notice/getNoticeById?id=${news.id}`)
    if (response.data.code === 1) {
      const updatedNews = response.data.data
      
      // 更新计数
      const updateData = {
        ...updatedNews,
        count: (updatedNews.count || 0) + 1
      }
      
      // 调用更新接口
      const updateResponse = await axios.put('/api/notice/updateNotice', updateData)
      if (updateResponse.data.code === 1) {
        console.log('阅读计数已更新')
        
        // 更新当前显示的数据
        currentNews.value.count = updateData.count
        
        // 更新本地数据
        const index = allNotices.value.findIndex(item => item.id === news.id)
        if (index !== -1) {
          allNotices.value[index].count = updateData.count
        }
      }
    }
  } catch (error) {
    console.error('更新阅读计数错误:', error)
  }
}

// 处理分页变化
const handlePageChange = (page) => {
  currentPage.value = page
}

// 主分类（固定）
const mainCategories = [
  { label: '全部资讯', value: 'all' }
  // 其他静态主分类可以在这里添加
]

// 动态生成的分类
const dynamicCategories = computed(() => {
  // 从所有通知中提取不同的aaa值作为分类
  const categories = new Set()
  categories.add('all') // 添加"全部"选项
  
  allNotices.value.forEach(notice => {
    if (notice.aaa && notice.aaa !== 'banner') {
      categories.add(notice.aaa)
    }
  })
  
  return Array.from(categories).map(category => {
    return {
      label: category === 'all' ? '全部' : category,
      value: category
    }
  })
})

// 动态子分类（基于aaa字段）
const dynamicSubCategories = computed(() => {
  return dynamicCategories.value
})

// 根据分类筛选新闻
const filteredNews = computed(() => {
  let filtered = allNotices.value.filter(notice => {
    // 排除轮播图（banner）
    if (notice.aaa === 'banner') {
      return false
    }
    
    // 主分类筛选
    if (activeMainCategory.value !== 'all') {
      // 如果实现了主分类，这里添加相应的筛选逻辑
      // 目前只有"全部"一个主分类，所以暂不筛选
    }
    
    // 子分类筛选（基于aaa字段）
    if (activeSubCategory.value !== 'all') {
      if (notice.aaa !== activeSubCategory.value) {
        return false
      }
    }
    
    return true
  })
  
  // 按创建时间降序排序
  filtered.sort((a, b) => {
    return new Date(b.createTime || 0) - new Date(a.createTime || 0)
  })
  
  // 计算总数（用于分页）
  total.value = filtered.length
  
  // 分页
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  
  return filtered.slice(start, end)
})

// 热门推荐（阅读量最高的5条）
const hotRecommends = computed(() => {
  return [...allNotices.value]
    .filter(notice => notice.aaa !== 'banner') // 排除轮播图
    .sort((a, b) => (b.count || 0) - (a.count || 0)) // 按阅读量降序排序
    .slice(0, 5) // 取前5条
})

// 当组件挂载时获取数据
onMounted(() => {
  fetchAllNotices()
})

// 监听分类变化，重新获取数据
watch([activeMainCategory, activeSubCategory], () => {
  currentPage.value = 1 // 重置分页
})
</script>

<style scoped>
.news-container {
  max-width: 1200px;
  margin: 80px auto 0;
  padding: 24px;
  min-height: calc(100vh - 80px);
  background-color: #f5f7fa;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.news-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 16px 0;
  border-bottom: 2px solid #e4e7ed;
}

.news-header h1 {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  position: relative;
}

.news-header h1::after {
  content: '';
  position: absolute;
  bottom: -18px;
  left: 0;
  width: 40%;
  height: 2px;
  background: var(--el-color-primary);
}

.media-coop-btn {
  padding: 10px 20px;
  font-weight: 500;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.category-section {
  margin: 24px 0;
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.main-categories {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.category-btn {
  padding: 10px 24px;
  font-size: 15px;
  font-weight: 600;
  color: #606266;
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.category-btn:hover {
  color: var(--el-color-primary);
  border-color: var(--el-color-primary-light-5);
  background: var(--el-color-primary-light-9);
  transform: translateY(-2px);
}

.category-btn.active {
  color: #409EFF;
  background: rgba(64, 158, 255, 0.1);
  border-color: var(--el-color-primary);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
  font-weight: 700;
}

.sub-categories {
  display: flex;
  justify-content: center;
  gap: 16px;
  flex-wrap: wrap;
}

.sub-category-btn {
  padding: 8px 20px;
  font-size: 14px;
  font-weight: 600;
  color: #606266;
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.sub-category-btn:hover {
  color: var(--el-color-success);
  border-color: var(--el-color-success-light-5);
  background: var(--el-color-success-light-9);
  transform: translateY(-2px);
}

.sub-category-btn.active {
  color: #67C23A;
  background: rgba(103, 194, 58, 0.1);
  border-color: var(--el-color-success);
  box-shadow: 0 2px 8px rgba(103, 194, 58, 0.1);
  font-weight: 700;
}

.content-wrapper {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 24px;
}

.news-list {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  min-height: 500px;
}

.news-item {
  padding: 24px;
  border-radius: 8px;
  margin-bottom: 16px;
  border: 1px solid #ebeef5;
  cursor: pointer;
  transition: all 0.3s ease;
}

.news-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: var(--el-color-primary-light-7);
}

.news-title {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
}

.news-title h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-left: 8px;
}

.news-summary {
  color: #606266;
  font-size: 14px;
  line-height: 1.8;
  margin-bottom: 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
}

.news-meta {
  padding-top: 12px;
  border-top: 1px dashed #ebeef5;
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #909399;
}

.news-meta .el-icon {
  margin-right: 4px;
}

.sidebar {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  height: fit-content;
}

.sidebar-title {
  padding-bottom: 16px;
  border-bottom: 2px solid #ebeef5;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.hot-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.hot-list li {
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.hot-list li:hover {
  background: #f5f7fa;
  transform: translateX(4px);
}

.hot-rank {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: #909399;
  color: white;
  border-radius: 4px;
  font-weight: 600;
  margin-right: 12px;
}

.hot-rank.top3 {
  background: linear-gradient(135deg, #ff6b6b 0%, #ff8e8e 100%);
  box-shadow: 0 2px 6px rgba(255, 107, 107, 0.2);
}

.hot-title {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.hot-views {
  font-size: 12px;
  color: #909399;
  margin-left: 8px;
}

.pagination {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #ebeef5;
  display: flex;
  justify-content: center;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

/* 详情弹窗样式 */
.news-detail {
  padding: 20px;
}

.news-category {
  margin-bottom: 16px;
}

.news-content {
  font-size: 16px;
  line-height: 1.8;
  margin-bottom: 24px;
  color: #333;
}

.news-footer {
  display: flex;
  justify-content: space-between;
  padding-top: 16px;
  border-top: 1px dashed #ebeef5;
  color: #909399;
  font-size: 14px;
}

.news-footer .el-icon {
  margin-right: 6px;
}

/* 响应式优化 */
@media (max-width: 1024px) {
  .news-container {
    margin-top: 60px;
    padding: 16px;
  }

  .content-wrapper {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .news-container {
    margin-top: 50px;
    padding: 12px;
  }

  .news-header h1 {
    font-size: 24px;
  }

  .news-item {
    padding: 16px;
  }

  .category-section {
    padding: 16px;
  }

  .main-categories,
  .sub-categories {
    overflow-x: auto;
    justify-content: flex-start;
    padding-bottom: 8px;
    margin-bottom: 16px;
  }

  .main-categories::-webkit-scrollbar,
  .sub-categories::-webkit-scrollbar {
    display: none;
  }

  .category-btn {
    padding: 8px 16px;
    font-size: 14px;
    white-space: nowrap;
  }

  .sub-category-btn {
    padding: 6px 14px;
    font-size: 13px;
    white-space: nowrap;
  }
}
</style>