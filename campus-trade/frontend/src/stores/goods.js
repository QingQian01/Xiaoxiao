import { defineStore } from "pinia";
import { ref } from "vue";
import { goodsApi } from "@/api";

export const useGoodsStore = defineStore("goods", () => {
  const goodsList = ref([]);
  const currentGoods = ref(null);
  const categories = ref([]);
  const pagination = ref({ total: 0, page: 1, per_page: 20, pages: 0 });

  async function fetchGoods(params = {}) {
    const res = await goodsApi.getList(params);
    goodsList.value = res.data.items;
    pagination.value = {
      total: res.data.total,
      page: res.data.page,
      per_page: res.data.per_page,
      pages: res.data.pages,
    };
  }

  async function fetchGoodsDetail(id) {
    const res = await goodsApi.getDetail(id);
    currentGoods.value = res.data;
  }

  async function fetchCategories() {
    const res = await goodsApi.getCategories();
    categories.value = res.data;
  }

  async function publishGoods(formData) {
    const res = await goodsApi.publish(formData);
    return res.data;
  }

  return { goodsList, currentGoods, categories, pagination, fetchGoods, fetchGoodsDetail, fetchCategories, publishGoods };
});
