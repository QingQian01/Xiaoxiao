<template>
  <el-header class="app-header">
    <div class="header-inner">
      <div class="logo" @click="$router.push('/')">
        <span class="logo-icon">校</span>
        <div class="logo-text">
          <span class="name">校校二手</span>
          <span class="slogan">买二手 · 上校校</span>
        </div>
      </div>
      <el-menu mode="horizontal" :default-active="activeMenu" router :ellipsis="false" class="nav-menu">
        <el-menu-item index="/">首页</el-menu-item>
        <el-menu-item index="/goods">逛逛</el-menu-item>
        <el-menu-item v-if="userStore.isLoggedIn" index="/goods/publish">
          <el-icon><Plus /></el-icon>发闲置
        </el-menu-item>
      </el-menu>
      <div class="campus-select-wrap">
        <el-icon class="campus-icon"><Location /></el-icon>
        <el-select
          v-model="selectedCampus"
          placeholder="选择校区"
          size="small"
          class="campus-select"
          @change="handleCampusChange"
        >
          <el-option
            v-for="c in campusList"
            :key="c.id"
            :label="c.name"
            :value="c.id"
          />
        </el-select>
      </div>
      <div class="header-right">
        <template v-if="userStore.isLoggedIn">
          <!-- 通知铃铛 -->
          <el-popover placement="bottom" :width="360" trigger="click" @show="fetchNotifications">
            <template #reference>
              <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99" class="notify-badge">
                <el-icon :size="20" class="notify-icon"><Bell /></el-icon>
              </el-badge>
            </template>
            <div class="notify-panel">
              <div class="notify-header">
                <span class="notify-title">消息通知</span>
                <el-button v-if="unreadCount > 0" link type="primary" size="small" @click="handleMarkAllRead">全部已读</el-button>
              </div>
              <div class="notify-list" v-if="notifications.length">
                <div
                  v-for="n in notifications" :key="n.id"
                  class="notify-item"
                  :class="{ unread: !n.is_read }"
                  @click="handleNotificationClick(n)"
                >
                  <div class="notify-dot" v-if="!n.is_read"></div>
                  <div class="notify-content">
                    <div class="notify-item-title">{{ n.title }}</div>
                    <div class="notify-item-desc">{{ n.content }}</div>
                    <div class="notify-item-time">{{ formatTime(n.created_at) }}</div>
                  </div>
                </div>
              </div>
              <div v-else class="notify-empty">暂无消息</div>
            </div>
          </el-popover>

          <el-dropdown trigger="click">
            <div class="user-entry">
              <el-avatar :size="30" :src="userStore.userInfo?.avatar" class="user-avatar">
                {{ (userStore.userInfo?.nickname || '?')[0] }}
              </el-avatar>
              <span class="user-name">{{ userStore.userInfo?.nickname || userStore.userInfo?.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="$router.push('/user/profile')">个人中心</el-dropdown-item>
                <el-dropdown-item @click="$router.push('/user/orders')">交易记录</el-dropdown-item>
                <el-dropdown-item @click="$router.push('/user/goods')">我的闲置</el-dropdown-item>
                <el-dropdown-item @click="$router.push('/user/favorites')">收藏</el-dropdown-item>
                <el-dropdown-item v-if="userStore.isAdmin" divided @click="$router.push('/admin')">
                  管理后台
                </el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">退出</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" round size="small" @click="$router.push('/login')">登录</el-button>
          <el-button round size="small" @click="$router.push('/register')">注册</el-button>
        </template>
      </div>
    </div>
  </el-header>
</template>

<script setup>
import { ref, computed, onMounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { useUserStore } from "@/stores/user"
import { campusApi } from "@/api"
import { Plus, ArrowDown, Location, Bell } from "@element-plus/icons-vue"
import { notificationApi } from "@/api"

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const campusList = ref([])
const selectedCampus = ref(null)
const notifications = ref([])
const unreadCount = ref(0)

const activeMenu = computed(() => {
  if (route.path.startsWith("/goods") && route.path !== "/goods/publish") return "/goods"
  return route.path
})

const fetchCampuses = async () => {
  try {
    const res = await campusApi.getList()
    campusList.value = res.data || []
    // 恢复上次选择的校区
    const saved = localStorage.getItem("selected_campus")
    if (saved) selectedCampus.value = parseInt(saved)
  } catch (e) { /* ignore */ }
}

const handleCampusChange = (val) => {
  localStorage.setItem("selected_campus", val || "")
  // 通知其他组件校区已变更
  window.dispatchEvent(new CustomEvent("campus-change", { detail: val }))
}

const handleLogout = () => {
  userStore.logout()
  router.push("/")
}

// 通知相关
const fetchUnreadCount = async () => {
  if (!userStore.isLoggedIn) return
  try {
    const res = await notificationApi.getUnreadCount()
    unreadCount.value = res.data.count
  } catch (e) { /* ignore */ }
}

const fetchNotifications = async () => {
  if (!userStore.isLoggedIn) return
  try {
    const res = await notificationApi.getList({ per_page: 20 })
    notifications.value = res.data.items || []
  } catch (e) { /* ignore */ }
}

const handleNotificationClick = async (n) => {
  if (!n.is_read) {
    try {
      await notificationApi.markRead(n.id)
      n.is_read = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    } catch (e) { /* ignore */ }
  }
  // 跳转到相关订单
  if (n.related_id) {
    router.push("/user/orders")
  }
}

const handleMarkAllRead = async () => {
  try {
    await notificationApi.markAllRead()
    notifications.value.forEach(n => n.is_read = true)
    unreadCount.value = 0
  } catch (e) { /* ignore */ }
}

const formatTime = (iso) => {
  if (!iso) return ""
  const d = new Date(iso)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return "刚刚"
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return `${d.getMonth() + 1}/${d.getDate()} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`
}

// 定时轮询未读数
let pollTimer = null

onMounted(() => {
  fetchCampuses()
  fetchUnreadCount()
  pollTimer = setInterval(fetchUnreadCount, 30000) // 30秒轮询
})

// 组件销毁时清除定时器
import { onUnmounted } from "vue"
onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped>
.app-header {
  background: #fff;
  border-bottom: 2px solid #ff6b35;
  padding: 0;
  height: 56px;
  position: sticky;
  top: 0;
  z-index: 999;
}

.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  height: 100%;
  padding: 0 16px;
  gap: 24px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  flex-shrink: 0;
}

.logo-icon {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #ff6b35, #ff8f5e);
  color: #fff;
  font-size: 20px;
  font-weight: 900;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
}

.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.name {
  font-size: 16px;
  font-weight: 800;
  color: #1a1a1a;
  letter-spacing: 1px;
}

.slogan {
  font-size: 10px;
  color: #ff6b35;
  font-weight: 500;
}

.nav-menu {
  flex: 1;
  border-bottom: none !important;
}

.nav-menu .el-menu-item {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.campus-select-wrap {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
}

.campus-icon {
  color: #ff6b35;
  font-size: 16px;
}

.campus-select {
  width: 160px;
}

.campus-select :deep(.el-input__wrapper) {
  box-shadow: none !important;
  background: #f7f7f7;
  border-radius: 20px;
}

.campus-select :deep(.el-input__inner) {
  font-size: 13px;
  color: #333;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.user-entry {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 20px;
  transition: background 0.2s;
}

.user-entry:hover {
  background: #f5f5f5;
}

.user-avatar {
  background: #ff6b35;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
}

.user-name {
  font-size: 13px;
  color: #333;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.notify-badge {
  cursor: pointer;
}

.notify-icon {
  color: #666;
  transition: color 0.2s;
}

.notify-icon:hover {
  color: #ff6b35;
}

.notify-panel {
  max-height: 400px;
  overflow-y: auto;
}

.notify-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 10px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 8px;
}

.notify-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.notify-list {
  display: flex;
  flex-direction: column;
}

.notify-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 4px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.notify-item:hover {
  background: #fafafa;
}

.notify-item.unread {
  background: #fff7f0;
}

.notify-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ff6b35;
  flex-shrink: 0;
  margin-top: 6px;
}

.notify-content {
  flex: 1;
  min-width: 0;
}

.notify-item-title {
  font-size: 13px;
  font-weight: 600;
  color: #333;
  margin-bottom: 2px;
}

.notify-item-desc {
  font-size: 12px;
  color: #666;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.notify-item-time {
  font-size: 11px;
  color: #bbb;
  margin-top: 4px;
}

.notify-empty {
  text-align: center;
  color: #bbb;
  padding: 30px 0;
  font-size: 13px;
}
</style>
