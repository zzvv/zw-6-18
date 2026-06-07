<template>
  <div>
    <h2>订单管理</h2>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="service_date" label="服务时间" width="160" />
      <el-table-column prop="customer_id" label="客户ID" width="80" />
      <el-table-column prop="worker_id" label="工人ID" width="80" />
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="openAssign(row)">分配</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="分配工人" width="600px" @open="onDialogOpen">
      <div v-if="currentOrder" class="order-info">
        <div class="info-row">
          <span class="label">订单号：</span>
          <span>{{ currentOrder.order_no }}</span>
        </div>
        <div class="info-row">
          <span class="label">订单地址：</span>
          <span class="address">{{ currentOrder.address }}</span>
        </div>
      </div>

      <el-tabs v-model="activeTab" class="mt-4">
        <el-tab-pane label="推荐工人" name="recommend">
          <div v-if="recommendWorkers.length > 0" class="worker-list">
            <div
              v-for="w in recommendWorkers"
              :key="w.id"
              class="worker-card"
              :class="{ 'worker-matched': w.area_matched, 'worker-mismatched': w.area_matched === false, 'worker-selected': workerId === w.id }"
              @click="selectWorker(w.id)"
            >
              <div class="worker-header">
                <span class="worker-name">{{ w.real_name }} ({{ w.username }})</span>
                <el-tag v-if="w.area_matched" type="success" effect="dark" size="small">服务区域匹配</el-tag>
                <el-tag v-else-if="w.area_matched === false" type="danger" effect="dark" size="small">服务区域不匹配</el-tag>
              </div>
              <div class="worker-detail">
                <span>服务区域：<strong>{{ w.service_area || '未设置' }}</strong></span>
                <span v-if="w.order_district">订单行政区：<strong>{{ w.order_district }}</strong></span>
              </div>
              <div class="worker-detail">
                <span>评分：{{ w.rating?.toFixed(1) }} / 5.0</span>
                <span>经验：{{ w.experience }}年</span>
                <span>评价数：{{ w.review_count }}</span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无推荐工人" />
        </el-tab-pane>

        <el-tab-pane label="全部工人" name="all">
          <el-select v-model="workerId" placeholder="选择工人" style="width: 100%">
            <el-option
              v-for="w in workers"
              :key="w.id"
              :value="w.id"
            >
              <span style="display: flex; justify-content: space-between; align-items: center; width: 100%;">
                <span>{{ w.real_name }} ({{ w.username }})</span>
                <el-tag v-if="w.area_matched" type="success" effect="dark" size="small" style="margin-left: 8px;">匹配</el-tag>
                <el-tag v-else-if="w.area_matched === false" type="danger" effect="dark" size="small" style="margin-left: 8px;">不匹配</el-tag>
              </span>
            </el-option>
          </el-select>
          <div v-if="selectedWorkerInfo" class="selected-info">
            <div class="info-row">
              <span class="label">服务区域：</span>
              <span>
                <strong>{{ selectedWorkerInfo.service_area || '未设置' }}</strong>
                <el-tag v-if="selectedWorkerInfo.area_matched" type="success" effect="dark" size="small" style="margin-left: 8px;">匹配</el-tag>
                <el-tag v-else-if="selectedWorkerInfo.area_matched === false" type="danger" effect="dark" size="small" style="margin-left: 8px;">不匹配</el-tag>
              </span>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>

      <el-alert
        v-if="showMismatchWarning"
        type="error"
        :closable="false"
        show-icon
        class="mismatch-warning"
      >
        <template #title>
          <strong>服务区域不匹配警告</strong>
        </template>
        当前选择的家政人员服务区域（{{ mismatchInfo.worker_service_area }}）与订单地址行政区（{{ mismatchInfo.order_district }}）不在同一区域，该人员可能无法上门服务。
        <br />
        请确认是否仍要分配此订单？
      </el-alert>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign" :disabled="!workerId">
          {{ showMismatchWarning ? '确认强制分配' : '确认分配' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const orders = ref([])
const workers = ref([])
const recommendWorkers = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const workerId = ref(null)
const activeTab = ref('recommend')
const showMismatchWarning = ref(false)
const mismatchInfo = ref({ order_district: '', worker_service_area: '' })

const selectedWorkerInfo = computed(() => {
  if (!workerId.value) return null
  return workers.value.find(w => w.id === workerId.value) || recommendWorkers.value.find(w => w.id === workerId.value)
})

onMounted(async () => {
  orders.value = await request.get('/admin/orders')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

async function openAssign(row) {
  currentOrder.value = row
  workerId.value = null
  showMismatchWarning.value = false
  dialogVisible.value = true
}

async function onDialogOpen() {
  if (!currentOrder.value) return
  try {
    workers.value = await request.get('/admin/workers/for-assign?order_id=' + currentOrder.value.id)
    recommendWorkers.value = await request.get('/admin/orders/' + currentOrder.value.id + '/recommend-workers')
  } catch (e) {
    console.error(e)
  }
}

function selectWorker(id) {
  workerId.value = id
  const info = workers.value.find(w => w.id === id) || recommendWorkers.value.find(w => w.id === id)
  if (info && info.area_matched === false) {
    showMismatchWarning.value = true
    mismatchInfo.value = {
      order_district: info.order_district || '未知',
      worker_service_area: info.service_area || '未设置'
    }
  } else {
    showMismatchWarning.value = false
  }
}

async function submitAssign() {
  if (!workerId.value) return
  const info = workers.value.find(w => w.id === workerId.value) || recommendWorkers.value.find(w => w.id === workerId.value)
  const isMismatched = info && info.area_matched === false

  if (isMismatched && !showMismatchWarning.value) {
    showMismatchWarning.value = true
    mismatchInfo.value = {
      order_district: info.order_district || '未知',
      worker_service_area: info.service_area || '未设置'
    }
    return
  }

  if (isMismatched) {
    try {
      await ElMessageBox.confirm(
        `该家政人员服务区域（${info.service_area}）与订单地址行政区（${info.order_district || '未知'}）不在同一区域，可能导致无法上门服务。确认要强制分配吗？`,
        '区域不匹配确认',
        {
          confirmButtonText: '强制分配',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
    } catch {
      return
    }
  }

  try {
    const forceParam = isMismatched ? '&force_assign=true' : ''
    await request.post('/admin/orders/' + currentOrder.value.id + '/assign?worker_id=' + workerId.value + forceParam)
    ElMessage.success('分配成功')
    dialogVisible.value = false
    orders.value = await request.get('/admin/orders')
  } catch (err) {
    if (err.areaError) {
      mismatchInfo.value = {
        order_district: err.areaError.order_district || '未知',
        worker_service_area: err.areaError.worker_service_area || '未设置'
      }
      showMismatchWarning.value = true
    }
  }
}
</script>

<style scoped>
.order-info {
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 4px;
  margin-bottom: 16px;
}
.info-row {
  margin: 4px 0;
}
.label {
  color: #606266;
  font-weight: 500;
}
.address {
  color: #303133;
  font-weight: 500;
}
.worker-list {
  max-height: 400px;
  overflow-y: auto;
}
.worker-card {
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px 16px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.2s;
}
.worker-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}
.worker-card.worker-selected {
  border-color: #409eff;
  background: #ecf5ff;
}
.worker-card.worker-matched {
  border-left: 4px solid #67c23a;
}
.worker-card.worker-mismatched {
  border-left: 4px solid #f56c6c;
  background: #fef0f0;
}
.worker-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}
.worker-name {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}
.worker-detail {
  display: flex;
  gap: 20px;
  color: #606266;
  font-size: 13px;
  margin-top: 4px;
}
.selected-info {
  margin-top: 12px;
  padding: 10px 12px;
  background: #f5f7fa;
  border-radius: 4px;
}
.mismatch-warning {
  margin-top: 16px;
}
.mt-4 {
  margin-top: 16px;
}
</style>
