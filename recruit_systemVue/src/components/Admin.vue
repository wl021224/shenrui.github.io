<template>
  <div class="admin-layout">
    <!-- 左侧菜单 -->
    <div class="sidebar">
      <div class="menu-group">
        <div class="menu-title">系统管理</div>
        <div class="menu-item" :class="{ active: activeTab === 'users' }" @click="switchToUsers">
          <i class="el-icon-user"></i>
          用户管理
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'superAdmin' }" @click="toggleSuperAdmin">
          <i class="el-icon-document"></i>
          超级管理员功能
          <i :class="['arrow-icon', isSuperAdminOpen ? 'el-icon-arrow-up' : 'el-icon-arrow-down']"></i>
        </div>
        <div v-if="isSuperAdminOpen" class="sub-menu">
          <div class="sub-menu-item" :class="{ active: activeSubMenu === 'company' }" @click="switchToCompany">
            公司管理
          </div>
          <div class="sub-menu-item" :class="{ active: activeSubMenu === 'position' }" @click="switchToPosition">
            职位管理
          </div>
          <div class="sub-menu-item" :class="{ active: activeSubMenu === 'hr' }" @click="switchToHR">
            HR管理
          </div>
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'jobApproval' }" @click="switchToJobApproval">
          <i class="el-icon-s-check"></i>
          职位审核管理
          <el-badge v-if="pendingPositionCount > 0" :value="pendingPositionCount" type="warning" />
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'contentManage' }" @click="switchToContentManage">
          <i class="el-icon-picture"></i>
          首页内容管理
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'logs' }" @click="switchToLogs">
          <i class="el-icon-document"></i>
          操作日志
        </div>
        <div class="menu-item" @click="activeTab = 'carousel'">
          <i class="el-icon-picture"></i>
          <span>轮播图管理</span>
        </div>
      </div>
    </div>

    <!-- 右侧内容区 -->
    <div class="main-content">
      <!-- 欢迎信息 -->
      <div class="welcome-section">
        <div class="welcome-text">
          <i class="el-icon-user"></i>
          您好，管理员！欢迎使用本系统
          <div class="admin-actions">
            <el-button type="primary" @click="showUpdatePassword = true">修改密码</el-button>
            <el-button @click="logout">退出登录</el-button>
          </div>
        </div>
      </div>

      <!-- 首页内容管理 -->
      <div class="content-section" v-if="activeTab === 'contentManage'">
        <div class="section-header">
          <h2 class="section-title">聊天广场管理</h2>
          <el-button type="primary" @click="showAddChatDialog">
            <i class="el-icon-plus"></i>
            添加咨询
          </el-button>
        </div>
        
        <div class="chat-list-container">
          <el-table 
            :data="chatList" 
            border 
            style="width: 100%" 
            v-loading="loading.chat"
            :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
          >
            <el-table-column prop="id" label="ID" width="80" align="center" />
            <el-table-column prop="title" label="分类标题" min-width="150">
              <template #default="scope">
                <div class="title-cell">
                  <span class="title-text">{{ scope.row.title }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="context" label="咨询内容" min-width="300" show-overflow-tooltip>
              <template #default="scope">
                <div class="content-cell">
                  <el-tooltip 
                    :content="scope.row.context" 
                    placement="top" 
                    :show-after="500"
                  >
                    <p class="content-text">{{ scope.row.context }}</p>
                  </el-tooltip>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="count" label="浏览量" width="100" align="center">
              <template #default="scope">
                <el-tag type="info" effect="plain">{{ scope.row.count }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="createTime" label="创建时间" width="180" align="center">
              <template #default="scope">
                <span class="time-text">{{ formatTime(scope.row, { property: 'createTime' }) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right" align="center">
              <template #default="scope">
                <div class="operation-buttons">
                  <el-button 
                    type="primary" 
                    size="small" 
                    @click="editChat(scope.row)"
                    :icon="Edit"
                  >
                    编辑
                  </el-button>
                  <el-button 
                    type="danger" 
                    size="small" 
                    @click="deleteChat(scope.row.id)"
                    :icon="Delete"
                  >
                    删除
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>

          <div class="pagination-container">
            <el-pagination
              background
              layout="prev, pager, next"
              :total="totalChatItems"
              :page-size="batchSize"
              @current-change="handleChatPageChange"
              :current-page="currentChatPage"
            />
          </div>
        </div>
      </div>

      <!-- 职位审核管理 -->
      <div class="content-section" v-if="activeTab === 'jobApproval'">
        <h2 class="section-title">职位审核管理</h2>
        
        <el-tabs v-model="jobApprovalActiveTab">
          <!-- 待审核职位 -->
          <el-tab-pane label="待审核职位" name="pending">
            <el-table :data="pendingJobList" border style="width: 100%" v-loading="loading.pendingJobs">
              <el-table-column prop="id" label="职位ID" width="80" />
              <el-table-column prop="title" label="职位名称" min-width="150" show-overflow-tooltip />
              <el-table-column prop="companyName" label="公司名称" min-width="180" show-overflow-tooltip />
              <el-table-column prop="workLocation" label="工作地点" min-width="180" show-overflow-tooltip />
              <el-table-column prop="salary" label="薪资范围" width="100" />
              <el-table-column prop="education" label="学历要求" width="100" />
              <el-table-column prop="createTime" label="创建时间" width="180" :formatter="formatTime" />
              <el-table-column label="操作" width="280">
                <template #default="scope">
                  <el-button 
                    size="mini" 
                    type="primary" 
                    @click="viewJobDetail(scope.row)">查看详情</el-button>
                  <el-button 
                    size="mini" 
                    type="success" 
                    @click="approveJob(scope.row)">通过</el-button>
                  <el-button 
                    size="mini" 
                    type="danger" 
                    @click="rejectJob(scope.row)">拒绝</el-button>
                </template>
              </el-table-column>
            </el-table>
            
            <div class="paging-container" v-if="totalPendingJobs > batchSize">
              <el-pagination
                @current-change="changePendingJobsPage"
                :current-page="currentPendingJobsPage"
                :page-size="batchSize"
                layout="prev, pager, next"
                :total="totalPendingJobs">
              </el-pagination>
            </div>
          </el-tab-pane>
          
          <!-- 已审核职位 -->
          <el-tab-pane label="已审核职位" name="approved">
            <!-- 添加筛选和搜索区域 -->
            <div class="filter-section">
              <el-row :gutter="20" class="mb-4">
                <el-col :span="8">
                  <el-input
                    v-model="searchQuery"
                    placeholder="搜索职位名称"
                    prefix-icon="el-icon-search"
                    clearable
                    @input="handleSearch"
                  />
                </el-col>
                <el-col :span="8">
                  <el-select v-model="statusFilter" placeholder="审核状态" @change="handleStatusFilter">
                    <el-option label="全部" value="" />
                    <el-option label="已通过" :value="1" />
                    <el-option label="已拒绝" :value="2" />
          </el-select>
                </el-col>
              </el-row>
            </div>

            <el-table :data="filteredApprovedJobList" border style="width: 100%" v-loading="loading.approvedJobs">
              <el-table-column prop="id" label="职位ID" width="80" />
              <el-table-column prop="title" label="职位名称" min-width="150" show-overflow-tooltip />
              <el-table-column prop="companyName" label="公司名称" min-width="180" show-overflow-tooltip />
              <el-table-column prop="workLocation" label="工作地点" min-width="180" show-overflow-tooltip />
              <el-table-column prop="salary" label="薪资范围" width="100" />
              <el-table-column prop="education" label="学历要求" width="100" />
              <el-table-column prop="updateTime" label="更新时间" width="180" :formatter="formatTime" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag 
                    :type="scope.row.status === 1 || scope.row.status === '1' ? 'success' : 'danger'">
                    {{ scope.row.status === 1 || scope.row.status === '1' ? '已通过' : '已拒绝' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="180" fixed="right">
                <template #default="scope">
                  <div class="operation-buttons">
                    <el-button type="primary" size="small" @click="viewJobDetail(scope.row)">查看详情</el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>
            
            <div class="paging-container" v-if="totalApprovedJobs > batchSize">
              <el-pagination
                @current-change="changeApprovedJobsPage"
                :current-page="currentApprovedJobsPage"
                :page-size="batchSize"
                layout="prev, pager, next"
                :total="totalApprovedJobs">
              </el-pagination>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 用户管理 -->
      <div class="content-section" v-if="activeTab === 'users' && !isSuperAdminOpen">
        <el-table :data="userList" border v-loading="loading.users">
          <el-table-column prop="userId" label="用户ID" width="80" />
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="email" label="邮箱" />
          <el-table-column prop="phone" label="电话" />
          <el-table-column label="操作" width="180">
            <template #default="scope">
              <el-button type="primary" size="small" @click="editUser(scope.row)">编辑</el-button>
              <el-button type="danger" size="small" @click="deleteUser(scope.row.userId)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="load-more-container" v-if="userList.length > 0">
          <el-button type="primary" @click="loadMoreUsers" v-if="!allUsersLoaded" :loading="loading.loadMoreUsers">
            加载更多
          </el-button>
          <span v-else>已加载全部数据</span>
        </div>
      </div>

      <!-- 主要内容区 -->
      <div class="content-section" v-if="isSuperAdminOpen">
        <!-- 公司管理 -->
        <div v-if="activeSubMenu === 'company'" class="table-container">
          <h2 class="section-title">公司管理</h2>
          <el-table :data="companyList" border v-loading="loading.company">
            <el-table-column prop="companyId" label="ID" width="80" />
            <el-table-column prop="companyName" label="公司名称" />
            <el-table-column prop="companySize" label="公司规模" />
            <el-table-column prop="location" label="公司地址" />
            <el-table-column label="操作" width="180">
              <template #default="scope">
                <el-button type="primary" size="small" @click="editCompany(scope.row)">编辑</el-button>
                <el-button type="danger" size="small" @click="deleteCompany(scope.row.companyId)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="load-more-container" v-if="companyList.length > 0">
            <el-button type="primary" @click="loadMoreCompanies" v-if="!allCompaniesLoaded" :loading="loading.loadMoreCompanies">
              加载更多
            </el-button>
            <span v-else>已加载全部数据</span>
          </div>
        </div>

        <!-- 职位管理 -->
        <div v-if="activeSubMenu === 'position'" class="table-container">
          <h2 class="section-title">职位管理</h2>
          <el-table :data="positionList" border v-loading="loading.position">
            <el-table-column prop="positionId" label="职位ID" width="80" />
            <el-table-column prop="title" label="职位名称" />
            <el-table-column prop="companyName" label="所属公司" />
            <el-table-column prop="salary" label="薪资范围" />
            <el-table-column prop="workLocation" label="工作地点" />
            <el-table-column label="操作" width="180">
              <template #default="scope">
                <el-button type="primary" size="small" @click="editPosition(scope.row)">编辑</el-button>
                <el-button type="danger" size="small" @click="deletePosition(scope.row.positionId)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="load-more-container" v-if="positionList.length > 0">
            <el-button type="primary" @click="loadMorePositions" v-if="!allPositionsLoaded" :loading="loading.loadMorePositions">
              加载更多
            </el-button>
            <span v-else>已加载全部数据</span>
          </div>
        </div>

        <!-- HR管理 -->
        <div v-if="activeSubMenu === 'hr'" class="table-container">
          <h2 class="section-title">HR管理</h2>
          <el-table :data="hrList" border v-loading="loading.hr">
            <el-table-column prop="hrId" label="HR ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="companyName" label="所属公司" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column prop="phone" label="电话" />
            <el-table-column label="操作" width="300" fixed="right">
              <template #default="scope">
                <div class="operation-buttons">
                  <el-button type="primary" size="small" @click="editHR(scope.row)">编辑</el-button>
                  <el-button type="warning" size="small" @click="resetHRPassword(scope.row.hrId)">重置密码</el-button>
                  <el-button type="danger" size="small" @click="deleteHR(scope.row.hrId)">删除</el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
          <div class="load-more-container" v-if="hrList.length > 0">
            <el-button type="primary" @click="loadMoreHRs" v-if="!allHRsLoaded" :loading="loading.loadMoreHRs">
              加载更多
            </el-button>
            <span v-else>已加载全部数据</span>
          </div>
        </div>
      </div>

      <!-- 操作日志管理 -->
      <div class="content-section" v-if="activeTab === 'logs'">
        <div class="section-header">
          <div class="section-title">操作日志管理</div>
        </div>
        
        <el-table :data="logList" border style="width: 100%" v-loading="loading.logs">
          <el-table-column prop="id" label="日志ID" width="80" />
          <el-table-column prop="method_name" label="方法名称" width="120" />
          <el-table-column prop="parameters" label="参数" width="180" show-overflow-tooltip />
          <el-table-column prop="return_value" label="返回值" width="180" show-overflow-tooltip />
          <el-table-column label="操作时间" width="180">
            <template #default="scope">
              {{ formatOperationTime(scope.row.operation_time) }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="80">
            <template #default="scope">
              <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                {{ scope.row.status === 1 ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="error_message" label="错误信息" width="150" show-overflow-tooltip />
          <el-table-column prop="user_id" label="用户ID" width="80" />
          <el-table-column prop="username" label="用户名" width="120" />
          <el-table-column prop="atk" label="IP地址" width="120" />
          <el-table-column prop="role_id" label="角色ID" width="80" />
          <el-table-column prop="action" label="操作" width="120">
            <template #default="scope">
              <el-tag :type="getActionTagType(scope.row.action)">
                {{ getActionText(scope.row.action) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
        
        <div class="pagination-container">
          <el-pagination
            layout="prev, pager, next"
            :total="totalLogs"
            :page-size="batchSize"
            @current-change="handleLogPageChange"
            :current-page="currentLogPage">
          </el-pagination>
        </div>
      </div>

      <!-- 轮播图管理 -->
      <div v-if="activeTab === 'carousel'" class="tab-container">
        <CarouselManager />
      </div>
    </div>

    <!-- 添加/编辑轮播图对话框 -->
    <el-dialog 
      v-model="bannerDialogVisible" 
      :title="bannerDialogType === 'add' ? '添加轮播图' : '编辑轮播图'" 
      width="500px"
    >
      <el-form :model="bannerForm" label-width="100px">
        <el-form-item label="轮播图片">
          <el-upload
            class="avatar-uploader"
            :action="dummyAction"
            :http-request="uploadImage"
            :show-file-list="false"
            :before-upload="beforeUpload"
          >
            <img v-if="bannerForm.picture" :src="bannerForm.picture" class="avatar" />
            <div v-else class="el-upload-empty">
              <i class="el-icon-plus avatar-uploader-icon"></i>
              <div>点击上传图片</div>
            </div>
          </el-upload>
          <div class="upload-tip">
            建议尺寸：1920x400像素，支持JPG、PNG格式
          </div>
        </el-form-item>
        <el-form-item label="标题" v-if="bannerDialogType === 'edit'">
          <el-input v-model="bannerForm.title"></el-input>
        </el-form-item>
        <el-form-item label="链接URL" v-if="bannerDialogType === 'edit'">
          <el-input v-model="bannerForm.context"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bannerDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBanner" :loading="uploading">确认</el-button>
      </template>
    </el-dialog>

    <!-- 聊天咨询添加/编辑对话框 -->
    <el-dialog
      v-model="chatDialogVisible"
      :title="chatDialogType === 'add' ? '发布新咨询' : '编辑咨询'"
      width="50%"
      @opened="onDialogOpened"
      :close-on-click-modal="false"
    >
      <el-form
        ref="chatFormRef"
        :model="chatForm"
        :rules="chatFormRules"
        label-width="100px"
        :disabled="submitLoading"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="chatForm.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="内容" prop="context">
          <el-input
            v-model="chatForm.context"
            type="textarea"
            :rows="6"
            placeholder="请输入内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="chatDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveChatConsultationSimple" :loading="submitLoading">
            确认
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 修改密码对话框 -->
    <el-dialog v-model="showUpdatePassword" title="修改密码" width="400px">
      <el-form :model="passwordForm" label-width="100px">
        <el-form-item label="原密码">
          <el-input v-model="passwordForm.oldPassword" type="password" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="passwordForm.newPassword" type="password" />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="passwordForm.repeatPassword" type="password" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUpdatePassword = false">取消</el-button>
        <el-button type="primary" @click="handleUpdatePassword">确认</el-button>
      </template>
    </el-dialog>

    <!-- 编辑用户对话框 -->
    <el-dialog 
      v-model="userEditDialogVisible" 
      title="编辑用户信息" 
      width="500px"
    >
      <el-form :model="userEditForm" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="userEditForm.username" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="userEditForm.email" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="userEditForm.phone" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="userEditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitUserEdit">确认</el-button>
      </template>
    </el-dialog>

    <!-- 添加编辑公司的对话框 -->
    <el-dialog 
      v-model="editDialogVisible" 
      title="编辑公司信息" 
      width="500px"
    >
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="公司名称">
          <el-input v-model="editForm.companyName" />
        </el-form-item>
        <el-form-item label="公司规模">
          <el-input v-model="editForm.companySize" />
        </el-form-item>
        <el-form-item label="公司地址">
          <el-input v-model="editForm.location" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCompanyEdit">确认</el-button>
      </template>
    </el-dialog>

    <!-- 职位编辑对话框 -->
    <el-dialog 
      v-model="positionEditDialogVisible" 
      title="编辑职位信息" 
      width="500px"
    >
      <el-form :model="positionEditForm" label-width="100px">
        <el-form-item label="职位ID">
          <el-input v-model="positionEditForm.positionId" disabled />
        </el-form-item>
        <el-form-item label="职位名称">
          <el-input v-model="positionEditForm.title" />
        </el-form-item>
        <el-form-item label="所属公司">
          <el-select v-model="positionEditForm.companyId" placeholder="选择公司" style="width: 100%">
            <el-option
              v-for="company in companyList"
              :key="company.companyId"
              :label="company.companyName"
              :value="company.companyId">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="薪资范围">
          <el-input v-model="positionEditForm.salary" />
        </el-form-item>
        <el-form-item label="工作地点">
          <el-input v-model="positionEditForm.workLocation" />
        </el-form-item>
        <el-form-item label="职位描述">
          <el-input type="textarea" v-model="positionEditForm.description" rows="4" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="positionEditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPositionEdit">确认</el-button>
      </template>
    </el-dialog>

    <!-- HR编辑对话框 -->
    <el-dialog 
      v-model="hrEditDialogVisible" 
      title="编辑HR信息" 
      width="500px"
    >
      <el-form :model="hrEditForm" label-width="100px">
        <el-form-item label="HR ID">
          <el-input v-model="hrEditForm.hrId" disabled />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input v-model="hrEditForm.username" />
        </el-form-item>
        <el-form-item label="所属公司">
          <el-select v-model="hrEditForm.companyId" placeholder="选择公司" style="width: 100%">
            <el-option
              v-for="company in companyList"
              :key="company.companyId"
              :label="company.companyName"
              :value="company.companyId">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="hrEditForm.nickname" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="hrEditForm.email" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="hrEditForm.phone" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="hrEditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitHrEdit">确认</el-button>
      </template>
    </el-dialog>

    <!-- 职位详情对话框 -->
    <el-dialog 
      v-model="jobDetailDialogVisible" 
      title="职位详情" 
      width="700px"
    >
      <div v-if="currentJob" class="job-detail">
        <h3>{{ currentJob.title }}</h3>
        <div class="job-meta">
          <p><strong>公司名称：</strong>{{ currentJob.companyName }}</p>
          <p><strong>工作地点：</strong>{{ currentJob.workLocation }}</p>
          <p><strong>薪资范围：</strong>{{ currentJob.salary }}</p>
          <p><strong>学历要求：</strong>{{ currentJob.education || '无' }}</p>
          <p><strong>创建时间：</strong>{{ currentJob.createTime }}</p>
          <p><strong>审核状态：</strong>
            <el-tag type="success" v-if="currentJob.status === 1">已通过</el-tag>
            <el-tag type="danger" v-else-if="currentJob.status === 2">已拒绝</el-tag>
            <el-tag type="warning" v-else>待审核</el-tag>
          </p>
        </div>
        <div class="job-description">
          <h4>职位描述</h4>
          <p>{{ currentJob.description || '无描述信息' }}</p>
        </div>
      </div>
      <template #footer>
        <div v-if="currentJob && currentJob.checking !== 1 && currentJob.isDelete !== 1">
          <el-button @click="jobDetailDialogVisible = false">取消</el-button>
          <el-button type="success" @click="approveJob(currentJob)">通过审核</el-button>
          <el-button type="danger" @click="rejectJob(currentJob)">拒绝</el-button>
        </div>
        <div v-else>
          <el-button @click="jobDetailDialogVisible = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import CarouselManager from './admin/CarouselManager.vue'
import { Plus, Edit, Delete } from '@element-plus/icons-vue'
import { ref, onMounted, nextTick, defineComponent } from 'vue';
import { useTokenStore } from '@/stores/token'

// 添加请求拦截器
axios.interceptors.request.use(config => {
  // 从 localStorage 获取 token
  const token = localStorage.getItem('token')
  if (token) {
    // 直接使用token，不添加Bearer前缀
    config.headers.Authorization = token
  }
  return config
})

export default defineComponent({
  name: 'AdminPanel',
  data() {
    return {
      users: [],
      companyList: [],
      positionList: [],
      hrList: [],
      activeTab: 'dashboard',
      isLoading: true,
      submenuStates: {
        resume: false,
        position: false,
        company: false
      },
      editDialogVisible: false,
      editForm: {
        companyId: '',
        companyName: '',
        location: '',
        companyType: '',
        companySize: ''
      },
      showUpdatePassword: false,
      passwordForm: {
        oldPassword: '',
        newPassword: '',
        repeatPassword: ''
      },
      isSuperAdminOpen: false, // 控制超级管理员模块的展开和收起
      activeSubMenu: '', // 当前激活的子菜单
      
      // 加载更多功能
      companyOffset: 0,
      positionOffset: 0,
      hrOffset: 0,
      batchSize: 10, // 每次加载的数据量
      allCompaniesLoaded: false,
      allPositionsLoaded: false,
      allHRsLoaded: false,
      
      // 加载状态
      loading: {
        company: false,
        position: false,
        hr: false,
        loadMoreCompanies: false,
        loadMorePositions: false,
        loadMoreHRs: false,
        users: false,
        loadMoreUsers: false,
        allUsersLoaded: false,
        banner: false,
        chat: false,
        pendingJobs: false,
        approvedJobs: false,
        logs: false
      },

      // 用户管理相关
      userList: [],
      userOffset: 0,
      allUsersLoaded: false,
      userEditDialogVisible: false,
      userEditForm: {
        userId: '',
        username: '',
        email: '',
        phone: ''
      },

      // 职位管理相关
      positionEditDialogVisible: false,
      positionEditForm: {
        positionId: '',
        title: '',
        salary: '',
        workLocation: '',
        description: ''
      },

      // HR相关
      hrEditDialogVisible: false,
      hrEditForm: {
        hrId: '',
        username: '',
        nickname: '',
        email: '',
        phone: '',
        companyId: null,
        updateTime: ''
      },

      // 首页内容管理相关
      contentActiveTab: 'banner',
      bannerList: [],
      chatList: [],
      
      // 轮播图表单
      bannerDialogVisible: false,
      bannerDialogType: 'add', // 'add' or 'edit'
      bannerForm: {
        id: null,
        picture: '',
        title: '',
        context: '',
        count: 0,
        adminId: null,
        aaa: 'banner', // 标记为轮播图
        isDelete: 0
      },
      uploading: false,
      dummyAction: 'https://jsonplaceholder.typicode.com/posts/', // 占位的上传URL
      
      // 聊天广场表单
      chatDialogVisible: false,
      chatDialogType: 'add', // 'add' or 'edit'
      chatForm: {
        id: null,
        title: '',
        context: '',
        count: 0,
        picture: '',
        adminId: null,
        isDelete: 0,
        aaa: null
      },
      
      // 分页相关
      currentChatPage: 1,
      totalChatItems: 0,

      // 职位审核管理相关
      jobApprovalActiveTab: 'pending',
      pendingJobList: [],
      approvedJobList: [],
      totalPendingJobs: 0,
      totalApprovedJobs: 0,
      currentPendingJobsPage: 1,
      currentApprovedJobsPage: 1,
      jobDetailDialogVisible: false,
      currentJob: null,

      // 筛选和搜索相关
      searchQuery: '',
      statusFilter: '',

      // 日志管理相关
      logList: [],
      totalLogs: 0,
      currentLogPage: 1,
      
      // 添加表单验证规则
      chatRules: {
        title: [
          { required: true, message: '请输入分类标题', trigger: 'blur' },
          { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
        ],
        context: [
          { required: true, message: '请输入咨询内容', trigger: 'blur' },
          { min: 5, max: 1500, message: '长度在 5 到 1500 个字符', trigger: 'blur' }
        ]
      },
      submitting: false,
      debugMode: true, // 启用调试模式
      chatFormRef: null, // 确保这个变量被定义
      
      // 添加本地tokenStore对象
      tokenStore: {
        token: localStorage.getItem('token') || '',
        
        setToken(token) {
          this.token = token
          localStorage.setItem('token', token)
        },
        
        clearToken() {
          this.token = ''
          localStorage.removeItem('token')
        }
      },
      
      // 聊天广场相关
      chatSearchQuery: '', // 聊天广场搜索关键词
      chatDetailDialogVisible: false, // 查看详情对话框
      currentChatDetail: null, // 当前查看的详情
      submitLoading: false, // 提交加载状态
      
      // 聊天表单验证规则
      chatFormRules: {
        title: [
          { required: true, message: '请输入标题', trigger: 'blur' },
          { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
        ],
        context: [
          { required: true, message: '请输入内容', trigger: 'blur' },
          { min: 5, max: 2000, message: '长度在 5 到 2000 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  
  setup() {
    const tokenStore = useTokenStore()
    
    // 返回给模板使用
    return {
      tokenStore
    }
  },
  
  computed: {
    filteredApprovedJobList() {
      let result = [...this.approvedJobList];
      
      // 应用状态筛选
      if (this.statusFilter !== '') {
        result = result.filter(job => job.status === this.statusFilter);
      }
      
      // 应用搜索筛选
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase();
        result = result.filter(job => 
          job.title.toLowerCase().includes(query) ||
          job.companyName.toLowerCase().includes(query)
        );
      }
      
      return result;
    }
  },
  
  methods: {
    // 切换到内容管理
    switchToContentManage() {
      this.activeTab = 'contentManage';
      this.isSuperAdminOpen = false;
      this.activeSubMenu = ''; // Reset sub-menu selection
      // 默认加载轮播图数据
      this.fetchBannerList();
      this.fetchChatList();
    },

    // 获取轮播图列表
    async fetchBannerList() {
      this.loading.banner = true;
      console.log('开始获取轮播图列表...');
      
      try {
        // 安全地获取token
        const token = localStorage.getItem('token') || 
                     (this.tokenStore && this.tokenStore.token) || 
                     '';
        
        if (!token) {
          console.warn('未找到有效的token，可能需要重新登录');
        }
        
        const response = await axios.get('/api/notice/getAllNotice', {
          headers: {
            'Authorization': token
          },
          timeout: 10000
        });
        
        console.log('轮播图数据响应:', response.data);
        
        if (response.data && response.data.code === 1) {
          // 过滤出aaa字段不为null且等于"banner"的数据，这些是轮播图
          this.bannerList = response.data.data.filter(item => item.aaa === 'banner' && item.isDelete === 0);
        } else {
          throw new Error(response.data?.msg || '获取轮播图列表失败');
        }
      } catch (error) {
        console.error('获取轮播图列表错误:', error);
        this.$message.error('获取轮播图列表失败: ' + (error.message || '未知错误'));
        this.bannerList = [];
      } finally {
        this.loading.banner = false;
      }
    },

    // 获取聊天广场列表
    async fetchChatList() {
      this.loading.chat = true;
      
      try {
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        const response = await axios.get('/api/notice/getAllNotice', {
          headers: {
            'Authorization': token
          }
        });
        
        console.log('聊天广场数据响应:', response.data);
        
        if (response.data && response.data.code === 1) {
          // 检查数据格式
          if (!Array.isArray(response.data.data)) {
            console.warn('服务器返回的数据不是数组:', response.data.data);
            this.chatList = [];
            this.totalChatItems = 0;
            return;
          }
          
          // 过滤出聊天广场内容
          const allChats = response.data.data.filter(item => 
            item && item.aaa !== 'banner' && item.isDelete === 0
          );
          
          console.log(`获取到${allChats.length}条聊天广场数据`);
          
          this.totalChatItems = allChats.length;
          
          // 计算当前页数据
          const start = (this.currentChatPage - 1) * this.batchSize;
          const end = start + this.batchSize;
          this.chatList = allChats.slice(start, end);
          
          console.log(`当前页(${this.currentChatPage})显示${this.chatList.length}条数据`);
        } else {
          throw new Error(response.data?.msg || '获取聊天广场列表失败');
        }
      } catch (error) {
        console.error('获取聊天广场列表错误:', error);
        if (error.response) {
          console.error('服务器响应:', error.response.status, error.response.data);
        }
        this.$message.error('获取聊天广场列表失败: ' + (error.message || '未知错误'));
        this.chatList = [];
        this.totalChatItems = 0;
      } finally {
        this.loading.chat = false;
        console.log('聊天广场数据加载完成');
      }
    },

    // 聊天广场分页切换
    handleChatPageChange(page) {
      this.currentChatPage = page;
      this.fetchChatList();
    },

    // 显示添加轮播图对话框
    showAddBannerDialog() {
      this.bannerDialogType = 'add';
      this.bannerForm = {
        id: null,
        picture: '',
        title: '',
        context: '',
        count: 0,
        adminId: null,
        aaa: 'banner', // 标记为轮播图
        isDelete: 0
      };
      this.bannerDialogVisible = true;
    },

    // 编辑轮播图
    editBanner(banner) {
      this.bannerDialogType = 'edit';
      // 确保所有需要的字段都有值
      this.bannerForm = { 
        ...banner,
        title: banner.title || '',
        context: banner.context || '',
        count: banner.count || 0,
        adminId: banner.adminId || null,
        isDelete: banner.isDelete || 0,
        aaa: 'banner'
      };
      this.bannerDialogVisible = true;
    },

    // 显示添加聊天咨询对话框
    showAddChatDialog() {
      this.chatForm = {
        title: '',
        context: '',
        adminId: null,
        count: 0,
        isDelete: 0,
        picture: '',
        aaa: null,
        createTime: null
      };
      this.chatDialogType = 'add';
      this.chatDialogVisible = true;
      // 表单引用将在对话框opened事件中获取
    },

    // 编辑聊天咨询
    editChat(row) {
      if (!row || !row.id) {
        console.error('编辑的行数据无效:', row);
        ElMessage.error('无法编辑：数据无效');
        return;
      }
      
      console.log('开始编辑行数据:', row);
      
      // 先清空现有表单数据
      this.chatForm = {};
      
      // 创建一个全新的对象来存储要编辑的数据
      const editData = {
        id: row.id,
        title: typeof row.title === 'string' ? row.title : '',
        context: typeof row.context === 'string' ? row.context : '',
        adminId: row.adminId,
        count: row.count || 0,
        isDelete: row.isDelete || 0,
        picture: row.picture || '',
        aaa: row.aaa,
        createTime: row.createTime || null
      };
      
      console.log('处理后的编辑数据:', editData);
      
      // 使用深拷贝以确保所有字段都是全新的
      this.chatForm = JSON.parse(JSON.stringify(editData));
      this.chatDialogType = 'edit';
      this.chatDialogVisible = true;
      // 表单引用将在对话框opened事件中获取
    },

    // 删除轮播图
    deleteBanner(bannerId) {
      ElMessageBox.confirm(
        '确定要删除这个轮播图吗？该操作不能撤销。',
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          const response = await axios.delete(`/api/notice/deleteNotice?id=${bannerId}`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('轮播图删除成功');
            this.fetchBannerList(); // 重新加载轮播图列表
          } else {
            ElMessage.error(response.data.msg || '删除轮播图失败');
          }
        } catch (error) {
          console.error('删除轮播图错误:', error);
          ElMessage.error('删除轮播图失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消删除操作
      });
    },

    // 删除聊天咨询
    deleteChat(id) {
      ElMessageBox.confirm(
        '确定要删除此咨询吗？此操作不可恢复。',
        '警告',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      )
        .then(async () => {
          try {
            const token = this.tokenStore.token;
            const response = await axios.delete(`/api/notice/deleteNotice?id=${id}`, {
              headers: {
                'Authorization': `Bearer ${token}`
              }
            });
            
            if (response.data.code === 1) {
              ElMessage.success('删除成功');
              this.fetchChatList();
            } else {
              throw new Error(response.data.msg || '删除失败');
            }
          } catch (error) {
            console.error('删除聊天消息错误:', error);
            ElMessage.error('删除失败：' + (error.response?.data?.msg || error.message));
          }
        })
        .catch(() => {
          ElMessage.info('已取消删除');
        });
    },

    // 图片上传前的验证
    beforeUpload(file) {
      const isJPG = file.type === 'image/jpeg';
      const isPNG = file.type === 'image/png';
      const isLt2M = file.size / 1024 / 1024 < 2;

      if (!isJPG && !isPNG) {
        ElMessage.error('上传图片只能是 JPG 或 PNG 格式!');
        return false;
      }
      if (!isLt2M) {
        ElMessage.error('上传图片大小不能超过 2MB!');
        return false;
      }
      return true;
    },

    // 自定义上传方法
    async uploadImage(options) {
      this.uploading = true;
      const { file } = options;
      
      // 创建表单数据
      const formData = new FormData();
      formData.append('file', file);
      
      try {
        const token = this.tokenStore.token;
        const response = await axios.put('/api/upload/uploadPicture', formData, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'multipart/form-data'
          }
        });
        
        if (response.data.code === 1) {
          // 确保response.data.data不为null
          if (response.data.data) {
            this.bannerForm.picture = response.data.data;
            ElMessage.success('图片上传成功');
            options.onSuccess && options.onSuccess();
          } else {
            throw new Error('上传成功但未返回图片URL');
          }
        } else {
          throw new Error(response.data.msg || '上传图片失败');
        }
      } catch (error) {
        console.error('上传图片错误:', error);
        ElMessage.error('上传图片失败：' + (error.response?.data?.msg || error.message));
        options.onError && options.onError(error);
      } finally {
        this.uploading = false;
      }
    },

    // 提交轮播图表单
    async submitBanner() {
      if (!this.bannerForm.picture) {
        ElMessage.warning('请上传轮播图片');
        return;
      }
      
      try {
        // 确保所有字段都有值，避免null值引起后端错误
        const bannerData = {
          ...this.bannerForm,
          title: this.bannerForm.title || '',
          context: this.bannerForm.context || '',
          adminId: null, // 确保有这个字段，即使是null
          count: this.bannerForm.count || 0,
          isDelete: this.bannerForm.isDelete || 0,
          aaa: 'banner' // 确保标记为banner
        };
        
        const token = this.tokenStore.token;
        let response;
        
        if (this.bannerDialogType === 'add') {
          // 添加轮播图
          response = await axios.post('/api/notice/addNotice', bannerData, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
        } else {
          // 更新轮播图
          response = await axios.put('/api/notice/updateNotice', bannerData, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
        }
        
        if (response.data.code === 1) {
          ElMessage.success(this.bannerDialogType === 'add' ? '添加轮播图成功' : '更新轮播图成功');
          this.bannerDialogVisible = false;
          this.fetchBannerList(); // 重新加载轮播图列表
        } else {
          throw new Error(response.data.msg || (this.bannerDialogType === 'add' ? '添加轮播图失败' : '更新轮播图失败'));
        }
      } catch (error) {
        console.error(this.bannerDialogType === 'add' ? '添加轮播图错误:' : '更新轮播图错误:', error);
        ElMessage.error((this.bannerDialogType === 'add' ? '添加轮播图失败：' : '更新轮播图失败：') + (error.response?.data?.msg || error.message));
      }
    },

    // 完善提交聊天咨询表单的方法
    async submitChat() {
      if (!this.chatFormRef) {
        console.log('表单引用不存在');
        return;
      }
      
      try {
        await this.chatFormRef.validate();
        this.submitting = true;
        
        // 获取有效token
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        // 构建提交数据和发送请求...
      } catch (error) {
        console.error('提交表单出错:', error);
        this.$message.error(error.message || '操作失败，请稍后重试');
      } finally {
        this.submitting = false;
      }
    },

    toggleSuperAdmin() {
      this.isSuperAdminOpen = !this.isSuperAdminOpen;
      if (this.isSuperAdminOpen) {
        this.activeTab = 'superAdmin';
      } else {
        this.activeTab = '';
        this.activeSubMenu = '';
      }
    },
    
    // 切换到公司管理
    switchToCompany() {
      this.activeSubMenu = 'company';
      if (this.companyList.length === 0) {
        this.fetchCompanyList();
      }
    },
    
    // 切换到职位管理
    switchToPosition() {
      this.activeSubMenu = 'position';
      if (this.positionList.length === 0) {
        this.fetchPositionList();
      }
    },
    
    // 切换到HR管理
    switchToHR() {
      this.activeSubMenu = 'hr';
      if (this.hrList.length === 0) {
        this.fetchHRList();
      }
    },
    
    // 切换到用户管理
    switchToUsers() {
      this.activeTab = 'users';
      this.isSuperAdminOpen = false;
      this.fetchUserList();
    },
    
    async fetchUsers() {
      try {
        const token = this.tokenStore.token
        const response = await axios.get('/api/administrator/getAllUser', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
        
        if (response.data.code === 1) {
          this.users = response.data.data
        } else {
          throw new Error(response.data.msg || '获取用户列表失败')
        }
      } catch (error) {
        console.error('获取用户列表错误:', error)
        ElMessage.error('获取用户列表失败：' + (error.response?.data?.msg || error.message))
      }
    },
    
    // 获取公司列表，使用 limit 和 offset 限制数据量
    async fetchCompanyList() {
      this.loading.company = true;
      try {
        // 获取公司列表
        const token = this.tokenStore.token;
        const companyResponse = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        // 获取职位列表以获取地址信息
        const positionResponse = await axios.get('/api/position', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (companyResponse.data.code === 1 && positionResponse.data.code === 1) {
          const companies = companyResponse.data.data;
          const positions = positionResponse.data.data;

          // 为每个公司找到对应的职位地址
          if (Array.isArray(companies)) {
            this.companyList = companies.slice(0, this.batchSize).map(company => {
              // 找到该公司的所有职位
              const companyPositions = positions.filter(pos => pos.companyId === company.companyId);
              // 获取第一个职位的地址作为公司地址（如果有的话）
              const address = companyPositions.length > 0 ? companyPositions[0].address : '';
              return {
                ...company,
                location: address // 使用职位表中的地址
              };
            });
            this.companyOffset = this.batchSize;
            this.allCompaniesLoaded = companies.length <= this.batchSize;
          } else {
            this.companyList = [];
            ElMessage.warning('获取到的公司数据格式异常');
          }
        } else {
          throw new Error(companyResponse.data.msg || positionResponse.data.msg || '获取公司列表失败');
        }
      } catch (error) {
        console.error('获取公司列表错误:', error);
        ElMessage.error('获取公司列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.company = false;
      }
    },
    
    // 加载更多公司
    async loadMoreCompanies() {
      this.loading.loadMoreCompanies = true;
      try {
        const token = this.tokenStore.token;
        const [companyResponse, positionResponse] = await Promise.all([
          axios.get('/api/administrator/getAllCompany', {
            headers: { 'Authorization': `Bearer ${token}` }
          }),
          axios.get('/api/position', {
            headers: { 'Authorization': `Bearer ${token}` }
          })
        ]);
        
        if (companyResponse.data.code === 1 && positionResponse.data.code === 1) {
          const companies = companyResponse.data.data;
          const positions = positionResponse.data.data;
          
          if (Array.isArray(companies)) {
            const newItems = companies.slice(this.companyOffset, this.companyOffset + this.batchSize)
              .map(company => {
                const companyPositions = positions.filter(pos => pos.companyId === company.companyId);
                const address = companyPositions.length > 0 ? companyPositions[0].address : '';
                return {
                  ...company,
                  location: address
                };
              });
            
            this.companyList = [...this.companyList, ...newItems];
            this.companyOffset += newItems.length;
            this.allCompaniesLoaded = newItems.length < this.batchSize || this.companyOffset >= companies.length;
          }
        } else {
          throw new Error(companyResponse.data.msg || positionResponse.data.msg || '加载更多公司失败');
        }
      } catch (error) {
        console.error('加载更多公司错误:', error);
        ElMessage.error('加载更多公司失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.loadMoreCompanies = false;
      }
    },
    
    // 获取职位列表
    async fetchPositionList() {
      this.loading.position = true;
      try {
        const token = this.tokenStore.token;
        
        // 同时获取职位列表和公司列表
        const [positionResponse, companyResponse] = await Promise.all([
          axios.get('/api/position', {
            headers: { 'Authorization': token }
          }),
          axios.get('/api/administrator/getAllCompany', {
            headers: { 'Authorization': token }
          })
        ]);

        if (positionResponse.data.code === 1 && companyResponse.data.code === 1) {
          const positions = positionResponse.data.data;
          const companies = companyResponse.data.data;
          
          // 创建公司ID到公司名称的映射
          const companyMap = {};
          companies.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          if (Array.isArray(positions)) {
            this.positionList = positions.slice(0, this.batchSize).map(position => ({
              ...position,
              positionId: position.id,
              workLocation: position.address,
              companyName: companyMap[position.companyId] || '未知公司'
            }));
            
            this.positionOffset = this.batchSize;
            this.allPositionsLoaded = positions.length <= this.batchSize;
          } else {
            this.positionList = [];
            ElMessage.warning('获取到的职位数据格式异常');
          }
        } else {
          throw new Error(positionResponse.data.msg || companyResponse.data.msg || '获取职位列表失败');
        }
      } catch (error) {
        console.error('获取职位列表错误:', error);
        ElMessage.error('获取职位列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.position = false;
      }
    },
    
    // 加载更多职位
    async loadMorePositions() {
      this.loading.loadMorePositions = true;
      try {
        const token = this.tokenStore.token;
        
        // 获取职位列表
        const positionResponse = await axios.get('/api/position', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        // 获取公司列表
        const companyResponse = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (positionResponse.data.code === 1 && companyResponse.data.code === 1) {
          const positionData = positionResponse.data.data;
          const companyData = companyResponse.data.data;
          
          // 创建公司ID到公司名称的映射
          const companyMap = {};
          companyData.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          if (Array.isArray(positionData)) {
            const newItems = positionData.slice(this.positionOffset, this.positionOffset + this.batchSize)
              .map(position => ({
                ...position,
                workLocation: position.address, // 使用 address 作为工作地点
                companyName: position.companyId ? companyMap[position.companyId] || '未知公司' : '未知公司'
              }));
              
            this.positionList = [...this.positionList, ...newItems];
            this.positionOffset += newItems.length;
            this.allPositionsLoaded = newItems.length < this.batchSize || this.positionOffset >= positionData.length;
          }
        } else {
          throw new Error(positionResponse.data.msg || companyResponse.data.msg || '加载更多职位失败');
        }
      } catch (error) {
        console.error('加载更多职位错误:', error);
        ElMessage.error('加载更多职位失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.loadMorePositions = false;
      }
    },
    
    // 获取HR列表
    async fetchHRList() {
      this.loading.hr = true;
      try {
        const token = this.tokenStore.token;
        
        // 获取HR列表
        const hrResponse = await axios.get('/api/administrator/getAllHr', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        // 获取公司列表
        const companyResponse = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (hrResponse.data.code === 1 && companyResponse.data.code === 1) {
          const hrData = hrResponse.data.data;
          const companyData = companyResponse.data.data;
          
          // 创建公司ID到公司名称的映射
          const companyMap = {};
          companyData.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          if (Array.isArray(hrData)) {
            // 为每个HR添加公司名称
            this.hrList = hrData.slice(0, this.batchSize).map(hr => ({
              ...hr,
              companyName: hr.companyId ? companyMap[hr.companyId] || '未分配' : '未分配'
            }));
            
            this.hrOffset = this.batchSize;
            this.allHRsLoaded = hrData.length <= this.batchSize;
          } else {
            this.hrList = [];
            ElMessage.warning('获取到的HR数据格式异常');
          }
        } else {
          throw new Error(hrResponse.data.msg || companyResponse.data.msg || '获取HR列表失败');
        }
      } catch (error) {
        console.error('获取HR列表错误:', error);
        ElMessage.error('获取HR列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.hr = false;
      }
    },
    
    // 加载更多HR
    async loadMoreHRs() {
      this.loading.loadMoreHRs = true;
      try {
        const token = this.tokenStore.token;
        
        // 获取HR列表
        const hrResponse = await axios.get('/api/administrator/getAllHr', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        // 获取公司列表
        const companyResponse = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (hrResponse.data.code === 1 && companyResponse.data.code === 1) {
          const hrData = hrResponse.data.data;
          const companyData = companyResponse.data.data;
          
          // 创建公司ID到公司名称的映射
          const companyMap = {};
          companyData.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          if (Array.isArray(hrData)) {
            const newItems = hrData.slice(this.hrOffset, this.hrOffset + this.batchSize).map(hr => ({
              ...hr,
              companyName: hr.companyId ? companyMap[hr.companyId] || '未分配' : '未分配'
            }));
            
            this.hrList = [...this.hrList, ...newItems];
            this.hrOffset += newItems.length;
            this.allHRsLoaded = newItems.length < this.batchSize || this.hrOffset >= hrData.length;
          }
        } else {
          throw new Error(hrResponse.data.msg || companyResponse.data.msg || '加载更多HR失败');
        }
      } catch (error) {
        console.error('加载更多HR错误:', error);
        ElMessage.error('加载更多HR失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.loadMoreHRs = false;
      }
    },

    // 获取用户列表
    async fetchUserList() {
      if (this.loading.users) return;
      
      this.loading.users = true;
      try {
        const token = this.tokenStore.token;
        const response = await axios.get('/api/administrator/getAllUser', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (response.data.code === 1) {
          // 假设返回的数据是一个数组
          const users = response.data.data;
          
          // 只取前 batchSize 条数据
          this.userList = users.slice(0, this.batchSize);
          
          // 更新偏移量和是否已加载全部数据
          this.userOffset = this.userList.length;
          this.allUsersLoaded = users.length <= this.batchSize;
        } else {
          ElMessage.error(response.data.msg || '获取用户列表失败');
        }
      } catch (error) {
        console.error('获取用户列表错误:', error);
        ElMessage.error('获取用户列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.users = false;
      }
    },
    
    // 加载更多用户
    async loadMoreUsers() {
      if (this.loading.loadMoreUsers) return;
      
      this.loading.loadMoreUsers = true;
      try {
        const token = this.tokenStore.token;
        const response = await axios.get('/api/administrator/getAllUser', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (response.data.code === 1) {
          const allUsers = response.data.data;
          const newUsers = allUsers.slice(this.userOffset, this.userOffset + this.batchSize);
          
          if (newUsers.length > 0) {
            this.userList = [...this.userList, ...newUsers];
            this.userOffset += newUsers.length;
          }
          
          this.allUsersLoaded = this.userOffset >= allUsers.length;
        } else {
          ElMessage.error(response.data.msg || '获取更多用户失败');
        }
      } catch (error) {
        console.error('获取更多用户错误:', error);
        ElMessage.error('获取更多用户失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.loadMoreUsers = false;
      }
    },
    
    // 编辑用户
    editUser(user) {
      this.userEditForm = { ...user };
      this.userEditDialogVisible = true;
    },
    
    // 提交用户编辑
    async submitUserEdit() {
      try {
        const token = this.tokenStore.token;
        const response = await axios.put('/api/administrator/userUpdate', this.userEditForm, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          ElMessage.success('用户信息更新成功');
          this.userEditDialogVisible = false;
          
          // 更新本地列表中的用户信息
          const index = this.userList.findIndex(u => u.userId === this.userEditForm.userId);
          if (index !== -1) {
            this.userList[index] = { ...this.userEditForm };
          }
        } else {
          ElMessage.error(response.data.msg || '更新用户信息失败');
        }
      } catch (error) {
        console.error('更新用户信息错误:', error);
        ElMessage.error('更新用户信息失败：' + (error.response?.data?.msg || error.message));
      }
    },
    
    // 删除用户
    deleteUser(userId) {
      ElMessageBox.confirm(
        '确定要删除这个用户吗？该操作不能撤销。',
        '删除确认',
        {
          confirmButtonText: '确定',
            cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          const response = await axios.delete(`/api/administrator/deleteUser?id=${userId}`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('用户删除成功');
            
            // 从列表中移除该用户
            this.userList = this.userList.filter(user => user.userId !== userId);
          } else {
            ElMessage.error(response.data.msg || '删除用户失败');
          }
        } catch (error) {
          console.error('删除用户错误:', error);
          ElMessage.error('删除用户失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消删除操作
      });
    },
    
    // 编辑公司
    editCompany(company) {
      this.editForm = {
        companyId: company.companyId,
        companyName: company.companyName,
        location: company.location
      };
      this.editDialogVisible = true;
    },
    
    // 编辑公司信息
    async submitCompanyEdit() {
      try {
        const token = this.tokenStore.token;
        const response = await axios.put('/api/administrator/companyUpdate', this.editForm, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (response.data.code === 1) {
          ElMessage.success('公司信息更新成功');
          this.editDialogVisible = false;
          
          // 更新本地列表中的公司信息
          const index = this.companyList.findIndex(c => c.companyId === this.editForm.companyId);
          if (index !== -1) {
            this.companyList[index] = { ...this.editForm };
          }
        } else {
          ElMessage.error(response.data.msg || '更新公司信息失败');
        }
      } catch (error) {
        console.error('更新公司信息错误:', error);
        ElMessage.error('更新公司信息失败：' + (error.response?.data?.msg || error.message));
      }
    },
    
    // 删除公司
    deleteCompany(companyId) {
      ElMessageBox.confirm(
        '确定要删除这个公司吗？该操作不能撤销。',
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          const response = await axios.delete(`/api/administrator/deleteCompany?id=${companyId}`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('公司删除成功');
            
            // 从列表中移除该公司
            this.companyList = this.companyList.filter(company => company.companyId !== companyId);
          } else {
            ElMessage.error(response.data.msg || '删除公司失败');
          }
        } catch (error) {
          console.error('删除公司错误:', error);
          ElMessage.error('删除公司失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消删除操作
      });
    },
    
    // 编辑职位
    editPosition(position) {
      // 如果公司列表为空，先获取公司列表
      if (this.companyList.length === 0) {
        this.fetchCompanyListForSelect();
      }
      
      this.positionEditForm = {
        ...position,
        positionId: position.id || position.positionId, // 确保使用正确的ID
        workLocation: position.address // 使用 address 作为工作地点
      };
      this.positionEditDialogVisible = true;
    },
    
    // 提交职位编辑
    async submitPositionEdit() {
      try {
        const token = this.tokenStore.token;
        // 准备提交数据，确保使用正确的ID字段和更新时间
        const submitData = {
          ...this.positionEditForm,
          id: this.positionEditForm.positionId,
          address: this.positionEditForm.workLocation,
          createTime: new Date().toISOString() // HR修改时更新创建时间
        };
        
        const response = await axios.put('/api/administrator/positionUpdate', submitData, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          ElMessage.success('职位信息更新成功');
          this.positionEditDialogVisible = false;
          
          // 获取更新后的公司名称
          const companyName = this.companyList.find(c => c.companyId === this.positionEditForm.companyId)?.companyName || '未知公司';
          
          // 更新本地列表中的职位信息
          const index = this.positionList.findIndex(p => p.positionId === this.positionEditForm.positionId);
          if (index !== -1) {
            this.positionList[index] = { 
              ...this.positionEditForm,
              companyName: companyName,
              createTime: submitData.createTime // 更新创建时间
            };
          }
          
          // 如果在职位审核管理页面，刷新列表
          if (this.activeTab === 'jobApproval') {
            this.fetchPendingJobs();
            this.fetchApprovedJobs();
          }
        } else {
          ElMessage.error(response.data.msg || '更新职位信息失败');
        }
      } catch (error) {
        console.error('更新职位信息错误:', error);
        ElMessage.error('更新职位信息失败：' + (error.response?.data?.msg || error.message));
      }
    },
    
    // 删除职位
    deletePosition(positionId) {
      ElMessageBox.confirm(
        '确定要删除这个职位吗？该操作不能撤销。',
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          // 使用正确的ID参数名称
          const response = await axios.delete(`/api/administrator/deletePosition?id=${positionId}`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('职位删除成功');
            
            // 从列表中移除该职位
            this.positionList = this.positionList.filter(position => position.positionId !== positionId);
          } else {
            ElMessage.error(response.data.msg || '删除职位失败');
          }
        } catch (error) {
          console.error('删除职位错误:', error);
          ElMessage.error('删除职位失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消删除操作
      });
    },
    
    // 编辑HR
    editHR(hr) {
      // 如果公司列表为空，先获取公司列表
      if (this.companyList.length === 0) {
        this.fetchCompanyListForSelect();
      }
      
      this.hrEditForm = { 
        ...hr,
        updateTime: new Date().toISOString() // 设置更新时间为当前时间
      };
      this.hrEditDialogVisible = true;
    },
    
    // 提交HR编辑
    async submitHrEdit() {
      try {
        const token = this.tokenStore.token;
        const response = await axios.put('/api/administrator/hrUpdate', this.hrEditForm, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          ElMessage.success('HR信息更新成功');
          this.hrEditDialogVisible = false;
          
          // 获取更新后的公司名称
          const companyName = this.companyList.find(c => c.companyId === this.hrEditForm.companyId)?.companyName || '未分配';
          
          // 更新本地列表中的HR信息
          const index = this.hrList.findIndex(h => h.hrId === this.hrEditForm.hrId);
          if (index !== -1) {
            this.hrList[index] = { 
              ...this.hrEditForm,
              companyName: companyName
            };
          }
        } else {
          ElMessage.error(response.data.msg || '更新HR信息失败');
        }
      } catch (error) {
        console.error('更新HR信息错误:', error);
        ElMessage.error('更新HR信息失败：' + (error.response?.data?.msg || error.message));
      }
    },
    
    // 重置HR密码
    resetHRPassword(hrId) {
      ElMessageBox.confirm(
        '确定要重置该HR的密码为"123456"吗？',
        '重置确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          const response = await axios.patch(`/api/administrator/resetHrPassword?id=${hrId}`, null, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('HR密码重置成功');
          } else {
            ElMessage.error(response.data.msg || '重置HR密码失败');
          }
        } catch (error) {
          console.error('重置HR密码错误:', error);
          ElMessage.error('重置HR密码失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消操作
      });
    },
    
    // 删除HR
    deleteHR(hrId) {
      ElMessageBox.confirm(
        '确定要删除这个HR吗？该操作不能撤销。',
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
        }
      ).then(async () => {
        try {
          const token = this.tokenStore.token;
          const response = await axios.delete(`/api/administrator/deleteHr?id=${hrId}`, {
          headers: {
            'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('HR删除成功');
            
            // 从列表中移除该HR
            this.hrList = this.hrList.filter(hr => hr.hrId !== hrId);
          } else {
            ElMessage.error(response.data.msg || '删除HR失败');
          }
        } catch (error) {
          console.error('删除HR错误:', error);
          ElMessage.error('删除HR失败：' + (error.response?.data?.msg || error.message));
        }
      }).catch(() => {
        // 用户取消删除操作
      });
    },
    
    async handleUpdatePassword() {
      try {
        const token = this.tokenStore.token
        const response = await axios.patch('/api/administrator/updatePassword', this.passwordForm, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })

        if (response.data.code === 1) {
          ElMessage.success('密码修改成功')
          this.showUpdatePassword = false
        } else {
          throw new Error(response.data.msg || '密码修改失败')
        }
      } catch (error) {
        console.error('修改密码错误:', error)
        ElMessage.error('修改密码失败：' + (error.response?.data?.msg || error.message))
      }
    },
    
    async logout() {
      try {
        // 清除本地存储的token
        localStorage.removeItem('token');
        localStorage.removeItem('adminId'); // 如果有其他存储的信息也清除

        // 清除tokenStore中的token
        if (this.tokenStore) {
          this.tokenStore.clearToken();
        }

        // 提示用户已退出登录
        ElMessage.success('您已成功退出登录');

        // 重定向到登录页面
        this.$router.push('/login');
      } catch (error) {
        console.error('退出登录错误:', error);
        ElMessage.error('退出登录失败：' + (error.response?.data?.msg || error.message));
      }
    },

    // 切换到职位审核管理
    switchToJobApproval() {
      this.activeTab = 'jobApproval';
      this.isSuperAdminOpen = false;
      this.activeSubMenu = '';
      this.fetchPendingJobs();
      this.fetchApprovedJobs();
    },

    // 获取待审核职位列表
    async fetchPendingJobs() {
      this.loading.pendingJobs = true;
      try {
        const token = this.tokenStore.token;
        
        // 同时获取职位列表和公司列表
        const [positionResponse, companyResponse] = await Promise.all([
          axios.get('/api/position', {
            headers: { 'Authorization': token }
          }),
          axios.get('/api/administrator/getAllCompany', {
            headers: { 'Authorization': token }
          })
        ]);
        
        if (positionResponse.data.code === 1 && companyResponse.data.code === 1) {
          const positions = positionResponse.data.data || [];
          const companies = companyResponse.data.data || [];
          
          // 创建公司ID到公司名称的映射
          const companyMap = {};
          companies.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          // 根据status值筛选待审核职位（status为0）
          const pendingJobs = positions.filter(job => {
            // status为0的职位为待审核职位
            const isPending = job.status === 0 || job.status === '0';
              
            // 检查isDelete字段
            const isNotDeleted = 
              job.isDelete === 0 || 
              job.isDelete === '0' || 
              job.isDelete === null || 
              job.isDelete === undefined || 
              !job.isDelete;
              
            // 返回待审核且未删除的职位
            return isPending && isNotDeleted;
          });
          
          // 筛选已审核职位（status为1或2）
          const reviewedJobs = positions.filter(job => {
            // status为1或2的职位为已审核职位
            const isReviewed = job.status === 1 || job.status === '1' || job.status === 2 || job.status === '2';
              
            // 检查isDelete字段
            const isNotDeleted = 
              job.isDelete === 0 || 
              job.isDelete === '0' || 
              job.isDelete === null || 
              job.isDelete === undefined || 
              !job.isDelete;
              
            // 返回已审核且未删除的职位
            return isReviewed && isNotDeleted;
          });
          
          // 为每个职位添加公司名称
          const formatJobs = (jobs) => {
            return jobs.map(job => ({
              ...job,
              companyName: companyMap[job.companyId] || '未知公司'
            }));
          };
          
          this.pendingJobs = formatJobs(pendingJobs);
          this.reviewedJobs = formatJobs(reviewedJobs);
          
          this.totalPendingJobs = pendingJobs.length;
          
          // 计算当前页数据
          const start = (this.currentPendingJobsPage - 1) * this.batchSize;
          const end = start + this.batchSize;
          this.pendingJobList = pendingJobs.slice(start, end).map(job => ({
            ...job,
            id: job.id,  // 确保ID被正确保留
            workLocation: job.address || '',
            companyName: companyMap[job.companyId] || '未知公司'
          }));
        } else {
          throw new Error(positionResponse.data.msg || companyResponse.data.msg || '获取待审核职位列表失败');
        }
      } catch (error) {
        console.error('获取待审核职位列表错误:', error);
        ElMessage.error('获取待审核职位列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.pendingJobs = false;
      }
    },

    // 获取已审核职位列表
    async fetchApprovedJobs() {
      this.loading.approvedJobs = true;
      try {
        const token = this.tokenStore.token;
        
        const [positionResponse, companyResponse] = await Promise.all([
          axios.get('/api/position', {
            headers: { 'Authorization': token }
          }),
          axios.get('/api/administrator/getAllCompany', {
            headers: { 'Authorization': token }
          })
        ]);

        if (positionResponse.data.code === 1 && companyResponse.data.code === 1) {
          const positions = positionResponse.data.data;
          const companies = companyResponse.data.data;
          
          const companyMap = {};
          companies.forEach(company => {
            companyMap[company.companyId] = company.companyName;
          });
          
          // 过滤出所有已审核的职位（status为1或2）
          let allApprovedJobs = positions.filter(job => {
            const status = Number(job.status || 0);
            return (status === 1 || status === 2) && 
                  (job.isDelete === 0 || job.isDelete === '0' || 
                   job.isDelete === null || job.isDelete === undefined || 
                   !job.isDelete);
          });
          
          // 应用搜索筛选
          if (this.searchQuery) {
            const query = this.searchQuery.toLowerCase();
            allApprovedJobs = allApprovedJobs.filter(job => 
              job.title.toLowerCase().includes(query) ||
              (companyMap[job.companyId] || '').toLowerCase().includes(query)
            );
          }
          
          // 应用状态筛选
          if (this.statusFilter !== '') {
            allApprovedJobs = allApprovedJobs.filter(job => 
              Number(job.status) === this.statusFilter
            );
          }
          
          this.totalApprovedJobs = allApprovedJobs.length;
          
          const start = (this.currentApprovedJobsPage - 1) * this.batchSize;
          const end = start + this.batchSize;
          
          this.approvedJobList = allApprovedJobs.slice(start, end).map(job => ({
            ...job,
            id: job.id || job.positionId,  // 确保ID被正确保留，尝试从positionId获取如果id不存在
            positionId: job.id || job.positionId, // 添加positionId确保显示一致
            workLocation: job.address,
            companyName: companyMap[job.companyId] || '未知公司',
            status: Number(job.status || 0)
          }));
        } else {
          throw new Error(positionResponse.data.msg || companyResponse.data.msg || '获取已审核职位列表失败');
        }
      } catch (error) {
        console.error('获取已审核职位列表错误:', error);
        ElMessage.error('获取已审核职位列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.approvedJobs = false;
      }
    },

    // 查看职位详情
    viewJobDetail(job) {
      this.currentJob = {
        ...job,
        workLocation: job.address // 确保工作地点显示正确
      };
      this.jobDetailDialogVisible = true;
    },

    // 通过职位审核
    approveJob(job) {
      this.confirmDialog('确认通过该职位审核吗？', async () => {
        try {
          const token = this.tokenStore.token;
          const updatedJob = { ...job, status: 1 };
          
          const response = await axios.put('/api/position/updatePosition', updatedJob, {
            headers: { 'Authorization': token }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('职位审核已通过');
            this.fetchPendingJobs();
            this.fetchApprovedJobs();
            console.log('职位审核已通过=====',job)
            await this.extractPositionTriples(job.id)
          } else {
            ElMessage.error(response.data.msg || '操作失败');
          }
        } catch (error) {
          console.error('审核职位时出错:', error);
          ElMessage.error('操作失败，请稍后重试');
        }
      });
    },
    async extractPositionTriples(positionId) {
      try {
        const response = await axios.post('/py-api/TiquTriples', { id: positionId }, {
          headers: {
            'Content-Type': 'application/json',
            'Authorization': localStorage.getItem('token') 
          },
          timeout: 60000
        })

        if (response.data.code === 1) {
        } else {
          ElMessage.error(response.data.message || '提取职位三元组失败')
        }
      } catch (error) {
        console.error('Extract position triples error:', error)
        ElMessage.error('提取职位三元组失败：' + (error.message || '未知错误'))
      }
    },
    
    // 拒绝职位审核
    rejectJob(job) {
      this.confirmDialog('确认拒绝该职位审核吗？', async () => {
        try {
          const token = this.tokenStore.token;
          const updatedJob = { ...job, status: 2 };
          
          const response = await axios.put('/api/position/updatePosition', updatedJob, {
            headers: { 'Authorization': token }
          });
          
          if (response.data.code === 1) {
            ElMessage.success('已拒绝该职位');
            this.fetchPendingJobs();
            this.fetchApprovedJobs();
          } else {
            ElMessage.error(response.data.msg || '操作失败');
          }
        } catch (error) {
          console.error('拒绝职位时出错:', error);
          ElMessage.error('操作失败，请稍后重试');
        }
      });
    },
    
    // 确认对话框
    confirmDialog(message, callback) {
      this.$confirm(message, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        callback();
      }).catch(() => {
        this.$message.info('已取消操作');
      });
    },

    // 待审核职位分页切换
    changePendingJobsPage(page) {
      this.currentPendingJobsPage = page;
      this.fetchPendingJobs();
    },

    // 已审核职位分页切换
    changeApprovedJobsPage(page) {
      this.currentApprovedJobsPage = page;
      this.fetchApprovedJobs();
    },

    // 获取公司列表用于下拉选择
    async fetchCompanyListForSelect() {
      try {
        const token = this.tokenStore.token;
        const response = await axios.get('/api/administrator/getAllCompany', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          this.companyList = response.data.data;
        } else {
          ElMessage.warning('获取公司列表失败，请刷新页面重试');
        }
      } catch (error) {
        console.error('获取公司列表错误:', error);
        ElMessage.error('获取公司列表失败：' + (error.response?.data?.msg || error.message));
      }
    },

    // 添加时间格式化方法
    formatTime(row, column) {
      const time = row[column.property];
      if (!time) return '';
      return time.replace('T', ' ').substring(0, 19);
    },

    // 处理搜索输入
    handleSearch() {
      this.currentApprovedJobsPage = 1; // 重置页码
      this.fetchApprovedJobs();
    },

    // 处理状态筛选
    handleStatusFilter() {
      this.currentApprovedJobsPage = 1; // 重置页码
      this.fetchApprovedJobs();
    },

    // 获取职位状态文本
    getStatusText(status) {
      if (status === 1) return '已通过'
      if (status === 2) return '已拒绝'
      return '待审核'
    },
    
    // 获取职位状态标签类型
    getStatusType(status) {
      if (status === 1) return 'success'
      if (status === 2) return 'danger'
      return 'warning'
    },

    // 切换到日志管理
    switchToLogs() {
      this.activeTab = 'logs';
      this.isSuperAdminOpen = false;
      this.activeSubMenu = '';
      this.fetchLogs();
    },
    
    // 获取日志列表
    async fetchLogs() {
      this.loading.logs = true;
      try {
        const token = this.tokenStore.token;
        
        // 从JWT令牌解析管理员ID
        let adminId = null;
        
        if (token) {
          try {
            // JWT令牌通常由三部分组成，用点（.）分隔：头部、负载和签名
            // 我们需要解析第二部分（负载）来获取用户信息
            const tokenParts = token.split('.');
            if (tokenParts.length >= 2) {
              // Base64解码令牌的payload部分
              const payload = JSON.parse(atob(tokenParts[1].replace(/-/g, '+').replace(/_/g, '/')));
              console.log("令牌负载:", payload);
              
              // 根据打印的结果，管理员ID在claims对象中
              if (payload.claims) {
                adminId = payload.claims.administratorId || payload.claims.id;
                console.log("从令牌claims中提取的管理员ID:", adminId);
              }
            }
          } catch (e) {
            console.error("解析令牌失败:", e);
          }
        }
        
        // 如果从令牌中无法获取ID，尝试其他方法
        if (!adminId) {
          adminId = this.tokenStore.adminId || localStorage.getItem('adminId') || localStorage.getItem('userId');
        }
        
        // 管理员的roleId固定为2
        const roleId = 0;
        
        if (!adminId) {
          throw new Error('未能获取管理员ID，请重新登录');
        }
        
        console.log(`正在查询日志，管理员ID:${adminId}, 角色ID:${roleId}`);
        
        const response = await axios.get(`/api/log/getLogByUserIdAndRoleId?userId=${adminId}&roleId=${roleId}`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          const logs = response.data.data || [];
          this.totalLogs = logs.length;
          
          // 计算当前页数据
          const start = (this.currentLogPage - 1) * this.batchSize;
          const end = start + this.batchSize;
          this.logList = logs.slice(start, end);
        } else {
          throw new Error(response.data.msg || '获取日志列表失败');
        }
      } catch (error) {
        console.error('获取日志列表错误:', error);
        ElMessage.error('获取日志列表失败：' + (error.response?.data?.msg || error.message));
      } finally {
        this.loading.logs = false;
      }
    },
    
    // 日志分页切换
    handleLogPageChange(page) {
      this.currentLogPage = page;
      this.fetchLogs();
    },
    
    // 获取操作类型文本
    getActionText(action) {
      if (action === null || action === undefined) return '未知操作';
      
      // 直接使用action的值，不进行Number()转换
      switch(action) {
        case 0:
        case '0': return '更新招聘信息';
        case 1:
        case '1': return '操作成功';
        case 2:
        case '2': return '更新信息';
        case 3:
        case '3': return '删除';
        case 4:
        case '4': return '新增';
        case 5:
        case '5': return '登录';
        default: return action.toString(); // 返回原始值作为文本
      }
    },
    
    // 获取操作类型标签样式
    getActionTagType(action) {
      if (action === null || action === undefined) return '';
      
      // 直接使用action的值，不进行Number()转换
      switch(action) {
        case 0:
        case '0': return 'warning';
        case 1:
        case '1': return 'success';
        case 2:
        case '2': return 'primary';
        case 3:
        case '3': return 'danger';
        case 4:
        case '4': return 'info';
        case 5:
        case '5': return 'success';
        default: return 'info'; // 默认使用info样式
      }
    },
    
    // 格式化操作时间
    formatOperationTime(time) {
      if (!time) return '无'
      
      // 如果时间字段包含三个点，说明它被截断了
      if (time.includes('...')) {
        return time.replace('...', '')
      }
      
      // 尝试格式化日期时间
      try {
        const date = new Date(time)
        if (isNaN(date.getTime())) {
          return time // 如果转换失败，直接返回原始字符串
        }
        
        return date.toLocaleString('zh-CN', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
          hour12: false
        })
      } catch (e) {
        console.error('时间格式化错误:', e)
        return time
      }
    },
    debugLog(message, data) {
      if (this.debugMode) {
        console.log(`[Debug] ${message}`, data);
      }
    },
    // 添加日期验证方法
    isValidDate(dateString) {
      const date = new Date(dateString);
      return !isNaN(date.getTime());
    },
    // 添加格式化时间的方法 (可能在提交时需要)
    formatDateTime(dateTime) {
      if (!dateTime) return null;
      
      try {
        const date = new Date(dateTime);
        if (isNaN(date.getTime())) return dateTime;
        
        return date.toISOString();
      } catch (e) {
        console.error('日期格式化错误:', e);
        return dateTime;
      }
    },
    // 添加一个方法来验证数据一致性
    async verifyChatData(id) {
      try {
        const token = this.tokenStore.token;
        const response = await axios.get(`/api/notice/getNoticeById?id=${id}`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        
        if (response.data.code === 1) {
          console.log('获取的通知详情:', response.data.data);
          return response.data.data;
        } else {
          throw new Error(response.data.msg || '获取通知详情失败');
        }
      } catch (error) {
        console.error('获取通知详情错误:', error);
        return null;
      }
    },
    // 添加一个功能，在操作前验证token有效性
    async validateToken() {
      try {
        const token = localStorage.getItem('token') || this.tokenStore.token;
        if (!token) return false;
        
        // 发送一个简单请求来验证token
        const response = await axios.get('/api/user/userInfo', {
          headers: {
            'Authorization': token
          },
          timeout: 5000
        });
        
        return response.status === 200;
      } catch (error) {
        console.error('Token验证失败:', error);
        return false;
      }
    },
    onDialogOpened() {
      console.log('对话框已完全打开');
      
      // 确保DOM已完全渲染
      this.$nextTick(() => {
        // 获取表单引用
        this.chatFormRef = this.$refs.chatFormRef;
        console.log('表单引用:', this.chatFormRef);
        
        if (this.chatFormRef) {
          if (this.chatDialogType === 'add') {
            this.chatFormRef.resetFields();
            console.log('表单字段已重置');
          } else {
            this.chatFormRef.clearValidate();
            console.log('表单验证已重置');
          }
        } else {
          console.error('严重错误: 无法获取表单引用');
          // 记录DOM状态以便调试
          const formElements = document.querySelectorAll('.el-dialog form');
          console.log('对话框中表单元素数量:', formElements.length);
        }
      });
    },
    onDialogClose() {
      // 对话框关闭时的钩子
      console.log('对话框已关闭');
      this.submitting = false;
      
      // 清空表单数据以避免干扰下次打开
      this.$nextTick(() => {
        if (this.chatFormRef) {
          this.chatFormRef.resetFields();
        }
      });
    },
    // 添加到 methods 或 setup 中
    debugFormRef() {
      console.log('------ 表单引用调试信息 ------');
      console.log('直接访问 this.$refs:', this.$refs);
      console.log('chatFormRef 变量:', this.chatFormRef);
      console.log('对话框是否可见:', this.chatDialogVisible);
      
      // 检查DOM中的表单元素
      const formElements = document.querySelectorAll('form');
      console.log('DOM中的表单元素数量:', formElements.length);
      
      // 在对话框内查找表单
      const dialogForms = document.querySelectorAll('.el-dialog form');
      console.log('对话框中的表单元素数量:', dialogForms.length);
    },
    getToken() {
      return this.tokenStore ? this.tokenStore.token : localStorage.getItem('token') || ''
    },
    // 添加缺失的 initData 方法
    initData() {
      // 检查token是否有效
      const token = this.getToken();
      if (!token) {
        console.warn('未找到有效的token，可能需要重新登录');
        // 可以考虑重定向到登录页
        // this.$router.push('/login');
        return;
      }
      
      // 初始化时根据当前标签页加载数据
      if (this.activeTab === 'contentManage') {
        this.fetchChatList().catch(err => {
          console.error('获取聊天列表失败:', err);
        });
      }
    },
    // 保存聊天咨询(新增或编辑)
    async saveChatConsultation() {
      // 再次尝试获取表单引用（以防万一）
      if (!this.chatFormRef) {
        this.chatFormRef = this.$refs.chatFormRef;
      }
      
      if (!this.chatFormRef) {
        console.error('表单引用不存在，尝试直接验证数据');
        // 如果无法获取表单引用，执行手动验证
        if (!this.chatForm.title || !this.chatForm.title.trim()) {
          ElMessage.warning('标题不能为空');
          return;
        }
        
        if (!this.chatForm.context || !this.chatForm.context.trim()) {
          ElMessage.warning('内容不能为空');
          return;
        }
      } else {
        // 使用表单验证
        const valid = await new Promise(resolve => {
          this.chatFormRef.validate(valid => {
            resolve(valid);
          });
        });
        
        if (!valid) {
          console.error('表单验证失败');
          return;
        }
      }
      
      try {
        this.submitLoading = true;
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        // 准备请求数据
        const chatData = {
          ...this.chatForm,
          // 确保必要的字段存在
          title: this.chatForm.title.trim(),
          context: this.chatForm.context.trim(),
          // 如果是新增，设置创建时间
          createTime: this.chatDialogType === 'add' ? new Date().toISOString() : this.chatForm.createTime
        };
        
        console.log('准备保存的聊天数据:', chatData);
        
        // 根据是新增还是编辑选择不同的API
        let response;
        if (this.chatDialogType === 'add') {
          response = await axios.post('/api/notice/addNotice', chatData, {
            headers: {
              'Authorization': token
            }
          });
        } else {
          response = await axios.put('/api/notice/updateNotice', chatData, {
            headers: {
              'Authorization': token
            }
          });
        }
        
        if (response.data && response.data.code === 1) {
          ElMessage.success(this.chatDialogType === 'add' ? '发布成功' : '更新成功');
          this.chatDialogVisible = false;
          this.fetchChatList(); // 刷新列表
        } else {
          throw new Error(response.data?.msg || (this.chatDialogType === 'add' ? '发布失败' : '更新失败'));
        }
      } catch (error) {
        console.error('保存聊天咨询错误:', error);
        ElMessage.error((this.chatDialogType === 'add' ? '发布' : '更新') + '失败: ' + (error.message || '未知错误'));
      } finally {
        this.submitLoading = false;
      }
    },

    // 获取聊天咨询详情
    async getChatDetail(id) {
      try {
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        const response = await axios.get(`/api/notice/getNoticeById?id=${id}`, {
          headers: {
            'Authorization': token
          }
        });
        
        if (response.data && response.data.code === 1) {
          return response.data.data;
        } else {
          throw new Error(response.data?.msg || '获取咨询详情失败');
        }
      } catch (error) {
        console.error('获取咨询详情错误:', error);
        ElMessage.error('获取咨询详情失败: ' + (error.message || '未知错误'));
        return null;
      }
    },

    // 查看聊天咨询详情
    async viewChatDetail(row) {
      try {
        const chatDetail = await this.getChatDetail(row.id);
        if (chatDetail) {
          this.currentChatDetail = chatDetail;
          this.chatDetailDialogVisible = true;
        }
      } catch (error) {
        console.error('查看详情错误:', error);
      }
    },

    // 搜索聊天广场内容
    searchChatContent() {
      this.currentChatPage = 1; // 重置到第一页
      this.fetchChatList();
    },

    // 重置搜索条件
    resetChatSearch() {
      this.chatSearchQuery = '';
      this.currentChatPage = 1;
      this.fetchChatList();
    },

    // 修改获取聊天广场列表方法，增加搜索功能
    async fetchChatList() {
      this.loading.chat = true;
      
      try {
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        const response = await axios.get('/api/notice/getAllNotice', {
          headers: {
            'Authorization': token
          }
        });
        
        console.log('聊天广场数据响应:', response.data);
        
        if (response.data && response.data.code === 1) {
          // 检查数据格式
          if (!Array.isArray(response.data.data)) {
            console.warn('服务器返回的数据不是数组:', response.data.data);
            this.chatList = [];
            this.totalChatItems = 0;
            return;
          }
          
          // 过滤出聊天广场内容
          let allChats = response.data.data.filter(item => 
            item && item.aaa !== 'banner' && item.isDelete === 0
          );
          
          // 如果有搜索关键词，进行搜索过滤
          if (this.chatSearchQuery && this.chatSearchQuery.trim() !== '') {
            const keyword = this.chatSearchQuery.toLowerCase().trim();
            allChats = allChats.filter(item => 
              (item.title && item.title.toLowerCase().includes(keyword)) || 
              (item.context && item.context.toLowerCase().includes(keyword))
            );
          }
          
          console.log(`获取到${allChats.length}条聊天广场数据`);
          
          this.totalChatItems = allChats.length;
          
          // 计算当前页数据
          const start = (this.currentChatPage - 1) * this.batchSize;
          const end = start + this.batchSize;
          this.chatList = allChats.slice(start, end);
          
          console.log(`当前页(${this.currentChatPage})显示${this.chatList.length}条数据`);
        } else {
          throw new Error(response.data?.msg || '获取聊天广场列表失败');
        }
      } catch (error) {
        console.error('获取聊天广场列表错误:', error);
        if (error.response) {
          console.error('服务器响应:', error.response.status, error.response.data);
        }
        this.$message.error('获取聊天广场列表失败: ' + (error.message || '未知错误'));
        this.chatList = [];
        this.totalChatItems = 0;
      } finally {
        this.loading.chat = false;
        console.log('聊天广场数据加载完成');
      }
    },

    // 启用行编辑模式
    enableEdit(row) {
      // 保存原始数据，以便取消时恢复
      if (!row._originalData) {
        row._originalData = JSON.parse(JSON.stringify({
          title: row.title,
          context: row.context
        }));
      }
      
      // 设置编辑状态
      this.$set(row, 'editing', true);
    },

    // 取消编辑
    cancelEdit(row) {
      // 恢复原始数据
      if (row._originalData) {
        row.title = row._originalData.title;
        row.context = row._originalData.context;
      }
      
      // 清除编辑状态
      this.$set(row, 'editing', false);
    },

    // 保存编辑后的数据
    async saveChat(row) {
      // 简单的客户端验证
      if (!row.title || !row.context) {
        ElMessage.warning('标题和内容不能为空');
        return;
      }
      
      try {
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        // 准备更新数据
        const updateData = {
          id: row.id,
          title: row.title,
          context: row.context,
          // 保留其他字段
          count: row.count || 0,
          adminId: row.adminId,
          isDelete: row.isDelete || 0,
          picture: row.picture || '',
          aaa: row.aaa,
          createTime: row.createTime
        };
        
        // 调用更新API
        const response = await axios.put('/api/notice/updateNotice', updateData, {
          headers: {
            'Authorization': token
          }
        });
        
        if (response.data && response.data.code === 1) {
          // 更新成功
          ElMessage.success('更新成功');
          
          // 清除编辑状态和临时数据
          delete row._originalData;
          this.$set(row, 'editing', false);
          
          // 刷新列表，获取最新数据
          this.fetchChatList();
        } else {
          throw new Error(response.data?.msg || '更新失败');
        }
      } catch (error) {
        console.error('保存咨询错误:', error);
        ElMessage.error('更新失败: ' + (error.message || '未知错误'));
      }
    },

    // 添加新咨询
    addNewChat() {
      // 创建一个新的空行
      const newChat = {
        id: null,
        title: '',
        context: '',
        count: 0,
        adminId: null,
        isDelete: 0,
        picture: '',
        aaa: null,
        createTime: new Date().toISOString(),
        editing: true, // 直接进入编辑模式
        isNew: true // 标记为新记录
      };
      
      // 添加到列表顶部
      this.chatList.unshift(newChat);
    },

    // 保存新增或编辑的聊天
    async saveChat(row) {
      // 验证表单
      if (!row.title || !row.title.trim()) {
        ElMessage.warning('标题不能为空');
        return;
      }
      
      if (!row.context || !row.context.trim()) {
        ElMessage.warning('内容不能为空');
        return;
      }
      
      try {
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        // 准备数据
        const chatData = {
          title: row.title.trim(),
          context: row.context.trim(),
          count: row.count || 0,
          adminId: row.adminId,
          isDelete: 0,
          picture: row.picture || '',
          aaa: row.aaa,
          createTime: row.createTime
        };
        
        // 如果是编辑，添加ID
        if (!row.isNew) {
          chatData.id = row.id;
        }
        
        // 根据是新增还是编辑选择不同的API
        let response;
        if (row.isNew) {
          response = await axios.post('/api/notice/addNotice', chatData, {
            headers: {
              'Authorization': token
            }
          });
        } else {
          response = await axios.put('/api/notice/updateNotice', chatData, {
            headers: {
              'Authorization': token
            }
          });
        }
        
        if (response.data && response.data.code === 1) {
          ElMessage.success(row.isNew ? '添加成功' : '更新成功');
          
          // 清除编辑状态
          row.editing = false;
          if (row.isNew) {
            row.isNew = false;
          }
          
          // 刷新数据
          this.fetchChatList();
        } else {
          throw new Error(response.data?.msg || (row.isNew ? '添加失败' : '更新失败'));
        }
      } catch (error) {
        console.error('保存聊天错误:', error);
        ElMessage.error((row.isNew ? '添加' : '更新') + '失败: ' + (error.message || '未知错误'));
      }
    },

    // 简化版保存方法（不依赖表单引用）
    async saveChatConsultationSimple() {
      // 手动验证必填字段
      if (!this.chatForm.title || !this.chatForm.title.trim()) {
        ElMessage.warning('标题不能为空');
        return;
      }
      
      if (!this.chatForm.context || !this.chatForm.context.trim() || 
          this.chatForm.context.trim().length < 5) {
        ElMessage.warning('内容不能为空且长度至少为5个字符');
        return;
      }
      
      try {
        this.submitLoading = true;
        const token = this.getToken();
        
        if (!token) {
          throw new Error('找不到有效的授权令牌，请重新登录');
        }
        
        // 准备请求数据
        const chatData = {
          ...this.chatForm,
          title: this.chatForm.title.trim(),
          context: this.chatForm.context.trim(),
          createTime: this.chatDialogType === 'add' ? new Date().toISOString() : this.chatForm.createTime
        };
        
        // API调用
        let response;
        const apiUrl = this.chatDialogType === 'add' 
          ? '/api/notice/addNotice' 
          : '/api/notice/updateNotice';
        
        const method = this.chatDialogType === 'add' ? 'post' : 'put';
        
        response = await axios({
          method,
          url: apiUrl,
          data: chatData,
          headers: { 'Authorization': token }
        });
        
        if (response.data && response.data.code === 1) {
          ElMessage.success(this.chatDialogType === 'add' ? '发布成功' : '更新成功');
          this.chatDialogVisible = false;
          this.fetchChatList();
        } else {
          throw new Error(response.data?.msg || '操作失败');
        }
      } catch (error) {
        console.error('操作失败:', error);
        ElMessage.error('操作失败: ' + (error.message || '未知错误'));
      } finally {
        this.submitLoading = false;
      }
    }
  },
  
  async created() {
    // 初始化tokenStore
    this.tokenStore = useTokenStore();
    
    // 添加全局错误处理
    window.onerror = (message, source, lineno, colno, error) => {
      console.error('全局错误:', message, 'at', source, lineno, colno);
      console.error('Error对象:', error);
      return false;
    };
    
    // 处理未捕获的Promise异常
    window.addEventListener('unhandledrejection', (event) => {
      console.error('未处理的Promise异常:', event.reason);
    });
    
    // 调用初始化数据方法
    this.initData();
  },
  
  // 添加侦听器
  watch: {
    activeTab: {
      handler: 'handleTabChange',
      immediate: true
    }
  },
  
  mounted() {
    // 如果默认显示用户管理，则加载用户列表
    if (this.activeTab === 'users') {
      this.fetchUserList();
    }
  },
  
  components: {
    CarouselManager,
    Plus,
    Edit,
    Delete
  }
})
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  background-color: #001529;
  width: 240px;
  transition: all 0.3s;
}

/* 菜单组样式 */
.menu-group {
  padding: 0;
  background: transparent;
  border-bottom: none;
}

/* 菜单标题样式 */
.menu-title {
  color: #8c8c8c;
  font-size: 14px;
  padding: 8px 20px;
  margin: 0;
}

/* 菜单项样式 */
.menu-item {
  display: flex;
  align-items: center;
  padding: 8px 20px;
  cursor: pointer;
  transition: all 0.3s;
  color: #8c8c8c;
  font-size: 14px;
  margin: 2px 0;
}

.menu-item i:first-child {
  margin-right: 10px;
  font-size: 16px;
}

.menu-item.active {
  background-color: #722ed1 !important;
  color: #fff !important;
}

/* 子菜单样式 */
.sub-menu {
  background-color: rgba(255, 255, 255, 0.02);
  margin: 0;
  padding: 2px 0;
}

.sub-menu-item {
  padding: 8px 20px 8px 40px;
  cursor: pointer;
  font-size: 14px;
  color: #8c8c8c;
  transition: all 0.3s;
}

.sub-menu-item i {
  margin-right: 8px;
  font-size: 14px;
}

.sub-menu-item:hover,
.menu-item:hover {
  background-color: rgba(114, 46, 209, 0.1) !important;
  color: #fff !important;
}

.sub-menu-item.active {
  background-color: #722ed1 !important;
  color: #fff !important;
}

/* 箭头图标样式 */
.arrow-icon {
  font-size: 12px;
  margin-left: auto;
  transition: transform 0.3s;
}

/* 当子菜单展开时箭头旋转 */
.arrow-icon.el-icon-arrow-down {
  transform: rotate(180deg);
}

/* 图标颜色跟随文字颜色 */
.menu-item.active i,
.sub-menu-item.active i {
  color: #fff;
}

/* 悬停时图标颜色变化 */
.menu-item:hover i,
.sub-menu-item:hover i {
  color: #fff;
}

/* 主内容区域样式 */
.main-content {
  flex: 1;
  padding: 16px;
  background-color: #f0f2f5;
}

/* 欢迎区域样式 */
.welcome-section {
  background-color: #fff;
  padding: 16px;
  margin-bottom: 16px;
  border-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.welcome-text {
  display: flex;
  align-items: center;
  font-size: 16px;
  color: #333;
}

.welcome-text i {
  margin-right: 8px;
  color: #722ed1;
}

/* 内容区域样式 */
.content-section {
  background-color: #fff;
  padding: 16px;
  border-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.section-header {
  margin-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 12px;
}

.section-title {
  font-size: 16px;
  font-weight: 500;
  color: #333;
}

/* 表格容器样式 */
.table-container {
  margin-bottom: 20px;
}

/* 加载更多按钮容器 */
.load-more-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
  padding: 10px 0;
}

/* Element Plus 表格样式覆盖 */
:deep(.el-table) {
  --el-table-border-color: #f0f0f0;
  --el-table-header-background-color: #fafafa;
}

:deep(.el-button--primary) {
  --el-button-bg-color: #722ed1;
  --el-button-border-color: #722ed1;
  --el-button-hover-bg-color: #9254de;
  --el-button-hover-border-color: #9254de;
}

/* 响应式设计 */
@media screen and (max-width: 768px) {
  .sidebar {
    width: 64px;
  }
  
  .menu-title {
    display: none;
  }
  
  .menu-item span,
  .sub-menu-item span {
    display: none;
  }
  
  .main-content {
    margin-left: 64px;
  }
}

/* 添加操作按钮样式 */
.operation-buttons {
  display: flex;
  gap: 8px;
  justify-content: flex-start;
  flex-wrap: nowrap;
}

.operation-buttons .el-button {
  margin: 0;
  flex-shrink: 0;
}

/* 确保表格内容不换行 */
:deep(.el-table .cell) {
  white-space: nowrap;
}

/* 轮播图卡片样式 */
.banner-list {
  margin-top: 20px;
}

.banner-card {
  background-color: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
  overflow: hidden;
}

.banner-image {
  width: 100%;
  height: 180px;
  overflow: hidden;
  position: relative;
}

.image-error {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  background-color: #f5f7fa;
  color: #909399;
}

.image-error i {
  font-size: 40px;
}

.banner-info {
  padding: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.banner-title {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.banner-actions {
  display: flex;
  gap: 8px;
}

/* 上传样式 */
.avatar-uploader {
  display: flex;
  justify-content: center;
  width: 100%;
}

.avatar {
  width: 300px;
  height: auto;
  max-height: 200px;
  object-fit: contain;
  display: block;
}

.el-upload-empty {
  width: 300px;
  height: 150px;
  background-color: #f5f7fa;
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  cursor: pointer;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  margin-bottom: 8px;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
  text-align: center;
}

/* 分页容器 */
.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
  padding: 10px 0;
}

/* 职位详情样式 */
.job-detail {
  padding: 10px;
}

.job-detail h3 {
  font-size: 20px;
  margin-bottom: 15px;
  color: #333;
  font-weight: 600;
}

.job-meta {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}

.job-meta p {
  margin: 5px 0;
  color: #606266;
}

.job-meta strong {
  color: #333;
  font-weight: 500;
}

.job-description {
  border-top: 1px solid #eaeaea;
  padding-top: 15px;
}

.job-description h4 {
  margin-bottom: 10px;
  font-size: 16px;
  font-weight: 500;
  color: #333;
}

.job-description p {
  line-height: 1.6;
  white-space: pre-line; /* 保留换行 */
  color: #606266;
}

/* 筛选和搜索区域样式 */
.filter-section {
  margin-bottom: 20px;
}

.mb-4 {
  margin-bottom: 16px;
}

.el-select {
  width: 100%;
}

/* 聊天广场管理样式 */
.chat-list-container {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.title-cell {
  padding: 8px 0;
}

.title-text {
  font-weight: 500;
  color: #303133;
}

.content-cell {
  padding: 8px 0;
}

.content-text {
  margin: 0;
  line-height: 1.5;
  color: #606266;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.time-text {
  color: #909399;
  font-size: 13px;
}

.operation-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}

.operation-buttons .el-button {
  padding: 6px 12px;
}

.pagination-container {
  margin-top: 24px;
  display: flex;
  justify-content: center;
}

/* 对话框样式优化 */
.el-dialog {
  border-radius: 8px;
  overflow: hidden;
}

.el-dialog__header {
  margin: 0;
  padding: 20px 24px;
  border-bottom: 1px solid #dcdfe6;
}

.el-dialog__body {
  padding: 24px;
}

.dialog-footer {
  padding: 16px 24px;
  border-top: 1px solid #dcdfe6;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 表单样式优化 */
.el-form-item__label {
  font-weight: 500;
}

.el-input__wrapper,
.el-textarea__wrapper {
  box-shadow: 0 0 0 1px #dcdfe6 inset;
}

.el-input__wrapper:hover,
.el-textarea__wrapper:hover {
  box-shadow: 0 0 0 1px #c0c4cc inset;
}

.el-input__wrapper:focus-within,
.el-textarea__wrapper:focus-within {
  box-shadow: 0 0 0 1px var(--el-color-primary) inset;
}

.search-bar {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

.chat-detail {
  padding: 10px;
}

.chat-detail h2 {
  margin-top: 0;
  color: #303133;
}

.detail-meta {
  display: flex;
  justify-content: space-between;
  color: #909399;
  font-size: 14px;
  margin: 10px 0;
}

.detail-content {
  line-height: 1.8;
  color: #606266;
  white-space: pre-wrap;
  word-break: break-word;
}

.time-text {
  color: #909399;
  font-size: 13px;
}

.operation-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}

.operation-buttons .el-button {
  padding: 6px 12px;
}

.pagination-container {
  margin-top: 24px;
  display: flex;
  justify-content: center;
}
</style>