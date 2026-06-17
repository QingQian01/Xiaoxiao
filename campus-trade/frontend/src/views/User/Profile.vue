<template>
  <div class="profile-page" v-loading="pageLoading">
    <!-- 顶部个人信息卡片 -->
    <div class="profile-header">
      <div class="header-bg"></div>
      <div class="header-content">
        <div class="avatar-wrap" @click="triggerUpload">
          <el-avatar :size="88" :src="user?.avatar" class="user-avatar">
            <el-icon :size="40"><User /></el-icon>
          </el-avatar>
          <div class="avatar-edit-hint">更换</div>
          <input ref="avatarInput" type="file" accept="image/*" style="display:none" @change="handleAvatarChange" />
        </div>
        <div class="user-meta">
          <div class="name-row">
            <h2 class="nickname">{{ user?.nickname || user?.username || '用户' }}</h2>
            <el-tag v-if="user?.campus_name" size="small" class="campus-tag">{{ user.campus_name }}</el-tag>
          </div>
          <div class="username-row">@{{ user?.username }}</div>
          <div class="credit-row">
            <span class="credit-label">信用评分</span>
            <el-rate v-model="creditScore" disabled :colors="['#ff6b35','#ff6b35','#ff6b35']" size="small" />
            <span class="credit-text">{{ creditScore.toFixed(1) }}分</span>
          </div>
          <div class="join-time">注册于 {{ formatDate(user?.created_at) }}</div>
        </div>
      </div>
      <!-- 统计数据 -->
      <div class="stats-bar">
        <div class="stat-item">
          <span class="stat-num">{{ goodsCount }}</span>
          <span class="stat-label">发布商品</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <span class="stat-num">{{ completedCount }}</span>
          <span class="stat-label">完成交易</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <span class="stat-num">{{ goodReviewCount }}</span>
          <span class="stat-label">收到好评</span>
        </div>
      </div>
    </div>

    <!-- Tab 页签切换 -->
    <div class="profile-body">
      <el-tabs v-model="activeTab" class="profile-tabs">
        <!-- 账号设置 -->
        <el-tab-pane label="账号设置" name="settings">
          <el-card shadow="hover" class="tab-card">
            <el-form :model="form" label-width="90px" class="settings-form">
              <el-form-item label="用户名">
                <el-input :value="user?.username" disabled placeholder="用户名" />
              </el-form-item>
              <el-form-item label="昵称">
                <el-input v-model="form.nickname" placeholder="请输入昵称" />
              </el-form-item>
              <el-form-item label="手机号">
                <el-input v-model="form.phone" placeholder="请输入手机号" />
              </el-form-item>
              <el-form-item label="邮箱">
                <el-input v-model="form.email" placeholder="请输入邮箱" />
              </el-form-item>
              <el-form-item label="校区">
                <el-select v-model="form.campus_id" placeholder="请选择校区" clearable style="width:100%">
                  <el-option v-for="campus in campuses" :key="campus.id" :label="campus.name" :value="campus.id" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleSave" :loading="saving">保存修改</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-tab-pane>

        <!-- 修改密码 -->
        <el-tab-pane label="修改密码" name="password">
          <el-card shadow="hover" class="tab-card">
            <el-form :model="passwordForm" label-width="90px" class="settings-form">
              <el-form-item label="原密码">
                <el-input v-model="passwordForm.old_password" type="password" show-password placeholder="请输入原密码" />
              </el-form-item>
              <el-form-item label="新密码">
                <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="请输入新密码" />
              </el-form-item>
              <el-form-item label="确认密码">
                <el-input v-model="passwordForm.confirm_password" type="password" show-password placeholder="请再次输入新密码" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleChangePassword" :loading="changingPwd">修改密码</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-tab-pane>

        <!-- 我的评价 -->
        <el-tab-pane label="我的评价" name="reviews">
          <el-card shadow="hover" class="tab-card">
            <!-- 评分概览 -->
            <div class="review-overview">
              <div class="overview-left">
                <div class="avg-score">{{ avgRating }}</div>
                <el-rate :model-value="avgRating" disabled :colors="['#ff6b35','#ff6b35','#ff6b35']" size="large" />
                <div class="review-total">共 {{ reviewsTotal }} 条评价</div>
              </div>
              <div class="overview-right">
                <div v-for="star in [5,4,3,2,1]" :key="star" class="rating-bar-row">
                  <span class="bar-star">{{ star }}星</span>
                  <div class="bar-track">
                    <div class="bar-fill" :style="{ width: ratingPercent(star) + '%' }"></div>
                  </div>
                  <span class="bar-count">{{ ratingCount(star) }}</span>
                </div>
              </div>
            </div>

            <el-divider />

            <!-- 评价列表 -->
            <div class="review-list" v-loading="reviewsLoading">
              <div v-if="reviews.length === 0 && !reviewsLoading" class="no-reviews">
                <el-empty description="暂无评价" />
              </div>
              <div v-for="review in reviews" :key="review.id" class="review-item">
                <div class="review-item-header">
                  <el-avatar :size="36" class="reviewer-avatar">
                    {{ (review.reviewer_name || '?')[0] }}
                  </el-avatar>
                  <div class="reviewer-info">
                    <span class="reviewer-name">{{ review.reviewer_name || '匿名用户' }}</span>
                    <el-rate :model-value="review.rating" disabled :colors="['#ff6b35','#ff6b35','#ff6b35']" size="small" />
                  </div>
                  <span class="review-time">{{ formatDate(review.created_at) }}</span>
                </div>
                <div class="review-content">{{ review.content || '用户未留下评价内容' }}</div>
              </div>
              <!-- 分页 -->
              <div class="review-pagination" v-if="reviewsTotal > reviewPerPage">
                <el-pagination
                  v-model:current-page="reviewPage"
                  :page-size="reviewPerPage"
                  :total="reviewsTotal"
                  layout="prev, pager, next"
                  @current-change="fetchReviews"
                  background
                />
              </div>
            </div>
          </el-card>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue"
import { useUserStore } from "@/stores/user"
import { userApi, campusApi, goodsApi, orderApi } from "@/api"
import { ElMessage } from "element-plus"
import { User } from "@element-plus/icons-vue"

const userStore = useUserStore()
const pageLoading = ref(false)
const saving = ref(false)
const changingPwd = ref(false)
const campuses = ref([])
const activeTab = ref("settings")

const user = ref(userStore.userInfo)
const avatarInput = ref(null)

// 统计数据
const goodsCount = ref(0)
const completedCount = ref(0)
const goodReviewCount = ref(0)

// 信用评分（基于平均评价计算）
const creditScore = ref(5)

// 表单数据
const form = reactive({
  nickname: user.value?.nickname || "",
  phone: user.value?.phone || "",
  email: user.value?.email || "",
  campus_id: user.value?.campus_id || null,
})

const passwordForm = reactive({
  old_password: "",
  new_password: "",
  confirm_password: "",
})

// 评价相关
const reviews = ref([])
const reviewsTotal = ref(0)
const reviewPage = ref(1)
const reviewPerPage = 10
const reviewsLoading = ref(false)
const ratingDistribution = reactive({ 5: 0, 4: 0, 3: 0, 2: 0, 1: 0 })

// 平均评分
const avgRating = computed(() => {
  if (reviewsTotal.value === 0) return 0
  let sum = 0
  for (const [star, count] of Object.entries(ratingDistribution)) {
    sum += Number(star) * count
  }
  return Math.round((sum / reviewsTotal.value) * 10) / 10
})

// 评分分布百分比
function ratingPercent(star) {
  if (reviewsTotal.value === 0) return 0
  return Math.round((ratingDistribution[star] / reviewsTotal.value) * 100)
}

// 评分数量
function ratingCount(star) {
  return ratingDistribution[star] || 0
}

// 格式化日期
function formatDate(d) {
  if (!d) return ""
  return new Date(d).toLocaleDateString("zh-CN", { year: "numeric", month: "long", day: "numeric" })
}

// 触发头像上传
function triggerUpload() {
  avatarInput.value?.click()
}

// 头像更换
async function handleAvatarChange(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const formData = new FormData()
  formData.append("avatar", file)
  try {
    await userApi.updateProfile(formData, true)
    await userStore.fetchProfile()
    user.value = userStore.userInfo
    ElMessage.success("头像更新成功")
  } catch {
    // 错误已处理
  }
}

// 保存个人资料
async function handleSave() {
  saving.value = true
  try {
    await userApi.updateProfile(form)
    await userStore.fetchProfile()
    user.value = userStore.userInfo
    ElMessage.success("保存成功")
  } catch {
    // 错误已处理
  } finally {
    saving.value = false
  }
}

// 修改密码
async function handleChangePassword() {
  if (!passwordForm.old_password || !passwordForm.new_password) {
    ElMessage.warning("请填写完整")
    return
  }
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.warning("两次密码输入不一致")
    return
  }
  changingPwd.value = true
  try {
    await userApi.changePassword({ old_password: passwordForm.old_password, new_password: passwordForm.new_password })
    ElMessage.success("密码修改成功")
    passwordForm.old_password = ""
    passwordForm.new_password = ""
    passwordForm.confirm_password = ""
  } catch {
    // 错误已处理
  } finally {
    changingPwd.value = false
  }
}

// 获取评价列表
async function fetchReviews() {
  reviewsLoading.value = true
  try {
    const res = await userApi.getReviews({ page: reviewPage.value, per_page: reviewPerPage })
    const data = res.data
    reviews.value = data.items || []
    reviewsTotal.value = data.total || 0
    // 计算评分分布
    Object.keys(ratingDistribution).forEach(k => ratingDistribution[k] = 0)
    reviews.value.forEach(r => {
      const star = Math.min(5, Math.max(1, Math.round(r.rating)))
      ratingDistribution[star]++
    })
    // 更新信用评分
    if (reviewsTotal.value > 0) {
      let sum = 0
      reviews.value.forEach(r => sum += r.rating)
      creditScore.value = Math.round((sum / reviews.value.length) * 2) / 2
    }
  } catch {
    // 静默处理
  } finally {
    reviewsLoading.value = false
  }
}

onMounted(async () => {
  pageLoading.value = true
  try {
    // 获取最新用户信息
    await userStore.fetchProfile()
    user.value = userStore.userInfo
    form.nickname = user.value?.nickname || ""
    form.phone = user.value?.phone || ""
    form.email = user.value?.email || ""
    form.campus_id = user.value?.campus_id || null

    // 并行获取校区、统计数据、评价
    const [campusRes, goodsRes, orderRes, reviewRes] = await Promise.allSettled([
      campusApi.getList(),
      goodsApi.getList({ seller_id: user.value?.id, per_page: 1 }),
      orderApi.getList({ role: "seller", status: "completed", per_page: 1 }),
      userApi.getReviews({ page: 1, per_page: reviewPerPage }),
    ])

    // 校区列表
    if (campusRes.status === "fulfilled") campuses.value = campusRes.value.data

    // 发布商品数
    if (goodsRes.status === "fulfilled") goodsCount.value = goodsRes.value.data?.total || 0

    // 完成交易数
    if (orderRes.status === "fulfilled") completedCount.value = orderRes.value.data?.total || 0

    // 评价数据
    if (reviewRes.status === "fulfilled") {
      const data = reviewRes.value.data
      reviews.value = data.items || []
      reviewsTotal.value = data.total || 0
      // 计算评分分布和好评数
      Object.keys(ratingDistribution).forEach(k => ratingDistribution[k] = 0)
      let goodCount = 0
      reviews.value.forEach(r => {
        const star = Math.min(5, Math.max(1, Math.round(r.rating)))
        ratingDistribution[star]++
        if (r.rating >= 4) goodCount++
      })
      goodReviewCount.value = goodCount
      // 信用评分
      if (reviewsTotal.value > 0) {
        let sum = 0
        reviews.value.forEach(r => sum += r.rating)
        creditScore.value = Math.round((sum / reviews.value.length) * 2) / 2
      }
    }
  } catch {
    // 静默处理
  } finally {
    pageLoading.value = false
  }
})
</script>

<style scoped>
.profile-page {
  max-width: 820px;
  margin: 0 auto;
}

/* ========== 顶部个人信息卡片 ========== */
.profile-header {
  position: relative;
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(255, 107, 53, 0.1);
  margin-bottom: 24px;
}

.header-bg {
  height: 140px;
  background: linear-gradient(135deg, #ff6b35 0%, #ff8f5e 50%, #ffba8c 100%);
  position: relative;
}

.header-bg::after {
  content: "";
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 40px;
  background: linear-gradient(to top, #fff, transparent);
}

.header-content {
  display: flex;
  align-items: flex-end;
  gap: 24px;
  padding: 0 32px;
  margin-top: -52px;
  position: relative;
  z-index: 1;
}

.avatar-wrap {
  position: relative;
  cursor: pointer;
  flex-shrink: 0;
}

.user-avatar {
  border: 4px solid #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
  background: linear-gradient(135deg, #fff5f0, #ffe8d6);
}

.avatar-edit-hint {
  position: absolute;
  bottom: 2px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 10px;
  opacity: 0;
  transition: opacity 0.2s;
  white-space: nowrap;
}

.avatar-wrap:hover .avatar-edit-hint {
  opacity: 1;
}

.user-meta {
  padding-bottom: 4px;
  flex: 1;
  min-width: 0;
}

.name-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.nickname {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.campus-tag {
  background: linear-gradient(135deg, #fff5f0, #ffe8d6) !important;
  color: #ff6b35 !important;
  border-color: #ffd1a9 !important;
  font-weight: 600;
}

.username-row {
  font-size: 13px;
  color: #999;
  margin-bottom: 8px;
}

.credit-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.credit-label {
  font-size: 13px;
  color: #888;
}

.credit-text {
  font-size: 13px;
  color: #ff6b35;
  font-weight: 600;
}

.join-time {
  font-size: 12px;
  color: #bbb;
}

/* 统计数据栏 */
.stats-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px 32px 24px;
  gap: 0;
}

.stat-item {
  flex: 1;
  text-align: center;
}

.stat-num {
  display: block;
  font-size: 26px;
  font-weight: 800;
  color: #ff6b35;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.stat-divider {
  width: 1px;
  height: 32px;
  background: #f0f0f0;
}

/* ========== Tab 主体区域 ========== */
.profile-body {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  padding: 8px 24px 24px;
}

/* Element Plus Tabs 样式覆盖 */
.profile-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background: #f0f0f0;
}

.profile-tabs :deep(.el-tabs__item) {
  font-size: 15px;
  font-weight: 600;
  color: #888;
  padding: 0 24px;
}

.profile-tabs :deep(.el-tabs__item.is-active) {
  color: #ff6b35;
}

.profile-tabs :deep(.el-tabs__active-bar) {
  background-color: #ff6b35;
  height: 3px;
  border-radius: 2px;
}

.profile-tabs :deep(.el-tabs__item:hover) {
  color: #ff8f5e;
}

.tab-card {
  border: none;
  box-shadow: none;
}

.tab-card :deep(.el-card__body) {
  padding: 16px 8px;
}

.settings-form {
  max-width: 480px;
}

.settings-form :deep(.el-button--primary) {
  background: #ff6b35;
  border-color: #ff6b35;
}

.settings-form :deep(.el-button--primary:hover) {
  background: #e55a2b;
  border-color: #e55a2b;
}

/* ========== 评价概览 ========== */
.review-overview {
  display: flex;
  gap: 32px;
  align-items: flex-start;
  padding: 8px 0;
}

.overview-left {
  text-align: center;
  min-width: 120px;
  flex-shrink: 0;
}

.avg-score {
  font-size: 42px;
  font-weight: 800;
  color: #ff6b35;
  line-height: 1.1;
}

.review-total {
  font-size: 12px;
  color: #bbb;
  margin-top: 4px;
}

.overview-right {
  flex: 1;
  min-width: 0;
}

.rating-bar-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.bar-star {
  font-size: 12px;
  color: #999;
  width: 28px;
  text-align: right;
  flex-shrink: 0;
}

.bar-track {
  flex: 1;
  height: 8px;
  background: #f5f5f5;
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #ff6b35, #ff8f5e);
  border-radius: 4px;
  transition: width 0.4s ease;
}

.bar-count {
  font-size: 12px;
  color: #bbb;
  width: 20px;
  text-align: left;
  flex-shrink: 0;
}

/* ========== 评价列表 ========== */
.review-list {
  min-height: 100px;
}

.no-reviews {
  padding: 20px 0;
}

.review-item {
  padding: 16px 0;
  border-bottom: 1px solid #f5f5f5;
}

.review-item:last-child {
  border-bottom: none;
}

.review-item-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.reviewer-avatar {
  background: linear-gradient(135deg, #fff5f0, #ffe8d6);
  color: #ff6b35;
  font-weight: 700;
  flex-shrink: 0;
}

.reviewer-info {
  flex: 1;
  min-width: 0;
}

.reviewer-name {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 2px;
}

.review-time {
  font-size: 12px;
  color: #ccc;
  flex-shrink: 0;
}

.review-content {
  font-size: 14px;
  color: #555;
  line-height: 1.7;
  padding-left: 48px;
}

.review-pagination {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}

.review-pagination :deep(.el-pagination.is-background .el-pager li.is-active) {
  background-color: #ff6b35;
}

/* ========== 响应式 ========== */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 0 20px;
  }

  .name-row {
    justify-content: center;
  }

  .credit-row {
    justify-content: center;
  }

  .review-overview {
    flex-direction: column;
    align-items: center;
  }

  .overview-right {
    width: 100%;
  }

  .review-content {
    padding-left: 0;
  }

  .profile-body {
    padding: 8px 12px 16px;
  }

  .settings-form {
    max-width: 100%;
  }
}
</style>
