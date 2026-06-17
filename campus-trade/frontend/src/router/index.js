import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    name: "Home",
    component: () => import("@/views/Home/Index.vue"),
  },
  {
    path: "/goods",
    name: "GoodsList",
    component: () => import("@/views/Goods/List.vue"),
  },
  {
    path: "/goods/:id",
    name: "GoodsDetail",
    component: () => import("@/views/Goods/Detail.vue"),
  },
  {
    path: "/goods/publish",
    name: "GoodsPublish",
    component: () => import("@/views/Goods/Publish.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("@/views/Auth/Login.vue"),
  },
  {
    path: "/register",
    name: "Register",
    component: () => import("@/views/Auth/Register.vue"),
  },
  {
    path: "/user/profile",
    name: "UserProfile",
    component: () => import("@/views/User/Profile.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/user/orders",
    name: "UserOrders",
    component: () => import("@/views/User/Orders.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/user/goods",
    name: "UserGoods",
    component: () => import("@/views/User/MyGoods.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/user/favorites",
    name: "UserFavorites",
    component: () => import("@/views/User/Favorites.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/admin",
    name: "AdminDashboard",
    component: () => import("@/views/Admin/Dashboard.vue"),
    meta: { requiresAdmin: true },
  },
  {
    path: "/admin/users",
    name: "AdminUsers",
    component: () => import("@/views/Admin/Users.vue"),
    meta: { requiresAdmin: true },
  },
  {
    path: "/admin/goods",
    name: "AdminGoods",
    component: () => import("@/views/Admin/Goods.vue"),
    meta: { requiresAdmin: true },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  },
});

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("access_token");
  const userRole = localStorage.getItem("user_role");

  if (to.meta.requiresAuth && !token) {
    next({ name: "Login", query: { redirect: to.fullPath } });
  } else if (to.meta.requiresAdmin && userRole !== "admin") {
    next({ name: "Home" });
  } else {
    next();
  }
});

export default router;
