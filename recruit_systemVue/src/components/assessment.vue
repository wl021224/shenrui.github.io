<template>
  <div class="assessment-container">
    <!-- 如果能力评估成功，则显示评估报告 -->
    <div v-if="assessmentSuccess" class="assessment-report">
      <h1 class="report-title">简历评估报告</h1>
      <div v-if="assessment">
        <div ref="chartContainer" class="chart-container"></div>
        <div class="report-section">
          <h2>求职者基本情况</h2>
          <p>{{ assessment.Personal_Summary }}</p>
        </div>
        <div class="report-section">
          <h2>核心能力和专业技能</h2>
          <ul>
            <li v-for="(value, key) in assessment.Ability_Feedback" :key="key">
              <strong>{{ key }}：</strong>{{ value }}
            </li>
          </ul>
        </div>
        <div class="report-section">
          <h2>工作经历深度</h2>
          <ul>
            <li v-for="(value, key) in assessment.Experience_Depth" :key="key">
              <strong>{{ key }}：</strong>{{ value }}
            </li>
          </ul>
        </div>
        <div class="report-section">
          <h2>竞争力分析</h2>
          <ul>
            <li v-for="(value, key) in assessment.Competitiveness" :key="key">
              <strong>{{ key }}：</strong>{{ value }}
            </li>
          </ul>
        </div>
        <div class="report-section">
          <h2>个性特质分析</h2>
          <ul>
            <li v-for="(value, key) in assessment.Personality_And_Qualities" :key="key">
              <strong>{{ key }}：</strong>{{ value }}
            </li>
          </ul>
        </div>
        <div class="report-section">
          <h2>能力中的薄弱点</h2>
          <ul>
            <li v-for="(value, key) in assessment.Weaknesses" :key="key">
              <strong>{{ key }}：</strong>{{ value }}
            </li>
          </ul>
        </div>
      </div>
      <div v-else>
        <p>没有找到评估报告。</p>
      </div>
      <!-- 重新评估按钮 -->
      <div class="re-evaluate">
        <el-button type="primary" @click="reEvaluate">重新评估</el-button>
      </div>
    </div>

    <!-- 否则显示原来的上传简历和选择简历页面 -->
    <div v-else>
      <div class="assessment-header">
        <h2>个人测评</h2>
        <p class="subtitle">选择以下方式开始您的职业测评</p>
      </div>

      <div class="assessment-options">
        <!-- 上传简历选项 -->
        <el-card class="option-card upload-card" shadow="hover" @click="selectFile">
          <div class="option-content">
            <div class="icon-wrapper upload">
              <el-icon class="option-icon"><Upload /></el-icon>
            </div>
            <h3>上传简历</h3>
            <p>支持Word 格式</p>
            <el-button type="primary" class="option-button upload-btn">
              选择文件
            </el-button>
          </div>
        </el-card>

        <!-- 选择简历选项 -->
        <el-card class="option-card fill-card" shadow="hover" @click="showResumeSelection">
          <div class="option-content">
            <div class="icon-wrapper fill">
              <el-icon class="option-icon"><Edit /></el-icon>
            </div>
            <h3>选择简历</h3>
            <p>选择已有的简历</p>
            <el-button type="success" class="option-button fill-btn">
              开始选择
            </el-button>
          </div>
        </el-card>

        <!-- 隐藏的文件输入 -->
        <input
          type="file"
          ref="fileInput"
          @change="handleFileUpload"
          accept=".pdf,.docx,.doc"
          style="display: none"
        />
      </div>

      <!-- 文件上传进度对话框 -->
      <el-dialog
        v-model="showUploadDialog"
        title="上传简历"
        width="400px"
        :close-on-click-modal="false"
        :show-close="false"
        class="upload-dialog"
      >
        <div class="upload-progress">
          <div v-if="uploadStatus === 'selecting'">
            <div class="file-info" v-if="selectedFile">
              <el-icon><Document /></el-icon>
              <span>{{ selectedFile.name }}</span>
            </div>
            <div class="dialog-footer">
              <el-button
                class="cancel-btn"
                @click="cancelSelection"
              >
                取消
              </el-button>
              <el-button
                type="primary"
                class="confirm-btn"
                @click="confirmUpload"
              >
                确认上传
              </el-button>
            </div>
          </div>

          <div v-if="uploadStatus === 'uploading'" class="uploading-status">
            <el-progress
              type="circle"
              :percentage="uploadProgress"
              :status="uploadProgress === 100 ? 'success' : ''"
            ></el-progress>
            <p>{{ uploadProgress === 100 ? '上传完成' : '正在上传...' }}</p>
          </div>
        </div>
      </el-dialog>

      <!-- 选择简历对话框 -->
      <el-dialog
        v-model="showResumeDialog"
        title="选择简历"
        width="600px"
        :before-close="(done) => handleCloseDialog('resume', done)"
      >
        <template v-if="userResumes">
          <div v-if="userResumes.length === 0" class="no-resume-tip">
            <el-empty description="您还没有创建简历">
            </el-empty>
          </div>

          <div v-else class="resume-list">
            <div
              v-for="resume in userResumes"
              :key="resume.id"
              class="resume-item"
              :class="{ 'selected': selectedResumeId === resume.id }"
              @click="selectResume(resume.id)"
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
        <template #footer>
          <span class="dialog-footer">
            <el-button type="primary" @click="showResumeFormModal = true">添加简历</el-button>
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

      <!-- 确认评估对话框 -->
      <el-dialog
        v-model="showConfirmDialog"
        title="确认评估"
        width="300px"
        :before-close="handleCloseConfirmDialog"
      >
        <p>是否上传该简历进行评估？</p>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="showConfirmDialog = false">取消</el-button>
            <el-button type="primary" @click="startEvaluation">开始评估</el-button>
          </span>
        </template>
      </el-dialog>

      <!-- 加载组件 -->
      <loading-spinner v-if="showLoadingSpinner" message="正在评估..." />

      <!-- 简历表单对话框 -->
        <el-dialog
          v-model="showResumeFormModal"
          title="填写简历信息"
          width="60%"
          :close-on-click-modal="false"
          class="resume-form-dialog"
        >
          <el-form
            ref="resumeFormRef"
            :model="resumeForm"
            :rules="formRules"
            label-width="100px"
            class="resume-form"
          >
            <el-form-item label="姓名" prop="name">
              <el-input v-model="resumeForm.name" placeholder="请输入姓名" />
            </el-form-item>

            <el-form-item label="性别" prop="sex">
              <el-select v-model="resumeForm.sex" placeholder="请选择性别" style="width: 100%">
                <el-option
                  v-for="item in genderOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="年龄" prop="age">
              <el-input-number v-model="resumeForm.age" placeholder="请输入年龄" />
            </el-form-item>

            <el-form-item label="现居地" prop="currentAddress">
              <el-input v-model="resumeForm.currentAddress" placeholder="请输入现居地" />
            </el-form-item>

            <el-form-item label="电话" prop="phone">
              <el-input v-model="resumeForm.phone" placeholder="请输入电话号码" />
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input v-model="resumeForm.email" placeholder="请输入邮箱" />
            </el-form-item>

            <el-form-item label="政治面貌" prop="politicalStatus">
              <el-select v-model="resumeForm.politicalStatus" placeholder="请选择政治面貌" style="width: 100%">
                <el-option
                  v-for="item in politicalStatusOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>

            <el-form-item prop="educationExperiences">
              <template #label>
                <span style="font-weight: bold;">教育经历</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.educationExperiences"
                placeholder="请输入教育经历，可多行输入，每行代表一段经历"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="projectExperiences">
              <template #label>
                <span style="font-weight: bold;">项目经历</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.projectExperiences"
                placeholder="请输入项目经历，可多行输入，每行代表一个项目"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="workExperiences">
              <template #label>
                <span style="font-weight: bold;">工作经历</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.workExperiences"
                placeholder="请输入工作经历，可多行输入，每行代表一段工作"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="professionalSkills">
              <template #label>
                <span style="font-weight: bold;">专业技能</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.professionalSkills"
                placeholder="请输入专业技能"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="schoolHonors">
              <template #label>
                <span style="font-weight: bold;">校内荣誉</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.schoolHonors"
                placeholder="请输入校内荣誉"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="personalEvaluation">
              <template #label>
                <span style="font-weight: bold;">个人评价</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.personalEvaluation"
                placeholder="请输入个人评价"
                :rows="4"
              />
            </el-form-item>

            <el-form-item prop="expectedPosition">
              <template #label>
                <span style="font-weight: bold;">期望职位</span>
              </template>
              <el-input
                type="textarea"
                v-model="resumeForm.expectedPosition"
                placeholder="请输入期望职位"
                :rows="4"
              />
            </el-form-item>
          </el-form>

          <template #footer>
            <span class="dialog-footer">
              <el-button @click="showResumeFormModal = false">取消</el-button>
              <el-button type="primary" @click="submitResumeForm">提交</el-button>
            </span>
          </template>
        </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch, nextTick } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { FormInstance, FormRules } from 'element-plus';
import { Upload, Edit, Document } from '@element-plus/icons-vue';
import { userTokenStore } from '@/store/token';
import axios from 'axios';
import * as echarts from 'echarts';
import { AxiosError } from 'axios';
import ResumePreview from '@/components/ResumePreview.vue';
import LoadingSpinner from '@/components/LoadingSpinner.vue';


// 文件上传相关
const fileInput = ref<HTMLInputElement | null>(null);
const selectedFile = ref<File | null>(null);
const showUploadDialog = ref(false);
const uploadStatus = ref<'selecting' | 'uploading' | 'complete'>('selecting');
const uploadProgress = ref(0);
const showLoadingSpinner = ref(false);

// 表单相关
const showResumeFormModal = ref(false);
const resumeFormRef = ref<FormInstance | null>(null);
const router = useRouter();
const store = userTokenStore();

// 新增：判断是否能力评估成功的标志，以及存放评估报告的变量
const assessmentSuccess = ref(false);
const assessment = ref<any>(null);

// 提取 onMounted 的逻辑到一个独立函数
const fetchAssessmentData = async () => {
  try {
    const userResponse = await axios.get('/api/user/userInfo', {
      headers: {
        Authorization: `Bearer ${store.token}`
      }
    });
    // 如果 rep 存在，则解析并赋值，同时标记能力评估成功
    if (userResponse.data && userResponse.data.data && userResponse.data.data.rep) {
      const rep = userResponse.data.data.rep;
      assessment.value = typeof rep === 'string' ? JSON.parse(rep) : rep;
      assessmentSuccess.value = true;
      await nextTick();
      initChart();
    }
  } catch (error: any) {
    ElMessage.error('获取用户信息失败：' + error.message);
  }
};

// 在 onMounted 中调用提取的函数
onMounted(async () => {
  await fetchAssessmentData();
});

// 确认评估对话框相关变量
const showConfirmDialog = ref(false);
const resumeToEvaluate = ref<any | null>(null);

// 选择简历相关
const showResumeDialog = ref(false);
const userResumes = ref<any[]>([]);
const selectedResumeId = ref<number | 0>(0);
const showPreviewDialog = ref(false);
const previewResumeData = ref<any | null>(null);;

interface ResumeForm {
    userId: number;
    name: string;
    sex: string;
    age: number;
    currentAddress: string;
    phone: string;
    email: string;
    politicalStatus: string;
    educationExperiences: string;
    projectExperiences: string;
    workExperiences: string;
    professionalSkills: string;
    schoolHonors: string;
    personalEvaluation: string;
    expectedPosition: string;
    title: string;
}

const resumeForm = reactive<ResumeForm>({
    userId: 0,
    name: '',
    sex: '',
    age: 0,
    currentAddress: '',
    phone: '',
    email: '',
    politicalStatus: '',
    educationExperiences: '',
    projectExperiences: '',
    workExperiences: '',
    professionalSkills: '',
    schoolHonors: '',
    personalEvaluation: '',
    expectedPosition: '',
    title: '我的简历'
});

// 选项数据
const genderOptions = [
    { value: '男', label: '男' },
    { value: '女', label: '女' }
];

const politicalStatusOptions = [
    { value: '群众', label: '群众' },
    { value: '团员', label: '团员' },
    { value: '党员', label: '党员' },
    { value: '预备党员', label: '预备党员' }
];

// 表单验证规则
const formRules: any = {
    name: [
        { required: true, message: '请输入姓名', trigger: 'blur' },
        { min: 2, max: 20, message: '长度在 2 到 20 个字符', trigger: 'blur' }
    ],
    sex: [
        { required: true, message: '请选择性别', trigger: 'change' }
    ],
    age: [
    { required: true, message: '请输入年龄', trigger: 'blur' },
    { 
      validator: (rule:any, value:number, callback: (error?: Error) => void) => {
        if (value < 0 || value > 100) {
          callback(new Error('年龄必须在 0 到 100 之间'));
        } else {
          callback();
        }
      },
      trigger: 'blur'
    }
  ],
    currentAddress: [
        { required: true, message: '请输入现居地', trigger: 'blur' }
    ],
    email: [
        { required: true, message: '请输入邮箱', trigger: 'blur' },
        { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
    ],
    phone: [
        { required: true, message: '请输入手机号', trigger: 'blur' },
    ],
    politicalStatus: [
        { required: true, message: '请选择政治面貌', trigger: 'change' }
    ],
    educationExperiences: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.educationExperiences = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    projectExperiences: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.projectExperiences = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    workExperiences: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.workExperiences = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    professionalSkills: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.professionalSkills = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    schoolHonors: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.schoolHonors = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    personalEvaluation: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.personalEvaluation = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ],
    expectedPosition: [
        {
            validator: (rule:any, value:string, callback: (error?: Error) => void) => {
                if (!value) {
                    resumeForm.expectedPosition = '无';
                }
                callback();
            },
            trigger: 'blur'
        }
    ]
};

// 用于 ECharts 渲染的容器引用
const chartContainer = ref<HTMLDivElement | null>(null);

const initChart = () => {
  if (!assessment.value || !assessment.value.pfen || !chartContainer.value) return;
  const chart = echarts.init(chartContainer.value);
  const skillNames = Object.keys(assessment.value.pfen);
  const skillScores = Object.values(assessment.value.pfen);

  const option = {
    tooltip: {
      formatter: () => {
        const content = ['<div style="font-weight: 600; color: #2c3e50; font-size: 14px;">能力评分</div>'];
        skillNames.forEach((name, index) => {
          content.push(`<div style="color: #34495e; font-size: 12px; margin: 4px 0;">• ${name}：${skillScores[index]}</div>`);
        });
        return content.join('');
      },
      backgroundColor: '#fff', // 改为不透明白色
      borderColor: '#bdc3c7',
      borderWidth: 1,
      borderRadius: 8,
      padding: [12, 16],
      textStyle: { color: '#34495e' },
      extraCssText: 'box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);', // 阴影不透明度提高
      confine: true,
      axisPointer: { type: 'none' }
    },
    radar: {
      center: ['50%', '50%'], // 让雷达图稍微下移，避免顶部拥挤
      radius: '60%', // 让六边形更加协调
      indicator: skillNames.map(name => ({
        name,
        max: 10
      })),
      shape: 'polygon',
      splitNumber: 5,
      nameGap: 40, // 让文字离雷达图更远，避免重叠
      name: {
        textStyle: {
          color: '#333',
          fontSize: 14,
          lineHeight: 20,
          backgroundColor: 'rgba(255, 255, 255, 0)', // 轻微透明，柔和背景
          padding: [5, 10], // 增加内边距
          borderRadius: 6, // 圆角优化
          shadowColor: 'rgba(0, 0, 0, 0.1)', // 增加阴影，增强立体感
          shadowBlur: 5
        },
        formatter: (name: string) => {
          // 仅在超长时换行，保证短文本不变成竖排
          const maxLength = 6; // 设定最大字数
          if (name.length > maxLength) {
            return name.slice(0, maxLength) + '\n' + name.slice(maxLength);
          }
          return name;
        }
      },
      axisLine: {
        lineStyle: {
          color: '#999',
          width: 1.2
        }
      },
      splitArea: {
        areaStyle: {
          color: ['#f8f8f8', '#eaeaea'],
          shadowColor: 'rgba(0, 0, 0, 0.05)',
          shadowBlur: 5
        }
      }
    },
    series: [
      {
        type: 'radar',
        avoidLabelOverlap: true,
        data: [{ value: skillScores, name: '能力评分' }],
        lineStyle: {
          color: '#007AFF',
          width: 2.5,
          type: 'solid'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(0, 122, 255, 0.4)' },
            { offset: 1, color: 'rgba(0, 122, 255, 0.1)' }
          ])
        },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: {
          color: '#007AFF',
          borderColor: '#fff',
          borderWidth: 1.5
        }
      }
    ]
  };

  chart.setOption(option);
};

// 选择文件
const selectFile = () => {
  fileInput.value?.click();
};

// 处理文件选择
const handleFileUpload = (event: Event) => {
  const target = event.target as HTMLInputElement;
  if (target.files && target.files.length > 0) {
    selectedFile.value = target.files[0];
    showUploadDialog.value = true;
  }
};

// 取消选择文件
const cancelSelection = () => {
  selectedFile.value = null;
  showUploadDialog.value = false;
};

const confirmUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.error('请先选择文件');
    return;
  }

  uploadStatus.value = 'uploading';

  try {
    // 获取当前用户的ID
    const userResponse = await axios.get('/api/user/userInfo', {
      headers: {
        Authorization: `Bearer ${store.token}` // 使用存储的token来进行授权
      }
    });

    if (userResponse.data && userResponse.data.data && userResponse.data.data.userId) {
      const userId = userResponse.data.data.userId;

      // 模拟上传进度
      const interval = setInterval(() => {
        if (uploadProgress.value < 100) {
          uploadProgress.value += 10;
        } else {
          clearInterval(interval);
          showUploadDialog.value = false; // 上传进度完成后，设置为完成状态
          showLoadingSpinner.value = true; 
          // 上传进度完成后，上传文件和用户ID
          const formData = new FormData();
          if (selectedFile.value) {
            formData.append('resume', selectedFile.value); // 使用 selectedFile.value
          } else {
            ElMessage.error('未选择任何文件');
            return;
          }
          formData.append('userId', userId.toString()); // 添加用户ID到 FormData 中

          // 使用axios进行文件上传
          axios.post('/py-api/resumes/upload', formData, {
            headers: {
              Authorization: `Bearer ${store.token}`,
              'Content-Type': 'multipart/form-data'
            },
            timeout: 600000 // 设置较长的超时时间
          })
          .then((response) => {
            if (response.data.code === 1) {
              ElMessage.success('解析成功');
              fetchAssessmentData(); // 重新加载页面
            } else {
              ElMessage.error(response.data.message || '解析失败');
            }
          })
          .catch((error) => {
            ElMessage.error('解析失败：' + error.message);
          })
          .finally(() => {
            resetUpload(); // 重置上传状态
            showLoadingSpinner.value = false;
          });
        }
      }, 300); // 上传进度每300ms增加一次
    } else {
      throw new Error('获取用户信息失败，数据格式错误');
    }
  } catch (error) {
    ElMessage.error('获取用户信息失败：' + error.message);
    resetUpload();
    showLoadingSpinner.value = false;
  }
};

const resetUpload = () => {
  selectedFile.value = null;
  uploadProgress.value = 0;
  uploadStatus.value = 'selecting';
  showUploadDialog.value = false;
};


// 获取用户简历列表
const getUserResumes = async () => {
  try {
    const token = store.token; // 从store中获取token
    if (!token) {
      throw new Error('无法获取授权信息');
    }

    // 从token中获取用户ID
    let userId:any = null;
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
    } catch (error:unknown) {
      const axiosError = error as AxiosError;
      console.error('获取简历列表失败:', error);

      // 显示详细错误信息
      if (axiosError.response) {
        console.error('错误响应:', axiosError.response.data);
        console.error('状态码:', axiosError.response.status);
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

// 选择简历的能力评估方法
const startEvaluation = async () => {
  if (!resumeToEvaluate.value) return;
  try {
    showConfirmDialog.value =false;
    showResumeDialog.value=false;
    showLoadingSpinner.value = true;
    console.log('开始解析简历：', resumeToEvaluate.value);
    const formData = new FormData();
    formData.append('resume', JSON.stringify(resumeToEvaluate.value));
    // 获取当前用户的ID
    const userResponse = await axios.get('/api/user/userInfo', {
      headers: {
        Authorization: `Bearer ${store.token}` // 使用存储的token来进行授权
      }
    });
    console.log('获取用户信息成功：', userResponse.data);
    if (userResponse.data && userResponse.data.data && userResponse.data.data.userId) {
      const userId = userResponse.data.data.userId;
      formData.append('userId', userId.toString());
    } else {
      throw new Error('获取用户信息失败，数据格式错误');
    }

    const response = await axios.post('/py-api/resumes/upload', formData, {
      headers: {
        Authorization: `Bearer ${store.token}`,
        'Content-Type': 'multipart/form-data'
      },
      timeout: 600000
    });

    if (response.data.code === 1) {
      ElMessage.success('解析成功');
      fetchAssessmentData(); // 重新加载页面
    } else {
      showLoadingSpinner.value = false;
      ElMessage.error(response.data.message || '解析失败');
    }
  } catch (error) {
    showLoadingSpinner.value = false;
    ElMessage.error('解析失败：' + error.message);
  } finally {
    showLoadingSpinner.value = false;
    showConfirmDialog.value = false;
    resumeToEvaluate.value = null;
  }
};

// 显示选择简历对话框并获取用户简历列表
const showResumeSelection = async () => {
  const token = store.token;
  await getUserResumes(token);
  showResumeDialog.value = true;
};

// 修改 selectResume 方法
const selectResume = (id: number) => {
  const selectedResume = userResumes.value.find(resume => resume.id === id);
  if (selectedResume) {
    resumeToEvaluate.value = selectedResume;
    showConfirmDialog.value = true;
  }
};

// handleCloseConfirmDialog 方法
const handleCloseConfirmDialog = (done: () => void) => {
  showConfirmDialog.value = false;
  done();
};

// 预览简历
const previewResume = async (resume) => {
  console.log('预览简历:', resume);
  previewResumeData.value = resume;
  showPreviewDialog.value = true;
};

// 关闭对话框的方法
const handleCloseDialog = (dialogType: 'resume' | 'preview', done?: () => void) => {
  if (dialogType === 'resume') {
    showResumeDialog.value = false;
    if (done) done();
  } else if (dialogType === 'preview') {
    showPreviewDialog.value = false;
  }
};

// 提交简历表单
const submitResumeForm = async () => {
  if (resumeFormRef.value) {
    // 调用 validate 方法并处理验证结果
    resumeFormRef.value.validate((valid: boolean) => {
      if (valid) {
        handleFormSubmission(); // 异步提交逻辑封装到单独函数中
      } else {
        console.log('表单验证失败');
        ElMessage.error('请检查表单信息是否填写正确');
      }
    });
  }
};

// 封装异步提交逻辑
const handleFormSubmission = async () => {
  try {
    const token = store.token; // 从store中获取token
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
      return;
    }

    resumeForm.userId = userId;

    // 将性别转换为数字，1表示男，0表示女
    resumeForm.sex = resumeForm.sex === '男' ? '1' : '0';

    const response = await axios.post('/api/resume/addResume', resumeForm);
    console.log('简历提交结果:', response.data);
    if (response.data.msg === '简历添加成功') { 
      ElMessage.success('简历提交成功');
      showResumeFormModal.value = false;
      // 重新获取用户简历列表
      await getUserResumes();
    } else {
      ElMessage.error('简历提交失败1');
    }
  } catch (error) {
    ElMessage.error('简历提交失败');
  }
};
// 格式化日期
const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString();
};

// 重新评估
const reEvaluate = () => {
  assessmentSuccess.value = false;
  assessment.value = null;
  showUploadDialog.value = false;
  showResumeDialog.value = false;
  showPreviewDialog.value = false;
  showConfirmDialog.value = false;
  showResumeFormModal.value = false;
  showLoadingSpinner.value = false;
};

// 选择简历对话框显示时重新获取简历列表
watch(showResumeDialog, async (newValue) => {
  if (newValue) {
    await getUserResumes();
  }
});
</script>

<style scoped>
.assessment-container {
  padding: 40px;
  max-width: 1200px;
  margin: 0 auto;
}

/* 评估报告整体容器 */
.assessment-report {
  background: #fff;
  padding: 40px;
  border-radius: 10px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.1);
  text-align: left;
  max-width: 900px; /* 避免超宽，适配不同屏幕 */
  margin: 0 auto;
}

/* 标题样式优化 */
.report-title {
  text-align: center;
  margin-bottom: 35px;
  color: var(--el-text-color-primary);
  font-size: 24px;
  font-weight: bold;
  letter-spacing: 1px;
}

/* 各部分的标题 */
.report-section h2 {
  font-size: 18px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
}
.report-section ul {
  list-style-type: none; /* 移除默认的列表符号 */
  padding-left: 0;
}

.report-section li {
  font-size: 16px;
  line-height: 1.8;
  color: var(--el-text-color-secondary);
  background: rgba(0, 0, 0, 0.03); /* 浅色背景，提升可读性 */
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 10px;
}

.report-section li strong {
  color: var(--el-text-color-primary); /* 强调文本颜色 */
}
/* 段落样式优化 */
.report-section p {
  font-size: 16px;
  line-height: 1.8;
  color: var(--el-text-color-secondary);
  background: rgba(0, 0, 0, 0.03); /* 浅色背景，提升可读性 */
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 20px;
}

/* 雷达图容器优化 */
.chart-container {
  max-width: 800px; /* 让宽度适配不同屏幕 */
  width: 100%;
  height: 500px;
  margin: 20px auto; /* 保持居中 */
  display: flex;
  justify-content: center;
  align-items: center;
  border-radius: 8px;
  background: #f9f9f9; /* 增加背景色，让图表部分更明显 */
}

/* 重新评估按钮 */
.re-evaluate {
  text-align: center;
  margin-top: 30px;
}

.re-evaluate el-button {
  font-size: 16px;
  padding: 12px 24px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.re-evaluate el-button:hover {
  background: var(--el-color-primary-dark);
}

/* 原有样式 */
.assessment-header {
  text-align: center;
  margin-bottom: 48px;
}

.assessment-header h2 {
  font-size: 32px;
  color: var(--el-text-color-primary);
  margin-bottom: 12px;
}

.assessment-header .subtitle {
  font-size: 16px;
  color: var(--el-text-color-secondary);
}

.assessment-options {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-top: 40px;
}

.option-card {
  width: 300px;
  height: 320px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  background: linear-gradient(145deg, #ffffff, #f5f5f5);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
}

.upload-card {
  border-color: var(--el-color-primary);
  background: linear-gradient(145deg, #f0f7ff, #e6f1ff);
}

.fill-card {
  border-color: var(--el-color-success);
  background: linear-gradient(145deg, #f0f9eb, #e7f6e1);
}

.option-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
}

.option-content {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 20px;
}

.icon-wrapper {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.icon-wrapper.upload {
  background: var(--el-color-primary-light-9);
  border: 2px solid var(--el-color-primary);
}

.icon-wrapper.fill {
  background: var(--el-color-success-light-9);
  border: 2px solid var(--el-color-success);
}

.option-icon {
  font-size: 36px;
  transition: all 0.3s ease;
}

.upload-card .option-icon {
  color: var(--el-color-primary);
}

.fill-card .option-icon {
  color: var(--el-color-success);
}

.option-card:hover .icon-wrapper {
  transform: scale(1.1);
}

.option-button {
  width: 160px;
  height: 40px;
  border-radius: 20px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.upload-btn {
  background: linear-gradient(45deg, var(--el-color-primary), var(--el-color-primary-light-3));
  border: none;
}

.fill-btn {
  background: linear-gradient(45deg, var(--el-color-success), var(--el-color-success-light-3));
  border: none;
}

.option-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

/* 上传对话框样式 */
.upload-dialog :deep(.el-dialog) {
  border-radius: 16px;
  overflow: hidden;
}

.upload-dialog :deep(.el-dialog__header) {
  background: var(--el-color-primary-light-9);
  padding: 20px;
  margin: 0;
}

.file-info {
  background: var(--el-color-primary-light-9);
  border: 1px solid var(--el-color-primary-light-5);
  padding: 15px;
  border-radius: 8px;
  margin: 20px 0;
}

.dialog-footer {
  padding: 10px 20px;
  border-top: 1px solid var(--el-border-color-light);
  display: flex;
  justify-content: center;
  gap: 12px;
}

.dialog-footer .el-button {
  padding: 12px 24px;
  border-radius: 6px;
  font-weight: 500;
}

/* 简历表单对话框样式优化 */
.resume-form-dialog {
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.1);
}

.resume-form-dialog :deep(.el-dialog__header) {
  background: var(--el-color-primary-light-9);
  padding: 20px;
  margin: 0;
}

.resume-form {
  padding: 20px;
}

/* 分组标题样式 */
.group-title {
  font-size: 18px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-top: 20px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
}

/* 表单项样式优化 */
.resume-form .el-form-item {
  margin-bottom: 15px;
}

.resume-form .el-form-item__label {
  font-weight: 500;
}

.resume-form .el-input {
  border-radius: 6px;
}

.resume-form .el-textarea__inner {
  border-radius: 6px;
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

/* 简历预览样式 */
.resume-preview {
  padding: 20px;
}

.resume-header {
  text-align: center;
  margin-bottom: 30px;
}

.resume-header h2 {
  margin-bottom: 16px;
  color: #333;
}

.basic-info {
  display: flex;
  justify-content: center;
  gap: 24px;
  flex-wrap: wrap;
}

.basic-info p {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
}

.resume-section {
  margin-bottom: 24px;
}

.resume-section h3 {
  font-size: 16px;
  color: #333;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #eee;
}

.resume-section p {
  color: #666;
  line-height: 1.6;
}
</style>