<template>
    <div class="carousel-manager">
      <div class="header">
        <h2>轮播图管理</h2>
        <el-button type="primary" @click="openUploadDialog">添加轮播图</el-button>
      </div>
  
      <div class="carousel-list">
        <el-empty description="暂无轮播图" v-if="carouselItems.length === 0"></el-empty>
        
        <el-row :gutter="20" v-else>
          <el-col :span="8" v-for="(item, index) in carouselItems" :key="item.id">
            <el-card class="carousel-item">
              <img 
                :src="item.picture" 
                class="carousel-image" 
                @error="handleImageError($event, item)" 
                style="background-color: #f5f7fa; min-height: 150px;"
              />
              <div class="carousel-actions">
                <el-button type="danger" size="small" @click="deleteCarousel(item.id, index)">
                  删除
                </el-button>
                <el-button type="primary" size="small" @click="openUpdateDialog(item)">
                  更换图片
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
  
      <!-- 上传/更新图片对话框 -->
      <el-dialog
        :title="dialogType === 'add' ? '添加轮播图' : '更换轮播图'"
        v-model="dialogVisible"
        width="500px"
      >
        <el-upload
          class="upload-demo"
          drag
          action="#"
          :auto-upload="false"
          :file-list="fileList"
          :on-change="handleFileChange"
          :limit="1"
        >
          <i class="el-icon-upload"></i>
          <div class="el-upload__text">
            将文件拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              只能上传jpg/png文件，且不超过10MB
            </div>
          </template>
        </el-upload>
        
        <div class="preview" v-if="previewUrl">
          <h4>图片预览</h4>
          <img :src="previewUrl" class="preview-image" />
        </div>
        
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="dialogVisible = false">取消</el-button>
            <el-button type="primary" @click="uploadImage" :loading="uploading">
              {{ dialogType === 'add' ? '添加' : '更新' }}
            </el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </template>
  
  <script>
  import axios from 'axios';
  import { ElMessage, ElMessageBox } from 'element-plus';
  import { userTokenStore } from '../../store/token';
  
  export default {
    name: 'CarouselManager',
    data() {
      return {
        carouselItems: [],
        dialogVisible: false,
        dialogType: 'add', // 'add' 或 'update'
        currentItem: null, // 当前编辑的轮播图
        fileList: [],
        previewUrl: '',
        uploading: false,
        tokenStore: userTokenStore(),
        // 添加默认图片地址作为备用
        defaultImage: 'https://via.placeholder.com/800x400?text=图片加载失败'
      };
    },
    mounted() {
      this.fetchCarouselData();
    },
    methods: {
      // 获取轮播图数据
      fetchCarouselData() {
        const token = this.tokenStore.token;
        
        axios.get('/api/notice/getAllNotice', { 
          headers: { Authorization: token } 
        })
          .then(response => {
            if (response.data && response.data.code === 1) {
              // 过滤标题为"轮播图"的notice
              this.carouselItems = response.data.data.filter(item => 
                item.title === '轮播图' && item.picture
              );
              
              console.log('获取到轮播图数据:', this.carouselItems);
            } else {
              console.warn('获取轮播图数据失败:', response.data);
              ElMessage.warning('获取轮播图数据失败');
            }
          })
          .catch(error => {
            console.error('获取轮播图数据错误:', error);
            ElMessage.error('获取轮播图数据出错: ' + error.message);
          });
      },
      
      // 处理图片加载错误
      handleImageError(event, item) {
        console.error(`图片加载失败: ${item.picture}`);
        event.target.src = this.defaultImage;
      },
      
      // 打开上传对话框
      openUploadDialog() {
        this.dialogType = 'add';
        this.currentItem = null;
        this.fileList = [];
        this.previewUrl = '';
        this.dialogVisible = true;
      },
      
      // 打开更新对话框
      openUpdateDialog(item) {
        this.dialogType = 'update';
        this.currentItem = item;
        this.fileList = [];
        this.previewUrl = item.picture;
        this.dialogVisible = true;
      },
      
      // 处理文件变更
      handleFileChange(file) {
        this.fileList = [file];
        
        // 创建预览URL
        if (file.raw) {
          this.previewUrl = URL.createObjectURL(file.raw);
        }
      },
      
      // 上传图片
      uploadImage() {
        if (this.fileList.length === 0) {
          ElMessage.warning('请先选择图片');
          return;
        }
        
        this.uploading = true;
        const formData = new FormData();
        formData.append('file', this.fileList[0].raw);
        
        // 修改为正确的API地址
        axios.put('/api/upload/uploadPicture', formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
            'Authorization': this.tokenStore.token
          }
        })
          .then(response => {
            if (response.data && response.data.code === 1) {
              const imageUrl = response.data.data;
              console.log('上传成功，图片URL:', imageUrl);
              
              // 根据对话框类型，执行添加或更新操作
              if (this.dialogType === 'add') {
                this.addCarousel(imageUrl);
              } else {
                this.updateCarousel(imageUrl);
              }
            } else {
              ElMessage.error('上传图片失败: ' + (response.data.message || '未知错误'));
              this.uploading = false;
            }
          })
          .catch(error => {
            console.error('上传图片出错:', error);
            this.uploading = false;
            ElMessage.error('上传图片失败，请稍后重试');
          });
      },
      
      // 添加轮播图
      addCarousel(imageUrl) {
        // 调用添加notice接口
        axios.post('/api/notice/addNotice', {
          title: '轮播图',
          picture: imageUrl,
          content: '轮播图' // 可以为空或添加描述
        }, {
          headers: { Authorization: this.tokenStore.token }
        })
          .then(response => {
            this.uploading = false;
            
            if (response.data && response.data.code === 1) {
              ElMessage.success('添加轮播图成功');
              this.dialogVisible = false;
              this.fetchCarouselData(); // 刷新列表
            } else {
              ElMessage.error('添加轮播图失败: ' + (response.data.message || '未知错误'));
            }
          })
          .catch(error => {
            this.uploading = false;
            console.error('添加轮播图出错:', error);
            ElMessage.error('添加轮播图出错: ' + error.message);
          });
      },
      
      // 更新轮播图
      updateCarousel(imageUrl) {
        // 调用更新notice接口
        axios.put('/api/notice/updateNotice', {
          id: this.currentItem.id,
          title: '轮播图',
          picture: imageUrl,
          content: this.currentItem.content || '轮播图'
        }, {
          headers: { Authorization: this.tokenStore.token }
        })
          .then(response => {
            this.uploading = false;
            
            if (response.data && response.data.code === 1) {
              ElMessage.success('更新轮播图成功');
              this.dialogVisible = false;
              this.fetchCarouselData(); // 刷新列表
            } else {
              ElMessage.error('更新轮播图失败: ' + (response.data.message || '未知错误'));
            }
          })
          .catch(error => {
            this.uploading = false;
            console.error('更新轮播图出错:', error);
            ElMessage.error('更新轮播图出错: ' + error.message);
          });
      },
      
      // 删除轮播图
      deleteCarousel(id, index) {
        ElMessageBox.confirm(
          '确定要删除这张轮播图吗？',
          '删除确认',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        )
          .then(() => {
            // 调用删除notice接口
            axios.delete(`/api/notice/deleteNotice?id=${id}`, {
              headers: { Authorization: this.tokenStore.token }
            })
              .then(response => {
                if (response.data && response.data.code === 1) {
                  ElMessage.success('删除轮播图成功');
                  this.carouselItems.splice(index, 1); // 从列表中移除
                } else {
                  ElMessage.error('删除轮播图失败: ' + (response.data.message || '未知错误'));
                }
              })
              .catch(error => {
                console.error('删除轮播图出错:', error);
                ElMessage.error('删除轮播图出错: ' + error.message);
              });
          })
          .catch(() => {
            // 取消删除
          });
      }
    }
  };
  </script>
  
  <style scoped>
  .carousel-manager {
    padding: 20px;
  }
  
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .carousel-list {
    margin-top: 20px;
  }
  
  .carousel-item {
    margin-bottom: 20px;
    position: relative;
  }
  
  .carousel-image {
    width: 100%;
    height: 150px;
    object-fit: cover;
    display: block;
  }
  
  .carousel-actions {
    margin-top: 10px;
    display: flex;
    justify-content: space-between;
  }
  
  .preview {
    margin-top: 20px;
  }
  
  .preview h4 {
    margin-bottom: 10px;
  }
  
  .preview-image {
    width: 100%;
    max-height: 300px;
    object-fit: contain;
    border: 1px solid #eee;
    border-radius: 4px;
  }
  
  .upload-demo {
    width: 100%;
  }
  </style> 