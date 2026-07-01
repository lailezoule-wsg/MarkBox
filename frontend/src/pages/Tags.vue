<template>
  <div class="tags-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>标签管理</span>
          <el-button type="primary" @click="showDialog()">
            <el-icon><Plus /></el-icon> 新建标签
          </el-button>
        </div>
      </template>

      <div class="tag-list" v-loading="loading">
        <el-tag
          v-for="tag in tags"
          :key="tag.id"
          size="large"
          closable
          class="tag-item"
          @close="handleDelete(tag.id)"
        >
          <span class="tag-name" @click="showDialog(tag)">{{ tag.name }}</span>
        </el-tag>
        <el-tag v-if="tags.length === 0" type="info">暂无标签</el-tag>
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑标签' : '新建标签'" width="400px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="标签名称" maxlength="30" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { tagApi } from '@/api'

const loading = ref(false)
const submitting = ref(false)
const tags = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref()
const form = reactive({ name: '' })
const rules = { name: [{ required: true, message: '请输入标签名称', trigger: 'blur' }] }

async function fetchData() {
  loading.value = true
  try {
    const res = await tagApi.list()
    tags.value = res.data
  } finally { loading.value = false }
}

function showDialog(tag) {
  if (tag) {
    isEdit.value = true
    editId.value = tag.id
    form.name = tag.name
  } else {
    isEdit.value = false
    editId.value = null
    form.name = ''
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value) {
      await tagApi.update(editId.value, form)
      ElMessage.success('更新成功')
    } else {
      await tagApi.create(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } finally { submitting.value = false }
}

async function handleDelete(id) {
  try {
    await ElMessageBox.confirm('确定删除该标签？', '提示', { type: 'warning' })
  } catch {
    return
  }
  try {
    await tagApi.delete(id)
    ElMessage.success('删除成功')
    fetchData()
  } catch {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchData)
</script>

<style scoped>
.card-header { display: flex; align-items: center; justify-content: space-between; }
.tag-list { display: flex; flex-wrap: wrap; gap: 12px; }
.tag-item { cursor: pointer; }
.tag-name { font-size: 14px; }
</style>
