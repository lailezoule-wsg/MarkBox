<template>
  <div class="dashboard">
    <el-row :gutter="20" class="stat-row">
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="收藏总数" :value="stats.total || 0">
            <template #prefix><el-icon><Star /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="分类数量" :value="categories.length">
            <template #prefix><el-icon><FolderOpened /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="标签数量" :value="tags.length">
            <template #prefix><el-icon><PriceTag /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="recent-card">
      <template #header>
        <span>最近收藏</span>
      </template>
      <el-table :data="recentBookmarks" style="width: 100%">
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <router-link :to="`/bookmarks/${row.id}`" class="link">{{ row.title || row.url }}</router-link>
          </template>
        </el-table-column>
        <el-table-column prop="url" label="地址" min-width="250" show-overflow-tooltip />
        <el-table-column prop="created_at" label="收藏时间" width="180">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { bookmarkApi, categoryApi, tagApi } from '@/api'

const stats = ref({})
const categories = ref([])
const tags = ref([])
const recentBookmarks = ref([])

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(async () => {
  try {
    const [statsRes, catRes, tagRes, bmRes] = await Promise.all([
      bookmarkApi.stats(),
      categoryApi.list(),
      tagApi.list(),
      bookmarkApi.list({ page: 1, size: 10, sort_by: 'created_at', order: 'desc' }),
    ])
    stats.value = statsRes.data
    categories.value = catRes.data
    tags.value = tagRes.data
    recentBookmarks.value = bmRes.data.items
  } catch {
    // errors handled by axios interceptor
  }
})
</script>

<style scoped>
.stat-row {
  margin-bottom: 20px;
}
.recent-card {
  margin-bottom: 20px;
}
.link {
  color: #409eff;
  text-decoration: none;
}
.link:hover {
  text-decoration: underline;
}
</style>
