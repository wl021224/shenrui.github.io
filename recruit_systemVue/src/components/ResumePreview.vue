<template>
  <div class="resume-preview">
    <div class="resume-header">
      <h2>{{ resumeData.title || '我的简历' }}</h2>
      <div class="basic-info">
        <h3 class="section-title">基本信息</h3>
        <div class="info-item">
          <i class="fas fa-user"></i>
          <span class="label">姓名:</span>
          <span>{{ resumeData.name }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-phone"></i>
          <span class="label">电话:</span>
          <span>{{ resumeData.phone }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-envelope"></i>
          <span class="label">邮箱:</span>
          <span>{{ resumeData.email }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-map-marker-alt"></i>
          <span class="label">现居地:</span>
          <span>{{ resumeData.currentAddress }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-birthday-cake"></i>
          <span class="label">年龄:</span>
          <span>{{ resumeData.age }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-venus-mars"></i>
          <span class="label">性别:</span>
          <span>{{ resumeData.sex === '1' ? '男' : '女' }}</span>
        </div>
        <div class="info-item">
          <i class="fas fa-user-tag"></i>
          <span class="label">政治面貌:</span>
          <span>{{ resumeData.politicalStatus }}</span>
        </div>
      </div>
    </div>

    <div class="resume-section">
      <h3>教育背景</h3>
      <div class="education-info">
        <p>{{ resumeData.educationExperiences }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>工作经验</h3>
      <div class="experience-info">
        <p>{{ resumeData.workExperiences }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>项目经验</h3>
      <div class="project-info">
        <p>{{ resumeData.projectExperiences }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>专业技能</h3>
      <div class="skills-info">
        <p>{{ resumeData.professionalSkills }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>学校荣誉</h3>
      <div class="honors-info">
        <p>{{ resumeData.schoolHonors }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>自我评价</h3>
      <div class="self-evaluation">
        <p>{{ resumeData.personalEvaluation }}</p>
      </div>
    </div>

    <div class="resume-section">
      <h3>期望职位</h3>
      <div class="expected-position">
        <p>{{ resumeData.expectedPosition }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  interface ResumeData {
    title?: string;
    name: string;
    phone: string;
    email: string;
    currentAddress: string;
    age: number;
    sex: string;
    politicalStatus: string;
    educationExperiences: string;
    workExperiences: string;
    projectExperiences: string;
    professionalSkills: string;
    schoolHonors: string;
    personalEvaluation: string;
    expectedPosition: string;
  }

  defineProps<{
    resumeData: ResumeData;
  }>();
</script>

<style scoped>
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
  justify-content: flex-start;
  gap: 24px;
  flex-wrap: wrap;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
  padding: 8px 12px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background-color: #f9f9f9;
  width: calc(50% - 12px);
}

.info-item .label {
  font-weight: bold;
  margin-right: 4px;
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
.section-title {
  font-size: 18px; /* 调整字体大小 */
  font-weight: bold; /* 加粗 */
  font-family: SimHei, '黑体', sans-serif; /* 使用黑体 */
  margin-bottom: 16px; /* 添加底部间距 */
  width: 100%; /* 确保标题占满一行 */
  text-align: left; /* 确保标题靠左对齐 */
}
</style>