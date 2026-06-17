import http from "./http";

// 认证相关
export const authApi = {
  register: (data) => http.post("/auth/register", data),
  login: (data) => http.post("/auth/login", data),
  refresh: () => http.post("/auth/refresh"),
};

// 用户相关
export const userApi = {
  getProfile: () => http.get("/user/profile"),
  updateProfile: (data, isFormData = false) =>
    http.put("/user/profile", data, {
      headers: isFormData ? { "Content-Type": "multipart/form-data" } : {},
    }),
  changePassword: (data) => http.post("/user/change-password", data),
  getFavorites: (params) => http.get("/user/favorites", { params }),
  getReviews: (params) => http.get("/user/reviews", { params }),
  createReview: (data) => http.post("/user/reviews", data),
  getPublicProfile: (userId) => http.get(`/user/${userId}/public`),
};

// 商品相关
export const goodsApi = {
  getList: (params) => http.get("/goods", { params }),
  getDetail: (id) => http.get(`/goods/${id}`),
  publish: (formData) =>
    http.post("/goods", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  update: (id, formData) =>
    http.put(`/goods/${id}`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  delete: (id) => http.delete(`/goods/${id}`),
  toggleFavorite: (id) => http.post(`/goods/${id}/favorite`),
  getCategories: () => http.get("/goods/categories"),
  getStats: () => http.get("/goods/stats"),
  getRecommend: (params) => http.get("/goods/recommend", { params }),
};

// 订单相关
export const orderApi = {
  getList: (params) => http.get("/order", { params }),
  create: (data) => http.post("/order", data),
  getDetail: (id) => http.get(`/order/${id}`),
  updateStatus: (id, data) => http.put(`/order/${id}/status`, data),
  requestContact: (id) => http.post(`/order/${id}/request-contact`),
  approveContact: (id, data) => http.post(`/order/${id}/approve-contact`, data),
  getMessages: (id) => http.get(`/order/${id}/messages`),
  sendMessage: (id, data) => http.post(`/order/${id}/messages`, data),
  createPayment: (id, data) => http.post(`/order/${id}/pay`, data),
  confirmPayment: (id, data) => http.post(`/order/${id}/pay-confirm`, data),
};

// 通知相关
export const notificationApi = {
  getList: (params) => http.get("/notifications", { params }),
  getUnreadCount: () => http.get("/notifications/unread-count"),
  markRead: (id) => http.put(`/notifications/${id}/read`),
  markAllRead: () => http.put("/notifications/read-all"),
};

// 校区相关
export const campusApi = {
  getList: () => http.get("/campus"),
};

// 管理员相关
export const adminApi = {
  getStats: () => http.get("/admin/stats"),
  getUsers: (params) => http.get("/admin/users", { params }),
  toggleUserStatus: (id, data) => http.put(`/admin/users/${id}/status`, data),
  getGoods: (params) => http.get("/admin/goods", { params }),
  updateGoods: (id, formData) =>
    http.put(`/admin/goods/${id}`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  deleteGoods: (id) => http.delete(`/admin/goods/${id}`),
};
