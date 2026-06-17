<template>
  <div class="goods-detail" v-loading="loading">
    <template v-if="goods">
      <div class="detail-grid">
        <div class="detail-imgs">
          <el-carousel v-if="goods.images?.length" height="420px" indicator-position="outside">
            <el-carousel-item v-for="img in goods.images" :key="img.id">
              <el-image :src="img.image_url" fit="contain" class="main-img" />
            </el-carousel-item>
          </el-carousel>
          <div v-else class="no-img">
            <el-icon :size="60"><Picture /></el-icon>
          </div>
        </div>

        <div class="detail-info">
          <div class="tag-row">
            <span v-if="goods.category_name" class="category-tag">{{ goods.category_name }}</span>
            <span class="condition-tag" :class="goods.condition">{{ conditionLabel }}</span>
          </div>
          <h1 class="detail-title">{{ goods.title }}</h1>
          <div class="price-row">
            <em>¥{{ goods.price }}</em>
            <span v-if="goods.original_price" class="orig">原价 ¥{{ goods.original_price }}</span>
            <span v-if="goods.original_price > 0" class="discount">
              省{{ Math.round((1 - goods.price / goods.original_price) * 100) }}%
            </span>
          </div>

          <div class="info-list">
            <div class="info-item"><span class="label">卖家</span><span class="seller-link" @click="showSellerProfile">{{ goods.seller_name }}</span></div>
            <div class="info-item"><span class="label">校区</span><span>{{ goods.campus_name || '未选择' }}</span></div>
            <div class="info-item"><span class="label">联系</span><span class="contact-hint">{{ contactTypeLabel }}（下单后可申请交换）</span></div>
            <div class="info-item"><span class="label">浏览</span><span>{{ goods.view_count }}人看过</span></div>
            <div class="info-item"><span class="label">发布</span><span>{{ formatDate(goods.created_at) }}</span></div>
          </div>

          <div class="action-row">
            <el-button type="primary" size="large" @click="handleBuy" :disabled="goods.status !== 'on_sale'" class="buy-btn">
              {{ goods.status === 'on_sale' ? '我想要' : '已售出' }}
            </el-button>
            <el-button size="large" @click="handleFavorite">
              {{ goods.is_favorited ? '已收藏' : '收藏' }}
            </el-button>
          </div>

          <p class="trust-hint">
            <el-icon><CircleCheck /></el-icon> 买二手，上校校，校内当面验货更靠谱
          </p>
        </div>
      </div>

      <div class="detail-desc">
        <h3>宝贝描述</h3>
        <p>{{ goods.description || '卖家很懒，没有写描述~' }}</p>
      </div>
    </template>

    <!-- 下单确认弹窗 -->
    <el-dialog v-model="buyDialogVisible" title="确认下单" width="460px" class="buy-dialog" :close-on-click-modal="false">
      <div class="buy-summary">
        <div class="buy-goods-row">
          <div class="buy-goods-img">
            <img v-if="goods?.images?.length" :src="goods.images[0].image_url" alt="商品图片" />
            <div v-else class="img-placeholder-sm"><el-icon :size="24"><Picture /></el-icon></div>
          </div>
          <div class="buy-goods-info">
            <div class="buy-goods-title">{{ goods?.title }}</div>
            <div class="buy-goods-price">¥{{ goods?.price }}</div>
          </div>
        </div>

        <div class="buy-info-grid">
          <div class="buy-info-item"><span class="label">卖家</span><span>{{ goods?.seller_name }}</span></div>
          <div class="buy-info-item"><span class="label">校区</span><span>{{ goods?.campus_name || '未选择' }}</span></div>
          <div class="buy-info-item"><span class="label">联系</span><span>{{ contactTypeLabel }}</span></div>
        </div>

        <el-input
          v-model="buyerNote"
          type="textarea"
          :rows="2"
          placeholder="给卖家留言（选填，如：什么时候方便面交？）"
          maxlength="200"
          show-word-limit
        />
      </div>

      <template #footer>
        <el-button @click="buyDialogVisible = false">再想想</el-button>
        <el-button type="warning" :loading="buyLoading" @click="confirmBuy('contact')">
          先交换联系方式
        </el-button>
        <el-button type="primary" :loading="buyLoading" @click="confirmBuy('pay')">
          直接付款
        </el-button>
      </template>
    </el-dialog>

    <!-- 支付弹窗 -->
    <el-dialog
      v-model="payDialogVisible"
      title="收银台"
      width="440px"
      class="pay-dialog"
      :close-on-click-modal="false"
      @close="handlePayDialogClose"
    >
      <!-- 支付方式选择 -->
      <div v-if="payStep === 'select'" class="pay-select">
        <div class="pay-amount-row">
          <span class="pay-amount-label">支付金额</span>
          <span class="pay-amount-value">¥{{ payAmount }}</span>
        </div>
        <div class="pay-goods-name">{{ payGoodsTitle }}</div>
        <div class="pay-method-list">
          <div
            :class="['pay-method-item', { active: selectedPayMethod === 'wechat' }]"
            @click="selectedPayMethod = 'wechat'"
          >
            <svg class="pay-method-icon" viewBox="0 0 48 48" fill="none">
              <rect width="48" height="48" rx="8" fill="#07C160"/>
              <path d="M17.5 20.5a2 2 0 110-4 2 2 0 010 4zm8 0a2 2 0 110-4 2 2 0 010 4z" fill="#fff"/>
              <path d="M15 26c0-4.4 4.5-8 10-8s10 3.6 10 8-4.5 8-10 8c-1.2 0-2.3-.2-3.4-.5L17 35l1.2-2.8C16 30.8 15 28.5 15 26z" fill="#fff"/>
              <circle cx="20" cy="26" r="1.5" fill="#07C160"/>
              <circle cx="28" cy="26" r="1.5" fill="#07C160"/>
            </svg>
            <span class="pay-method-name">微信支付</span>
            <span class="pay-method-check" v-if="selectedPayMethod === 'wechat'">✓</span>
          </div>
          <div
            :class="['pay-method-item', { active: selectedPayMethod === 'alipay' }]"
            @click="selectedPayMethod = 'alipay'"
          >
            <svg class="pay-method-icon" viewBox="0 0 48 48" fill="none">
              <rect width="48" height="48" rx="8" fill="#1677FF"/>
              <path d="M34 22c-2.5-1-5.5-2-8.5-2.5 1.5-2.5 2.5-5.5 3-8.5h-6v-2h7v-2h-7V5h-3v4.5h-7v2h7v2h-6c.5 3 1.5 6 3 8.5-3 .5-6 1.5-8.5 2.5l1 2.5c3-1.5 6-2.5 9-3 1.5 2 3.5 3.5 6 4.5l1.5-2.5c-2-1-4-2.5-5.5-4.5 3 .5 6 1.5 9 3l1-2.5z" fill="#fff"/>
              <path d="M16 33h16v2.5H16V33z" fill="#fff"/>
            </svg>
            <span class="pay-method-name">支付宝</span>
            <span class="pay-method-check" v-if="selectedPayMethod === 'alipay'">✓</span>
          </div>
        </div>
        <el-button type="primary" class="pay-confirm-btn" @click="handleCreatePayment" :loading="payLoading">
          确认支付 ¥{{ payAmount }}
        </el-button>
      </div>

      <!-- 扫码支付 -->
      <div v-if="payStep === 'qrcode'" class="pay-qrcode">
        <div class="qrcode-header">
          <svg v-if="selectedPayMethod === 'wechat'" class="qrcode-pay-icon" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="8" fill="#07C160"/>
            <path d="M17.5 20.5a2 2 0 110-4 2 2 0 010 4zm8 0a2 2 0 110-4 2 2 0 010 4z" fill="#fff"/>
            <path d="M15 26c0-4.4 4.5-8 10-8s10 3.6 10 8-4.5 8-10 8c-1.2 0-2.3-.2-3.4-.5L17 35l1.2-2.8C16 30.8 15 28.5 15 26z" fill="#fff"/>
          </svg>
          <svg v-else class="qrcode-pay-icon" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="8" fill="#1677FF"/>
            <path d="M34 22c-2.5-1-5.5-2-8.5-2.5 1.5-2.5 2.5-5.5 3-8.5h-6v-2h7v-2h-7V5h-3v4.5h-7v2h7v2h-6c.5 3 1.5 6 3 8.5-3 .5-6 1.5-8.5 2.5l1 2.5c3-1.5 6-2.5 9-3 1.5 2 3.5 3.5 6 4.5l1.5-2.5c-2-1-4-2.5-5.5-4.5 3 .5 6 1.5 9 3l1-2.5z" fill="#fff"/>
          </svg>
          <span class="qrcode-pay-name">{{ paymentInfo?.pay_name }}</span>
        </div>
        <div class="qrcode-amount">¥{{ payAmount }}</div>
        <div class="qrcode-box">
          <canvas ref="qrcodeCanvas" width="200" height="200"></canvas>
        </div>
        <div class="qrcode-tip">请使用{{ paymentInfo?.pay_name }}扫描二维码完成支付</div>
        <div class="qrcode-scan-tip">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M1 4V1h3M20 1h3v3M1 20v3h3M20 23h3v-3"/>
          </svg>
          <span>模拟扫码：点击下方按钮模拟支付成功</span>
        </div>
        <el-button type="primary" class="pay-confirm-btn" @click="handleConfirmPayment" :loading="payLoading">
          模拟支付成功
        </el-button>
      </div>

      <!-- 支付成功 -->
      <div v-if="payStep === 'success'" class="pay-success">
        <div class="success-icon">
          <svg viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="32" r="30" fill="#52c41a"/>
            <path d="M20 32l8 8 16-16" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="success-text">支付成功</div>
        <div class="success-amount">¥{{ payAmount }}</div>
        <el-button type="primary" class="pay-confirm-btn" @click="payDialogVisible = false; router.push('/user/orders')">
          查看订单
        </el-button>
      </div>
    </el-dialog>

    <!-- 卖家信息弹窗 -->
    <el-dialog v-model="sellerDialogVisible" title="卖家信息" width="480px" class="seller-dialog">
      <div v-loading="sellerLoading" class="seller-profile">
        <template v-if="sellerInfo">
          <div class="seller-header">
            <el-avatar :size="64" :src="sellerInfo.avatar || undefined">
              {{ sellerInfo.nickname?.charAt(0) }}
            </el-avatar>
            <div class="seller-meta">
              <div class="seller-name">{{ sellerInfo.nickname }}</div>
              <div class="seller-campus">{{ sellerInfo.campus_name || '未选择校区' }}</div>
              <div class="seller-stats">
                <span>在售 <em>{{ sellerInfo.on_sale_count }}</em></span>
                <span>评价 <em>{{ sellerInfo.review_count }}</em></span>
                <span>评分 <em>{{ sellerInfo.avg_rating || '暂无' }}</em></span>
              </div>
            </div>
          </div>

          <div class="seller-join">注册时间：{{ formatDate(sellerInfo.created_at) }}</div>

          <div class="seller-reviews" v-if="sellerInfo.reviews?.length">
            <h4>收到评价（{{ sellerInfo.review_count }}条）</h4>
            <div class="review-list">
              <div v-for="r in sellerInfo.reviews" :key="r.id" class="review-item">
                <div class="review-top">
                  <span class="reviewer-name">{{ r.reviewer_name }}</span>
                  <el-rate :model-value="r.rating" disabled size="small" />
                </div>
                <div class="review-content" v-if="r.content">{{ r.content }}</div>
                <div class="review-date">{{ formatDate(r.created_at) }}</div>
              </div>
            </div>
          </div>
          <div v-else class="no-reviews">暂无评价</div>
        </template>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from "vue"
import { useRoute, useRouter } from "vue-router"
import { goodsApi, orderApi, userApi } from "@/api"
import { useUserStore } from "@/stores/user"
import { ElMessage } from "element-plus"
import { Picture, CircleCheck } from "@element-plus/icons-vue"

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const loading = ref(true)
const goods = ref(null)

// 下单弹窗相关
const buyDialogVisible = ref(false)
const buyLoading = ref(false)
const buyerNote = ref("")

// 支付弹窗相关
const payDialogVisible = ref(false)
const payStep = ref("select") // select -> qrcode -> success
const payLoading = ref(false)
const selectedPayMethod = ref("wechat")
const payAmount = ref("0")
const payGoodsTitle = ref("")
const paymentInfo = ref(null)
const payOrderId = ref(null)
const qrcodeCanvas = ref(null)

// 卖家信息弹窗
const sellerDialogVisible = ref(false)
const sellerLoading = ref(false)
const sellerInfo = ref(null)

const conditionMap = {
  new: "全新", almost_new: "几乎全新",
  lightly_used: "轻微使用", well_used: "明显使用",
}
const contactTypeMap = { phone: "手机号", wechat: "微信", qq: "QQ" }
const conditionLabel = computed(() => conditionMap[goods.value?.condition] || "")
const contactTypeLabel = computed(() => contactTypeMap[goods.value?.contact_type] || "手机号")

function formatDate(d) { return d ? new Date(d).toLocaleDateString("zh-CN") : "" }

async function fetchDetail() {
  loading.value = true
  try {
    const res = await goodsApi.getDetail(route.params.id)
    goods.value = res.data
  } catch (e) { ElMessage.error("商品不存在") } finally { loading.value = false }
}

function handleBuy() {
  if (!userStore.isLoggedIn) {
    router.push({ name: "Login", query: { redirect: route.fullPath } }); return
  }
  buyerNote.value = ""
  buyDialogVisible.value = true
}

async function confirmBuy(action = "pay") {
  buyLoading.value = true
  try {
    const res = await orderApi.create({
      goods_id: goods.value.id,
      buyer_note: buyerNote.value,
    })
    buyDialogVisible.value = false

    if (action === "pay") {
      // 直接付款：弹出支付窗口
      payOrderId.value = res.data.id
      payAmount.value = res.data.price
      payGoodsTitle.value = goods.value.title
      payStep.value = "select"
      selectedPayMethod.value = "wechat"
      paymentInfo.value = null
      payDialogVisible.value = true
    } else {
      // 先交换联系方式：自动申请交换
      try {
        await orderApi.requestContact(res.data.id)
        ElMessage.success("下单成功！已向卖家发送联系方式交换申请")
      } catch (e) {
        ElMessage.success("下单成功！可在订单中申请交换联系方式")
      }
      router.push("/user/orders")
    }
  } catch (e) {
    // http 拦截器已处理
  } finally {
    buyLoading.value = false
  }
}

// ========== 支付相关 ==========
function handlePayDialogClose() {
  payStep.value = "select"
}

async function handleCreatePayment() {
  payLoading.value = true
  try {
    const res = await orderApi.createPayment(payOrderId.value, {
      pay_method: selectedPayMethod.value,
    })
    paymentInfo.value = res.data
    payStep.value = "qrcode"
    await nextTick()
    drawQRCode(res.data.qr_url)
  } catch (e) {
    ElMessage.error("创建支付失败")
  } finally {
    payLoading.value = false
  }
}

function drawQRCode(url) {
  const canvas = qrcodeCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext("2d")
  const size = 200
  const moduleCount = 25
  const moduleSize = size / moduleCount

  ctx.clearRect(0, 0, size, size)
  ctx.fillStyle = "#fff"
  ctx.fillRect(0, 0, size, size)

  let seed = 0
  for (let i = 0; i < url.length; i++) {
    seed = ((seed << 5) - seed + url.charCodeAt(i)) | 0
  }
  function pseudoRandom() {
    seed = (seed * 16807 + 0) % 2147483647
    return (seed & 1) === 0
  }

  const isWechat = selectedPayMethod.value === "wechat"
  const darkColor = isWechat ? "#07C160" : "#1677FF"

  function drawFinderPattern(x, y) {
    ctx.fillStyle = darkColor
    ctx.fillRect(x * moduleSize, y * moduleSize, 7 * moduleSize, 7 * moduleSize)
    ctx.fillStyle = "#fff"
    ctx.fillRect((x + 1) * moduleSize, (y + 1) * moduleSize, 5 * moduleSize, 5 * moduleSize)
    ctx.fillStyle = darkColor
    ctx.fillRect((x + 2) * moduleSize, (y + 2) * moduleSize, 3 * moduleSize, 3 * moduleSize)
  }

  drawFinderPattern(0, 0)
  drawFinderPattern(moduleCount - 7, 0)
  drawFinderPattern(0, moduleCount - 7)

  ctx.fillStyle = darkColor
  for (let row = 0; row < moduleCount; row++) {
    for (let col = 0; col < moduleCount; col++) {
      if ((row < 8 && col < 8) || (row < 8 && col >= moduleCount - 8) || (row >= moduleCount - 8 && col < 8)) continue
      if (pseudoRandom()) {
        ctx.fillRect(col * moduleSize, row * moduleSize, moduleSize, moduleSize)
      }
    }
  }

  const centerX = size / 2
  const centerY = size / 2
  const logoSize = 36
  ctx.fillStyle = "#fff"
  ctx.beginPath()
  ctx.roundRect(centerX - logoSize / 2 - 4, centerY - logoSize / 2 - 4, logoSize + 8, logoSize + 8, 6)
  ctx.fill()
  ctx.fillStyle = darkColor
  ctx.beginPath()
  ctx.roundRect(centerX - logoSize / 2, centerY - logoSize / 2, logoSize, logoSize, 4)
  ctx.fill()
  ctx.fillStyle = "#fff"
  ctx.font = "bold 12px sans-serif"
  ctx.textAlign = "center"
  ctx.textBaseline = "middle"
  ctx.fillText(isWechat ? "微信" : "支付宝", centerX, centerY)
}

async function handleConfirmPayment() {
  payLoading.value = true
  try {
    await orderApi.confirmPayment(payOrderId.value, {
      payment_no: paymentInfo.value.payment_no,
    })
    payStep.value = "success"
    ElMessage.success("支付成功")
  } catch (e) {
    ElMessage.error("支付失败，请重试")
  } finally {
    payLoading.value = false
  }
}

async function handleFavorite() {
  if (!userStore.isLoggedIn) {
    router.push({ name: "Login", query: { redirect: route.fullPath } }); return
  }
  try {
    const res = await goodsApi.toggleFavorite(goods.value.id)
    goods.value.is_favorited = res.data.is_favorited
    ElMessage.success(res.data.is_favorited ? "已收藏" : "取消收藏")
  } catch (e) { /* 已处理 */ }
}

async function showSellerProfile() {
  if (!goods.value?.seller_id) return
  sellerDialogVisible.value = true
  sellerLoading.value = true
  try {
    const res = await userApi.getPublicProfile(goods.value.seller_id)
    sellerInfo.value = res.data
  } catch (e) {
    ElMessage.error("获取卖家信息失败")
  } finally {
    sellerLoading.value = false
  }
}

onMounted(fetchDetail)
</script>

<style scoped>
.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  margin-bottom: 24px;
}

.detail-imgs {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
}

.main-img { width: 100%; height: 420px; }

.no-img {
  display: flex; align-items: center; justify-content: center;
  height: 420px; background: #f8f8f8; color: #ccc;
}

.detail-info {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
}

.condition-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  color: #fff;
}

.condition-tag.new { background: #52c41a; }
.condition-tag.almost_new { background: #1890ff; }
.condition-tag.lightly_used { background: #faad14; color: #333; }
.condition-tag.well_used { background: #999; }

.tag-row {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.category-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
  background: #fff5f0;
  color: #ff6b35;
  border: 1px solid #ffd1a9;
}

.detail-title {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 16px;
  line-height: 1.4;
}

.price-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 20px;
}

.price-row em {
  font-style: normal;
  color: #ff4d4f;
  font-size: 30px;
  font-weight: 800;
}

.price-row .orig {
  color: #bbb;
  text-decoration: line-through;
  font-size: 14px;
}

.price-row .discount {
  background: #fff1f0;
  color: #ff4d4f;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
}

.info-list {
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  padding: 8px 0;
  border-bottom: 1px solid #f5f5f5;
  font-size: 14px;
}

.info-item .label {
  width: 60px;
  color: #999;
  flex-shrink: 0;
}

.contact-hint {
  color: #ff6b35;
  font-size: 13px;
}

.action-row {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.buy-btn {
  min-width: 160px;
}

.trust-hint {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #ff6b35;
}

.detail-desc {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
}

.detail-desc h3 {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 12px;
  color: #1a1a1a;
}

.detail-desc p {
  font-size: 14px;
  line-height: 1.8;
  color: #666;
  white-space: pre-wrap;
}

@media (max-width: 768px) {
  .detail-grid { grid-template-columns: 1fr; }
}

.goods-detail {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px 16px;
}

/* 下单弹窗 */
.buy-summary {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.buy-goods-row {
  display: flex;
  gap: 14px;
  padding: 14px;
  background: #fafafa;
  border-radius: 10px;
}

.buy-goods-img {
  width: 72px;
  height: 72px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  background: #f0f0f0;
}

.buy-goods-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.img-placeholder-sm {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
}

.buy-goods-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.buy-goods-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.buy-goods-price {
  font-size: 20px;
  font-weight: 800;
  color: #ff4d4f;
  margin-top: 4px;
}

.buy-info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 12px;
}

.buy-info-item {
  font-size: 13px;
  color: #666;
}

.buy-info-item .label {
  color: #999;
  margin-right: 4px;
}

.buy-tips {
  background: #fff8f3;
  border-radius: 8px;
  padding: 12px 14px;
}

.buy-tips p {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #ff6b35;
  margin: 0;
  line-height: 1.8;
}

/* ========== 支付弹窗 ========== */
.pay-dialog :deep(.el-dialog__header) {
  text-align: center;
  font-weight: 700;
}

.pay-dialog :deep(.el-dialog__body) {
  padding: 20px 30px 30px;
}

.pay-select,
.pay-qrcode,
.pay-success {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.pay-amount-row {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 4px;
}

.pay-amount-label {
  font-size: 14px;
  color: #999;
}

.pay-amount-value {
  font-size: 32px;
  font-weight: 700;
  color: #ff6b35;
}

.pay-goods-name {
  font-size: 13px;
  color: #999;
  margin-bottom: 20px;
}

.pay-method-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.pay-method-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.pay-method-item:hover {
  border-color: #ff9a5c;
}

.pay-method-item.active {
  border-color: #ff6b35;
  background: #fff8f5;
}

.pay-method-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  flex-shrink: 0;
}

.pay-method-name {
  flex: 1;
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.pay-method-check {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #ff6b35;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
}

.pay-confirm-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 22px;
  background: #ff6b35 !important;
  border-color: #ff6b35 !important;
}

.pay-confirm-btn:hover {
  background: #e85d2b !important;
  border-color: #e85d2b !important;
}

.qrcode-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.qrcode-pay-icon {
  width: 32px;
  height: 32px;
  border-radius: 6px;
}

.qrcode-pay-name {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.qrcode-amount {
  font-size: 28px;
  font-weight: 700;
  color: #ff6b35;
  margin-bottom: 16px;
}

.qrcode-box {
  width: 200px;
  height: 200px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 12px;
}

.qrcode-box canvas {
  width: 100%;
  height: 100%;
}

.qrcode-tip {
  font-size: 13px;
  color: #666;
  margin-bottom: 12px;
}

.qrcode-scan-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #ff6b35;
  background: #fff8f5;
  padding: 8px 14px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.success-icon {
  margin-bottom: 12px;
}

.success-icon svg {
  width: 64px;
  height: 64px;
}

.success-text {
  font-size: 20px;
  font-weight: 700;
  color: #52c41a;
  margin-bottom: 4px;
}

.success-amount {
  font-size: 24px;
  font-weight: 700;
  color: #ff6b35;
  margin-bottom: 24px;
}

/* 卖家链接 */
.seller-link {
  color: #ff6b35;
  cursor: pointer;
  font-weight: 600;
}
.seller-link:hover {
  text-decoration: underline;
}

/* 卖家信息弹窗 */
.seller-dialog :deep(.el-dialog__header) {
  font-weight: 700;
}
.seller-profile {
  min-height: 120px;
}
.seller-header {
  display: flex;
  gap: 16px;
  align-items: center;
  margin-bottom: 16px;
}
.seller-meta {
  flex: 1;
}
.seller-name {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 4px;
}
.seller-campus {
  font-size: 13px;
  color: #999;
  margin-bottom: 8px;
}
.seller-stats {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #666;
}
.seller-stats em {
  font-style: normal;
  font-weight: 700;
  color: #ff6b35;
}
.seller-join {
  font-size: 12px;
  color: #bbb;
  margin-bottom: 16px;
}
.seller-reviews h4 {
  font-size: 14px;
  font-weight: 700;
  color: #333;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}
.review-item {
  padding: 10px 0;
  border-bottom: 1px solid #f8f8f8;
}
.review-top {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}
.reviewer-name {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}
.review-content {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  margin-bottom: 4px;
}
.review-date {
  font-size: 12px;
  color: #ccc;
}
.no-reviews {
  text-align: center;
  color: #ccc;
  padding: 30px 0;
  font-size: 14px;
}
</style>
