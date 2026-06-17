<template>
  <div class="admin-dashboard">
    <h2 class="page-title">管理后台</h2>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #e8f5e9; color: #52c41a;">
            <el-icon :size="28"><User /></el-icon>
          </div>
          <div class="stat-body">
            <div class="stat-value">{{ stats.user_count }}</div>
            <div class="stat-label">用户总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #fff3e0; color: #ff9800;">
            <el-icon :size="28"><Goods /></el-icon>
          </div>
          <div class="stat-body">
            <div class="stat-value">{{ stats.goods_count }}</div>
            <div class="stat-label">商品总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #e3f2fd; color: #1890ff;">
            <el-icon :size="28"><List /></el-icon>
          </div>
          <div class="stat-body">
            <div class="stat-value">{{ stats.order_count }}</div>
            <div class="stat-label">订单总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #fce4ec; color: #f44336;">
            <el-icon :size="28"><Warning /></el-icon>
          </div>
          <div class="stat-body">
            <div class="stat-value">{{ stats.on_sale_count }}</div>
            <div class="stat-label">在售商品</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div style="margin-top: 24px">
      <el-card>
        <template #header>快捷操作</template>
        <div class="quick-actions">
          <el-button type="primary" @click="$router.push('/admin/users')">
            <el-icon><User /></el-icon> 用户管理
          </el-button>
          <el-button type="warning" @click="$router.push('/admin/goods')">
            <el-icon><Goods /></el-icon> 商品管理
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { reactive, onMounted } from "vue"
import { adminApi } from "@/api"
import { User, Goods, List, Warning } from "@element-plus/icons-vue"

const stats = reactive({
  user_count: 0,
  goods_count: 0,
  order_count: 0,
  on_sale_count: 0,
  banned_count: 0,
})

async function fetchStats() {
  try {
    const res = await adminApi.getStats()
    Object.assign(stats, res.data)
  } catch (e) { /* 已处理 */ }
}

onMounted(fetchStats)
</script>

<style scoped>
.page-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
  color: #1a1a1a;
}

.stat-card {
  display: flex;
  align-items: center;
}

.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-body {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 800;
  color: #1a1a1a;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #999;
  margin-top: 2px;
}

.quick-actions {
  display: flex;
  gap: 12px;
}

.admin-dashboard {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
</style>
