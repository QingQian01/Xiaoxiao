import axios from "axios";
import { ElMessage } from "element-plus";
import router from "@/router";

const http = axios.create({
  baseURL: "/api",
  timeout: 10000,
});

// 请求拦截器
http.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 清除登录状态并跳转登录页
function handleAuthExpired() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.removeItem("user_info");
  localStorage.removeItem("user_role");
  router.push({ name: "Login" });
}

// 响应拦截器
http.interceptors.response.use(
  (response) => {
    const res = response.data;
    if (res.code !== 200 && res.code !== 201) {
      ElMessage.error(res.message || "请求失败");
      if (res.code === 401) {
        handleAuthExpired();
      }
      return Promise.reject(new Error(res.message));
    }
    return res;
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response;
      // 422 = token无效/过期，401 = 未登录
      if (status === 422 || status === 401) {
        const msg = data?.msg || data?.message || "登录已过期，请重新登录";
        ElMessage.error(msg);
        handleAuthExpired();
      } else {
        ElMessage.error(data?.message || data?.msg || "请求失败");
      }
    } else {
      ElMessage.error("网络错误，请稍后重试");
    }
    return Promise.reject(error);
  }
);

export default http;
