<template>
  <div class="home">
    <!-- 动态背景装饰 -->
    <div class="home-bg-decor">
      <div class="bg-orb bg-orb-1"></div>
      <div class="bg-orb bg-orb-2"></div>
      <div class="bg-orb bg-orb-3"></div>
      <div class="bg-shape bg-shape-1"></div>
      <div class="bg-shape bg-shape-2"></div>
    </div>

    <!-- Hero Banner -->
    <section class="hero">
      <div class="hero-bg"></div>
      <div class="hero-content">
        <div class="hero-left">
          <div class="hero-badge">校园二手交易平台</div>
          <div class="hero-title-wrap" ref="heroTitle">
            <h1 class="hero-title">好物不必全新</h1>
            <h1 class="hero-title">省钱才是真香</h1>
          </div>
          <p ref="heroDesc" class="hero-desc">
            学长学姐的宝藏闲置，等你来捡漏！教材数码、生活好物，校内交易当面验货，靠谱又省心
          </p>
          <div ref="heroBtns" class="hero-btns">
            <el-button type="primary" size="large" round @click="$router.push('/goods')">
              去捡漏
            </el-button>
            <el-button size="large" round @click="$router.push('/goods/publish')">
              发闲置
            </el-button>
          </div>
          <div class="hero-trust">
            <span class="trust-item">
              <el-icon><CircleCheck /></el-icon>校内认证
            </span>
            <span class="trust-item">
              <el-icon><CircleCheck /></el-icon>当面验货
            </span>
            <span class="trust-item">
              <el-icon><CircleCheck /></el-icon>交易保障
            </span>
          </div>
        </div>
        <div class="hero-right">
          <div class="hero-pics">
            <img
              v-for="(img, i) in heroSrcList"
              :key="img"
              :src="img"
              :class="['hero-pic', { 'hero-pic-active': i === picIndex % 3, 'hero-pic-prev': i === (picIndex + 2) % 3, 'hero-pic-next': i === (picIndex + 1) % 3 }]"
              alt="校园二手交易"
            />
          </div>
        </div>
      </div>
    </section>

    <!-- 数据统计 -->
    <section ref="statsSection" class="stats-row">
      <div class="stats-inner">
        <div class="stat" v-for="s in stats" :key="s.label">
          <div class="stat-icon"><HomeIcon :name="s.icon" :size="28" color="#ff6b35" /></div>
          <span class="stat-num">{{ s.display }}</span>
          <span class="stat-label">{{ s.label }}</span>
        </div>
      </div>
    </section>

    <!-- 分类入口 -->
    <section ref="catSection" class="section cat-section">
      <div class="section-inner">
        <div class="section-head">
          <h2>分个类，更好找</h2>
          <router-link to="/goods" class="see-all">查看全部 &rarr;</router-link>
        </div>
        <div class="cat-grid">
          <div
            v-for="cat in categories"
            :key="cat.id"
            class="cat-item"
            @click="$router.push({ path: '/goods', query: { category_id: cat.id } })"
          >
            <div class="cat-icon"><HomeIcon :name="cat.icon" :size="36" /></div>
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-count">{{ cat.count }}件</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 最新上架 -->
    <section class="section">
      <div class="section-inner">
        <div class="section-head">
          <h2><HomeIcon name="fire" :size="22" />刚上架的宝贝</h2>
          <router-link to="/goods" class="see-all">更多 &rarr;</router-link>
        </div>
        <div class="goods-grid" ref="newGoodsGrid">
          <GoodsCard
            v-for="item in newGoods"
            :key="item.id"
            :goods="item"
            class="goods-item"
          />
        </div>
        <el-empty v-if="!loading && newGoods.length === 0" description="暂无商品" />
      </div>
    </section>

    <!-- AI智能推荐（登录用户可见） -->
    <section v-if="isLoggedIn" class="section recommend-section">
      <div class="section-inner">
        <div class="section-head">
          <h2>
            <svg class="ai-icon" viewBox="0 0 24 24" fill="none" width="22" height="22">
              <path d="M12 2L14.5 8.5L21 9.5L16.5 14L17.5 21L12 17.5L6.5 21L7.5 14L3 9.5L9.5 8.5L12 2Z" fill="#ff6b35" stroke="#ff6b35" stroke-width="0.5"/>
              <circle cx="12" cy="11" r="2" fill="#fff"/>
              <path d="M10 11h4M12 9v4" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>
            </svg>
            猜你喜欢
            <span class="ai-badge">AI推荐</span>
          </h2>
          <span class="recommend-tip" @click="fetchRecommend">
            <el-icon :class="{ 'is-loading': recommendLoading }"><Refresh /></el-icon>
            换一批
          </span>
        </div>
        <div class="goods-grid" ref="recommendGrid">
          <GoodsCard
            v-for="item in recommendGoods"
            :key="item.id"
            :goods="item"
            class="goods-item"
          />
        </div>
        <div v-if="recommendLoading" class="recommend-loading">
          <el-icon class="is-loading" :size="24"><Loading /></el-icon>
          <span>AI正在分析你的喜好...</span>
        </div>
        <el-empty v-if="!recommendLoading && recommendGoods.length === 0" description="浏览更多商品，AI将为你精准推荐" />
      </div>
    </section>

    <!-- 热门推荐 -->
    <section class="section">
      <div class="section-inner">
        <div class="section-head">
          <h2><HomeIcon name="star" :size="22" />热门推荐</h2>
          <router-link to="/goods" class="see-all">更多 &rarr;</router-link>
        </div>
        <div class="goods-grid" ref="hotGoodsGrid">
          <GoodsCard
            v-for="item in hotGoods"
            :key="item.id"
            :goods="item"
            class="goods-item"
          />
        </div>
      </div>
    </section>

    <!-- 精选专区 -->
    <section class="section featured-section">
      <div class="section-inner">
        <div class="section-head">
          <h2><HomeIcon name="diamond" :size="22" />精选专区</h2>
        </div>
        <div class="featured-grid">
          <div class="featured-card featured-main" @click="$router.push('/goods')">
            <img :src="'/uploads/the1.png'" alt="精选" class="featured-img" />
            <div class="featured-overlay">
              <h3>开学季特惠</h3>
              <p>教材/数码/生活用品大降价</p>
              <span class="featured-btn">去看看</span>
            </div>
          </div>
          <div class="featured-card featured-side">
            <img :src="'/uploads/the2.png'" alt="数码专区" class="featured-img" />
            <div class="featured-overlay">
              <h4>数码好物</h4>
              <p>手机/电脑/平板</p>
            </div>
          </div>
          <div class="featured-card featured-side">
            <img :src="'/uploads/the3.png'" alt="教材专区" class="featured-img" />
            <div class="featured-overlay">
              <h4>教材专区</h4>
              <p>课本/教辅/笔记</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 信任保障 -->
    <section class="trust-section">
      <div class="section-inner">
        <div class="trust-inner">
          <div class="trust-card">
            <div class="trust-icon"><HomeIcon name="lock" :size="36" color="#ff6b35" /></div>
            <h3>安全交易</h3>
            <p>实名认证，身份核验</p>
          </div>
          <div class="trust-card">
            <div class="trust-icon"><HomeIcon name="chat" :size="36" color="#ff6b35" /></div>
            <h3>沟通无忧</h3>
            <p>在线聊天，随时沟通</p>
          </div>
          <div class="trust-card">
            <div class="trust-icon"><HomeIcon name="location" :size="36" color="#ff6b35" /></div>
            <h3>校内交易</h3>
            <p>同校见面，当面验货</p>
          </div>
          <div class="trust-card">
            <div class="trust-icon"><HomeIcon name="star" :size="36" color="#ff6b35" /></div>
            <h3>信誉评价</h3>
            <p>交易评价，信誉积累</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 广告横幅 -->
    <section class="ad-banner">
      <div class="section-inner">
        <div class="ad-inner">
          <span class="ad-icon"><HomeIcon name="gift" :size="24" color="#fff" /></span>
          <span class="ad-text">邀请同学注册，分享好平台！</span>
          <span class="ad-btn" @click="handleShare">立即分享</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue"
import { ElMessage } from "element-plus"
import { CircleCheck, Refresh, Loading } from "@element-plus/icons-vue"
import { goodsApi } from "@/api"
import { useUserStore } from "@/stores/user"
import GoodsCard from "@/components/common/GoodsCard.vue"
import HomeIcon from "@/components/common/HomeIcon.vue"
import gsap from "gsap"
import { ScrollTrigger } from "gsap/ScrollTrigger"

gsap.registerPlugin(ScrollTrigger)

const userStore = useUserStore()
const isLoggedIn = computed(() => userStore.isLoggedIn)

const heroTitle = ref(null)
const heroDesc = ref(null)
const heroBtns = ref(null)
const statsSection = ref(null)
const catSection = ref(null)
const newGoodsGrid = ref(null)
const hotGoodsGrid = ref(null)
const loading = ref(false)

const heroSrcList = ["/uploads/the1.png", "/uploads/the2.png", "/uploads/the3.png"]
const picIndex = ref(0)
let picTimer = null

function rotatePics() {
  picTimer = setInterval(() => { picIndex.value++ }, 3500)
}

const newGoods = ref([])
const hotGoods = ref([])
const recommendGoods = ref([])
const recommendLoading = ref(false)
const recommendGrid = ref(null)
const categories = ref([])

// 分类图标映射
const categoryIconMap = {
  "教材教辅": "book", "电子数码": "phone", "生活用品": "home", "生活日用": "home",
  "服饰鞋包": "clothes", "服装鞋帽": "clothes", "运动户外": "sports",
  "美妆护肤": "beauty", "文体乐器": "art", "文化体育": "art", "其他": "box", "其他物品": "box",
}

const stats = ref([
  { value: 0, display: "0", label: "在线好物", icon: "sparkle" },
  { value: 0, display: "0", label: "校校用户", icon: "users" },
  { value: 0, display: "0", label: "成功交易", icon: "check" },
  { value: 0, display: "0", label: "覆盖高校", icon: "school" },
])

function initHeroAnim() {
  const tl = gsap.timeline({ defaults: { ease: "power3.out" } })
  if (heroTitle.value) {
    const titles = heroTitle.value.querySelectorAll(".hero-title")
    titles.forEach((el) => {
      const text = el.textContent
      el.innerHTML = text
        .split("")
        .map((c) => `<span class="ch" style="display:inline-block">${c}</span>`)
        .join("")
    })
    const chs = heroTitle.value.querySelectorAll(".ch")
    tl.from(chs, { y: 50, opacity: 0, stagger: 0.03, duration: 0.5 })
  }
  tl.from(heroDesc.value, { y: 20, opacity: 0, duration: 0.5 }, "-=0.2")
  tl.from(heroBtns.value, { y: 15, opacity: 0, duration: 0.4 }, "-=0.2")
}

function initStatsAnim() {
  if (!statsSection.value) return
  ScrollTrigger.create({
    trigger: statsSection.value,
    start: "top 85%",
    once: true,
    onEnter: () => {
      stats.value.forEach((s, i) => {
        const obj = { v: 0 }
        gsap.to(obj, {
          v: s.value,
          duration: 1.8,
          ease: "power1.out",
          onUpdate: () => { stats.value[i].display = Math.floor(obj.v).toLocaleString() },
        })
      })
    },
  })
}

function initCatAnim() {
  if (!catSection.value) return
  const items = catSection.value.querySelectorAll(".cat-item")
  // 使用 fromTo 确保元素初始可见，动画触发时从透明滑入
  gsap.fromTo(items,
    { y: 30, opacity: 0 },
    {
      y: 0, opacity: 1, stagger: 0.08, duration: 0.5, ease: "power2.out",
      scrollTrigger: { trigger: catSection.value, start: "top 88%", once: true },
    }
  )
}

function initGoodsAnim() {
  if (newGoodsGrid.value) {
    const items = newGoodsGrid.value.querySelectorAll(".goods-item")
    if (items.length) {
      gsap.fromTo(items,
        { y: 40, opacity: 0 },
        {
          y: 0, opacity: 1, stagger: 0.08, duration: 0.5, ease: "power2.out",
          scrollTrigger: { trigger: newGoodsGrid.value, start: "top 88%", once: true },
        }
      )
    }
  }
  if (hotGoodsGrid.value) {
    const items = hotGoodsGrid.value.querySelectorAll(".goods-item")
    if (items.length) {
      gsap.fromTo(items,
        { y: 40, opacity: 0 },
        {
          y: 0, opacity: 1, stagger: 0.08, duration: 0.5, ease: "power2.out",
          scrollTrigger: { trigger: hotGoodsGrid.value, start: "top 88%", once: true },
        }
      )
    }
  }
}

async function fetchGoods() {
  loading.value = true
  try {
    const params = { per_page: 8 }
    if (campusId.value) params.campus_id = campusId.value

    const newRes = await goodsApi.getList({ ...params, sort_by: "created_at", sort_order: "desc" })
    newGoods.value = newRes.data?.items || []

    const hotRes = await goodsApi.getList({ ...params, sort_by: "view_count", sort_order: "desc" })
    hotGoods.value = hotRes.data?.items || []
  } catch (e) { /* 静默 */ }
  loading.value = false
}

async function fetchRecommend() {
  if (!isLoggedIn.value) return
  recommendLoading.value = true
  try {
    const res = await goodsApi.getRecommend({ limit: 8 })
    recommendGoods.value = res.data || []
  } catch (e) {
    // 未登录或接口异常，静默处理
    recommendGoods.value = []
  } finally {
    recommendLoading.value = false
  }
}

function handleShare() {
  const baseUrl = window.location.origin
  const shareUrl = userStore.isLoggedIn
    ? `${baseUrl}/auth/register?inviter=${userStore.userInfo?.id || ''}`
    : `${baseUrl}/auth/register`
  navigator.clipboard.writeText(shareUrl).then(() => {
    ElMessage.success("分享链接已复制到剪贴板！快去发给同学吧~")
  }).catch(() => {
    // 降级方案
    const input = document.createElement("input")
    input.value = shareUrl
    document.body.appendChild(input)
    input.select()
    document.execCommand("copy")
    document.body.removeChild(input)
    ElMessage.success("分享链接已复制到剪贴板！快去发给同学吧~")
  })
}

async function fetchStats() {
  try {
    const res = await goodsApi.getStats()
    const data = res.data
    // 更新统计数据
    stats.value[0].value = data.goods_count || 0
    stats.value[1].value = data.user_count || 0
    stats.value[2].value = data.sold_count || 0
    stats.value[3].value = data.campus_count || 0
    // 更新分类数据（添加图标映射）
    if (data.categories) {
      categories.value = data.categories.map((cat) => ({
        ...cat,
        icon: categoryIconMap[cat.name] || "box",
      }))
    }
  } catch (e) { /* 静默 */ }
}

const campusId = ref(null)

function handleCampusChange(e) {
  campusId.value = e.detail || null
  fetchGoods()
}

onMounted(async () => {
  const saved = localStorage.getItem("selected_campus")
  if (saved) campusId.value = parseInt(saved)
  await Promise.all([fetchGoods(), fetchStats()])
  // 登录用户获取AI推荐
  if (isLoggedIn.value) {
    fetchRecommend()
  }

  setTimeout(() => {
    initHeroAnim()
    initStatsAnim()
    initCatAnim()
    initGoodsAnim()
  }, 80)

  rotatePics()
  window.addEventListener("campus-change", handleCampusChange)
})

onUnmounted(() => {
  ScrollTrigger.getAll().forEach((t) => t.kill())
  window.removeEventListener("campus-change", handleCampusChange)
  if (picTimer) clearInterval(picTimer)
})
</script>

<style scoped>
/* ===== 首页全宽布局 ===== */
.home {
  position: relative;
  min-height: 100vh;
  overflow-x: hidden;
}

/* 动态背景装饰 */
.home-bg-decor {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

.bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
}

.bg-orb-1 {
  width: 500px;
  height: 500px;
  top: -120px;
  left: -100px;
  background: radial-gradient(circle, rgba(255,107,53,0.18) 0%, transparent 70%);
  animation: orbFloat1 20s ease-in-out infinite;
}

.bg-orb-2 {
  width: 600px;
  height: 600px;
  bottom: -150px;
  right: -100px;
  background: radial-gradient(circle, rgba(255,143,94,0.14) 0%, transparent 70%);
  animation: orbFloat2 25s ease-in-out infinite;
}

.bg-orb-3 {
  width: 350px;
  height: 350px;
  top: 40%;
  left: 50%;
  background: radial-gradient(circle, rgba(255,180,120,0.12) 0%, transparent 70%);
  animation: orbFloat3 18s ease-in-out infinite;
}

.bg-shape {
  position: absolute;
  border: 2px solid rgba(255,107,53,0.08);
  border-radius: 30% 70% 70% 30% / 30% 30% 70% 70%;
}

.bg-shape-1 {
  width: 300px;
  height: 300px;
  top: 20%;
  right: 10%;
  animation: shapeRotate 30s linear infinite;
}

.bg-shape-2 {
  width: 200px;
  height: 200px;
  bottom: 30%;
  left: 8%;
  animation: shapeRotate 22s linear infinite reverse;
}

@keyframes orbFloat1 {
  0%, 100% { transform: translate(0, 0); }
  33% { transform: translate(60px, 40px); }
  66% { transform: translate(-40px, 60px); }
}

@keyframes orbFloat2 {
  0%, 100% { transform: translate(0, 0); }
  33% { transform: translate(-50px, -40px); }
  66% { transform: translate(40px, -50px); }
}

@keyframes orbFloat3 {
  0%, 100% { transform: translate(-50%, -50%) scale(1); }
  50% { transform: translate(-50%, -50%) scale(1.3); }
}

@keyframes shapeRotate {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 通用内部容器 - 让内容居中 */
.section-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
}

/* Hero */
.hero {
  position: relative;
  overflow: hidden;
}

.hero-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #ff6b35 0%, #ff8f5e 40%, #ffd1a9 100%);
}

.hero-bg::after {
  content: "";
  position: absolute;
  inset: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}

.hero-content {
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
  padding: 60px 24px 48px;
  display: flex;
  align-items: center;
  gap: 48px;
}

.hero-left {
  flex: 1;
}

.hero-badge {
  display: inline-block;
  background: rgba(255,255,255,0.25);
  color: #fff;
  font-size: 12px;
  padding: 6px 16px;
  border-radius: 20px;
  margin-bottom: 16px;
  -webkit-backdrop-filter: blur(10px);
  backdrop-filter: blur(10px);
  animation: badgePulse 3s ease-in-out infinite;
}

@keyframes badgePulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(255,255,255,0.3); }
  50% { box-shadow: 0 0 0 8px rgba(255,255,255,0); }
}

.hero-title-wrap {
  margin-bottom: 16px;
}

.hero-title {
  font-size: 42px;
  font-weight: 900;
  color: #fff;
  line-height: 1.25;
}

.hero-desc {
  font-size: 16px;
  color: rgba(255,255,255,0.9);
  line-height: 1.7;
  margin-bottom: 28px;
  max-width: 450px;
}

.hero-btns {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.hero-btns .el-button--primary {
  background: #fff;
  color: #ff6b35;
  border-color: #fff;
  font-weight: 700;
  padding: 12px 32px;
}

.hero-btns .el-button--primary:hover {
  background: #fff5f0;
}

.hero-btns .el-button:not(.el-button--primary) {
  background: transparent;
  color: #fff;
  border-color: rgba(255,255,255,0.6);
  padding: 12px 32px;
}

.hero-trust {
  display: flex;
  gap: 24px;
}

.trust-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: rgba(255,255,255,0.85);
}

.hero-right {
  flex: 0 0 520px;
}

.hero-pics {
  position: relative;
  width: 100%;
  height: 340px;
}

.hero-pic {
  position: absolute;
  width: 100%;
  height: 300px;
  border-radius: 16px;
  object-fit: cover;
  box-shadow: 0 12px 32px rgba(0,0,0,0.18);
  transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  opacity: 0.5;
  filter: blur(2px);
  transform: scale(0.9);
}

.hero-pic-active {
  z-index: 3;
  left: 0;
  top: 0;
  opacity: 1;
  filter: blur(0);
  transform: scale(1);
}

.hero-pic-prev {
  z-index: 2;
  left: -8%;
  top: 20px;
  opacity: 0.55;
  filter: blur(1.5px);
  transform: scale(0.88) rotate(-2deg);
}

.hero-pic-next {
  z-index: 1;
  left: 8%;
  top: 20px;
  opacity: 0.55;
  filter: blur(1.5px);
  transform: scale(0.88) rotate(2deg);
}

/* 统计数据 */
.stats-row {
  padding: 40px 0;
  background: #fff;
  border-radius: 20px 20px 0 0;
  position: relative;
  z-index: 1;
  box-shadow: 0 -4px 30px rgba(0,0,0,0.04);
}

.stats-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-around;
}

.stat {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-num {
  font-size: 32px;
  font-weight: 800;
  color: #ff6b35;
}

.stat-label {
  font-size: 14px;
  color: #888;
}

/* 通用section */
.section {
  margin-top: 40px;
  position: relative;
  z-index: 1;
}

.section-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 20px;
}

.section-head h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a1a;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-icon {
  margin-right: 8px;
}

.see-all {
  font-size: 14px;
  color: #ff6b35;
  text-decoration: none;
  font-weight: 500;
}

.see-all:hover {
  color: #e55a2b;
}

/* 分类 */
.cat-section {
  background: linear-gradient(180deg, #fff 0%, #fff8f3 100%);
  padding: 40px 0 48px;
  margin-top: 0;
}

.cat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.cat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px 12px;
  background: #fff;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.03);
}

.cat-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(255,107,53,0.15);
  border-color: #ffe8d6;
}

.cat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.3s ease;
}

.cat-item:hover .cat-icon {
  transform: scale(1.15);
}

.cat-name {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.cat-count {
  font-size: 12px;
  color: #999;
}

/* 商品网格 */
.goods-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
}

/* AI智能推荐 */
.recommend-section {
  background: linear-gradient(180deg, #fff8f3 0%, #fff 100%);
  padding: 40px 0 48px;
  margin-top: 0;
}

.ai-icon {
  vertical-align: middle;
}

.ai-badge {
  display: inline-block;
  background: linear-gradient(135deg, #ff6b35 0%, #ff9a5c 100%);
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 10px;
  margin-left: 6px;
  vertical-align: middle;
  letter-spacing: 0.5px;
}

.recommend-tip {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  color: #ff6b35;
  cursor: pointer;
  font-weight: 500;
  transition: opacity 0.2s;
}

.recommend-tip:hover {
  opacity: 0.8;
}

.recommend-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px 0;
  color: #ff6b35;
  font-size: 14px;
}

/* 精选专区 */
.featured-section {
  margin-top: 48px;
}

.featured-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.featured-main {
  grid-column: span 1;
  grid-row: span 2;
  height: 400px;
}

.featured-side {
  height: 192px;
}

.featured-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
}

.featured-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.featured-card:hover .featured-img {
  transform: scale(1.05);
}

.featured-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(255,107,53,0.9) 0%, rgba(255,143,94,0.7) 100%);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #fff;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.featured-card:hover .featured-overlay {
  opacity: 1;
}

.featured-overlay h3 {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 8px;
}

.featured-overlay h4 {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
}

.featured-overlay p {
  font-size: 13px;
  opacity: 0.9;
}

.featured-btn {
  margin-top: 12px;
  padding: 8px 24px;
  background: #fff;
  color: #ff6b35;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
}

/* 信任保障 */
.trust-section {
  margin-top: 48px;
  background: linear-gradient(135deg, #fff8f3 0%, #fff 100%);
  padding: 48px 0;
}

.trust-inner {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
}

.trust-card {
  text-align: center;
  padding: 24px;
  background: #fff;
  border-radius: 16px;
  border: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.trust-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(255,107,53,0.1);
}

.trust-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12px;
}

.trust-card h3 {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 6px;
}

.trust-card p {
  font-size: 13px;
  color: #888;
}

/* 广告横幅 */
.ad-banner {
  margin-top: 32px;
  background: linear-gradient(135deg, #ff6b35 0%, #ff8f5e 100%);
  padding: 0;
  position: relative;
  z-index: 1;
}

.ad-inner {
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.ad-icon {
  display: flex;
  align-items: center;
}

.ad-text {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
}

.ad-btn {
  margin-left: 16px;
  padding: 8px 24px;
  background: #fff;
  color: #ff6b35;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.3s;
}

.ad-btn:hover {
  opacity: 0.9;
}

@media (max-width: 768px) {
  .home { margin: -20px -20px 0; }
  .hero-content { flex-direction: column; padding: 32px 16px; }
  .hero-right { display: none; }
  .hero-title { font-size: 30px; }
  .stats-inner { flex-wrap: wrap; }
  .stat { width: 50%; margin-bottom: 16px; }
  .cat-grid { grid-template-columns: repeat(4, 1fr); }
  .trust-inner { grid-template-columns: repeat(2, 1fr); }
  .featured-grid { grid-template-columns: 1fr; }
  .featured-main { height: 200px; grid-row: span 1; }
  .featured-side { height: 160px; }
}
</style>
