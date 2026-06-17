<template>
  <div class="goods-list">
    <div class="page-head">
      <h1>逛逛</h1>
      <p class="page-sub">总有一款宝贝在等你，买二手上校校</p>
      <el-tag v-if="activeCategoryName" closable @close="clearCategoryFilter" class="filter-tag">
        分类：{{ activeCategoryName }}
      </el-tag>
    </div>

    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索好物..." clearable style="width: 280px" @keyup.enter="fetchGoods">
        <template #append>
          <el-button @click="fetchGoods" :icon="Search" />
        </template>
      </el-input>
      <el-select v-model="categoryId" placeholder="全部分类" clearable @change="fetchGoods" style="width: 140px">
        <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
      </el-select>
      <el-select v-model="condition" placeholder="全部成色" clearable @change="fetchGoods" style="width: 140px">
        <el-option label="全新" value="new" />
        <el-option label="几乎全新" value="almost_new" />
        <el-option label="轻微使用" value="lightly_used" />
        <el-option label="明显使用" value="well_used" />
      </el-select>
    </div>

    <div v-loading="loading" class="goods-grid">
      <GoodsCard v-for="goods in goodsList" :key="goods.id" :goods="goods" />
    </div>

    <el-empty v-if="!loading && goodsList.length === 0" description="暂无商品，换个关键词试试？" />

    <div class="pagination" v-if="pagination.total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pagination.per_page"
        :total="pagination.total"
        layout="prev, pager, next"
        @current-change="fetchGoods"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue"
import { useRoute } from "vue-router"
import { Search } from "@element-plus/icons-vue"
import { goodsApi } from "@/api"
import GoodsCard from "@/components/common/GoodsCard.vue"

const route = useRoute()
const loading = ref(false)
const goodsList = ref([])
const categories = ref([])
const keyword = ref("")
const categoryId = ref(null)
const campusId = ref(null)
const condition = ref("")
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })

// 当前分类名称
const activeCategoryName = computed(() => {
  if (!categoryId.value) return ""
  const cat = categories.value.find((c) => c.id === categoryId.value)
  return cat ? cat.name : ""
})

// 清除分类筛选
function clearCategoryFilter() {
  categoryId.value = null
  currentPage.value = 1
  fetchGoods()
}

async function fetchGoods() {
  loading.value = true
  try {
    const res = await goodsApi.getList({
      page: currentPage.value, per_page: 20,
      keyword: keyword.value || undefined,
      category_id: categoryId.value || undefined,
      campus_id: campusId.value || undefined,
      condition: condition.value || undefined,
    })
    goodsList.value = res.data.items
    pagination.value = res.data
  } catch (e) { /* 静默 */ } finally {
    loading.value = false
  }
}

function handleCampusChange(e) {
  campusId.value = e.detail || null
  currentPage.value = 1
  fetchGoods()
}

// 从路由读取筛选参数
function applyRouteQuery() {
  const q = route.query
  if (q.category_id) {
    categoryId.value = parseInt(q.category_id)
  }
  if (q.keyword) {
    keyword.value = q.keyword
  }
  if (q.condition) {
    condition.value = q.condition
  }
}

onMounted(async () => {
  // 恢复校区筛选
  const saved = localStorage.getItem("selected_campus")
  if (saved) campusId.value = parseInt(saved)
  // 从路由读取筛选参数
  applyRouteQuery()
  fetchGoods()
  try {
    const res = await goodsApi.getCategories()
    categories.value = res.data
  } catch (e) { /* 静默 */ }
  // 监听导航栏校区切换
  window.addEventListener("campus-change", handleCampusChange)
})

// 监听路由变化（从首页再次点分类时）
watch(() => route.query, (newQuery) => {
  if (newQuery.category_id || newQuery.keyword || newQuery.condition) {
    categoryId.value = newQuery.category_id ? parseInt(newQuery.category_id) : null
    keyword.value = newQuery.keyword || ""
    condition.value = newQuery.condition || ""
    currentPage.value = 1
    fetchGoods()
  }
})

onUnmounted(() => {
  window.removeEventListener("campus-change", handleCampusChange)
})
</script>

<style scoped>
.page-head {
  margin-bottom: 20px;
}

.page-head h1 {
  font-size: 24px;
  font-weight: 800;
  color: #1a1a1a;
}

.page-sub {
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}

.filter-tag {
  margin-top: 8px;
  background: #fff5f0;
  color: #ff6b35;
  border-color: #ffd1a9;
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.goods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
  min-height: 200px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.goods-list {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
</style>
