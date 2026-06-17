<template>
  <div class="publish">
    <el-card class="publish-card">
      <template #header>
        <div class="card-header">
          <h2>{{ isEdit ? '编辑闲置' : '发闲置' }}</h2>
          <p class="hint">{{ isEdit ? '修改宝贝信息，再次上架' : '闲置别浪费，挂校校赚一笔' }}</p>
        </div>
      </template>
      <div v-loading="fetchingGoods">
        <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
          <el-form-item label="标题" prop="title">
            <el-input v-model="form.title" placeholder="给宝贝起个吸引人的标题" maxlength="100" show-word-limit />
          </el-form-item>
          <el-form-item label="描述" prop="description">
            <el-input v-model="form.description" type="textarea" :rows="4" placeholder="描述越详细，卖得越快~ 成色、配件、购买时间都可以写" />
          </el-form-item>
          <el-form-item label="售价" prop="price">
            <el-input-number v-model="form.price" :min="0.01" :precision="2" :step="1" />
            <span class="unit">元</span>
          </el-form-item>
          <el-form-item label="原价">
            <el-input-number v-model="form.original_price" :min="0" :precision="2" :step="1" />
            <span class="unit">元</span>
          </el-form-item>
          <el-form-item label="分类" prop="category_id">
            <el-select v-model="form.category_id" placeholder="选择分类">
              <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="校区" prop="campus_id">
            <el-select v-model="form.campus_id" placeholder="选择校区">
              <el-option v-for="c in campusList" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="联系方式" prop="contact_value">
            <div style="display: flex; gap: 12px; width: 100%">
              <el-select v-model="form.contact_type" style="width: 120px" placeholder="联系类型">
                <el-option label="手机号" value="phone" />
                <el-option label="微信" value="wechat" />
                <el-option label="QQ" value="qq" />
              </el-select>
              <el-input v-model="form.contact_value" placeholder="填写联系方式，买家下单后可交换" style="flex: 1" />
            </div>
          </el-form-item>
          <el-form-item label="成色" prop="condition">
            <el-radio-group v-model="form.condition">
              <el-radio value="new">全新</el-radio>
              <el-radio value="almost_new">几乎全新</el-radio>
              <el-radio value="lightly_used">轻微使用</el-radio>
              <el-radio value="well_used">明显使用</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="图片">
            <el-upload
              v-model:file-list="fileList"
              action=""
              :auto-upload="false"
              list-type="picture-card"
              accept="image/*"
              :limit="5"
            >
              <el-icon><Plus /></el-icon>
            </el-upload>
            <p class="upload-tip">最多5张，首张为封面</p>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="loading" @click="handleSubmit">
              {{ isEdit ? '保存修改' : '发布宝贝' }}
            </el-button>
            <el-button @click="$router.back()">取消</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from "vue"
import { useRouter, useRoute } from "vue-router"
import { goodsApi, campusApi } from "@/api"
import { useUserStore } from "@/stores/user"
import { ElMessage } from "element-plus"
import { Plus } from "@element-plus/icons-vue"

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const fetchingGoods = ref(false)
const fileList = ref([])
const categories = ref([])
const campusList = ref([])
const editGoodsId = ref(null)

const isEdit = computed(() => !!editGoodsId.value)

const form = reactive({
  title: "", description: "", price: null,
  original_price: 0, category_id: null, campus_id: null,
  contact_type: "phone", contact_value: "",
  condition: "lightly_used",
})

const rules = {
  title: [{ required: true, message: "请输入标题", trigger: "blur" }],
  price: [{ required: true, message: "请输入售价", trigger: "blur" }],
  category_id: [{ required: true, message: "请选择分类", trigger: "change" }],
  campus_id: [{ required: true, message: "请选择校区", trigger: "change" }],
  contact_value: [{ required: true, message: "请填写联系方式", trigger: "blur" }],
  condition: [{ required: true, message: "请选择成色", trigger: "change" }],
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    if (isEdit.value) {
      // 编辑模式：使用 FormData 提交（支持图片上传）
      const formData = new FormData()
      formData.append("title", form.title)
      formData.append("description", form.description)
      formData.append("price", form.price)
      formData.append("original_price", form.original_price)
      formData.append("category_id", form.category_id)
      formData.append("campus_id", form.campus_id)
      formData.append("contact_type", form.contact_type)
      formData.append("contact_value", form.contact_value)
      formData.append("condition", form.condition)
      // 只上传新选择的图片（非已有图片）
      fileList.value.forEach((f) => {
        if (f.raw) formData.append("images", f.raw)
      })
      await goodsApi.update(editGoodsId.value, formData)
      ElMessage.success("修改成功！")
      router.push("/user/goods")
    } else {
      // 新建模式：调用发布 API
      const formData = new FormData()
      Object.keys(form).forEach((k) => {
        if (form[k] !== null && form[k] !== undefined) formData.append(k, form[k])
      })
      fileList.value.forEach((f) => formData.append("images", f.raw))
      await goodsApi.publish(formData)
      ElMessage.success("发布成功！等买家来撩~")
      router.push("/goods")
    }
  } catch (e) { /* 已处理 */ } finally { loading.value = false }
}

onMounted(async () => {
  // 检查是否为编辑模式
  const id = route.query.id
  if (id) {
    editGoodsId.value = parseInt(id)
  }

  try {
    const [catRes, campusRes] = await Promise.all([
      goodsApi.getCategories(),
      campusApi.getList(),
    ])
    categories.value = catRes.data
    campusList.value = campusRes.data
    // 默认选择用户所在校区
    if (userStore.userInfo?.campus_id) {
      form.campus_id = userStore.userInfo.campus_id
    }
  } catch (e) { /* 静默 */ }

  // 编辑模式：加载商品数据
  if (editGoodsId.value) {
    fetchingGoods.value = true
    try {
      const res = await goodsApi.getDetail(editGoodsId.value)
      const goods = res.data
      form.title = goods.title || ""
      form.description = goods.description || ""
      form.price = goods.price
      form.original_price = goods.original_price || 0
      form.category_id = goods.category_id
      form.campus_id = goods.campus_id
      form.contact_type = goods.contact_type || "phone"
      form.contact_value = goods.contact_value || ""
      form.condition = goods.condition || "lightly_used"
      // 已有图片展示（不可编辑，仅展示）
      if (goods.images && goods.images.length > 0) {
        fileList.value = goods.images.map((img, idx) => ({
          name: `image_${idx}`,
          url: img.image_url,
          status: "success",
        }))
      }
    } catch (e) {
      ElMessage.error("加载商品信息失败")
    } finally {
      fetchingGoods.value = false
    }
  }
})
</script>

<style scoped>
.publish {
  max-width: 680px;
  margin: 0 auto;
}

.publish-card {
  border-radius: 12px;
}

.card-header h2 {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a1a;
}

.hint {
  font-size: 13px;
  color: #ff6b35;
  margin-top: 4px;
}

.unit {
  margin-left: 8px;
  color: #999;
  font-size: 13px;
}

.upload-tip {
  font-size: 12px;
  color: #bbb;
  margin-top: 4px;
}
</style>
