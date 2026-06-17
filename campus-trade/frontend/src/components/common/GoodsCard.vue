<template>
  <div class="goods-card" @click="$router.push(`/goods/${goods.id}`)">
    <div class="card-img">
      <el-image :src="imageUrl" fit="cover" class="img" lazy>
        <template #error>
          <div class="img-fallback">
            <el-icon :size="32"><Picture /></el-icon>
          </div>
        </template>
      </el-image>
      <span class="condition-badge" :class="goods.condition">{{ conditionText }}</span>
    </div>
    <div class="card-body">
      <h3 class="card-title">{{ goods.title }}</h3>
      <div class="card-tags">
        <span v-if="goods.category_name" class="category-tag">{{ goods.category_name }}</span>
        <span class="condition-tag" :class="goods.condition">{{ conditionText }}</span>
      </div>
      <div class="card-price">
        <em>¥{{ goods.price }}</em>
        <span v-if="goods.original_price" class="orig">¥{{ goods.original_price }}</span>
      </div>
      <div class="card-meta">
        <span>{{ goods.campus_name || '全部校区' }}</span>
        <span>{{ goods.view_count }}人看过</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue"
import { Picture } from "@element-plus/icons-vue"

const props = defineProps({
  goods: { type: Object, required: true },
})

const imageUrl = computed(() => {
  if (props.goods.images && props.goods.images.length > 0) {
    return props.goods.images[0].image_url
  }
  return ""
})

const conditionMap = {
  new: "全新",
  almost_new: "几乎全新",
  lightly_used: "轻微使用",
  well_used: "明显使用",
}

const conditionText = computed(() => conditionMap[props.goods.condition] || "")
</script>

<style scoped>
.goods-card {
  background: #fff;
  border-radius: 10px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  will-change: transform;
}

.goods-card:hover {
  transform: translateY(-6px) scale(1.01);
  box-shadow: 0 12px 28px rgba(255, 107, 53, 0.12);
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

.condition-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  color: #fff;
}

.condition-badge.new { background: #52c41a; }
.condition-badge.almost_new { background: #1890ff; }
.condition-badge.lightly_used { background: #faad14; color: #333; }
.condition-badge.well_used { background: #999; }

.card-body {
  padding: 10px 12px 14px;
}

.card-title {
  font-size: 13px;
  font-weight: 500;
  line-height: 1.5;
  color: #1a1a1a;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 6px;
}

.card-tags {
  display: flex;
  gap: 6px;
  margin-bottom: 8px;
}

.category-tag {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 500;
  background: #fff5f0;
  color: #ff6b35;
  border: 1px solid #ffd1a9;
}

.condition-tag {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 500;
  color: #fff;
}

.condition-tag.new { background: #52c41a; }
.condition-tag.almost_new { background: #1890ff; }
.condition-tag.lightly_used { background: #faad14; color: #333; }
.condition-tag.well_used { background: #999; }

.card-price {
  margin-bottom: 6px;
}

.card-price em {
  font-style: normal;
  color: #ff4d4f;
  font-size: 17px;
  font-weight: 700;
}

.card-price .orig {
  color: #bbb;
  font-size: 11px;
  text-decoration: line-through;
  margin-left: 4px;
}

.card-meta {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: #aaa;
}
</style>
