<template>
  <div class="register-page">
    <div class="register-card">
      <div class="register-brand">
        <span class="brand-icon">校</span>
        <span class="brand-name">校校二手</span>
      </div>
      <p class="register-tip">加入校校，好物捡漏不停</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="0" @submit.prevent="handleRegister">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名（4-20位）" prefix-icon="User" size="large" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="密码（6-20位）" prefix-icon="Lock" size="large" show-password />
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="确认密码" prefix-icon="Lock" size="large" show-password />
        </el-form-item>
        <el-form-item prop="phone">
          <el-input v-model="form.phone" placeholder="手机号" prefix-icon="Phone" size="large" maxlength="11" />
        </el-form-item>
        <el-form-item prop="campus_id">
          <el-select v-model="form.campus_id" placeholder="选择校区" size="large" style="width: 100%">
            <el-option
              v-for="c in campusList"
              :key="c.id"
              :label="c.name"
              :value="c.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item prop="nickname">
          <el-input v-model="form.nickname" placeholder="昵称（可选）" prefix-icon="UserFilled" size="large" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" style="width: 100%" :loading="loading" native-type="submit">
            注册
          </el-button>
        </el-form-item>
      </el-form>
      <div class="register-footer">
        已有账号？<router-link to="/login">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue"
import { useRouter } from "vue-router"
import { useUserStore } from "@/stores/user"
import { campusApi } from "@/api"
import { ElMessage } from "element-plus"

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const campusList = ref([])

const form = reactive({ username: "", password: "", confirmPassword: "", phone: "", campus_id: "", nickname: "" })

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== form.password) callback(new Error("两次输入密码不一致"))
  else callback()
}

const validatePhone = (rule, value, callback) => {
  if (!value) callback(new Error("请输入手机号"))
  else if (!/^1[3-9]\d{9}$/.test(value)) callback(new Error("手机号格式不正确"))
  else callback()
}

const rules = {
  username: [
    { required: true, message: "请输入用户名", trigger: "blur" },
    { min: 4, max: 20, message: "用户名长度4-20位", trigger: "blur" },
  ],
  password: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 6, max: 20, message: "密码长度6-20位", trigger: "blur" },
  ],
  confirmPassword: [
    { required: true, message: "请确认密码", trigger: "blur" },
    { validator: validateConfirmPassword, trigger: "blur" },
  ],
  phone: [
    { required: true, validator: validatePhone, trigger: "blur" },
  ],
  campus_id: [
    { required: true, message: "请选择校区", trigger: "change" },
  ],
}

const fetchCampuses = async () => {
  try {
    const res = await campusApi.getList()
    campusList.value = res.data || []
  } catch (e) { /* ignore */ }
}

const handleRegister = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await userStore.register({
      username: form.username,
      password: form.password,
      nickname: form.nickname,
      phone: form.phone,
      campus_id: form.campus_id,
    })
    ElMessage.success("注册成功")
    router.push("/")
  } catch (e) { /* 已处理 */ } finally {
    loading.value = false
  }
}

onMounted(fetchCampuses)
</script>

<style scoped>
.register-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 200px);
}

.register-card {
  width: 380px;
  padding: 40px 32px 32px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0,0,0,0.06);
}

.register-brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 8px;
}

.brand-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #ff6b35, #ff8f5e);
  color: #fff;
  font-size: 22px;
  font-weight: 900;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
}

.brand-name {
  font-size: 22px;
  font-weight: 800;
  color: #1a1a1a;
}

.register-tip {
  text-align: center;
  color: #ff6b35;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 28px;
}

.register-footer {
  text-align: center;
  margin-top: 16px;
  font-size: 13px;
  color: #999;
}
</style>
