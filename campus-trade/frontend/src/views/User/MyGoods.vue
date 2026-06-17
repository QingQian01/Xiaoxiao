<template>
  <div class="my-goods-page">
    <!-- 顶部标题 + 发闲置按钮 -->
    <div class="page-head">
      <h2 class="page-title">我的闲置</h2>
      <el-button type="primary" @click="$router.push('/goods/publish')">
        <el-icon><Plus /></el-icon>
        发闲置
      </el-button>
    </div>

    <!-- 状态筛选 -->
    <div class="filter-bar">
      <el-radio-group v-model="statusFilter" @change="handleFilterChange">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="on_sale">在售</el-radio-button>
        <el-radio-button label="off_shelf">已下架</el-radio-button>
        <el-radio-button label="sold">已售</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 商品卡片网格 -->
    <div v-loading="loading" class="goods-grid">
      <div v-for="item in goodsList" :key="item.id" class="my-goods-card">
        <!-- 商品图片 -->
        <div class="card-img">
          <el-image :src="getImage(item)" fit="cover" class="img" lazy>
            <template #error>
              <div class="img-fallback">
                <el-icon :size="32"><Picture /></el-icon>
              </div>
            </template>
          </el-image>
          <!-- 状态标签 -->
          <el-tag :type="statusTagType(item.status)" size="small" class="status-tag">
            {{ statusLabel(item.status) }}
          </el-tag>
        </div>

        <!-- 卡片内容 -->
        <div class="card-body">
          <h3 class="card-title">{{ item.title }}</h3>
          <div class="card-price">
            <em>¥{{ item.price }}</em>
          </div>
          <div class="card-meta">
            <span class="campus">{{ item.campus_name || '未知校区' }}</span>
            <span class="views">
              <el-icon><View /></el-icon>
              {{ item.view_count || 0 }}
            </span>
          </div>

          <!-- 操作按钮 -->
          <div class="card-actions">
            <el-button size="small" :icon="Edit" @click="handleEdit(item)">编辑</el-button>
            <el-button
              v-if="item.status === 'on_sale'"
              size="small"
              :icon="Download"
              @click="handleToggleShelf(item)"
            >下架</el-button>
            <el-button
              v-if="item.status === 'off_shelf'"
              size="small"
              type="success"
              :icon="Upload"
              @click="handleToggleShelf(item)"
            >上架</el-button>
            <el-button size="small" type="danger" :icon="Delete" @click="handleDelete(item)">删除</el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty v-if="!loading && goodsList.length === 0" description="暂无闲置商品，快去发布吧" />

    <!-- 分页 -->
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
import { ref, onMounted } from "vue"
import { useRouter } from "vue-router"
import { goodsApi } from "@/api"
import { useUserStore } from "@/stores/user"
import { ElMessage, ElMessageBox } from "element-plus"
import { View, Edit, Delete, Upload, Download, Plus, Picture } from "@element-plus/icons-vue"

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const goodsList = ref([])
const statusFilter = ref("")
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })

// 状态映射
const statusMap = {
  on_sale: { label: "在售", type: "success" },
  off_shelf: { label: "已下架", type: "info" },
  sold: { label: "已售", type: "warning" },
  reserved: { label: "已预留", type: "" },
}

function statusLabel(status) {
  return statusMap[status]?.label || status
}

function statusTagType(status) {
  return statusMap[status]?.type || ""
}

// 获取商品图片
function getImage(item) {
  if (item.images && item.images.length > 0) {
    return item.images[0].image_url
  }
  return ""
}

// 获取商品列表
async function fetchGoods() {
  loading.value = true
  try {
    const params = {
      seller_id: userStore.userInfo?.id,
      page: currentPage.value,
      per_page: 20,
    }
    if (statusFilter.value) {
      params.status = statusFilter.value
    }
    const res = await goodsApi.getList(params)
    goodsList.value = res.data.items
    pagination.value = res.data
  } catch (e) {
    // 静默处理
  } finally {
    loading.value = false
  }
}

// 切换筛选状态
function handleFilterChange() {
  currentPage.value = 1
  fetchGoods()
}

// 编辑商品
function handleEdit(item) {
  router.push(`/goods/publish?id=${item.id}`)
}

// 上下架切换
async function handleToggleShelf(item) {
  const isOnSale = item.status === "on_sale"
  const action = isOnSale ? "下架" : "上架"
  const newStatus = isOnSale ? "off_shelf" : "on_sale"
  try {
    await ElMessageBox.confirm(`确认${action}该商品？`, "提示", { type: "warning" })
    const fd = new FormData()
    fd.append("status", newStatus)
    fd.append("title", item.title)
    fd.append("description", item.description || "")
    fd.append("price", item.price)
    fd.append("original_price", item.original_price || 0)
    fd.append("category_id", item.category_id)
    fd.append("campus_id", item.campus_id)
    fd.append("condition", item.condition || "lightly_used")
    fd.append("contact_type", item.contact_type || "phone")
    fd.append("contact_value", item.contact_value || "")
    await goodsApi.update(item.id, fd)
    ElMessage.success(`${action}成功`)
    fetchGoods()
  } catch (e) {
    if (e !== "cancel") {
      // 静默处理
    }
  }
}

// 删除商品
async function handleDelete(item) {
  try {
    await ElMessageBox.confirm("删除后不可恢复，确认删除该商品？", "确认删除", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "error",
    })
    await goodsApi.delete(item.id)
    ElMessage.success("删除成功")
    fetchGoods()
  } catch (e) {
    if (e !== "cancel") {
      // 静默处理
    }
  }
}

onMounted(fetchGoods)
</script>

<style scoped>
.my-goods-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  font-size: 24px;
  font-weight: 800;
  color: #1a1a1a;
  margin: 0;
}

.filter-bar {
  margin-bottom: 20px;
}

.goods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
  min-height: 200px;
}

/* 商品卡片 */
.my-goods-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.my-goods-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(255, 107, 53, 0.15);
}

.card-img {
  position: relative;
  height: 190px;
  background: #f8f8f8;
}

.img {
  width: 100%;
  height: 100%;
}

.img-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #ccc;
}

.status-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.card-body {
  padding: 12px 14px 14px;
}

.card-title {
  font-size: 14px;
  font-weight: 500;
  line-height: 1.5;
  color: #1a1a1a;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin: 0 0 8px;
}

.card-price {
  margin-bottom: 8px;
}

.card-price em {
  font-style: normal;
  color: #ff4d4f;
  font-size: 18px;
  font-weight: 700;
}

.card-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #aaa;
  margin-bottom: 12px;
}

.card-meta .views {
  display: flex;
  align-items: center;
  gap: 3px;
}

.card-actions {
  display: flex;
  gap: 6px;
  border-top: 1px solid #f2f2f2;
  padding-top: 12px;
}

.card-actions .el-button {
  flex: 1;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}
</style>
