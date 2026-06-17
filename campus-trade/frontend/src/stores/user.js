import { defineStore } from "pinia";
import { ref, computed } from "vue";
import { authApi, userApi } from "@/api";

export const useUserStore = defineStore("user", () => {
  const token = ref(localStorage.getItem("access_token") || "");
  const userInfo = ref(JSON.parse(localStorage.getItem("user_info") || "null"));
  const userRole = ref(localStorage.getItem("user_role") || "");

  const isLoggedIn = computed(() => !!token.value);
  const isAdmin = computed(() => userRole.value === "admin");

  async function login(credentials) {
    const res = await authApi.login(credentials);
    const data = res.data;
    token.value = data.access_token;
    userInfo.value = data.user;
    userRole.value = data.user.role;
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);
    localStorage.setItem("user_info", JSON.stringify(data.user));
    localStorage.setItem("user_role", data.user.role);
    return data;
  }

  async function register(userData) {
    const res = await authApi.register(userData);
    const data = res.data;
    token.value = data.access_token;
    userInfo.value = data.user;
    userRole.value = data.user.role;
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);
    localStorage.setItem("user_info", JSON.stringify(data.user));
    localStorage.setItem("user_role", data.user.role);
    return data;
  }

  async function fetchProfile() {
    const res = await userApi.getProfile();
    userInfo.value = res.data;
    userRole.value = res.data.role;
    localStorage.setItem("user_info", JSON.stringify(res.data));
    localStorage.setItem("user_role", res.data.role);
  }

  function logout() {
    token.value = "";
    userInfo.value = null;
    userRole.value = "";
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user_info");
    localStorage.removeItem("user_role");
  }

  return { token, userInfo, userRole, isLoggedIn, isAdmin, login, register, fetchProfile, logout };
});
