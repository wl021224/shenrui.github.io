<template>
  <div class="carousel-container">
    <!-- 简化的轮播图组件 -->
    <el-carousel 
      :interval="4000" 
      arrow="always" 
      height="500px" 
      class="main-carousel"
    >
      <el-carousel-item v-for="(image, index) in imageUrls" :key="index">
        <div class="image-container">
          <img 
            :src="image" 
            :alt="`轮播图 ${index + 1}`"
            @error="handleImageError($event, index)"
          />
        </div>
      </el-carousel-item>
    </el-carousel>
    
    <!-- 调试信息 - 默认关闭 -->
    <div v-if="debug" class="debug-info">
      <h3>轮播图调试信息</h3>
      <p>图片数量: {{ imageUrls.length }}</p>
      <div v-for="(url, index) in imageUrls" :key="index" class="debug-item">
        <div>图片 {{ index + 1 }}: {{ url }}</div>
        <button @click="testImage(url)">测试图片</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { ElMessage } from 'element-plus';

export default {
  name: 'Swiper',
  data() {
    return {
      rawImages: [],
      debug: false,
      loading: false,
      // 设置默认图片，确保轮播图始终有内容
      defaultImages: [
      ]
    };
  },
  computed: {
    // 计算最终显示的图片URL列表
    imageUrls() {
      if (this.rawImages.length > 0) {
        return this.rawImages;
      }
      return this.defaultImages;
    }
  },
  mounted() {
    this.fetchImages();
  },
  methods: {
    async fetchImages() {
      try {
        this.loading = true;
        const response = await axios.get('/api/notice/getAllNotice');
        
        if (response.data && response.data.code === 1) {
          // 提取并处理图片URL
          const images = response.data.data
            .filter(item => item.title === '轮播图' && item.picture)
            .map(item => this.formatImageUrl(item.picture));
            
          console.log('处理后的图片URL:', images);
            
          if (images.length > 0) {
            this.rawImages = images;
          } else {
            console.warn('未找到有效的轮播图数据');
          }
        } else {
          console.error('获取轮播图数据失败:', response.data);
        }
      } catch (error) {
        console.error('轮播图请求错误:', error);
        ElMessage.error('加载轮播图失败');
      } finally {
        this.loading = false;
      }
    },
    
    // 格式化图片URL确保完整路径
    formatImageUrl(url) {
      if (!url) return '';
      
      // 已经是完整URL则直接返回
      if (url.startsWith('http')) {
        return url;
      }
      
      // 确保URL格式正确
      if (!url.startsWith('/')) {
        url = '/' + url;
      }
      
      // 返回完整URL
      return `http://127.0.0.1:8088${url}`;
    },
    
    // 图片加载错误处理
    handleImageError(event, index) {
      console.error(`图片加载失败 (${index}): ${this.imageUrls[index]}`);
      // 替换为默认图片
      event.target.src = 'https://via.placeholder.com/1200x500?text=图片加载失败';
    },
    
    // 测试图片是否可访问
    testImage(url) {
      window.open(url, '_blank');
    }
  }
};
</script>

<style scoped>
.carousel-container {
  width: 100%;
  margin: 0;
  padding: 0;
  position: relative;
}

.main-carousel {
  width: 100%;
  height: 500px;
}

/* 图片容器样式 - 简化优化 */
.image-container {
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f0f2f5;
  overflow: hidden;
}

.image-container img {
  width: 100%;
  height: 100%;
  object-fit: contain; /* 确保图片100%显示 */
}

/* Element Plus 轮播图样式覆盖 */
:deep(.el-carousel__container) {
  height: 500px !important;
}

:deep(.el-carousel__item) {
  overflow: hidden;
}

/* 美化箭头按钮 */
:deep(.el-carousel__arrow) {
  background-color: rgba(0, 0, 0, 0.3);
  width: 44px;
  height: 44px;
  border-radius: 50%;
  font-size: 22px;
  transition: all 0.3s;
}

:deep(.el-carousel__arrow:hover) {
  background-color: rgba(0, 0, 0, 0.5);
}

/* 移除指示器 */
:deep(.el-carousel__indicators) {
  display: none;
}

/* 调试信息样式 */
.debug-info {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: rgba(0, 0, 0, 0.75);
  color: #fff;
  padding: 15px;
  border-radius: 8px;
  max-width: 500px;
  max-height: 400px;
  overflow-y: auto;
  z-index: 9999;
  font-size: 12px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .main-carousel,
  :deep(.el-carousel__container) {
    height: 300px !important;
  }
}
</style>
