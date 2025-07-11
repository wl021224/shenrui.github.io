<template>
  <div class="home-page">
    <!-- 导航栏不在此组件中，假设是在外层App.vue中 -->
    
    <!-- 搜索区域 - 使用推荐页面的筛选组件 -->
    <div class="search-section">
      <div class="search-container">
        <el-input
          v-model="searchQuery"
          placeholder="搜索职位、公司、地点..."
          :prefix-icon="Search"
          clearable
          @input="debounceSearch"
          class="search-input"
        >
          <template #append>
            <el-button type="primary" :icon="Search">搜索</el-button>
          </template>
        </el-input>
      </div>
    </div>
    
    <!-- 城市选择弹窗 -->
    <el-dialog
      v-model="showCitySelector"
      title="选择地区"
      width="800px"
      class="region-selector-dialog"
      :close-on-click-modal="false"
    >
      <div class="region-selector">
        <!-- 搜索框 -->
        <div class="search-section">
          <el-input
            v-model="citySearchQuery"
            placeholder="搜索城市..."
            :prefix-icon="Search"
            clearable
            class="search-input"
          >
            <template #append>
              <el-button :icon="Search">搜索</el-button>
            </template>
          </el-input>
        </div>

        <!-- 当前选择 -->
        <div class="current-selection" v-if="selectedProvince">
          <el-tag class="selection-tag" type="info">
            {{ selectedRegion }}
          </el-tag>
          <el-icon><ArrowRight /></el-icon>
          <el-tag class="selection-tag" type="success">
            {{ selectedProvince }}
          </el-tag>
          <el-icon v-if="selectedCity"><ArrowRight /></el-icon>
          <el-tag v-if="selectedCity" class="selection-tag" type="primary">
            {{ selectedCity }}
          </el-tag>
        </div>

        <!-- 热门城市 -->
        <div class="hot-cities">
          <div class="section-title">
            <el-icon><Star /></el-icon>
            热门城市
          </div>
          <div class="hot-cities-grid">
            <div
              v-for="city in hotCities"
              :key="city"
              class="pill-button"
              :class="{ active: selectedLocation === city }"
              @click="selectCity(city)"
            >
              {{ city }}
            </div>
          </div>
        </div>

        <!-- 省份和城市选择区域 -->
        <div class="region-container">
          <div class="regions-list">
            <div
              v-for="(provinces, region) in provinceData"
              :key="region"
              class="region-group"
            >
              <div class="region-title">{{ region }}</div>
              <div class="provinces-list">
                <div
                  v-for="(cities, province) in provinces"
                  :key="province"
                  class="province-group"
                >
                  <div 
                    class="province-name"
                    :class="{ active: selectedProvince === province }"
                    @click="handleProvinceSelect(region, province)"
                  >
                    {{ province }}
                    <el-icon class="expand-icon" :class="{ expanded: selectedProvince === province }">
                      <ArrowRight />
                    </el-icon>
                  </div>
                  
                  <transition name="expand">
                    <div v-show="selectedProvince === province" class="cities-grid">
                      <div
                        v-for="city in cities"
                        :key="city.code"
                        class="city-item"
                        :class="{ active: selectedCity === city.name }"
                        @click="handleCitySelect(city.name)"
                      >
                        {{ city.name }}
                      </div>
                    </div>
                  </transition>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 搜索结果 -->
        <div class="search-results" v-if="citySearchQuery && searchResults.length">
          <div class="section-title">搜索结果</div>
          <div class="search-results-list">
            <div 
              v-for="result in searchResults" 
              :key="`${result.type}-${result.name}`"
              class="search-result-item"
              @click="handleSearchResultClick(result)"
            >
              <span v-if="result.type === 'province'" class="result-province">
                {{ result.name }}
              </span>
              <span v-else class="result-city">
                {{ result.name }} <span class="result-province-small">- {{ result.province }}</span>
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部操作栏 -->
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="resetAndClose">重 置</el-button>
          <el-button @click="resetAndClose">取 消</el-button>
          <el-button 
            type="primary" 
            @click="confirmSelection"
            :disabled="!selectedCity && !selectedProvince"
          >
            确 定
          </el-button>
        </div>
      </template>
    </el-dialog>
    
    <!-- 首先显示轮播图区域 -->
    <div class="swiper-section">
      <Swiper />
    </div>
    
    <!-- 然后是分类区域 -->
    <div class="category-section">
      <div class="category-header">
        <h2 class="section-title">探索职业分类</h2>
        <p class="section-subtitle">寻找适合你的职业方向</p>
      </div>
      
      <div class="category-layout">
        <!-- 左侧主分类 -->
        <div class="category-sidebar">
          <h3 class="sidebar-title">职业分类</h3>
          <ul class="main-categories-list">
            <li 
              v-for="(category, index) in mainCategories" 
              :key="category.id"
              :class="{ active: currentMainCategory === index }"
              @click="selectMainCategory(index)"
            >
              {{ category.name }}
              <span class="arrow">›</span>
            </li>
          </ul>
        </div>
        
        <!-- 右侧子分类 -->
        <div class="category-content" v-if="currentMainCategory !== null">
          <h3 class="content-title">{{ mainCategories[currentMainCategory].name }}</h3>
          <div class="subcategories-grid">
            <button 
              v-for="subCategory in currentSubCategories" 
              :key="subCategory.id"
              :class="{ active: selectedSubCategory === subCategory.id }"
              @click="selectSubCategory(subCategory)"
            >
              {{ subCategory.name }}
            </button>
          </div>
        </div>
        
        <!-- 右侧默认内容 -->
        <div class="category-content empty-state" v-else>
          <div class="placeholder-content">
            <i class="el-icon-s-grid"></i>
            <p>请从左侧选择职业类别</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 分类选择标签 -->
    <div class="selected-category-tags" v-if="selectedCategoryPath">
      <div class="container">
        <span class="path-text">当前筛选: {{ selectedCategoryPath }}</span>
        <button class="clear-btn" @click="clearCategorySelection">清除筛选</button>
      </div>
    </div>
    
    <!-- 在热门职位区域上方添加令牌过期警告 -->
    <div class="token-warning" v-if="showTokenWarning">
      <div class="warning-content">
        <i class="el-icon-warning"></i>
        <div class="warning-text">
          <h3>登录状态异常</h3>
          <p>{{ tokenError || '您的登录状态已失效，请重新登录' }}</p>
        </div>
        <button class="refresh-btn" @click="refreshToken">重新登录</button>
      </div>
    </div>
    
    <!-- 职位列表区域 -->
    <main class="content">
      <div class="section-header">
        <h2 class="section-title">热门职位推荐</h2>
        <p class="section-subtitle">更新于今日 10:00</p>
      </div>
      
      <!-- 添加筛选区域 -->
      <div class="filter-section">
        <div class="selected-filters" v-if="hasActiveFilters">
          <el-tag
            v-if="selectedSalary"
            closable
            @close="selectedSalary = ''"
            class="filter-tag"
          >
            薪资: {{ selectedSalary }}
          </el-tag>
          
          <el-tag
            v-if="selectedEducation"
            closable
            @close="selectedEducation = ''"
            class="filter-tag"
          >
            学历: {{ selectedEducation }}
          </el-tag>
          
          <el-tag
            v-if="selectedIndustry"
            closable
            @close="selectedIndustry = ''"
            class="filter-tag"
          >
            行业: {{ selectedIndustry }}
          </el-tag>
          
          <el-tag
            v-if="selectedLocation"
            closable
            @close="selectedLocation = ''"
            class="filter-tag"
          >
            地区: {{ selectedLocation }}
          </el-tag>
          
          <el-button
            type="text"
            size="small"
            @click="clearAllFilters"
            class="clear-filters"
          >
            清除所有筛选
          </el-button>
        </div>

        <el-form :inline="true" class="filter-form">
          <el-form-item>
            <el-button 
              @click="showCitySelector = true" 
              class="city-select-btn"
              :type="selectedLocation ? 'primary' : 'default'"
            >
              <el-icon><Location /></el-icon>
              {{ selectedLocation || '选择城市' }}
            </el-button>
          </el-form-item>

          

          <el-form-item>
            <el-select v-model="selectedSalary" placeholder="薪资范围" clearable>
              <el-option value="" label="不限薪资"/>
              <el-option 
                v-for="range in [
                  '3k以下',
                  '3-5k',
                  '5-10k',
                  '10-15k',
                  '15-20k',
                  '20-30k',
                  '30-50k',
                  '50k以上'
                ]" 
                :key="range" 
                :value="range" 
                :label="range"
              />
            </el-select>
          </el-form-item>

          <el-form-item>
            <el-select v-model="selectedEducation" placeholder="学历要求" clearable>
              <el-option value="" label="不限学历"/>
              <el-option 
                v-for="edu in [
                  '初中及以下',
                  '中专/中技',
                  '高中',
                  '大专',
                  '本科',
                  '硕士',
                  '博士'
                ]" 
                :key="edu" 
                :value="edu" 
                :label="edu"
              />
            </el-select>
          </el-form-item>
        </el-form>
      </div>
      
      <div class="jobs-list">
        <div v-if="showNoResults" class="no-results">
          <p>抱歉,未找到"{{ query }}"相关职位</p>
        </div>
        <div
          v-else
          v-for="job in paginatedPositions"
          :key="job.id"
          class="job-item"
          :class="{ selected: selectedJob === job }"
          @click="selectJob(job)"
        >
          <h3>{{ job.title || '暂无职位名称' }}</h3>
          <p><strong>公司:</strong> {{ job.company || '暂无公司名称' }}</p>
          <p><strong>地点:</strong> {{ job.address || '暂无地址信息' }}</p>
          <p><strong>薪资:</strong> {{ job.salary || '暂无薪资信息' }}</p>
          <p><strong>学历要求:</strong> {{ job.education || '暂无要求' }}</p>
          <p><strong>更新时间:</strong> {{ job.lastActive || '暂无' }}</p>
        </div>
      </div>
      <div class="pagination" v-if="!showNoResults && totalPages > 1">
        <button @click="prevPage" :disabled="currentPage === 1">上一页</button>
        <button
          v-for="page in displayedPages"
          :key="page"
          :class="{
            'active': currentPage === page,
            'ellipsis': page === '...'
          }"
          @click="page !== '...' && goToPage(page)"
          class="page-number"
        >
          {{ page }}
        </button>
        <button @click="nextPage" :disabled="currentPage === totalPages">下一页</button>
      </div>
    </main>
    
    <footer class="footer">
      <div class="footer-content">
        <h2>关于 offer帮</h2>
        <p>offer帮是一个专业的招聘网站，致力于为求职者和雇主提供高效、便捷的招聘服务。我们拥有丰富的职位资源和强大的搜索功能，帮助您快速找到理想的工作或人才。</p>
      </div>
    </footer>
  </div>
</template>

<script>
import Swiper from './Swiper.vue';
import SearchBar from './SearchBar.vue';
import axios from "axios"; 
import { ref, computed, onMounted, watch } from 'vue'
import { debounce } from 'lodash'
import { Search, Location, ArrowRight, Star } from '@element-plus/icons-vue'
import address from "@/assets/address.json"
import { ElMessage } from 'element-plus'

export default {
  name: 'Home',
  components: {
    SearchBar,
    Swiper,
    Search,
    Location,
    ArrowRight,
    Star
  },

  created() {
    this.debounceSearch = debounce(this.onSearch, 300);
  },
  
  data() {
    return {
      Search: Search,
      // 多级分类数据结构
      mainCategories: [
        {
          id: 'internet',
          name: '互联网/AI',
          subCategories: [
            { 
              id: 'frontend', 
              name: '前端开发',
              keywords: ['web前端', '前端开发', 'vue前端', '微信小程序']
            },
            { 
              id: 'backend', 
              name: '后端开发',
              keywords: ['java', 'php后端', 'JAVA初级']
            },
            { 
              id: 'operations', 
              name: '运维/测试',
              keywords: ['运维工程师', 'IT运维', '软件测试']
            },
            { 
              id: 'network', 
              name: '网络/通信',
              keywords: ['网络工程师', '5g通信']
            },
            { 
              id: 'game', 
              name: '游戏开发',
              keywords: ['unity工程师']
            },
            { 
              id: 'other', 
              name: '其他',
              keywords: ['电气工程师']
            }
          ]
        },
        {
          id: 'electronics',
          name: '电子/电气/通信',
          subCategories: [
            { id: 'hardware', name: '硬件工程师' },
            { id: 'electronic', name: '电子工程师' },
            { id: 'electric', name: '电气工程师' },
            { id: 'comm', name: '通信工程师' },
            { id: 'iot', name: '物联网工程师' }
          ]
        },
        {
          id: 'product',
          name: '产品',
          subCategories: [
            { id: 'product_manager', name: '产品经理' },
            { id: 'product_specialist', name: '产品专员/助理' },
            { id: 'product_design', name: '产品设计师' }
          ]
        },
        {
          id: 'customer_service',
          name: '客服/运营',
          subCategories: [
            { id: 'customer_rep', name: '客服专员' },
            { id: 'customer_manager', name: '客服主管' },
            { id: 'operations_specialist', name: '运营专员' },
            { id: 'operations_manager', name: '运营经理' }
          ]
        },
        {
          id: 'sales',
          name: '销售',
          subCategories: [
            { id: 'sales_rep', name: '销售专员' },
            { id: 'tele_sales', name: '电话销售' },
            { id: 'online_sales', name: '网络销售' }
          ]
        },
        {
          id: 'hr',
          name: '人力/行政/法务',
          subCategories: [
            { id: 'hr_specialist', name: '人力资源专员/助理' },
            { id: 'hr_manager', name: '人力资源经理/主管' },
            { id: 'hr_director', name: '人力资源总监' },
            { id: 'recruiter', name: '招聘' },
            { id: 'admin', name: '行政' },
            { id: 'legal', name: '法务' },
            { id: 'hrbp', name: 'HRBP' },
            { id: 'training', name: '培训' },
            { id: 'compensation', name: '员工关系' }
          ]
        },
        {
          id: 'finance',
          name: '财务/审计/税务',
          subCategories: [
            { id: 'accounting', name: '会计' },
            { id: 'finance', name: '总账会计' },
            { id: 'cost', name: '成本会计' }
          ]
        },
        {
          id: 'manufacturing',
          name: '生产/制造',
          subCategories: [
            { id: 'supervisor', name: '管工/操作工' },
            { id: 'packaging', name: '包装工' },
            { id: 'apprentice', name: '学徒工' }
          ]
        },
        {
          id: 'retail',
          name: '零售/生活服务',
          subCategories: [
            { id: 'store_manager', name: '店员/营业员' },
            { id: 'cashier', name: '收银' },
            { id: 'shopping_guide', name: '导购' }
          ]
        },
        {
          id: 'food',
          name: '餐饮',
          subCategories: [
            { id: 'waiter', name: '服务员' },
            { id: 'cashier_food', name: '收银' },
            { id: 'reception', name: '礼仪/迎宾/接待' }
          ]
        }
      ],
      currentMainCategory: null,
      selectedSubCategory: null,
      selectedCategoryPath: '',
      
      // 原有数据
      query: '',
      positionData: [],
      filteredData: [],
      currentPage: 1,
      pageSize: 12,
      selectedJob: null,
      showNoResults: false,
      
      // 添加登录状态属性
      isLoggedIn: false,
      
      // 添加令牌相关状态
      tokenError: null,
      showTokenWarning: false,
      
      // 添加城市选择相关数据
      cities: ['全部', '北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安', '厦门', '长沙', '苏州', '天津', '重庆', '南京'],
      selectedCity: '全部',
      
      // 新增的筛选相关数据
      searchQuery: '',
      selectedSalary: '',
      selectedEducation: '',
      selectedIndustry: '',
      selectedLocation: '',
      showCitySelector: false,
      
      // 添加预设选项
      presetOptions: {
        // jobTypes: ['全职', '兼职', '实习'],
        salaryRanges: ['0-5k', '5k-10k', '10k-15k', '15k-20k', '20k+'],
        // experiences: ['应届生', '1-3年', '3-5年', '5-10年', '10年以上'],
        educations: ['博士', '硕士', '本科', '专科'],
        // companySizes: ['小型', '中型', '大型']
      },
      
      // 城市选择相关数据
      // citySearchQuery: '',
      // selectedRegion: '',
      // selectedProvince: '',
      // provinceData: {},
      // hotCities: [
      //   '北京市', '上海市', '广州市', '深圳市', '成都市',
      //   '杭州市', '南京市', '武汉市', '西安市', '重庆市',
      //   '天津市', '苏州市', '青岛市', '长沙市', '大连市'
      // ],
    };
  },

  computed: {
    // 当前主分类下的所有子分类
    currentSubCategories() {
      if (this.currentMainCategory !== null && this.mainCategories[this.currentMainCategory].subCategories) {
        return this.mainCategories[this.currentMainCategory].subCategories;
      }
      return [];
    },
    
    paginatedPositions() {
      const dataToUse = this.filteredData.length > 0 ? this.filteredData : this.positionData;
      const start = (this.currentPage - 1) * this.pageSize;
      const end = start + this.pageSize;
      return dataToUse.slice(start, end);
    },
    totalPages() {
      const dataLength = this.filteredData.length > 0 ? this.filteredData.length : this.positionData.length;
      return Math.ceil(dataLength / this.pageSize); // 使用 Math.ceil 确保能显示所有数据
    },
    displayedPages() {
      const totalPages = this.totalPages;
      const current = this.currentPage;
      const delta = 5; // 当前页前后显示的页数

      let pages = [];
      let left = Math.max(1, current - delta);
      let right = Math.min(totalPages, current + delta);

      // 处理左边界
      if (left > 1) {
        pages.push(1);
        if (left > 2) {
          pages.push('...');
        }
      }

      // 添加中间的页码
      for (let i = left; i <= right; i++) {
        pages.push(i);
      }

      // 处理右边界
      if (right < totalPages) {
        if (right < totalPages - 1) {
          pages.push('...');
        }
        pages.push(totalPages);
      }

      return pages;
    },
    
    // 添加 jobStats 计算属性
    jobStats() {
      const stats = {
        jobTypes: {},
        salaryRanges: {},
        experiences: {},
        educations: {},
        companySizes: {}
      }

      // 初始化所有类型的计数为0
      this.presetOptions.jobTypes.forEach(type => {
        stats.jobTypes[type] = 0
      })
      this.presetOptions.salaryRanges.forEach(range => {
        stats.salaryRanges[range] = 0
      })
      this.presetOptions.experiences.forEach(exp => {
        stats.experiences[exp] = 0
      })
      this.presetOptions.educations.forEach(edu => {
        stats.educations[edu] = 0
      })
      this.presetOptions.companySizes.forEach(size => {
        stats.companySizes[size] = 0
      })

      // 统计职位数据
      this.positionData.forEach(job => {
        // 统计工作类型
        if (job.type && stats.jobTypes.hasOwnProperty(job.type)) {
          stats.jobTypes[job.type]++
        }

        // 统计薪资范围
        const salaryRange = this.getSalaryRange(job.salary)
        if (salaryRange && stats.salaryRanges.hasOwnProperty(salaryRange)) {
          stats.salaryRanges[salaryRange]++
        }

        // 统计经验要求
        if (job.experience && stats.experiences.hasOwnProperty(job.experience)) {
          stats.experiences[job.experience]++
        }

        // 统计学历要求
        if (job.education && stats.educations.hasOwnProperty(job.education)) {
          stats.educations[job.education]++
        }

        // 统计公司规模
        const companySize = this.getCompanySize(job.size)
        if (companySize && stats.companySizes.hasOwnProperty(companySize)) {
          stats.companySizes[companySize]++
        }
      })

      return stats
    },

    hasActiveFilters() {
      return this.selectedSalary ||
             this.selectedEducation ||
             this.selectedIndustry ||
             this.selectedLocation
    },
  },

  mounted() {
    // 检查登录状态
    this.checkLoginStatus();
    
    // 获取职位数据
    this.fetchPositions();
    
    this.parseCityData() // 初始化城市数据
  },

  methods: {
    resetSelection() {
      this.selectedRegion = '';
      this.selectedProvince = '';
      this.selectedCity = '';
      this.citySearchQuery = '';
      this.searchResults = [];
    },
    // 检查用户是否已登录
    checkLoginStatus() {
      const token = localStorage.getItem('token');
      this.isLoggedIn = !!token;
      
      // 如果之前记录了令牌错误，显示警告
      if (sessionStorage.getItem('token_error')) {
        this.showTokenWarning = true;
        this.tokenError = sessionStorage.getItem('token_error');
      }
    },
    
    // 重新登录按钮
    refreshToken() {
      // 清除错误标记
      sessionStorage.removeItem('token_error');
      
      // 重定向到登录页面
      this.$router.push('/login');
    },
    
    // 获取职位数据方法
    fetchPositions() {
      // 获取真实数据
      const token = localStorage.getItem('token');
      const headers = token ? { Authorization: `Bearer ${token}` } : {};
      
      axios.get('/api/position', { 
        params: {
          checking: 1,  // 只获取已上线的职位
          status: 0     // 只获取已审核通过的职位
        },
        headers 
      })
        .then(response => {
          if (response.data && (response.data.code === 1 || response.data.code === 200)) {
            this.positionData = (response.data.data || []).map(job => ({
          ...job,
          title: job.title || '',
          company: job.company || '',
          address: job.address || '',
          salary: job.salary || '',
          education: job.education || '',
          industry: job.industry || ''
        }));
            console.log('获取到的职位数据：', this.positionData);
            
            // 如果有搜索查询，重新过滤结果
            if (this.query) {
              this.onSearch(this.query);
            } else if (this.selectedCategory) {
              this.onSelectCategory(this.selectedCategory);
            }
          } else {
            console.warn('服务器响应异常:', response.data);
          }
        })
        .catch(error => {
          console.error('获取职位数据失败：', error);
          
          // 处理令牌过期错误
          if (error.toString().includes('TokenExpiredException') || 
              (error.response && error.response.status === 401)) {
            this.showTokenWarning = true;
            this.tokenError = '登录已过期，请重新登录';
            
            // 保存错误信息到会话存储
            sessionStorage.setItem('token_error', '登录已过期，请重新登录');
          }
        });
    },
    
    // 原有方法 - 搜索
    onSearch(query) {
      this.query = query;
      this.selectedCategoryPath = '';
      this.currentPage = 1; // 重置页码
      this.showNoResults = false; // 重置无结果状态

      if (query.trim() === '' && this.selectedCity === '全部') {
        this.filteredData = []; // 清空过滤数据,显示全部职位
        return;
      }

      const searchQuery = query.toLowerCase();
      
      // 根据搜索关键字和选择的城市过滤职位
      this.filteredData = this.positionData.filter(job => {
        const titleMatch = job.title && job.title.toLowerCase().includes(searchQuery);
        const cityMatch = this.selectedCity === '全部' || (job.address && job.address.includes(this.selectedCity));
        return titleMatch && cityMatch;
      });

      // 设置无结果状态
      this.showNoResults = this.filteredData.length === 0;
    },
    
    // 原有方法 - 返回
    onBack() {
      this.query = '';
      this.selectedCategoryPath = '';
      this.filteredData = []; // 清空过滤数据,会显示全部职位
      this.currentPage = 1;
      this.showNoResults = false; // 重置无结果状态
    },
    
    // 原有方法 - 分类选择
    onSelectCategory(category) {
      this.selectedCategory = category;
      this.currentPage = 1; // 重置页码到第一页
      
      if (!category) {
        // 点击"全部"时，清空过滤并显示所有数据
        this.filteredData = [];
        return;
      }

      // 根据职位标题进行分类过滤
      this.filteredData = this.positionData.filter(job => {
        const title = (job.title || '').toLowerCase();
        const description = (job.description || '').toLowerCase();
        
        // 定义各分类的关键词
        const categoryKeywords = {
          frontend: ['前端', 'web', 'frontend', 'vue', 'react', 'javascript', 'html', 'css'],
          backend: ['后端', 'backend', 'java', 'python', 'golang', 'php', 'nodejs', '服务端'],
          fullstack: ['全栈', 'fullstack', 'full stack', '全端'],
          mobile: ['移动', 'android', 'ios', 'flutter', '客户端', 'app'],
          ops: ['运维', '测试', 'devops', 'sre', 'qa', '运营', '网络']
        };

        // 获取当前分类的关键词
        const keywords = categoryKeywords[category.type] || [];

        // 检查标题或描述是否包含任何关键词
        return keywords.some(keyword => 
          title.includes(keyword) || description.includes(keyword)
        );
      });

      // 如果过滤后没有数据，可以显示提示信息
      if (this.filteredData.length === 0) {
        console.log('没有找到相关职位');
      }
    },
    
    // 原有方法 - 分页导航
    prevPage() {
      if (this.currentPage > 1) {
        this.currentPage--;
      }
    },
    
    nextPage() {
      if (this.currentPage < this.totalPages) {
        this.currentPage++;
      }
    },
    
    goToPage(pageNumber) {
      if (typeof pageNumber === 'number' && pageNumber !== this.currentPage) {
        this.currentPage = pageNumber;
      }
    },
    
    // 原有方法 - 选择职位
    selectJob(job) {
      this.selectedJob = job;
      this.recordUserInterest(job.id);
      this.addJobViewHistory(job.id);
      // 使用 query 方式传递参数
      this.$router.push({
        path: '/job/detail',
        query: {
          id: job.id,
          title: job.title || '',
          companyId:job.companyId || '',
          company: job.company || '',
          salary: job.salary || '',
          address: job.address || '',
          education: job.education || '',
          description: job.description || '',
          hiringManager: job.hiringManager || '',
          lastActive: job.lastActive || job.last_active || '',
          hrId: job.hrId || '',
        }
      });
    },

    // 选择主分类
    selectMainCategory(index) {
      this.currentMainCategory = index;
    },
    
    // 选择子分类
    selectSubCategory(subCategory) {
      this.selectedSubCategory = subCategory.id;
      
      // 设置分类路径显示
      const mainCategoryName = this.mainCategories[this.currentMainCategory].name;
      this.selectedCategoryPath = `${mainCategoryName} > ${subCategory.name}`;
      
      // 按分类筛选职位
      this.filterByCategory(subCategory.id);
    },
    
    // 清除分类选择
    clearCategorySelection() {
      this.currentMainCategory = null;
      this.selectedSubCategory = null;
      this.selectedCategoryPath = '';
      this.filteredData = [];
      this.currentPage = 1;
    },
    
    // 按分类筛选数据
    filterByCategory(categoryId) {
      this.currentPage = 1;
      
      // 获取当前选中的子分类
      const mainCategory = this.mainCategories.find(cat => cat.id === 'internet');
      const subCategory = mainCategory?.subCategories.find(sub => sub.id === categoryId);
      
      if (!subCategory) {
        console.warn('未找到对应的子分类');
        return;
      }

      // 根据关键词进行职位筛选
      this.filteredData = this.positionData.filter(job => {
        const title = job.title?.toLowerCase() || '';
        return subCategory.keywords.some(keyword => 
          title.includes(keyword.toLowerCase())
        );
      });

      if (this.filteredData.length === 0) {
        ElMessage.info(`未找到${subCategory.name}相关的职位`);
      } else {
        ElMessage.success(`找到${this.filteredData.length}个${subCategory.name}相关职位`);
      }
    },
    
    // 添加模糊搜索方法
    searchByTitle(query) {
      if (!query) return;
      
      const searchQuery = query.toLowerCase();
      this.filteredData = this.positionData.filter(job => {
        const title = job.title?.toLowerCase() || '';
        return title.includes(searchQuery);
      });

      this.currentPage = 1;
      
      if (this.filteredData.length === 0) {
        ElMessage.info(`未找到包含"${query}"的职位`);
      }
    },
    
    // 添加城市变化处理方法
    onCityChange() {
      this.currentPage = 1; // 重置页码
      this.showNoResults = false; // 重置无结果状态
      
      // 如果没有搜索关键字,直接根据城市过滤
      if (this.query.trim() === '') {
        if (this.selectedCity === '全部') {
          this.filteredData = []; // 清空过滤数据,显示全部职位
        } else {
          this.filteredData = this.positionData.filter(job => 
            job.address && job.address.includes(this.selectedCity)
          );
        }
      } else {
        // 如果有搜索关键字,同时根据关键字和城市过滤
        this.onSearch(this.query);
      }
    },
    
    // 添加辅助方法
    getSalaryRange(salary) {
      if (!salary) return null
      const value = parseInt(salary)
      if (isNaN(value)) return null
      
      if (value <= 5000) return '0-5k'
      if (value <= 10000) return '5k-10k'
      if (value <= 15000) return '10k-15k'
      if (value <= 20000) return '15k-20k'
      return '20k+'
    },

    getCompanySize(size) {
      if (!size) return null
      size = size.toLowerCase()
      if (size.includes('小型') || size.includes('50人以下')) return '小型'
      if (size.includes('中型') || (size.includes('50-') && size.includes('500'))) return '中型'
      if (size.includes('大型') || size.includes('500人以上')) return '大型'
      return null
    },

    getJobTypeTag(type) {
      const types = {
        '全职': 'primary',
        '兼职': 'warning',
        '实习': 'success'
      }
      return types[type] || 'info'
    },

    clearAllFilters() {
      this.selectedJobType = ''
      this.selectedSalary = ''
      this.selectedExperience = ''
      this.selectedEducation = ''
      this.selectedIndustry = ''
      this.selectedCompanySize = ''
      this.selectedLocation = ''
      this.searchQuery = ''
    },

    // 解析城市数据
    parseCityData() {
      const provinces = {}
      const regionMap = {}
      
      try {
        // 遍历所有省份
        address.data.forEach(province => {
          const provinceName = province.name
          provinces[provinceName] = []
          
          // 只获取市级城市
          if (province.pchilds) {
            const cities = province.pchilds
              .filter(city => city.name.includes('市')) // 只保留市级城市
              .map(city => ({
                code: city.code,
                name: city.name
              }))
            provinces[provinceName] = cities
          }
          
          // 按地区分类
          const region = this.getRegionByProvince(provinceName)
          if (!regionMap[region]) {
            regionMap[region] = {}
          }
          regionMap[region][provinceName] = provinces[provinceName]
        })
        
        this.provinceData = regionMap
      } catch (error) {
        console.error('解析城市数据出错:', error)
      }
    },

    // 根据省份判断所属地区
    getRegionByProvince(province) {
      const regions = {
        '华北地区': ['北京市', '天津市', '河北省', '山西省', '内蒙古自治区'],
        '华东地区': ['上海市', '江苏省', '浙江省', '安徽省', '福建省', '江西省', '山东省'],
        '华南地区': ['广东省', '广西壮族自治区', '海南省'],
        '华中地区': ['河南省', '湖北省', '湖南省'],
        '西南地区': ['重庆市', '四川省', '贵州省', '云南省', '西藏自治区'],
        '西北地区': ['陕西省', '甘肃省', '青海省', '宁夏回族自治区', '新疆维吾尔自治区'],
        '东北地区': ['辽宁省', '吉林省', '黑龙江省']
      }
      
      for (const [region, provinces] of Object.entries(regions)) {
        if (provinces.includes(province)) {
          return region
        }
      }
      
      return '其他地区'
    },

    // 处理省份选择
    handleProvinceSelect(region, province) {
      this.selectedRegion = region
      this.selectedProvince = province
      this.selectedCity = ''
    },

    // 处理城市选择
    handleCitySelect(cityName) {
      this.selectedCity = cityName
    },

    // 确认选择
    confirmSelection() {
      if (this.selectedCity) {
        this.selectedLocation = `${this.selectedProvince}-${this.selectedCity}`
      } else if (this.selectedProvince) {
        this.selectedLocation = this.selectedProvince
      }
      this.showCitySelector = false;
      this.filterJobs();
    },

    // 重置选择
    resetSelection() {
      this.selectedRegion = ''
      this.selectedProvince = ''
      this.selectedCity = ''
      this.citySearchQuery = ''
    },

    // 重置并关闭
    resetAndClose() {
      this.resetSelection()
      
    },

    // 搜索城市
    filterCities(query) {
      if (!query) return []
      
      const results = []
      query = query.toLowerCase()
      
      // 搜索省份和城市
      for (const [region, provinces] of Object.entries(this.provinceData)) {
        for (const [province, cities] of Object.entries(provinces)) {
          if (province.toLowerCase().includes(query)) {
            results.push({
              type: 'province',
              name: province,
              region
            })
          }
          
          cities.forEach(city => {
            if (city.name.toLowerCase().includes(query)) {
              results.push({
                type: 'city',
                name: city.name,
                province,
                region
              })
            }
          })
        }
      }
      
      return results.slice(0, 10) // 限制返回数量
    },
    // 记录用户兴趣
    async recordUserInterest(jobId) {
      try {
        // 获取当前用户的ID
        const userResponse = await axios.get('/api/user/userInfo', {
          headers: {
            Authorization: `Bearer ${localStorage.getItem('token')}` // 使用存储的token来进行授权
          }
        });
        console.log('获取用户信息成功：', userResponse.data);
        if (userResponse.data && userResponse.data.data && userResponse.data.data.userId) {
          const userId = userResponse.data.data.userId;
          // 记录用户兴趣
          const requestData = {
            user_id: String(userId), // 确保 user_id 是字符串类型
            job_id: String(jobId),   // 确保 job_id 是字符串类型
          };
          console.log('发送的请求数据:', requestData);

          const response = await axios.post('/pY-api/add_interest', requestData, {
            headers: {
              Authorization: `Bearer ${localStorage.getItem('token')}` // 确保请求头中包含Authorization
            }
          });

          if (response.status === 200) {
            console.log('记录兴趣成功:', response.data.message); // 打印后端返回的消息
          } else {
            console.error('记录兴趣失败:', response.data.message);
          }
        } else {
          throw new Error('获取用户信息失败，数据格式错误');
        }
      } catch (error) {
        console.error('调用 /add_interest 接口失败:', error);
        console.error('错误详情:', error.response ? error.response.data : error.message);
      }
    },
    // 添加浏览历史
    async addJobViewHistory(jobId) {
      try {
        // 获取当前用户的ID
        const userResponse = await axios.get('/api/user/userInfo', {
          headers: {
            Authorization: `Bearer ${localStorage.getItem('token')}` // 使用存储的token来进行授权
          }
        });
        console.log('获取用户信息成功：', userResponse.data);
        if (userResponse.data && userResponse.data.data && userResponse.data.data.userId) {
          const userId = userResponse.data.data.userId;

          // 记录浏览历史
          const requestData = {
            userId: parseInt(userId), // 确保 userId 是整数类型
            jobId: parseInt(jobId),   // 确保 jobId 是整数类型
          };
          console.log('发送的请求数据:', requestData);

          const response = await axios.post('/api/Hjobs/addHjobs', requestData, {
            headers: {
              'Content-Type': 'application/json', // 确保请求头中包含Content-Type
              Authorization: `Bearer ${localStorage.getItem('token')}` // 确保请求头中包含Authorization
            }
          });

          if (response.status === 200) {
            console.log('添加浏览历史成功:', response.data.message); // 打印后端返回的消息
          } else {
            console.error('添加浏览历史失败:', response.data.message);
          }
        } else {
          throw new Error('获取用户信息失败，数据格式错误');
        }
      } catch (error) {
        console.error('调用 /Hjobs/addHjobs 接口失败:', error);
        console.error('错误详情:', error.response ? error.response.data : error.message);
      }
    },

    // 处理搜索结果点击
    handleSearchResultClick(result) {
      if (result.type === 'province') {
        this.handleProvinceSelect(result.region, result.name)
      } else {
        this.handleProvinceSelect(result.region, result.province)
        this.handleCitySelect(result.name)
      }
    },
    filterJobs() {
    let filteredData = this.positionData;

    // 根据搜索关键字过滤
    if (this.searchQuery) {
      const searchQuery = this.searchQuery.toLowerCase();
      filteredData = filteredData.filter(job => 
        (job.title && job.title.toLowerCase().includes(searchQuery)) ||
        (job.company && job.company.toLowerCase().includes(searchQuery)) ||
        (job.address && job.address.toLowerCase().includes(searchQuery))
      );
    }

    // 根据薪资范围过滤
    if (this.selectedSalary) {
      const [min, max] = this.selectedSalary.split('-').map(num => parseInt(num.replace('k', '')) * 1000);
      filteredData = filteredData.filter(job => {
        const salary = parseInt(job.salary.replace('k', '')) * 1000;
        return salary >= min && salary <= max;
      });
    }

    // 根据学历要求过滤
    if (this.selectedEducation) {
      filteredData = filteredData.filter(job => job.education === this.selectedEducation);
    }

    // 根据行业过滤
    if (this.selectedIndustry) {
      filteredData = filteredData.filter(job => job.industry === this.selectedIndustry);
    }


    // 根据地区过滤
    if (this.selectedLocation) {
      const locationParts = this.selectedLocation.split('-').map(part => part.trim().toLowerCase());
      filteredData = filteredData.filter(job => {
        const addressParts = job.address.toLowerCase();
        return locationParts.every(part => addressParts.includes(part));
    });
    }

    this.filteredData = filteredData;
    this.currentPage = 1; // 重置页码
    this.showNoResults = this.filteredData.length === 0; // 设置无结果状态
  },
  },

  watch: {
    // 监听筛选条件变化
    searchQuery() {
      this.filterJobs()
    },
    selectedJobType() {
      this.filterJobs()
    },
    selectedSalary() {
      this.filterJobs()
    },
    selectedExperience() {
      this.filterJobs()
    },
    selectedEducation() {
      this.filterJobs()
    },
    selectedCompanySize() {
      this.filterJobs()
    },
    selectedLocation() {
      this.filterJobs()
    },
    citySearchQuery(newVal) {
      if (newVal) {
        this.searchResults = this.filterCities(newVal)
      } else {
        this.searchResults = []
      }
    },
    resetAndClose() {
      this.resetSelection();
    }
  }
};
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: #f9fafc;
  padding-top: 0;
}

/* 搜索区域样式优化 */
.search-section {
  background: linear-gradient(to bottom, #ffffff, #f8f9fa);
  padding: 40px 0;
  position: sticky;
  top: 0;
  z-index: 1000;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.search-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 20px;
}

.search-input {
  width: 100%;
}

.search-input .el-input__wrapper {
  padding-right: 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.search-input .el-input__wrapper:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.search-input .el-input__inner {
  height: 56px;
  font-size: 16px;
  padding-left: 20px;
}

.search-input .el-input-group__append {
  padding: 0;
}

.search-input .el-input-group__append .el-button {
  height: 56px;
  padding: 0 32px;
  font-size: 16px;
  border: none;
  border-radius: 0 8px 8px 0;
  background: #e6f7f3; /* 浅绿色背景 */
  color: #00b38a; /* 绿色文字 */
  transition: all 0.3s ease;
}

.search-input .el-input-group__append .el-button:hover {
  background: #c5e8e0; /* 悬停时更深的浅绿色 */
  color: #00b38a; /* 保持绿色文字 */
}
/* 更新轮播图区域样式 */
.swiper-section {
  background-color: #fff;
  padding: 0;
  margin: 0;
  width: 100%;
  overflow: hidden;
}


/* 新增分类区域容器样式 */
.category-section {
  max-width: 1200px;
  margin: 40px auto;
  padding: 0 20px;
}

.category-header {
  text-align: center;
  margin-bottom: 30px;
}

/* 分类区域样式优化 */
.category-layout {
  display: flex;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  margin-bottom: 40px;
}

/* 左侧主分类样式 */
.category-sidebar {
  width: 240px;
  border-right: 1px solid #eee;
  background: #f8f9fc;
}

.sidebar-title {
  padding: 20px;
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  border-bottom: 1px solid #eee;
  background: linear-gradient(to right, #f8f9fc, #fff);
}

.main-categories-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.main-categories-list li {
  padding: 14px 20px;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 15px;
  color: #555;
  transition: all 0.2s ease;
  border-bottom: 1px solid rgba(0,0,0,0.03);
}

.main-categories-list li:hover {
  background: #f0f6f4;
  color: #00b38a;
}

.main-categories-list li.active {
  background: #e6f7f3;
  color: #00b38a;
  font-weight: 500;
  border-left: 4px solid #00b38a;
}

.main-categories-list li .arrow {
  font-size: 18px;
  opacity: 0.7;
}

/* 右侧子分类样式 */
.category-content {
  flex: 1;
  padding: 25px 30px;
  min-height: 450px;
}

.content-title {
  margin: 0 0 20px;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.subcategories-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
}

.subcategories-grid button {
  padding: 10px 15px;
  background: #f8f9fc;
  border: 1px solid #eaeef2;
  border-radius: 6px;
  font-size: 14px;
  color: #555;
  cursor: pointer;
  text-align: center;
  transition: all 0.3s;
}

.subcategories-grid button:hover {
  color: #00b38a;
  background: #e6f7f3;
  border-color: #c5e8e0;
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0, 179, 138, 0.1);
}

.subcategories-grid button.active {
  color: white;
  background: #00b38a;
  border-color: #00b38a;
  font-weight: 500;
}

/* 空状态样式 */
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-content {
  text-align: center;
  color: #999;
}

.placeholder-content i {
  font-size: 48px;
  margin-bottom: 15px;
  opacity: 0.5;
}

.placeholder-content p {
  font-size: 16px;
}

/* 添加通用标题样式 */
.section-title {
  font-size: 26px;
  font-weight: 700;
  color: #333;
  margin: 0 0 10px;
}

.section-subtitle {
  font-size: 16px;
  color: #8c92a4;
  margin: 0;
}

/* 职位列表区域样式优化 */
.content {
  max-width: 1200px;
  margin: 40px auto;
  padding: 0 20px;
}

.section-header {
  text-align: center;
  margin-bottom: 20px;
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

/* 分页样式 */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  margin: 40px 0;
}

.pagination button {
  padding: 8px 16px;
  border: none;
  background: white;
  color: #666;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 500;
  min-width: 40px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.pagination button:hover:not(:disabled) {
  background: #00b38a;
  color: white;
  transform: translateY(-1px);
}

.pagination button.active {
  background: #00b38a;
  color: white;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  box-shadow: none;
}

.pagination button.ellipsis {
  background: transparent;
  cursor: default;
  box-shadow: none;
}

.pagination button.ellipsis:hover {
  background: transparent;
  transform: none;
  color: #666;
}

/* 页脚样式 */
.footer {
  background: #2c3e50;
  color: white;
  padding: 60px 20px;
  margin-top: 60px;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  text-align: center;
}

.footer-content h2 {
  font-size: 28px;
  margin-bottom: 20px;
  color: #00b38a;
}

.footer-content p {
  font-size: 16px;
  line-height: 1.8;
  color: #b8c2cc;
  max-width: 800px;
  margin: 0 auto;
}

/* 添加无结果提示样式 */
.no-results {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.no-results p {
  font-size: 16px;
  color: #666;
  margin: 0;
}

/* 令牌警告样式 */
.token-warning {
  max-width: 1200px;
  margin: 20px auto 0;
  padding: 0 20px;
}

.warning-content {
  background: #fff8e6;
  border: 1px solid #ffe7a3;
  border-radius: 8px;
  padding: 15px 20px;
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.warning-content i {
  font-size: 24px;
  color: #e6a23c;
  margin-right: 15px;
}

.warning-text {
  flex: 1;
}

.warning-text h3 {
  margin: 0 0 5px;
  font-size: 16px;
  color: #b88230;
}

.warning-text p {
  margin: 0;
  color: #916319;
  font-size: 14px;
}

.refresh-btn {
  padding: 8px 16px;
  background: #e6a23c;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.refresh-btn:hover {
  background: #d48f1c;
}

/* 响应式设计优化 */
@media (max-width: 1024px) {
  .jobs-list {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .subcategories-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

/* 响应式设计 - 768px以下 */
@media (max-width: 768px) {
  .category-layout {
    flex-direction: column;
  }
  .category-sidebar {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid #eee;
  }
  .jobs-list {
    grid-template-columns: 1fr;
  }
  .subcategories-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .search-container {
    padding: 0 16px;
  }
  .filter-form {
    flex-direction: column;
  }
  .filter-form .el-form-item {
    width: 100%;
  }
  .filter-form .el-form-item .el-select {
    width: 100%;
  }
  .city-select-btn {
    width: 100%;
  }
}

/* 筛选区域样式 */
.filter-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin: 20px auto;
  max-width: 1200px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.selected-filters {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.filter-form .el-form-item {
  margin-bottom: 0;
  margin-right: 0;
}

.filter-form .el-form-item .el-select {
  width: 160px;
}

.city-select-btn {
  width: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  transition: all 0.3s ease;
}

.city-select-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 当前选择显示 */
.current-selection {
  margin: 16px 0;
  padding: 12px;
  background: var(--el-fill-color-lighter);
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.current-selection .selection-tag {
  margin: 0;
  font-size: 14px;
}

/* 热门城市区域 */
.hot-cities {
  margin: 20px 0;
}

.hot-cities .section-title {
  font-size: 16px;
  color: var(--el-text-color-primary);
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.hot-cities .section-title .el-icon {
  color: var(--el-color-warning);
}

/* 热门城市网格 */
.hot-cities-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

/* 城市选择按钮样式 */
.pill-button {
  padding: 8px 16px;
  border-radius: 20px;
  background: var(--el-fill-color);
  border: 1px solid var(--el-border-color-lighter);
  color: var(--el-text-color-regular);
  cursor: pointer;
  text-align: center;
  font-size: 14px;
  transition: all 0.3s ease;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pill-button:hover {
  background: var(--el-fill-color-light);
  border-color: var(--el-border-color);
  transform: translateY(-1px);
}

.pill-button.active {
  background: var(--el-color-primary-light-9);
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

/* 地区和城市选择区域 */
.region-container {
  margin-top: 20px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  overflow: hidden;
}

.regions-list {
  max-height: 400px;
  overflow-y: auto;
}

.region-group {
  border-bottom: 1px solid var(--el-border-color-lighter);
}

.region-group:last-child {
  border-bottom: none;
}

.region-title {
  padding: 12px 16px;
  background: var(--el-fill-color-lighter);
  color: var(--el-text-color-secondary);
  font-size: 14px;
  font-weight: 500;
}

.provinces-list {
  padding: 12px;
}

.province-group {
  margin-bottom: 12px;
}

.province-group:last-child {
  margin-bottom: 0;
}

.province-name {
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: var(--el-text-color-regular);
  transition: all 0.3s ease;
}

.province-name:hover {
  background: var(--el-fill-color-light);
}

.province-name.active {
  color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
}

.province-name .expand-icon {
  transition: transform 0.3s;
}

.province-name .expand-icon.expanded {
  transform: rotate(90deg);
}

/* 城市网格 */
.cities-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 8px;
  padding: 12px;
  background: var(--el-fill-color-lighter);
  border-radius: 4px;
  margin-top: 8px;
}

.city-item {
  padding: 6px 12px;
  border-radius: 4px;
  background: white;
  border: 1px solid var(--el-border-color-lighter);
  cursor: pointer;
  text-align: center;
  font-size: 14px;
  transition: all 0.3s ease;
}

.city-item:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
  transform: translateY(-1px);
}

.city-item.active {
  background: var(--el-color-primary);
  color: white;
  border-color: var(--el-color-primary);
}

/* 搜索结果区域 */
.search-results {
  margin-top: 20px;
  padding: 16px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  background: white;
}

.search-results-list {
  margin-top: 12px;
}

.search-result-item {
  padding: 10px 16px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s ease;
}

.search-result-item:hover {
  background: var(--el-fill-color-lighter);
}

.search-result-item .result-province {
  color: var(--el-color-primary);
  font-weight: 500;
}

.search-result-item .result-city {
  color: var(--el-text-color-primary);
}

.search-result-item .result-province-small {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

/* 滚动条样式 */
.regions-list::-webkit-scrollbar,
.cities-list::-webkit-scrollbar {
  width: 6px;
}

.regions-list::-webkit-scrollbar-thumb,
.cities-list::-webkit-scrollbar-thumb {
  background: var(--el-border-color-lighter);
  border-radius: 3px;
}

.regions-list::-webkit-scrollbar-track,
.cities-list::-webkit-scrollbar-track {
  background: transparent;
}

/* 底部操作栏 */
.dialog-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--el-border-color-lighter);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 展开动画 */
.expand-enter-active,
.expand-leave-active {
  transition: all 0.3s ease-in-out;
  max-height: 1000px;
  opacity: 1;
  overflow: hidden;
}

.expand-enter-from,
.expand-leave-to {
  max-height: 0;
  opacity: 0;
}
</style>
