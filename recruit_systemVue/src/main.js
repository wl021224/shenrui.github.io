import { createApp } from 'vue';
import ElementPlus from 'element-plus';
import { ElMessage } from 'element-plus';
import 'element-plus/dist/index.css';
import App from './App.vue';
import router from './router';
import { createPinia } from 'pinia'
import {createPersistedState} from "pinia-persistedstate-plugin";
// import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
const pinia = createPinia()
const app = createApp(App);
const persistedstate = createPersistedState();
app.use(createPinia(persistedstate))
pinia.use(persistedstate);
// pinia.use(piniaPluginPersistedstate)
app.use(pinia)
// app.mount('#app')
// const axios = require('axios'); // 使用 axios 来完成 AJAX 请求
import axios  from "axios";
// axios.defaults.baseURL = 'http://localhost:8088/api';
app.config.globalProperties.$axios = axios;
app.config.productionTip = false;
axios.create({baseURL: '/api'})

import{userTokenStore} from '@/store/token'
const userToken = userTokenStore()
axios.interceptors.request.use(
    config => {
      const token =userToken.token

      console.log(token)
      if(token){
        config.headers.Authorization = token 
      }
      return config

    }
)

// 挂载Element Plus
app.use(ElementPlus);

// 添加自定义CSS样式确保成功消息显示绿色对勾
const style = document.createElement('style');
style.textContent = `
  /* 基本样式 - 所有成功消息绿色背景 */
  .el-message--success {
    background-color: #f0f9eb !important;
    border-color: #e1f3d8 !important;
  }
  
  /* 强制所有成功消息的图标为绿色 */
  .el-message--success .el-message__icon {
    color: #67c23a !important;
  }
  
  /* 针对旧版Element Plus - 确保显示对勾 */
  .el-message--success .el-icon-success:before {
    content: "" !important;
  }
  
  /* 针对新版Element Plus - 隐藏SVG图标 */
  .el-message--success .el-message__icon svg {
    display: none !important;
  }
  
  /* 添加自定义对勾图标 */
  .el-message--success .el-message__icon:after {
    content: "" !important;
    font-size: 18px;
    font-weight: bold;
    color: #67c23a !important;
  }
  
  /* 强制所有消息内容为绿色 */
  .el-message--success .el-message__content {
    color: #67c23a !important;
  }
  
  /* 特定消息类型强制样式 */
  .el-message:has(.el-message__content:contains("绑定成功")),
  .el-message:has(.el-message__content:contains("解绑成功")),
  .el-message:has(.el-message__content:contains("上线成功")),
  .el-message:has(.el-message__content:contains("下线成功")) {
    background-color: #f0f9eb !important;
    border-color: #e1f3d8 !important;
  }
  
  /* 在全局范围内确保一致性 */
  body .el-message--success,
  html .el-message--success {
    background-color: #f0f9eb !important;
    border-color: #e1f3d8 !important;
  }

  /* 自定义成功图标样式 */
  .custom-success-icon {
    font-size: 18px !important;
    font-weight: bold !important;
    color: #67c23a !important;
  }
`;
document.head.appendChild(style);

// 添加DOM观察器，自动处理页面上新消息
const setupMessageObserver = () => {
  // 创建一个观察器实例
  const observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
      if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
        // 检查新添加的节点
        mutation.addedNodes.forEach((node) => {
          if (node.classList && node.classList.contains('el-message')) {
            // 检查消息内容
            const contentNode = node.querySelector('.el-message__content');
            if (contentNode) {
              const messageText = contentNode.textContent || '';
              
              // 检查是否为成功类型消息或包含特定文本
              const isSuccessMessage = 
                node.classList.contains('el-message--success') || 
                messageText.includes('绑定成功') || 
                messageText.includes('解绑成功') ||
                messageText.includes('上线成功') ||
                messageText.includes('下线成功');
              
              if (isSuccessMessage || messageText === '更新成功') {
                // 强制应用成功样式
                node.classList.remove('el-message--error', 'el-message--warning', 'el-message--info');
                node.classList.add('el-message--success');
                
                // 设置正确的背景颜色
                node.style.backgroundColor = '#f0f9eb';
                node.style.borderColor = '#e1f3d8';
                
                // 修改图标
                const iconNode = node.querySelector('.el-message__icon');
                if (iconNode) {
                  // 设置图标颜色
                  iconNode.style.color = '#67c23a';
                  
                  // 移除SVG图标
                  const svg = iconNode.querySelector('svg');
                  if (svg) {
                    svg.style.display = 'none';
                  }
                  
                  // 添加✓图标
                  if (!iconNode.dataset.customized) {
                    iconNode.dataset.customized = 'true';
                    // 使用span包装确保样式正确应用
                    iconNode.innerHTML = '<span class="custom-success-icon">✓</span>';
                  }
                }
                
                // 设置文本颜色
                if (contentNode) {
                  contentNode.style.color = '#67c23a';
                }
                
                // 替换"更新成功"消息
                if (messageText === '更新成功' && window.__currentOperation) {
                  if (window.__currentOperation.bindingCompany) {
                    contentNode.textContent = '绑定成功';
                  } else if (window.__currentOperation.type === 'unbindCompany') {
                    contentNode.textContent = '解绑成功';
                  }
                }
              }
            }
          }
        });
      }
    });
  });
  
  // 开始观察文档
  observer.observe(document.body, {
    childList: true,
    subtree: true
  });
  
  return observer;
};

// 页面加载完成后设置观察器
document.addEventListener('DOMContentLoaded', () => {
  setupMessageObserver();
  
  // 添加自定义样式
  const customStyle = document.createElement('style');
  customStyle.textContent = `
    .custom-success-icon {
      font-size: 18px;
      font-weight: bold;
      color: #67c23a;
    }
  `;
  document.head.appendChild(customStyle);
});

// 全局变量，用于跟踪当前操作类型
window.__currentOperation = {
  type: null,
  bindingCompany: false
};

// 添加响应拦截器，处理和修改来自后端的消息
axios.interceptors.response.use(
  response => {
    // 检查当前操作类型，修改更新成功消息
    if (window.__currentOperation && 
        response.data && 
        response.data.msg === '更新成功') {
      
      if (window.__currentOperation.bindingCompany) {
        // 替换为绑定成功消息
        response.data.msg = '绑定成功';
        
        // 创建一个新的"绑定成功"消息，并确保显示绿色样式
        setTimeout(() => {
          // 移除可能存在的"更新成功"消息
          document.querySelectorAll('.el-message').forEach(el => {
            const contentEl = el.querySelector('.el-message__content');
            if (contentEl && contentEl.textContent === '更新成功') {
              el.remove();
            }
          });
        }, 10);
      } else if (window.__currentOperation.type === 'unbindCompany') {
        // 替换为解绑成功消息
        response.data.msg = '解绑成功';
        
        // 创建一个新的"解绑成功"消息，并确保显示绿色样式
        setTimeout(() => {
          // 移除可能存在的"更新成功"消息
          document.querySelectorAll('.el-message').forEach(el => {
            const contentEl = el.querySelector('.el-message__content');
            if (contentEl && contentEl.textContent === '更新成功') {
              el.remove();
            }
          });
        }, 10);
      }
    }
    return response;
  },
  error => {
    // 处理令牌过期
    if (error.response && error.response.status === 401) {
      console.error('认证失败:', error.response.data);
      // 可以添加重定向到登录页面
      // window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// 定义全局状态
app.config.globalProperties.$jobsData = {
  "IT与软件": [
    { title: '网页开发工程师', company: '腾讯', location: '上海', salary: '15k-25k', description: '负责网页开发工作' },
    { title: 'UI设计师', company: '阿里巴巴', location: '北京', salary: '12k-20k', description: '负责UI设计工作' },
    { title: '数据科学家', company: '华为', location: '深圳', salary: '20k-30k', description: '负责数据分析工作' },
    { title: '软件工程师', company: '百度', location: '广州', salary: '18k-28k', description: '负责软件开发工作' },
    { title: '网络工程师', company: '京东', location: '上海', salary: '16k-26k', description: '负责网络维护工作' },
    // 添加更多职位数据
    { title: '前端开发工程师', company: '腾讯', location: '北京', salary: '15k-25k', description: '负责前端开发工作' },
    { title: '后端开发工程师', company: '阿里巴巴', location: '深圳', salary: '12k-20k', description: '负责后端开发工作' },
    { title: '全栈开发工程师', company: '华为', location: '广州', salary: '20k-30k', description: '负责全栈开发工作' },
    { title: '移动开发工程师', company: '百度', location: '上海', salary: '18k-28k', description: '负责移动端开发工作' },
    { title: '系统架构师', company: '京东', location: '北京', salary: '16k-26k', description: '负责系统架构设计' }
  ],
  "设计与创意": [
    { title: '平面设计师', company: '网易', location: '上海', salary: '10k-20k', description: '负责平面设计工作' },
    { title: 'UX设计师', company: '美团', location: '北京', salary: '12k-22k', description: '负责UX设计工作' },
    { title: '产品设计师', company: '字节跳动', location: '深圳', salary: '15k-25k', description: '负责产品设计工作' },
    { title: '室内设计师', company: '小米', location: '广州', salary: '14k-24k', description: '负责室内设计工作' },
    // 添加更多职位数据
    { title: 'UI设计师', company: '网易', location: '北京', salary: '10k-20k', description: '负责UI设计工作' },
    { title: '视觉设计师', company: '美团', location: '深圳', salary: '12k-22k', description: '负责视觉设计工作' },
    { title: '交互设计师', company: '字节跳动', location: '广州', salary: '15k-25k', description: '负责交互设计工作' },
    { title: '工业设计师', company: '小米', location: '上海', salary: '14k-24k', description: '负责工业设计工作' }
  ],
  "销售与市场营销": [
    { title: '市场营销经理', company: '联想', location: '上海', salary: '18k-28k', description: '负责市场营销工作' },
    { title: '销售代表', company: '戴尔', location: '北京', salary: '12k-22k', description: '负责销售工作' },
    { title: '数字营销专家', company: '惠普', location: '深圳', salary: '15k-25k', description: '负责数字营销工作' },
    { title: '业务发展经理', company: '苹果', location: '广州', salary: '20k-30k', description: '负责业务发展工作' },
    // 添加更多职位数据
    { title: '市场分析师', company: '联想', location: '北京', salary: '18k-28k', description: '负责市场分析工作' },
    { title: '销售经理', company: '戴尔', location: '深圳', salary: '12k-22k', description: '负责销售管理工作' },
    { title: '品牌经理', company: '惠普', location: '广州', salary: '15k-25k', description: '负责品牌管理工作' },
    { title: '渠道经理', company: '苹果', location: '上海', salary: '20k-30k', description: '负责渠道管理工作' }
  ],
  "财务与会计": [
    { title: '财务分析师', company: '招商银行', location: '上海', salary: '16k-26k', description: '负责财务分析工作' },
    { title: '会计师', company: '中国银行', location: '北京', salary: '14k-24k', description: '负责会计工作' },
    { title: '审计师', company: '工商银行', location: '深圳', salary: '15k-25k', description: '负责审计工作' },
    { title: '财务顾问', company: '建设银行', location: '广州', salary: '18k-28k', description: '负责财务顾问工作' },
    // 添加更多职位数据
    { title: '税务专员', company: '招商银行', location: '北京', salary: '16k-26k', description: '负责税务工作' },
    { title: '成本会计', company: '中国银行', location: '深圳', salary: '14k-24k', description: '负责成本会计工作' },
    { title: '财务经理', company: '工商银行', location: '广州', salary: '15k-25k', description: '负责财务管理工作' },
    { title: '内部审计师', company: '建设银行', location: '上海', salary: '18k-28k', description: '负责内部审计工作' }
  ],
  "工程与制造": [
    { title: '机械工程师', company: '上汽集团', location: '上海', salary: '15k-25k', description: '负责机械设计工作' },
    { title: '土木工程师', company: '万科', location: '北京', salary: '14k-24k', description: '负责土木工程工作' },
    { title: '电气工程师', company: '格力', location: '深圳', salary: '16k-26k', description: '负责电气工程工作' },
    { title: '制造工程师', company: '海尔', location: '广州', salary: '15k-25k', description: '负责制造工程工作' },
    // 添加更多职位数据
    { title: '结构工程师', company: '上汽集团', location: '北京', salary: '15k-25k', description: '负责结构设计工作' },
    { title: '环境工程师', company: '万科', location: '深圳', salary: '14k-24k', description: '负责环境工程工作' },
    { title: '自动化工程师', company: '格力', location: '广州', salary: '16k-26k', description: '负责自动化工程工作' },
    { title: '质量工程师', company: '海尔', location: '上海', salary: '15k-25k', description: '负责质量管理工作' }
  ]
};

// 配置 axios 默认设置
axios.defaults.baseURL = ''; // 如果API有统一前缀可以在这里设置
axios.defaults.timeout = 10000; // 10秒超时
axios.defaults.headers.post['Content-Type'] = 'application/json';

// 请求拦截器 - 在每个请求中添加令牌
axios.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token');
    if (token) {
      // 尝试正确添加Bearer前缀
      config.headers.Authorization = token.startsWith('Bearer ') ? token : `Bearer ${token}`;
    }
    return config;
  },
  error => {
    return Promise.reject(error);
  }
);

app.use(router).mount('#app');
