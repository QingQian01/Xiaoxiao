<template>
  <div class="favorites-page">
    <h2 class="page-title">我的收藏</h2>

    <div v-loading="loading" class="goods-grid">
      <GoodsCard v-for="fav in favorites" :key="fav.id" :goods="fav.goods" />
    </div>

    <el-empty v-if="!loading && favorites.length === 0" description="暂无收藏" />

    <div class="pagination" v-if="pagination.total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pagination.per_page"
        :total="pagination.total"
        layout="prev, pager, next"
        @current-change="fetchFavorites"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue"
import { userApi } from "@/api"
import GoodsCard from "@/components/common/GoodsCard.vue"

const loading = ref(false)
const favorites = ref([])
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })

async function fetchFavorites() {
  loading.value = true
  try {
    const res = await userApi.getFavorites({ page: currentPage.value, per_page: 20 })
    favorites.value = res.data.items
    pagination.value = res.data
  } catch (e) {
    // 静默处理
  } finally {
    loading.value = false
  }
}

onMounted(fetchFavorites)
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
}

.goods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
  min-height: 200px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}

.favorites-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
</style>
