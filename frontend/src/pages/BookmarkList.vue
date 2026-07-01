<template>
  <div class="bookmark-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>书签管理</span>
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon> 添加书签
          </el-button>
        </div>
      </template>

      <div class="filter-bar">
        <el-input v-model="query.q" placeholder="搜索标题/地址/摘要" clearable style="width: 250px" @clear="fetchData" @keyup.enter="fetchData">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="query.category_id" placeholder="全部分类" clearable @change="fetchData" style="width: 150px">
          <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
        <el-select v-model="query.tag_id" placeholder="全部标签" clearable @change="fetchData" style="width: 150px">
          <el-option v-for="t in tags" :key="t.id" :label="t.name" :value="t.id" />
        </el-select>
        <el-select v-model="query.is_private" placeholder="全部可见性" clearable @change="fetchData" style="width: 150px">
          <el-option label="公开" :value="false" />
          <el-option label="私密" :value="true" />
        </el-select>
        <el-select v-model="query.sort_by" @change="fetchData" style="width: 130px">
          <el-option label="创建时间" value="created_at" />
          <el-option label="标题" value="title" />
        </el-select>
        <el-select v-model="query.order" @change="fetchData" style="width: 100px">
          <el-option label="降序" value="desc" />
          <el-option label="升序" value="asc" />
        </el-select>
      </div>

      <el-table :data="bookmarks" v-loading="loading" style="width: 100%">
        <el-table-column type="index" label="序号" width="60" :index="indexMethod" />
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <router-link :to="`/bookmarks/${row.id}`" class="link">{{ row.title || '无标题' }}</router-link>
          </template>
        </el-table-column>
        <el-table-column prop="url" label="地址" min-width="200" show-overflow-tooltip />
        <el-table-column label="分类" width="120">
          <template #default="{ row }">{{ row.category?.name || '-' }}</template>
        </el-table-column>
        <el-table-column label="标签" width="200">
          <template #default="{ row }">
            <el-tag v-for="tag in row.tags" :key="tag.id" size="small" style="margin-right: 4px">{{ tag.name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="可见性" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_private ? 'warning' : 'success'" size="small">{{ row.is_private ? '私密' : '公开' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="时间" width="170">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" text :loading="fetchingIds.has(row.id)" @click="handleAsyncData(row)">
              抓取数据
            </el-button>
            <el-button type="danger" size="small" text @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" title="添加书签" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="地址" prop="url">
          <el-input v-model="form.url" placeholder="https://example.com" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category_id" placeholder="选择分类" clearable style="width: 100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="可见性">
          <el-switch v-model="form.is_private" active-text="私密" inactive-text="公开" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { bookmarkApi, categoryApi, tagApi } from '@/api'

const loading = ref(false)
const submitting = ref(false)
const fetchingIds = ref(new Set())
const bookmarks = ref([])
const categories = ref([])
const tags = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const formRef = ref()

const query = reactive({ page: 1, size: 20, q: '', category_id: null, tag_id: null, is_private: null, sort_by: 'created_at', order: 'desc' })
const form = reactive({ url: '', category_id: null, is_private: false })
const rules = { url: [{ required: true, message: '请输入网址', trigger: 'blur' }] }

function formatDate(d) { return new Date(d).toLocaleString('zh-CN') }

function indexMethod(index) { return (query.page - 1) * query.size + index + 1 }

async function fetchData() {
  loading.value = true
  try {
    const params = { ...query }
    Object.keys(params).forEach(k => { if (params[k] === null || params[k] === '') delete params[k] })
    const res = await bookmarkApi.list(params)
    bookmarks.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

function showCreateDialog() {
  form.url = ''
  form.category_id = null
  form.is_private = false
  dialogVisible.value = true
}

async function handleCreate() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await bookmarkApi.create(form)
    ElMessage.success('添加成功，正在抓取网页信息...')
    dialogVisible.value = false
    fetchData()
  } finally { submitting.value = false }
}

async function handleAsyncData(row) {
  fetchingIds.value.add(row.id)
  fetchingIds.value = new Set(fetchingIds.value)
  try {
    const res = await bookmarkApi.asyncData(row.id)
    ElMessage.success(res.message)
    fetchData()
  } catch {
  } finally {
    fetchingIds.value.delete(row.id)
    fetchingIds.value = new Set(fetchingIds.value)
  }
}

async function handleDelete(id) {
  try {
    await ElMessageBox.confirm('确定删除该书签？', '提示', { type: 'warning' })
  } catch {
    return
  }
  try {
    await bookmarkApi.delete(id)
    ElMessage.success('删除成功')
    fetchData()
  } catch {
    ElMessage.error('删除失败')
  }
}

onMounted(async () => {
  const [catRes, tagRes] = await Promise.all([categoryApi.list(), tagApi.list()])
  categories.value = catRes.data
  tags.value = tagRes.data
  fetchData()
})
</script>

<style scoped>
.card-header { display: flex; align-items: center; justify-content: space-between; }
.filter-bar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.link { color: #409eff; text-decoration: none; }
.link:hover { text-decoration: underline; }
</style>
