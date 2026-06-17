<template>
  <div class="admin-goods">
    <div class="page-head">
      <div class="page-head-left">
        <el-button @click="$router.push('/admin')" :icon="ArrowLeft" circle size="small" />
        <h2>商品管理</h2>
      </div>
      <div class="filters">
        <el-input v-model="keyword" placeholder="搜索商品标题" style="width: 200px" clearable @clear="fetchGoods" @keyup.enter="fetchGoods">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="filterStatus" placeholder="状态筛选" style="width: 120px" clearable @change="fetchGoods">
          <el-option label="在售" value="on_sale" />
          <el-option label="已预留" value="reserved" />
          <el-option label="已售" value="sold" />
          <el-option label="下架" value="off_shelf" />
        </el-select>
      </div>
    </div>

    <el-table :data="goodsList" v-loading="loading" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column label="商品" min-width="260">
        <template #default="{ row }">
          <div class="goods-cell">
            <el-image
              v-if="row.images?.length"
              :src="row.images[0].image_url"
              fit="cover"
              class="goods-thumb"
              :preview-src-list="row.images.map(i => i.image_url)"
              preview-teleported
            />
            <div v-else class="goods-thumb no-img">
              <el-icon :size="20"><Picture /></el-icon>
            </div>
            <div class="goods-info">
              <span class="goods-title">{{ row.title }}</span>
              <span class="goods-seller">卖家: {{ row.seller_name }}</span>
            </div>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="价格" width="120">
        <template #default="{ row }">
          <span class="price">¥{{ row.price }}</span>
          <span v-if="row.original_price" class="orig">¥{{ row.original_price }}</span>
        </template>
      </el-table-column>
      <el-table-column label="分类" width="100">
        <template #default="{ row }">{{ row.category_name || '-' }}</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusMap[row.status]?.type || ''" size="small">{{ statusMap[row.status]?.label || row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="浏览" width="80">
        <template #default="{ row }">{{ row.view_count }}</template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" link @click="openEdit(row)">编辑</el-button>
          <el-button
            v-if="row.status === 'on_sale'"
            size="small" type="warning" link
            @click="changeStatus(row, 'off_shelf')"
          >下架</el-button>
          <el-button
            v-if="row.status === 'off_shelf'"
            size="small" type="success" link
            @click="changeStatus(row, 'on_sale')"
          >上架</el-button>
          <el-button size="small" type="danger" link @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination" v-if="pagination.total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pagination.per_page"
        :total="pagination.total"
        layout="total, prev, pager, next"
        @current-change="fetchGoods"
      />
    </div>

    <!-- ==================== 编辑弹窗 ==================== -->
    <el-dialog v-model="editVisible" title="编辑商品" width="680px" :close-on-click-modal="false" class="edit-dialog">
      <el-form :model="editForm" label-width="90px" class="edit-form">
        <el-form-item label="商品标题">
          <el-input v-model="editForm.title" maxlength="50" show-word-limit placeholder="请输入商品标题" />
        </el-form-item>

        <el-form-item label="商品描述">
          <el-input v-model="editForm.description" type="textarea" :rows="3" maxlength="500" show-word-limit placeholder="请输入商品描述" />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="售价">
              <el-input-number v-model="editForm.price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="原价">
              <el-input-number v-model="editForm.original_price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="分类">
              <el-select v-model="editForm.category_id" style="width: 100%" placeholder="请选择分类">
                <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="校区">
              <el-select v-model="editForm.campus_id" style="width: 100%" placeholder="请选择校区">
                <el-option v-for="c in campuses" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="成色">
              <el-select v-model="editForm.condition" style="width: 100%" placeholder="请选择成色">
                <el-option label="全新" value="new" />
                <el-option label="几乎全新" value="almost_new" />
                <el-option label="轻微使用" value="lightly_used" />
                <el-option label="明显使用" value="well_used" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品状态">
              <el-select v-model="editForm.status" style="width: 100%" placeholder="请选择状态">
                <el-option label="在售" value="on_sale" />
                <el-option label="已预留" value="reserved" />
                <el-option label="已售" value="sold" />
                <el-option label="下架" value="off_shelf" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="联系类型">
              <el-select v-model="editForm.contact_type" style="width: 100%" placeholder="请选择联系类型">
                <el-option label="手机号" value="phone" />
                <el-option label="微信" value="wechat" />
                <el-option label="QQ" value="qq" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系方式">
              <el-input v-model="editForm.contact_value" placeholder="请输入联系方式" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="商品图片">
          <div class="img-editor">
            <div class="current-images" v-if="editForm.existingImages?.length">
              <div class="img-label">当前图片（上传新图将替换全部）：</div>
              <div class="img-list">
                <el-image
                  v-for="(img, idx) in editForm.existingImages"
                  :key="idx"
                  :src="img.image_url"
                  fit="cover"
                  class="img-preview"
                  :preview-src-list="editForm.existingImages.map(i => i.image_url)"
                  preview-teleported
                />
              </div>
            </div>
            <el-upload
              v-model:file-list="editForm.newFiles"
              action="#"
              :auto-upload="false"
              accept="image/*"
              list-type="picture-card"
              :limit="5"
            >
              <el-icon :size="24"><Plus /></el-icon>
            </el-upload>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saveLoading" @click="saveEdit">保存修改</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue"
import { adminApi, goodsApi, campusApi } from "@/api"
import { ElMessage, ElMessageBox } from "element-plus"
import { Search, Picture, Plus, ArrowLeft } from "@element-plus/icons-vue"

const loading = ref(false)
const goodsList = ref([])
const keyword = ref("")
const filterStatus = ref("")
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })

const statusMap = {
  on_sale: { label: "在售", type: "success" },
  reserved: { label: "已预留", type: "warning" },
  sold: { label: "已售", type: "info" },
  off_shelf: { label: "下架", type: "danger" },
}

// 编辑相关
const editVisible = ref(false)
const saveLoading = ref(false)
const categories = ref([])
const campuses = ref([])
const editForm = ref({
  id: null,
  title: "",
  description: "",
  price: 0,
  original_price: 0,
  category_id: null,
  campus_id: null,
  condition: "new",
  status: "on_sale",
  contact_type: "phone",
  contact_value: "",
  existingImages: [],
  newFiles: [],
})

async function fetchGoods() {
  loading.value = true
  try {
    const res = await adminApi.getGoods({
      page: currentPage.value,
      per_page: 20,
      keyword: keyword.value || undefined,
      status: filterStatus.value || undefined,
    })
    goodsList.value = res.data.items
    pagination.value = res.data
  } catch (e) { /* 已处理 */ }
  loading.value = false
}

async function loadOptions() {
  try {
    const [catRes, campRes] = await Promise.all([
      goodsApi.getCategories(),
      campusApi.getList(),
    ])
    categories.value = catRes.data
    campuses.value = campRes.data
  } catch (e) { /* 已处理 */ }
}

function openEdit(row) {
  editForm.value = {
    id: row.id,
    title: row.title,
    description: row.description || "",
    price: row.price,
    original_price: row.original_price || 0,
    category_id: row.category_id,
    campus_id: row.campus_id,
    condition: row.condition || "new",
    status: row.status,
    contact_type: row.contact_type || "phone",
    contact_value: row.contact_value || "",
    existingImages: row.images || [],
    newFiles: [],
  }
  editVisible.value = true
}

async function saveEdit() {
  saveLoading.value = true
  try {
    const fd = new FormData()
    const f = editForm.value
    fd.append("title", f.title)
    fd.append("description", f.description)
    fd.append("price", f.price)
    fd.append("original_price", f.original_price)
    fd.append("category_id", f.category_id)
    fd.append("campus_id", f.campus_id)
    fd.append("condition", f.condition)
    fd.append("status", f.status)
    fd.append("contact_type", f.contact_type)
    fd.append("contact_value", f.contact_value)

    // 只有上传了新图片才发送
    if (f.newFiles?.length) {
      for (const file of f.newFiles) {
        fd.append("images", file.raw)
      }
    }

    await adminApi.updateGoods(f.id, fd)
    ElMessage.success("保存成功")
    editVisible.value = false
    fetchGoods()
  } catch (e) { /* 已处理 */ }
  saveLoading.value = false
}

async function changeStatus(row, newStatus) {
  const label = newStatus === "on_sale" ? "上架" : "下架"
  try {
    await ElMessageBox.confirm(`确认${label}「${row.title}」？`, "提示", { type: "warning" })
    const fd = new FormData()
    fd.append("status", newStatus)
    fd.append("title", row.title)
    fd.append("description", row.description || "")
    fd.append("price", row.price)
    fd.append("original_price", row.original_price || 0)
    fd.append("category_id", row.category_id)
    fd.append("campus_id", row.campus_id)
    fd.append("condition", row.condition || "new")
    fd.append("contact_type", row.contact_type || "phone")
    fd.append("contact_value", row.contact_value || "")
    await adminApi.updateGoods(row.id, fd)
    ElMessage.success(`${label}成功`)
    fetchGoods()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.title}」？此操作不可恢复`, "警告", { type: "error" })
    await adminApi.deleteGoods(row.id)
    ElMessage.success("删除成功")
    fetchGoods()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

onMounted(() => {
  fetchGoods()
  loadOptions()
})
</script>

<style scoped>
.admin-goods {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-head-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.page-head h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0;
}

.filters {
  display: flex;
  gap: 12px;
}

.goods-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.goods-thumb {
  width: 48px;
  height: 48px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
}

.goods-thumb.no-img {
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
}

.goods-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.goods-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.goods-seller {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.price {
  font-weight: 700;
  color: #ff4d4f;
}

.orig {
  font-size: 12px;
  color: #bbb;
  text-decoration: line-through;
  margin-left: 4px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.pagination :deep(.el-pager li.is-active) {
  background-color: #ff6b35;
  border-color: #ff6b35;
}

/* 编辑弹窗 */
.img-editor {
  width: 100%;
}

.current-images {
  margin-bottom: 12px;
}

.img-label {
  font-size: 12px;
  color: #999;
  margin-bottom: 6px;
}

.img-list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.img-preview {
  width: 80px;
  height: 80px;
  border-radius: 6px;
  border: 1px solid #eee;
}

.edit-form :deep(.el-input-number) {
  width: 100%;
}
</style>
