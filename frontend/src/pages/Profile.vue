<template>
  <div class="profile-page">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <div class="avatar-section">
            <el-avatar :size="100" :src="userStore.user?.avatar_url">
              {{ userStore.user?.username?.[0]?.toUpperCase() }}
            </el-avatar>
            <el-upload
              :show-file-list="false"
              :before-upload="beforeUpload"
              :http-request="handleUpload"
              accept="image/jpeg,image/png,image/gif"
            >
              <el-button size="small" type="primary" style="margin-top: 12px">更换头像</el-button>
            </el-upload>
            <div class="hint">支持 jpg/png/gif，不超过 2MB</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card>
          <template #header><span>个人信息</span></template>
          <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
            <el-form-item label="用户名">
              <el-input :model-value="userStore.user?.username" readonly disabled />
            </el-form-item>
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" :placeholder="userStore.user?.email" />
            </el-form-item>
            <el-form-item label="角色">
              <el-tag>{{ userStore.user?.role }}</el-tag>
            </el-form-item>
            <el-form-item label="注册时间">
              <span>{{ formatDate(userStore.user?.created_at) }}</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="handleUpdate">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { userApi } from '@/api'

const userStore = useUserStore()
const saving = ref(false)
const formRef = ref()
const form = reactive({ email: '' })
const rules = {
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' }, { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }],
}

function formatDate(d) { return d ? new Date(d).toLocaleString('zh-CN') : '-' }

async function handleUpdate() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    await userApi.updateMe({ email: form.email || userStore.user?.email })
    await userStore.fetchUser()
    ElMessage.success('更新成功')
  } finally { saving.value = false }
}

function beforeUpload(file) {
  const isImage = ['image/jpeg', 'image/png', 'image/gif'].includes(file.type)
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImage) { ElMessage.error('仅支持 jpg/png/gif 格式'); return false }
  if (!isLt2M) { ElMessage.error('文件大小不能超过 2MB'); return false }
  return true
}

async function handleUpload({ file }) {
  try {
    await userApi.uploadAvatar(file)
    await userStore.fetchUser()
    ElMessage.success('头像更新成功')
  } catch { /* error handled by interceptor */ }
}
</script>

<style scoped>
.avatar-section { display: flex; flex-direction: column; align-items: center; padding: 20px 0; }
.hint { font-size: 12px; color: #909399; margin-top: 8px; }
</style>
