<template>
  <div class="admin-users">
    <div class="page-head">
      <div class="page-head-left">
        <el-button @click="$router.push('/admin')" :icon="ArrowLeft" circle size="small" />
        <h2>用户管理</h2>
      </div>
      <el-input
        v-model="keyword"
        placeholder="搜索用户名/昵称/手机号"
        style="width: 260px"
        clearable
        @clear="fetchUsers"
        @keyup.enter="fetchUsers"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
    </div>

    <el-table :data="users" v-loading="loading" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column label="用户" min-width="180">
        <template #default="{ row }">
          <div class="user-cell">
            <el-avatar :size="36" :src="row.avatar || undefined">
              {{ (row.nickname || row.username || '?')[0] }}
            </el-avatar>
            <div class="user-info">
              <span class="user-name">{{ row.nickname || row.username }}</span>
              <span class="user-id">@{{ row.username }}</span>
            </div>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="phone" label="手机号" width="140">
        <template #default="{ row }">{{ row.phone || '-' }}</template>
      </el-table-column>
      <el-table-column prop="campus_name" label="校区" width="160">
        <template #default="{ row }">{{ row.campus_name || '-' }}</template>
      </el-table-column>
      <el-table-column prop="role" label="角色" width="100">
        <template #default="{ row }">
          <el-tag :type="row.role === 'admin' ? 'danger' : ''" size="small" effect="dark">
            {{ row.role === 'admin' ? '管理员' : '用户' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
            {{ row.status === 'active' ? '正常' : '封禁' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="注册时间" width="110">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button
            v-if="row.role !== 'admin'"
            size="small"
            :type="row.status === 'active' ? 'danger' : 'success'"
            round
            @click="toggleBan(row)"
          >
            {{ row.status === 'active' ? '封禁' : '解封' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination" v-if="pagination.total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pagination.per_page"
        :total="pagination.total"
        layout="total, prev, pager, next"
        @current-change="fetchUsers"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue"
import { adminApi } from "@/api"
import { ElMessage, ElMessageBox } from "element-plus"
import { Search, ArrowLeft } from "@element-plus/icons-vue"

const loading = ref(false)
const users = ref([])
const keyword = ref("")
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString("zh-CN") : ""
}

async function fetchUsers() {
  loading.value = true
  try {
    const res = await adminApi.getUsers({
      page: currentPage.value,
      per_page: 20,
      keyword: keyword.value || undefined,
    })
    users.value = res.data.items
    pagination.value = res.data
  } catch (e) { /* 已处理 */ }
  loading.value = false
}

async function toggleBan(user) {
  const newStatus = user.status === "active" ? "banned" : "active"
  const label = newStatus === "banned" ? "封禁" : "解封"
  try {
    await ElMessageBox.confirm(`确认${label}用户 "${user.nickname || user.username}"？`, "提示", { type: "warning" })
    await adminApi.toggleUserStatus(user.id, { status: newStatus })
    ElMessage.success(`${label}成功`)
    fetchUsers()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

onMounted(fetchUsers)
</script>

<style scoped>
.admin-users {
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

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.user-id {
  font-size: 12px;
  color: #999;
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
</style>
