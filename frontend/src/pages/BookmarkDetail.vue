<template>
  <div class="bookmark-detail" v-loading="loading">
    <el-page-header @back="$router.back()" title="返回" />

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span class="title">{{ bookmark.title || '无标题' }}</span>
              <el-tag :type="bookmark.is_private ? 'warning' : 'success'" size="small">{{ bookmark.is_private ? '私密' : '公开' }}</el-tag>
            </div>
          </template>
          <div class="info-row">
            <span class="label">地址：</span>
            <a :href="bookmark.url" target="_blank" class="link">{{ bookmark.url }}</a>
          </div>
          <div class="info-row">
            <span class="label">摘要：</span>
            <span>{{ bookmark.description || '暂无摘要' }}</span>
          </div>
          <div class="info-row">
            <span class="label">分类：</span>
            <span>{{ bookmark.category?.name || '未分类' }}</span>
          </div>
          <div class="info-row">
            <span class="label">标签：</span>
            <el-tag v-for="tag in bookmark.tags" :key="tag.id" size="small" closable @close="handleRemoveTag(tag.id)" style="margin-right: 6px">{{ tag.name }}</el-tag>
            <el-button size="small" text type="primary" @click="showAddTagDialog">+ 添加标签</el-button>
          </div>
          <div class="info-row">
            <span class="label">收藏时间：</span>
            <span>{{ formatDate(bookmark.created_at) }}</span>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header><span>编辑书签</span></template>
          <el-form :model="editForm" label-width="70px">
            <el-form-item label="标题">
              <el-input v-model="editForm.title" />
            </el-form-item>
            <el-form-item label="分类">
              <el-select v-model="editForm.category_id" placeholder="选择分类" clearable style="width: 100%">
                <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="可见性">
              <el-switch v-model="editForm.is_private" active-text="私密" inactive-text="公开" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleUpdate" :loading="saving">保存</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="tagDialogVisible" title="添加标签" width="400px">
      <el-select v-model="selectedTagIds" multiple placeholder="选择标签" style="width: 100%">
        <el-option v-for="t in availableTags" :key="t.id" :label="t.name" :value="t.id" />
      </el-select>
      <template #footer>
        <el-button @click="tagDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAddTags">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { bookmarkApi, categoryApi, tagApi } from '@/api'

const route = useRoute()
const loading = ref(false)
const saving = ref(false)
const bookmark = ref({})
const categories = ref([])
const allTags = ref([])
const tagDialogVisible = ref(false)
const selectedTagIds = ref([])

const editForm = reactive({ title: '', category_id: null, is_private: false })

const availableTags = computed(() => {
  const currentIds = new Set(bookmark.value.tags?.map(t => t.id) || [])
  return allTags.value.filter(t => !currentIds.has(t.id))
})

function formatDate(d) { return new Date(d).toLocaleString('zh-CN') }

async function fetchData() {
  const id = route.params.id
  loading.value = true
  try {
    const res = await bookmarkApi.get(id)
    bookmark.value = res.data
    editForm.title = res.data.title
    editForm.category_id = res.data.category_id
    editForm.is_private = res.data.is_private
  } finally { loading.value = false }
}

async function handleUpdate() {
  const id = route.params.id
  saving.value = true
  try {
    await bookmarkApi.update(id, editForm)
    ElMessage.success('更新成功')
    fetchData()
  } finally { saving.value = false }
}

function showAddTagDialog() {
  selectedTagIds.value = []
  tagDialogVisible.value = true
}

async function handleAddTags() {
  const id = route.params.id
  if (selectedTagIds.value.length === 0) return
  await bookmarkApi.addTags(id, selectedTagIds.value)
  ElMessage.success('标签已添加')
  tagDialogVisible.value = false
  fetchData()
}

async function handleRemoveTag(tagId) {
  const id = route.params.id
  await bookmarkApi.removeTag(id, tagId)
  ElMessage.success('标签已移除')
  fetchData()
}

watch(() => route.params.id, () => fetchData())

onMounted(async () => {
  const [catRes, tagRes] = await Promise.all([categoryApi.list(), tagApi.list()])
  categories.value = catRes.data
  allTags.value = tagRes.data
  fetchData()
})
</script>

<style scoped>
.card-header { display: flex; align-items: center; justify-content: space-between; }
.title { font-size: 18px; font-weight: bold; }
.info-row { margin-bottom: 14px; font-size: 14px; }
.label { color: #909399; margin-right: 8px; }
.link { color: #409eff; text-decoration: none; }
</style>
