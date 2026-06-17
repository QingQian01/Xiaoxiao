<template>
  <div class="orders-page">
    <!-- 页面标题 -->
    <h2 class="page-title">交易记录</h2>

    <!-- 三个Tab：我买到的 / 我卖出的 / 我的闲置 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="trade-tabs">
      <el-tab-pane label="我买到的" name="buyer" />
      <el-tab-pane label="我卖出的" name="seller" />
      <el-tab-pane label="我的闲置" name="goods" />
    </el-tabs>

    <!-- ==================== 订单列表（买家/卖家） ==================== -->
    <template v-if="activeTab !== 'goods'">
      <div class="order-list" v-loading="loading">
        <div
          v-for="order in orders"
          :key="order.id"
          class="order-card"
          @click="showDetail(order)"
        >
          <!-- 订单卡片头部：订单号 + 状态 -->
          <div class="order-card-header">
            <span class="order-no">订单号：{{ order.order_no }}</span>
            <el-tag :type="statusType(order.status)" size="small" effect="dark">
              {{ statusLabel(order.status) }}
            </el-tag>
          </div>

          <!-- 订单卡片内容 -->
          <div class="order-card-body">
            <!-- 商品图片 -->
            <div class="order-goods-img">
              <img
                v-if="order.goods?.images?.length"
                :src="order.goods.images[0].image_url"
                alt="商品图"
              />
              <div v-else class="img-placeholder">
                <el-icon :size="28"><Picture /></el-icon>
              </div>
            </div>

            <!-- 商品信息 -->
            <div class="order-goods-info">
              <div class="goods-title">{{ order.goods?.title || '未知商品' }}</div>
              <div class="goods-meta">
                <span class="goods-price">¥{{ order.price }}</span>
                <span class="goods-campus" v-if="order.goods?.campus_name">
                  <el-icon><Location /></el-icon>{{ order.goods.campus_name }}
                </span>
              </div>
              <div class="goods-bottom">
                <span class="contact-status">
                  <span v-if="order.contact_exchanged" class="contact-exchanged">✓ 已交换联系方式</span>
                  <span v-else-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'buyer' && activeTab === 'buyer'" class="contact-pending">⏳ 等待卖家同意交换</span>
                  <span v-else-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'buyer' && activeTab === 'seller'" class="contact-pending">🔔 买家申请交换联系方式</span>
                  <span v-else-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'seller' && activeTab === 'seller'" class="contact-pending">⏳ 等待买家同意交换</span>
                  <span v-else-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'seller' && activeTab === 'buyer'" class="contact-pending">🔔 卖家申请交换联系方式</span>
                  <span v-else-if="order.contact_request_status === 'rejected' && activeTab === 'buyer'" class="contact-rejected">✗ 卖家拒绝交换</span>
                  <span v-else-if="order.contact_request_status === 'rejected' && activeTab === 'seller'" class="contact-rejected">✗ 买家拒绝交换</span>
                  <span v-else class="contact-not">未交换联系方式</span>
                </span>
                <span class="order-time">{{ formatDate(order.created_at) }}</span>
              </div>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="order-card-actions" @click.stop>
            <el-button size="small" round @click="showDetail(order)">详情</el-button>
            <!-- 买家：申请交换联系方式 -->
            <el-button
              v-if="!order.contact_exchanged && order.contact_request_status === 'none' && activeTab === 'buyer'"
              size="small" type="warning" round
              @click="handleRequestContact(order.id)"
            >申请交换联系方式</el-button>
            <!-- 卖家：申请交换联系方式 -->
            <el-button
              v-if="!order.contact_exchanged && order.contact_request_status === 'none' && activeTab === 'seller'"
              size="small" type="warning" round
              @click="handleRequestContact(order.id)"
            >申请交换联系方式</el-button>
            <!-- 买家发起申请后等待中 -->
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'buyer' && activeTab === 'buyer'"
              size="small" type="info" round disabled
            >等待卖家同意</el-button>
            <!-- 卖家发起申请后等待中 -->
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'seller' && activeTab === 'seller'"
              size="small" type="info" round disabled
            >等待买家同意</el-button>
            <!-- 买家：被卖家拒绝后可重新申请 -->
            <el-button
              v-if="order.contact_request_status === 'rejected' && activeTab === 'buyer'"
              size="small" type="warning" round
              @click="handleRequestContact(order.id)"
            >重新申请交换</el-button>
            <!-- 卖家：被买家拒绝后可重新申请 -->
            <el-button
              v-if="order.contact_request_status === 'rejected' && activeTab === 'seller'"
              size="small" type="warning" round
              @click="handleRequestContact(order.id)"
            >重新申请交换</el-button>
            <!-- 卖家审批买家发起的申请 -->
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'buyer' && activeTab === 'seller'"
              size="small" type="success" round
              @click="handleApproveContact(order.id, true)"
            >同意交换</el-button>
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'buyer' && activeTab === 'seller'"
              size="small" type="danger" round
              @click="handleApproveContact(order.id, false)"
            >拒绝交换</el-button>
            <!-- 买家审批卖家发起的申请 -->
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'seller' && activeTab === 'buyer'"
              size="small" type="success" round
              @click="handleApproveContact(order.id, true)"
            >同意交换</el-button>
            <el-button
              v-if="order.contact_request_status === 'requested' && order.contact_requested_by === 'seller' && activeTab === 'buyer'"
              size="small" type="danger" round
              @click="handleApproveContact(order.id, false)"
            >拒绝交换</el-button>
            <!-- 买家：一键支付 -->
            <el-button
              v-if="order.status === 'pending' && activeTab === 'buyer'"
              size="small" type="primary" round
              @click="openPayDialog(order)"
            >一键支付</el-button>
            <!-- 卖家：确认完成 -->
            <el-button
              v-if="order.status === 'paid' && activeTab === 'seller'"
              size="small" type="success" round
              @click="handleStatus(order.id, 'completed')"
            >确认完成</el-button>
            <!-- 卖家：标记异常 -->
            <el-button
              v-if="order.status === 'paid' && activeTab === 'seller'"
              size="small" type="danger" round
              @click="handleStatus(order.id, 'abnormal')"
            >标记异常</el-button>
            <!-- 双方：取消订单 -->
            <el-button
              v-if="['pending', 'paid'].includes(order.status)"
              size="small" round
              @click="handleStatus(order.id, 'cancelled')"
            >取消订单</el-button>
            <!-- 已完成：评价按钮 -->
            <el-button
              v-if="order.status === 'completed' && !hasMyReview(order)"
              size="small" type="warning" round
              @click="openReviewDialog(order)"
            >评价</el-button>
            <el-button
              v-if="order.status === 'completed' && hasMyReview(order)"
              size="small" type="info" round disabled
            >已评价</el-button>
          </div>
        </div>

        <!-- 空状态 -->
        <el-empty v-if="!loading && orders.length === 0" description="暂无订单记录" />
      </div>

      <!-- 分页 -->
      <div class="pagination" v-if="pagination.total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pagination.per_page"
          :total="pagination.total"
          background
          layout="prev, pager, next"
          @current-change="fetchOrders"
        />
      </div>
    </template>

    <!-- ==================== 我的闲置（商品管理） ==================== -->
    <template v-if="activeTab === 'goods'">
      <div class="goods-list" v-loading="goodsLoading">
        <div v-for="item in goodsList" :key="item.id" class="goods-card">
          <!-- 右上角状态标签 -->
          <el-tag
            :type="goodsStatusType(item.status)"
            class="goods-status-tag"
            effect="dark"
            size="small"
          >{{ goodsStatusLabel(item.status) }}</el-tag>

          <!-- 商品图片 -->
          <div class="goods-card-img">
            <img
              v-if="item.images?.length"
              :src="item.images[0].image_url"
              alt="商品图"
            />
            <div v-else class="img-placeholder">
              <el-icon :size="36"><Picture /></el-icon>
            </div>
          </div>

          <!-- 商品信息 -->
          <div class="goods-card-info">
            <div class="goods-card-title">{{ item.title }}</div>
            <div class="goods-card-meta">
              <span class="goods-card-price">¥{{ item.price }}</span>
              <span class="goods-card-original" v-if="item.original_price">
                ¥{{ item.original_price }}
              </span>
            </div>
            <div class="goods-card-detail">
              <span v-if="item.campus_name">
                <el-icon><Location /></el-icon>{{ item.campus_name }}
              </span>
              <span v-if="item.category_name">{{ item.category_name }}</span>
              <span v-if="item.condition">{{ item.condition }}</span>
              <span><el-icon><View /></el-icon>{{ item.view_count || 0 }}</span>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="goods-card-actions">
            <el-button size="small" type="primary" round @click="editGoods(item.id)">
              编辑
            </el-button>
            <el-button
              v-if="item.status === 'on_sale'"
              size="small" type="warning" round
              @click="toggleGoodsStatus(item.id, 'off_shelf')"
            >下架</el-button>
            <el-button
              v-if="item.status === 'off_shelf'"
              size="small" type="success" round
              @click="toggleGoodsStatus(item.id, 'on_sale')"
            >上架</el-button>
            <el-button size="small" type="danger" round @click="deleteGoods(item.id)">
              删除
            </el-button>
          </div>
        </div>

        <!-- 空状态 -->
        <el-empty v-if="!goodsLoading && goodsList.length === 0" description="暂无发布的商品" />
      </div>

      <!-- 分页 -->
      <div class="pagination" v-if="goodsPagination.total > 0">
        <el-pagination
          v-model:current-page="goodsCurrentPage"
          :page-size="goodsPagination.per_page"
          :total="goodsPagination.total"
          background
          layout="prev, pager, next"
          @current-change="fetchGoods"
        />
      </div>
    </template>

    <!-- ==================== 订单详情弹窗 ==================== -->
    <el-dialog v-model="detailVisible" title="订单详情" width="560px" class="detail-dialog">
      <template v-if="detailOrder">
        <!-- 订单流程进度条 -->
        <div class="order-steps">
          <div
            v-for="(step, idx) in orderSteps"
            :key="idx"
            :class="['step', { active: idx <= currentStepIndex, current: idx === currentStepIndex }]"
          >
            <div class="step-dot">
              <el-icon v-if="idx < currentStepIndex"><CircleCheck /></el-icon>
              <span v-else>{{ idx + 1 }}</span>
            </div>
            <div class="step-label">{{ step.label }}</div>
            <div v-if="idx < orderSteps.length - 1" class="step-line" :class="{ done: idx < currentStepIndex }"></div>
          </div>
        </div>

        <el-descriptions :column="1" border style="margin-top: 20px;">
          <el-descriptions-item label="订单号">{{ detailOrder.order_no }}</el-descriptions-item>
          <el-descriptions-item label="商品">{{ detailOrder.goods?.title }}</el-descriptions-item>
          <el-descriptions-item label="金额">
            <span class="detail-price">¥{{ detailOrder.price }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="statusType(detailOrder.status)" size="small" effect="dark">
              {{ statusLabel(detailOrder.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item
            v-if="detailOrder.contact_exchanged && detailOrder.seller_contact_type"
            label="卖家联系方式"
          >
            <span class="contact-info">
              {{ contactTypeMap[detailOrder.seller_contact_type] || detailOrder.seller_contact_type }}：
              <strong>{{ detailOrder.seller_contact_value }}</strong>
            </span>
          </el-descriptions-item>
          <el-descriptions-item v-if="!detailOrder.contact_exchanged" label="联系方式状态">
            <span v-if="detailOrder.contact_request_status === 'none'" class="contact-not">未申请交换</span>
            <span v-else-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'buyer' && activeTab === 'buyer'" class="contact-pending">已申请，等待卖家同意</span>
            <span v-else-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'buyer' && activeTab === 'seller'" class="contact-pending">买家已申请，等待您同意</span>
            <span v-else-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'seller' && activeTab === 'seller'" class="contact-pending">已申请，等待买家同意</span>
            <span v-else-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'seller' && activeTab === 'buyer'" class="contact-pending">卖家已申请，等待您同意</span>
            <span v-else-if="detailOrder.contact_request_status === 'rejected' && activeTab === 'buyer'" class="contact-rejected">卖家已拒绝交换</span>
            <span v-else-if="detailOrder.contact_request_status === 'rejected' && activeTab === 'seller'" class="contact-rejected">买家已拒绝交换</span>
          </el-descriptions-item>
          <el-descriptions-item v-if="detailOrder.buyer_note" label="买家留言">
            {{ detailOrder.buyer_note }}
          </el-descriptions-item>
          <el-descriptions-item v-if="detailOrder.seller_note" label="卖家备注">
            {{ detailOrder.seller_note }}
          </el-descriptions-item>
          <el-descriptions-item label="下单时间">{{ formatDate(detailOrder.created_at) }}</el-descriptions-item>
        </el-descriptions>

        <!-- 评价展示区 -->
        <div v-if="detailOrder.reviews?.length" class="reviews-section">
          <div class="reviews-title">交易评价</div>
          <div v-for="r in detailOrder.reviews" :key="r.id" class="review-item">
            <div class="review-header">
              <span class="reviewer-name">{{ r.reviewer_name }}</span>
              <el-rate :model-value="r.rating" disabled size="small" />
            </div>
            <div class="review-content" v-if="r.content">{{ r.content }}</div>
            <div class="review-time">{{ formatDate(r.created_at) }}</div>
          </div>
        </div>

        <!-- 操作按钮区 -->
        <div class="detail-actions" v-if="detailOrder.status !== 'cancelled' && detailOrder.status !== 'abnormal'">
          <!-- 买家：申请交换联系方式 -->
          <el-button
            v-if="!detailOrder.contact_exchanged && detailOrder.contact_request_status === 'none' && activeTab === 'buyer'"
            type="warning"
            @click="handleRequestContact(detailOrder.id)"
          >申请交换联系方式</el-button>
          <!-- 卖家：申请交换联系方式 -->
          <el-button
            v-if="!detailOrder.contact_exchanged && detailOrder.contact_request_status === 'none' && activeTab === 'seller'"
            type="warning"
            @click="handleRequestContact(detailOrder.id)"
          >申请交换联系方式</el-button>
          <!-- 买家被拒绝后重新申请 -->
          <el-button
            v-if="detailOrder.contact_request_status === 'rejected' && activeTab === 'buyer'"
            type="warning"
            @click="handleRequestContact(detailOrder.id)"
          >重新申请交换</el-button>
          <!-- 卖家被拒绝后重新申请 -->
          <el-button
            v-if="detailOrder.contact_request_status === 'rejected' && activeTab === 'seller'"
            type="warning"
            @click="handleRequestContact(detailOrder.id)"
          >重新申请交换</el-button>
          <!-- 卖家审批买家发起的申请 -->
          <el-button
            v-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'buyer' && activeTab === 'seller'"
            type="success"
            @click="handleApproveContact(detailOrder.id, true)"
          >同意交换</el-button>
          <el-button
            v-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'buyer' && activeTab === 'seller'"
            type="danger"
            @click="handleApproveContact(detailOrder.id, false)"
          >拒绝交换</el-button>
          <!-- 买家审批卖家发起的申请 -->
          <el-button
            v-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'seller' && activeTab === 'buyer'"
            type="success"
            @click="handleApproveContact(detailOrder.id, true)"
          >同意交换</el-button>
          <el-button
            v-if="detailOrder.contact_request_status === 'requested' && detailOrder.contact_requested_by === 'seller' && activeTab === 'buyer'"
            type="danger"
            @click="handleApproveContact(detailOrder.id, false)"
          >拒绝交换</el-button>
          <el-button
            v-if="detailOrder.status === 'pending' && activeTab === 'buyer'"
            type="primary"
            @click="openPayDialog(detailOrder); detailVisible = false"
          >一键支付</el-button>
          <el-button
            v-if="detailOrder.status === 'paid' && activeTab === 'seller'"
            type="success"
            @click="handleStatus(detailOrder.id, 'completed'); detailVisible = false"
          >确认完成</el-button>
          <el-button
            v-if="detailOrder.status === 'paid' && activeTab === 'seller'"
            type="danger"
            @click="handleStatus(detailOrder.id, 'abnormal'); detailVisible = false"
          >标记异常</el-button>
          <el-button
            v-if="['pending', 'paid'].includes(detailOrder.status)"
            @click="handleStatus(detailOrder.id, 'cancelled'); detailVisible = false"
          >取消订单</el-button>
          <!-- 已完成：评价 -->
          <el-button
            v-if="detailOrder.status === 'completed' && !hasMyReview(detailOrder)"
            type="warning"
            @click="openReviewDialog(detailOrder)"
          >评价交易对方</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- ==================== 评价弹窗 ==================== -->
    <el-dialog v-model="reviewDialogVisible" title="评价交易对方" width="480px" class="review-dialog">
      <div class="review-form">
        <div class="review-target">
          评价对象：<strong>{{ reviewTargetName }}</strong>
        </div>
        <div class="review-rating-row">
          <span class="rating-label">评分：</span>
          <el-rate v-model="reviewForm.rating" :texts="['很差','较差','一般','较好','很好']" show-text />
        </div>
        <el-input
          v-model="reviewForm.content"
          type="textarea"
          :rows="4"
          placeholder="分享您的交易体验（选填）"
          maxlength="500"
          show-word-limit
        />
      </div>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="reviewSubmitting" @click="submitReview">提交评价</el-button>
      </template>
    </el-dialog>

    <!-- ==================== 支付弹窗 ==================== -->
    <el-dialog
      v-model="payDialogVisible"
      title="收银台"
      width="440px"
      class="pay-dialog"
      :close-on-click-modal="false"
      @close="handlePayDialogClose"
    >
      <!-- 支付方式选择 -->
      <div v-if="payStep === 'select'" class="pay-select">
        <div class="pay-amount-row">
          <span class="pay-amount-label">支付金额</span>
          <span class="pay-amount-value">¥{{ payAmount }}</span>
        </div>
        <div class="pay-goods-name">{{ payGoodsTitle }}</div>
        <div class="pay-method-list">
          <div
            :class="['pay-method-item', { active: selectedPayMethod === 'wechat' }]"
            @click="selectedPayMethod = 'wechat'"
          >
            <svg class="pay-method-icon wechat-icon" viewBox="0 0 48 48" fill="none">
              <rect width="48" height="48" rx="8" fill="#07C160"/>
              <path d="M17.5 20.5a2 2 0 110-4 2 2 0 010 4zm8 0a2 2 0 110-4 2 2 0 010 4z" fill="#fff"/>
              <path d="M15 26c0-4.4 4.5-8 10-8s10 3.6 10 8-4.5 8-10 8c-1.2 0-2.3-.2-3.4-.5L17 35l1.2-2.8C16 30.8 15 28.5 15 26z" fill="#fff"/>
              <circle cx="20" cy="26" r="1.5" fill="#07C160"/>
              <circle cx="28" cy="26" r="1.5" fill="#07C160"/>
            </svg>
            <span class="pay-method-name">微信支付</span>
            <span class="pay-method-check" v-if="selectedPayMethod === 'wechat'">✓</span>
          </div>
          <div
            :class="['pay-method-item', { active: selectedPayMethod === 'alipay' }]"
            @click="selectedPayMethod = 'alipay'"
          >
            <svg class="pay-method-icon alipay-icon" viewBox="0 0 48 48" fill="none">
              <rect width="48" height="48" rx="8" fill="#1677FF"/>
              <path d="M34 22c-2.5-1-5.5-2-8.5-2.5 1.5-2.5 2.5-5.5 3-8.5h-6v-2h7v-2h-7V5h-3v4.5h-7v2h7v2h-6c.5 3 1.5 6 3 8.5-3 .5-6 1.5-8.5 2.5l1 2.5c3-1.5 6-2.5 9-3 1.5 2 3.5 3.5 6 4.5l1.5-2.5c-2-1-4-2.5-5.5-4.5 3 .5 6 1.5 9 3l1-2.5z" fill="#fff"/>
              <path d="M16 33h16v2.5H16V33z" fill="#fff"/>
            </svg>
            <span class="pay-method-name">支付宝</span>
            <span class="pay-method-check" v-if="selectedPayMethod === 'alipay'">✓</span>
          </div>
        </div>
        <el-button type="primary" class="pay-confirm-btn" @click="handleCreatePayment" :loading="payLoading">
          确认支付 ¥{{ payAmount }}
        </el-button>
      </div>

      <!-- 扫码支付 -->
      <div v-if="payStep === 'qrcode'" class="pay-qrcode">
        <div class="qrcode-header">
          <svg v-if="selectedPayMethod === 'wechat'" class="qrcode-pay-icon" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="8" fill="#07C160"/>
            <path d="M17.5 20.5a2 2 0 110-4 2 2 0 010 4zm8 0a2 2 0 110-4 2 2 0 010 4z" fill="#fff"/>
            <path d="M15 26c0-4.4 4.5-8 10-8s10 3.6 10 8-4.5 8-10 8c-1.2 0-2.3-.2-3.4-.5L17 35l1.2-2.8C16 30.8 15 28.5 15 26z" fill="#fff"/>
          </svg>
          <svg v-else class="qrcode-pay-icon" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="8" fill="#1677FF"/>
            <path d="M34 22c-2.5-1-5.5-2-8.5-2.5 1.5-2.5 2.5-5.5 3-8.5h-6v-2h7v-2h-7V5h-3v4.5h-7v2h7v2h-6c.5 3 1.5 6 3 8.5-3 .5-6 1.5-8.5 2.5l1 2.5c3-1.5 6-2.5 9-3 1.5 2 3.5 3.5 6 4.5l1.5-2.5c-2-1-4-2.5-5.5-4.5 3 .5 6 1.5 9 3l1-2.5z" fill="#fff"/>
          </svg>
          <span class="qrcode-pay-name">{{ paymentInfo?.pay_name }}</span>
        </div>
        <div class="qrcode-amount">¥{{ payAmount }}</div>
        <!-- 模拟二维码 -->
        <div class="qrcode-box">
          <canvas ref="qrcodeCanvas" width="200" height="200"></canvas>
        </div>
        <div class="qrcode-tip">
          请使用{{ paymentInfo?.pay_name }}扫描二维码完成支付
        </div>
        <div class="qrcode-scan-tip">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M1 4V1h3M20 1h3v3M1 20v3h3M20 23h3v-3"/>
          </svg>
          <span>模拟扫码：点击下方按钮模拟支付成功</span>
        </div>
        <el-button type="primary" class="pay-confirm-btn" @click="handleConfirmPayment" :loading="payLoading">
          模拟支付成功
        </el-button>
      </div>

      <!-- 支付成功 -->
      <div v-if="payStep === 'success'" class="pay-success">
        <div class="success-icon">
          <svg viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="32" r="30" fill="#52c41a"/>
            <path d="M20 32l8 8 16-16" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="success-text">支付成功</div>
        <div class="success-amount">¥{{ payAmount }}</div>
        <el-button type="primary" class="pay-confirm-btn" @click="payDialogVisible = false">完成</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from "vue"
import { useRouter } from "vue-router"
import { orderApi, goodsApi, userApi } from "@/api"
import { ElMessage, ElMessageBox } from "element-plus"
import { Picture, Location, View, CircleCheck } from "@element-plus/icons-vue"

const router = useRouter()

// ========== 订单相关状态 ==========
const loading = ref(false)
const orders = ref([])
const activeTab = ref("buyer")
const currentPage = ref(1)
const pagination = ref({ total: 0, per_page: 20 })
const detailVisible = ref(false)
const detailOrder = ref(null)

// ========== 闲置商品相关状态 ==========
const goodsLoading = ref(false)
const goodsList = ref([])
const goodsCurrentPage = ref(1)
const goodsPagination = ref({ total: 0, per_page: 20 })

// ========== 订单流程进度 ==========
const orderSteps = [
  { key: "pending", label: "已下单" },
  { key: "paid", label: "已付款" },
  { key: "completed", label: "已完成" },
]

const currentStepIndex = computed(() => {
  if (!detailOrder.value) return 0
  const s = detailOrder.value.status
  if (s === "completed") return 2
  if (s === "paid") return 1
  if (s === "pending") return 0
  // cancelled / abnormal 回退到对应步骤
  return 0
})

// ========== 订单状态映射 ==========
const statusMap = {
  pending: { label: "待付款", type: "warning" },
  paid: { label: "已付款", type: "" },
  completed: { label: "已完成", type: "success" },
  abnormal: { label: "交易异常", type: "danger" },
  cancelled: { label: "已取消", type: "info" },
}
const contactTypeMap = { phone: "手机号", wechat: "微信", qq: "QQ" }

function statusLabel(status) { return statusMap[status]?.label || status }
function statusType(status) { return statusMap[status]?.type || "" }

// ========== 商品状态映射 ==========
const goodsStatusMap = {
  on_sale: { label: "在售", type: "success" },
  reserved: { label: "已预留", type: "warning" },
  sold: { label: "已售", type: "info" },
  off_shelf: { label: "已下架", type: "danger" },
}

function goodsStatusLabel(status) { return goodsStatusMap[status]?.label || status }
function goodsStatusType(status) { return goodsStatusMap[status]?.type || "" }

// ========== 工具函数 ==========
function formatDate(dateStr) {
  return dateStr ? new Date(dateStr).toLocaleString("zh-CN") : ""
}

// ========== Tab切换 ==========
function handleTabChange() {
  currentPage.value = 1
  goodsCurrentPage.value = 1
  if (activeTab.value === "goods") {
    fetchGoods()
  } else {
    fetchOrders()
  }
}

// ========== 获取订单列表 ==========
async function fetchOrders() {
  loading.value = true
  try {
    const res = await orderApi.getList({
      role: activeTab.value,
      page: currentPage.value,
      per_page: 20,
    })
    orders.value = res.data.items
    pagination.value = {
      total: res.data.total,
      per_page: res.data.per_page,
      page: res.data.page,
      pages: res.data.pages,
    }
  } catch (e) {
    // 静默处理
  } finally {
    loading.value = false
  }
}

// ========== 获取闲置商品列表 ==========
async function fetchGoods() {
  goodsLoading.value = true
  try {
    const res = await goodsApi.getList({
      seller_id: "me",
      page: goodsCurrentPage.value,
      per_page: 20,
    })
    goodsList.value = res.data.items
    goodsPagination.value = {
      total: res.data.total,
      per_page: res.data.per_page,
      page: res.data.page,
      pages: res.data.pages,
    }
  } catch (e) {
    // 静默处理
  } finally {
    goodsLoading.value = false
  }
}

// ========== 订单详情 ==========
async function showDetail(row) {
  try {
    const res = await orderApi.getDetail(row.id)
    detailOrder.value = res.data
    detailVisible.value = true
  } catch (e) { /* 已处理 */ }
}

// ========== 申请交换联系方式（买卖双方均可） ==========
async function handleRequestContact(orderId) {
  const role = activeTab.value === 'buyer' ? '卖家' : '买家'
  try {
    await ElMessageBox.confirm(
      `确认向${role}申请交换联系方式？${role}同意后双方将获得联系方式`,
      "申请交换联系方式",
      { type: "info" }
    )
    const res = await orderApi.requestContact(orderId)
    if (res.data.contact_exchanged) {
      ElMessage.success("联系方式交换成功！")
    } else {
      ElMessage.success(`已发送申请，等待${role}同意`)
    }
    detailOrder.value = res.data
    fetchOrders()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

// ========== 卖家同意/拒绝交换联系方式 ==========
async function handleApproveContact(orderId, approved) {
  const label = approved ? "同意" : "拒绝"
  try {
    await ElMessageBox.confirm(`确认${label}交换联系方式？`, "提示", { type: "warning" })
    const res = await orderApi.approveContact(orderId, { approved })
    ElMessage.success(approved ? "已同意交换联系方式" : "已拒绝交换联系方式")
    detailOrder.value = res.data
    fetchOrders()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

// ========== 订单状态操作 ==========
async function handleStatus(orderId, status) {
  const actionLabels = {
    paid: "确认付款",
    completed: "确认完成",
    abnormal: "标记交易异常",
    cancelled: "取消订单",
  }
  try {
    await ElMessageBox.confirm(`确认${actionLabels[status]}？`, "提示", { type: "warning" })
    await orderApi.updateStatus(orderId, { status })
    ElMessage.success("操作成功")
    fetchOrders()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

// ========== 编辑商品（跳转到编辑页） ==========
function editGoods(id) {
  router.push(`/goods/publish?id=${id}`)
}

// ========== 上架/下架商品 ==========
async function toggleGoodsStatus(id, newStatus) {
  const label = newStatus === "off_shelf" ? "下架" : "上架"
  try {
    await ElMessageBox.confirm(`确认${label}该商品？`, "提示", { type: "warning" })
    const fd = new FormData()
    fd.append("status", newStatus)
    await goodsApi.update(id, fd)
    ElMessage.success(`${label}成功`)
    fetchGoods()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

// ========== 删除商品 ==========
async function deleteGoods(id) {
  try {
    await ElMessageBox.confirm("确认删除该商品？删除后不可恢复", "提示", { type: "error" })
    await goodsApi.delete(id)
    ElMessage.success("删除成功")
    fetchGoods()
  } catch (e) { if (e !== "cancel") { /* 已处理 */ } }
}

// ========== 评价相关 ==========
const reviewDialogVisible = ref(false)
const reviewSubmitting = ref(false)
const reviewForm = ref({ rating: 5, content: "" })
const reviewOrderId = ref(null)
const reviewTargetId = ref(null)
const reviewTargetName = ref("")

function hasMyReview(order) {
  // 简单判断：当前用户是否已在 reviews 中
  const myId = JSON.parse(localStorage.getItem("user_info") || "{}").id
  return order.reviews?.some(r => r.reviewer_id === myId)
}

function openReviewDialog(order) {
  const myId = JSON.parse(localStorage.getItem("user_info") || "{}").id
  // 评价对象是交易对方
  if (order.buyer_id === myId) {
    reviewTargetId.value = order.seller_id
    reviewTargetName.value = order.seller_name || "卖家"
  } else {
    reviewTargetId.value = order.buyer_id
    reviewTargetName.value = order.buyer_name || "买家"
  }
  reviewOrderId.value = order.id
  reviewForm.value = { rating: 5, content: "" }
  reviewDialogVisible.value = true
}

async function submitReview() {
  if (reviewForm.value.rating < 1) {
    ElMessage.warning("请选择评分")
    return
  }
  reviewSubmitting.value = true
  try {
    await userApi.createReview({
      order_id: reviewOrderId.value,
      reviewed_id: reviewTargetId.value,
      rating: reviewForm.value.rating,
      content: reviewForm.value.content,
    })
    ElMessage.success("评价成功")
    reviewDialogVisible.value = false
    // 刷新订单详情
    if (detailOrder.value?.id === reviewOrderId.value) {
      const res = await orderApi.getDetail(reviewOrderId.value)
      detailOrder.value = res.data
    }
    fetchOrders()
  } catch (e) {
    // 已处理
  } finally {
    reviewSubmitting.value = false
  }
}

// ========== 支付相关 ==========
const payDialogVisible = ref(false)
const payStep = ref("select") // select -> qrcode -> success
const payLoading = ref(false)
const selectedPayMethod = ref("wechat")
const payAmount = ref("0")
const payGoodsTitle = ref("")
const paymentInfo = ref(null)
const payOrderId = ref(null)
const qrcodeCanvas = ref(null)

function openPayDialog(order) {
  payOrderId.value = order.id
  payAmount.value = order.price
  payGoodsTitle.value = order.goods?.title || ""
  payStep.value = "select"
  selectedPayMethod.value = "wechat"
  paymentInfo.value = null
  payDialogVisible.value = true
}

function handlePayDialogClose() {
  // 如果正在扫码中关闭，不做特殊处理
  payStep.value = "select"
}

async function handleCreatePayment() {
  payLoading.value = true
  try {
    const res = await orderApi.createPayment(payOrderId.value, {
      pay_method: selectedPayMethod.value,
    })
    paymentInfo.value = res.data
    payStep.value = "qrcode"
    // 等待DOM更新后绘制二维码
    await nextTick()
    drawQRCode(res.data.qr_url)
  } catch (e) {
    ElMessage.error("创建支付失败")
  } finally {
    payLoading.value = false
  }
}

function drawQRCode(url) {
  // 使用Canvas绘制模拟二维码
  const canvas = qrcodeCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext("2d")
  const size = 200
  const moduleCount = 25
  const moduleSize = size / moduleCount

  ctx.clearRect(0, 0, size, size)
  ctx.fillStyle = "#fff"
  ctx.fillRect(0, 0, size, size)

  // 基于URL生成伪随机二维码图案
  let seed = 0
  for (let i = 0; i < url.length; i++) {
    seed = ((seed << 5) - seed + url.charCodeAt(i)) | 0
  }
  function pseudoRandom() {
    seed = (seed * 16807 + 0) % 2147483647
    return (seed & 1) === 0
  }

  const isWechat = selectedPayMethod.value === "wechat"
  const darkColor = isWechat ? "#07C160" : "#1677FF"

  // 绘制定位图案（三个角）
  function drawFinderPattern(x, y) {
    // 外框
    ctx.fillStyle = darkColor
    ctx.fillRect(x * moduleSize, y * moduleSize, 7 * moduleSize, 7 * moduleSize)
    // 白色内框
    ctx.fillStyle = "#fff"
    ctx.fillRect((x + 1) * moduleSize, (y + 1) * moduleSize, 5 * moduleSize, 5 * moduleSize)
    // 中心
    ctx.fillStyle = darkColor
    ctx.fillRect((x + 2) * moduleSize, (y + 2) * moduleSize, 3 * moduleSize, 3 * moduleSize)
  }

  drawFinderPattern(0, 0)
  drawFinderPattern(moduleCount - 7, 0)
  drawFinderPattern(0, moduleCount - 7)

  // 绘制数据区域
  ctx.fillStyle = darkColor
  for (let row = 0; row < moduleCount; row++) {
    for (let col = 0; col < moduleCount; col++) {
      // 跳过定位图案区域
      if ((row < 8 && col < 8) || (row < 8 && col >= moduleCount - 8) || (row >= moduleCount - 8 && col < 8)) continue
      if (pseudoRandom()) {
        ctx.fillRect(col * moduleSize, row * moduleSize, moduleSize, moduleSize)
      }
    }
  }

  // 中心logo
  const centerX = size / 2
  const centerY = size / 2
  const logoSize = 36
  ctx.fillStyle = "#fff"
  ctx.beginPath()
  ctx.roundRect(centerX - logoSize / 2 - 4, centerY - logoSize / 2 - 4, logoSize + 8, logoSize + 8, 6)
  ctx.fill()
  ctx.fillStyle = darkColor
  ctx.beginPath()
  ctx.roundRect(centerX - logoSize / 2, centerY - logoSize / 2, logoSize, logoSize, 4)
  ctx.fill()
  // logo文字
  ctx.fillStyle = "#fff"
  ctx.font = "bold 12px sans-serif"
  ctx.textAlign = "center"
  ctx.textBaseline = "middle"
  ctx.fillText(isWechat ? "微信" : "支付宝", centerX, centerY)
}

async function handleConfirmPayment() {
  payLoading.value = true
  try {
    await orderApi.confirmPayment(payOrderId.value, {
      payment_no: paymentInfo.value.payment_no,
    })
    payStep.value = "success"
    ElMessage.success("支付成功")
    fetchOrders()
  } catch (e) {
    ElMessage.error("支付失败，请重试")
  } finally {
    payLoading.value = false
  }
}

// ========== 初始化 ==========
onMounted(fetchOrders)
</script>

<style scoped>
/* ========== 页面整体 ========== */
.orders-page {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px 16px;
}

.page-title {
  font-size: 26px;
  font-weight: 700;
  color: #2c2c2c;
  margin-bottom: 8px;
  position: relative;
  padding-left: 16px;
}

.page-title::before {
  content: "";
  position: absolute;
  left: 0;
  top: 4px;
  bottom: 4px;
  width: 4px;
  border-radius: 2px;
  background: #ff6b35;
}

/* ========== Tab样式 ========== */
.trade-tabs :deep(.el-tabs__item) {
  font-size: 15px;
  font-weight: 600;
}

.trade-tabs :deep(.el-tabs__active-bar) {
  background-color: #ff6b35;
}

.trade-tabs :deep(.el-tabs__item.is-active) {
  color: #ff6b35;
}

.trade-tabs :deep(.el-tabs__item:hover) {
  color: #ff6b35;
}

/* ========== 订单卡片 ========== */
.order-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  padding: 16px 20px;
  cursor: pointer;
  transition: box-shadow 0.25s, transform 0.15s;
  border: 1px solid #f0f0f0;
}

.order-card:hover {
  box-shadow: 0 4px 20px rgba(255, 107, 53, 0.12);
  transform: translateY(-1px);
}

.order-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px dashed #eee;
}

.order-no {
  font-size: 13px;
  color: #888;
}

.order-card-body {
  display: flex;
  gap: 16px;
}

.order-goods-img {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  background: #f7f7f7;
}

.order-goods-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.img-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
  background: #f7f7f7;
}

.order-goods-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.goods-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.goods-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 4px;
}

.goods-price {
  font-size: 18px;
  font-weight: 700;
  color: #ff6b35;
}

.goods-campus {
  font-size: 12px;
  color: #999;
  display: flex;
  align-items: center;
  gap: 2px;
}

.goods-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 4px;
}

.contact-status {
  font-size: 12px;
}

.contact-exchanged {
  color: #52c41a;
  font-weight: 600;
}

.contact-pending {
  color: #faad14;
  font-weight: 600;
}

.contact-rejected {
  color: #ff4d4f;
  font-weight: 600;
}

.contact-not {
  color: #bbb;
}

.order-time {
  font-size: 12px;
  color: #bbb;
}

.order-card-actions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #eee;
  flex-wrap: wrap;
}

/* ========== 闲置商品卡片 ========== */
.goods-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
}

.goods-card {
  position: relative;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  overflow: hidden;
  transition: box-shadow 0.25s, transform 0.15s;
  border: 1px solid #f0f0f0;
  display: flex;
  flex-direction: column;
}

.goods-card:hover {
  box-shadow: 0 6px 24px rgba(255, 107, 53, 0.15);
  transform: translateY(-2px);
}

.goods-status-tag {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
  border-radius: 10px;
}

.goods-card-img {
  width: 100%;
  height: 180px;
  overflow: hidden;
  background: #f7f7f7;
}

.goods-card-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.goods-card:hover .goods-card-img img {
  transform: scale(1.05);
}

.goods-card-img .img-placeholder {
  height: 100%;
}

.goods-card-info {
  padding: 14px 16px 10px;
  flex: 1;
}

.goods-card-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding-right: 60px;
}

.goods-card-meta {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-top: 6px;
}

.goods-card-price {
  font-size: 20px;
  font-weight: 700;
  color: #ff6b35;
}

.goods-card-original {
  font-size: 13px;
  color: #bbb;
  text-decoration: line-through;
}

.goods-card-detail {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 8px;
  font-size: 12px;
  color: #999;
}

.goods-card-detail span {
  display: flex;
  align-items: center;
  gap: 2px;
}

.goods-card-actions {
  display: flex;
  gap: 6px;
  padding: 10px 16px 14px;
  flex-wrap: wrap;
}

/* ========== 分页 ========== */
.pagination {
  display: flex;
  justify-content: center;
  margin-top: 28px;
}

.pagination :deep(.el-pagination .el-pager li.is-active) {
  background-color: #ff6b35;
  border-color: #ff6b35;
}

/* ========== 弹窗中的联系方式 ========== */
.contact-info {
  color: #ff6b35;
  font-weight: 600;
}

.detail-price {
  font-size: 18px;
  font-weight: 700;
  color: #ff6b35;
}

/* ========== 订单流程进度条 ========== */
.order-steps {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 8px 0 4px;
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  flex: 1;
}

.step-dot {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  color: #bbb;
  background: #f0f0f0;
  border: 2px solid #e0e0e0;
  transition: all 0.3s;
  z-index: 1;
}

.step.active .step-dot {
  color: #fff;
  background: #ff6b35;
  border-color: #ff6b35;
}

.step.current .step-dot {
  box-shadow: 0 0 0 4px rgba(255, 107, 53, 0.2);
}

.step-label {
  margin-top: 6px;
  font-size: 12px;
  color: #999;
  white-space: nowrap;
}

.step.active .step-label {
  color: #ff6b35;
  font-weight: 600;
}

.step-line {
  position: absolute;
  top: 15px;
  left: calc(50% + 20px);
  width: calc(100% - 40px);
  height: 2px;
  background: #e0e0e0;
  z-index: 0;
}

.step-line.done {
  background: #ff6b35;
}

/* ========== 弹窗操作按钮 ========== */
.detail-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

/* ========== 按钮主色调覆盖 ========== */
.orders-page :deep(.el-button--primary) {
  --el-button-bg-color: #ff6b35;
  --el-button-border-color: #ff6b35;
  --el-button-hover-bg-color: #e85d2b;
  --el-button-hover-border-color: #e85d2b;
  --el-button-active-bg-color: #d4521f;
  --el-button-active-border-color: #d4521f;
}

.orders-page :deep(.el-button--warning) {
  --el-button-bg-color: #ff9a5c;
  --el-button-border-color: #ff9a5c;
  --el-button-hover-bg-color: #ff6b35;
  --el-button-hover-border-color: #ff6b35;
}

.orders-page :deep(.el-button--success) {
  --el-button-bg-color: #67c23a;
  --el-button-border-color: #67c23a;
}

/* ========== 评价展示 ========== */
.reviews-section {
  margin-top: 16px;
  padding: 14px 16px;
  background: #fafafa;
  border-radius: 8px;
}

.reviews-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 10px;
}

.review-item {
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.review-item:last-child {
  border-bottom: none;
}

.review-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.reviewer-name {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.review-content {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  margin: 4px 0;
}

.review-time {
  font-size: 11px;
  color: #bbb;
}

/* ========== 评价弹窗 ========== */
.review-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.review-target {
  font-size: 14px;
  color: #333;
}

.review-rating-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rating-label {
  font-size: 14px;
  color: #333;
  white-space: nowrap;
}

/* ========== 支付弹窗 ========== */
.pay-dialog :deep(.el-dialog__header) {
  text-align: center;
  font-weight: 700;
}

.pay-dialog :deep(.el-dialog__body) {
  padding: 20px 30px 30px;
}

.pay-select,
.pay-qrcode,
.pay-success {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.pay-amount-row {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 4px;
}

.pay-amount-label {
  font-size: 14px;
  color: #999;
}

.pay-amount-value {
  font-size: 32px;
  font-weight: 700;
  color: #ff6b35;
}

.pay-goods-name {
  font-size: 13px;
  color: #999;
  margin-bottom: 20px;
}

.pay-method-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.pay-method-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.pay-method-item:hover {
  border-color: #ff9a5c;
}

.pay-method-item.active {
  border-color: #ff6b35;
  background: #fff8f5;
}

.pay-method-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  flex-shrink: 0;
}

.pay-method-name {
  flex: 1;
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.pay-method-check {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #ff6b35;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
}

.pay-confirm-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 22px;
  background: #ff6b35 !important;
  border-color: #ff6b35 !important;
}

.pay-confirm-btn:hover {
  background: #e85d2b !important;
  border-color: #e85d2b !important;
}

/* 扫码支付 */
.qrcode-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.qrcode-pay-icon {
  width: 32px;
  height: 32px;
  border-radius: 6px;
}

.qrcode-pay-name {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.qrcode-amount {
  font-size: 28px;
  font-weight: 700;
  color: #ff6b35;
  margin-bottom: 16px;
}

.qrcode-box {
  width: 200px;
  height: 200px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 12px;
}

.qrcode-box canvas {
  width: 100%;
  height: 100%;
}

.qrcode-tip {
  font-size: 13px;
  color: #666;
  margin-bottom: 12px;
}

.qrcode-scan-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #ff6b35;
  background: #fff8f5;
  padding: 8px 14px;
  border-radius: 8px;
  margin-bottom: 16px;
}

/* 支付成功 */
.success-icon {
  margin-bottom: 12px;
}

.success-icon svg {
  width: 64px;
  height: 64px;
}

.success-text {
  font-size: 20px;
  font-weight: 700;
  color: #52c41a;
  margin-bottom: 4px;
}

.success-amount {
  font-size: 24px;
  font-weight: 700;
  color: #ff6b35;
  margin-bottom: 24px;
}
</style>
