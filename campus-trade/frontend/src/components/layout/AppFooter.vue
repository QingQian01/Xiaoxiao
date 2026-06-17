<template>
  <footer class="app-footer">
    <div class="footer-inner">
      <div class="footer-brand">
        <span class="brand-icon">校</span>
        <span class="brand-name">校校二手交易</span>
      </div>
      <div class="footer-links">
        <router-link to="/goods">逛逛</router-link>
        <router-link to="/goods/publish">发闲置</router-link>
        <router-link to="/user/profile">我的</router-link>
      </div>
      <div class="footer-copy">
        <p>买二手，上校校，交易有保障</p>
        <p class="sub">&copy; 2026 校校二手交易 — 让好物找到新主人</p>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.app-footer {
  background: #1a1a1a;
  color: #999;
  margin-top: 60px;
}

.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 16px 24px;
  text-align: center;
}

.footer-brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 16px;
}

.brand-icon {
  width: 28px;
  height: 28px;
  background: linear-gradient(135deg, #ff6b35, #ff8f5e);
  color: #fff;
  font-size: 15px;
  font-weight: 900;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
}

.brand-name {
  color: #eee;
  font-size: 15px;
  font-weight: 700;
}

.footer-links {
  display: flex;
  justify-content: center;
  gap: 24px;
  margin-bottom: 16px;
}

.footer-links a {
  color: #aaa;
  font-size: 13px;
  transition: color 0.2s;
}

.footer-links a:hover {
  color: #ff6b35;
}

.footer-copy p {
  font-size: 12px;
  color: #666;
  line-height: 1.8;
}

.footer-copy .sub {
  font-size: 11px;
  color: #555;
}
</style>
