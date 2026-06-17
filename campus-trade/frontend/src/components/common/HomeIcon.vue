<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 48 48"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    :class="['home-icon', `home-icon-${name}`]"
    :style="{ color: color }"
  >
    <!-- 分类图标 -->
    <template v-if="name === 'book'">
      <path d="M8 6C8 4.89543 8.89543 4 10 4H30L40 14V42C40 43.1046 39.1046 44 38 44H10C8.89543 44 8 43.1046 8 42V6Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M30 4V14H40" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M16 24H32" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M16 32H26" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'phone'">
      <rect x="12" y="4" width="24" height="40" rx="4" :stroke="color" stroke-width="3"/>
      <path d="M20 38H28" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <circle cx="24" cy="10" r="2" :fill="color"/>
    </template>

    <template v-else-if="name === 'home'">
      <path d="M8 22L24 8L40 22" :stroke="color" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M14 20V40H34V20" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M20 40V28H28V40" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
    </template>

    <template v-else-if="name === 'clothes'">
      <path d="M16 8L6 18L12 22L12 40H36V22L42 18L32 8L28 12H20L16 8Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M20 12C20 12 22 16 24 16C26 16 28 12 28 12" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'sports'">
      <circle cx="24" cy="24" r="16" :stroke="color" stroke-width="3"/>
      <ellipse cx="24" cy="24" rx="6" ry="16" :stroke="color" stroke-width="3"/>
      <path d="M8 24H40" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'beauty'">
      <path d="M24 4C18 4 14 8 14 14C14 20 18 24 24 24C30 24 34 20 34 14C34 8 30 4 24 4Z" :stroke="color" stroke-width="3"/>
      <path d="M24 24V44" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M18 44H30" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M20 12L22 16H18L20 12Z" :fill="color"/>
    </template>

    <template v-else-if="name === 'art'">
      <path d="M36 40L30 18L38 14L42 6L34 10L30 4L26 16L8 40H36Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M18 28C22 24 28 24 30 30" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'box'">
      <path d="M6 14L24 6L42 14V34L24 42L6 34V14Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M24 6V42" :stroke="color" stroke-width="3"/>
      <path d="M6 14L24 22L42 14" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M24 22L42 34" :stroke="color" stroke-width="3"/>
      <path d="M24 22L6 34" :stroke="color" stroke-width="3"/>
    </template>

    <!-- 统计图标 -->
    <template v-else-if="name === 'sparkle'">
      <path d="M24 4L28 18L42 24L28 30L24 44L20 30L6 24L20 18L24 4Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M36 8L37 12L41 13L37 14L36 18L35 14L31 13L35 12L36 8Z" :fill="color"/>
    </template>

    <template v-else-if="name === 'users'">
      <circle cx="18" cy="16" r="6" :stroke="color" stroke-width="3"/>
      <path d="M6 40C6 32 11 28 18 28C25 28 30 32 30 40" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <circle cx="34" cy="18" r="5" :stroke="color" stroke-width="3"/>
      <path d="M34 28C38 28 42 31 42 36V40" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'check'">
      <circle cx="24" cy="24" r="16" :stroke="color" stroke-width="3"/>
      <path d="M16 24L22 30L34 18" :stroke="color" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    </template>

    <template v-else-if="name === 'school'">
      <path d="M24 6L4 18L24 30L44 18L24 6Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M12 22V36" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M36 22V36" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M8 36H40" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M40 36V16" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <!-- section 标题图标 -->
    <template v-else-if="name === 'fire'">
      <path d="M24 4C24 4 14 16 14 26C14 32 18 38 24 40C30 38 34 32 34 26C34 16 24 4 24 4Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M24 40C21 38 18 34 18 28C18 22 24 14 24 14" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'star'">
      <path d="M24 4L29.5 17.5L44 19L33 29L36 44L24 37L12 44L15 29L4 19L18.5 17.5L24 4Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
    </template>

    <template v-else-if="name === 'diamond'">
      <path d="M24 4L42 18L24 44L6 18L24 4Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M6 18H42" :stroke="color" stroke-width="3"/>
      <path d="M14 18L24 4L34 18" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
    </template>

    <!-- 信任保障图标 -->
    <template v-else-if="name === 'lock'">
      <rect x="10" y="22" width="28" height="20" rx="4" :stroke="color" stroke-width="3"/>
      <path d="M16 22V16C16 10 19 6 24 6C29 6 32 10 32 16V22" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <circle cx="24" cy="32" r="3" :fill="color"/>
    </template>

    <template v-else-if="name === 'chat'">
      <path d="M6 8H42V34H26L18 42V34H6V8Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M14 18H34" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M14 26H26" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>

    <template v-else-if="name === 'location'">
      <path d="M24 44C24 44 40 30 40 20C40 12 33 4 24 4C15 4 8 12 8 20C8 30 24 44 24 44Z" :stroke="color" stroke-width="3"/>
      <circle cx="24" cy="20" r="6" :stroke="color" stroke-width="3"/>
    </template>

    <!-- 广告横幅图标 -->
    <template v-else-if="name === 'gift'">
      <rect x="6" y="18" width="36" height="24" rx="3" :stroke="color" stroke-width="3"/>
      <path d="M6 18H42" :stroke="color" stroke-width="3"/>
      <path d="M24 18V42" :stroke="color" stroke-width="3"/>
      <path d="M24 18C24 18 16 14 16 10C16 7 18 4 22 4C26 4 24 10 24 18Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
      <path d="M24 18C24 18 32 14 32 10C32 7 30 4 26 4C22 4 24 10 24 18Z" :stroke="color" stroke-width="3" stroke-linejoin="round"/>
    </template>

    <!-- 默认 -->
    <template v-else>
      <circle cx="24" cy="24" r="20" :stroke="color" stroke-width="3"/>
      <path d="M24 14V34" :stroke="color" stroke-width="3" stroke-linecap="round"/>
      <path d="M14 24H34" :stroke="color" stroke-width="3" stroke-linecap="round"/>
    </template>
  </svg>
</template>

<script setup>
defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 36 },
  color: { type: String, default: '#ff6b35' },
})
</script>

<style scoped>
.home-icon {
  display: inline-block;
  vertical-align: middle;
  flex-shrink: 0;
}
</style>
