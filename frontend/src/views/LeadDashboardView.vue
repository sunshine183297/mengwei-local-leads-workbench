<template>
  <div class="space-y-5">
    <section class="flex flex-wrap items-start justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div>
        <p class="text-xs font-semibold tracking-[0.18em] text-blue-600">LEAD FOLLOW-UP</p>
        <h1 class="mt-2 text-2xl font-semibold text-slate-900">把已有客户资料整理清楚</h1>
        <p class="mt-2 text-sm leading-6 text-slate-500">记录跟进状态、负责人和下次联系时间；不抓取客户，也不自动发送消息。</p>
      </div>
      <div class="flex flex-wrap gap-2">
        <input ref="fileInput" class="hidden" type="file" accept=".csv,.xlsx" @change="handleImportFile" />
        <el-button @click="downloadTemplate">下载导入模板</el-button>
        <el-button :loading="importing" @click="fileInput?.click()">导入 CSV/XLSX</el-button>
        <el-dropdown @command="exportLeads">
          <el-button>导出备份</el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="xlsx">导出 XLSX</el-dropdown-item>
              <el-dropdown-item command="csv">导出 CSV</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="primary" @click="openCreateDialog">新增客户</el-button>
      </div>
    </section>

    <section class="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
      <div v-for="card in statCards" :key="card.label" class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <p class="text-sm text-slate-500">{{ card.label }}</p>
        <div class="mt-3 flex items-end justify-between">
          <strong class="text-3xl font-semibold" :class="card.color">{{ card.value }}</strong>
          <span class="text-xs text-slate-400">条</span>
        </div>
      </div>
    </section>

    <section class="rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div class="flex flex-wrap items-center gap-3 border-b border-slate-100 p-4">
        <el-input
          v-model="filters.q"
          clearable
          class="!w-72"
          placeholder="搜索客户、联系方式、沟通记录"
          @keyup.enter="loadData"
          @clear="loadData"
        />
        <el-select v-model="filters.status" clearable class="!w-40" placeholder="全部跟进状态" @change="loadData">
          <el-option v-for="option in statusOptions" :key="option.value" :label="option.label" :value="option.value" />
        </el-select>
        <el-button type="primary" plain @click="loadData">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
        <span class="ml-auto text-xs text-slate-400">当前显示 {{ leads.length }} 条</span>
      </div>

      <el-table v-loading="loading" :data="leads" empty-text="还没有客户线索，可以手工新增或导入表格">
        <el-table-column label="客户" min-width="170">
          <template #default="scope">
            <div class="font-medium text-slate-900">{{ scope.row.lead_nickname }}</div>
            <div class="mt-1 text-xs text-slate-400">{{ sourceLabel(scope.row.source_platform) }}</div>
          </template>
        </el-table-column>
        <el-table-column label="联系方式" min-width="180">
          <template #default="scope">
            <span class="break-all text-sm text-slate-700">{{ scope.row.contact_details || "-" }}</span>
          </template>
        </el-table-column>
        <el-table-column label="跟进状态" width="120">
          <template #default="scope">
            <el-tag :type="statusTag(scope.row.conversion_status)" effect="light">
              {{ statusLabel(scope.row.conversion_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="owner_name" label="负责人" width="120">
          <template #default="scope">{{ scope.row.owner_name || "未分配" }}</template>
        </el-table-column>
        <el-table-column label="下次跟进" min-width="160">
          <template #default="scope">
            <span :class="isOverdue(scope.row) ? 'font-medium text-red-600' : 'text-slate-700'">
              {{ formatDate(scope.row.next_follow_up_at) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="最近沟通 / 备注" min-width="220" show-overflow-tooltip>
          <template #default="scope">{{ scope.row.message_content || scope.row.notes || "-" }}</template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="scope">
            <el-button link type="primary" @click="openEditDialog(scope.row)">编辑</el-button>
            <el-button link type="danger" @click="removeLead(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑客户线索' : '新增客户线索'" width="660px">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <div class="grid gap-x-4 md:grid-cols-2">
          <el-form-item label="客户名称" prop="lead_nickname">
            <el-input v-model="form.lead_nickname" maxlength="120" placeholder="例如：张先生 / 某某公司" />
          </el-form-item>
          <el-form-item label="联系方式">
            <el-input v-model="form.contact_details" maxlength="255" placeholder="仅填写你有权保存的联系信息" />
          </el-form-item>
          <el-form-item label="客户来源">
            <el-select v-model="form.source_platform" class="w-full">
              <el-option v-for="option in sourceOptions" :key="option.value" :label="option.label" :value="option.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="跟进状态">
            <el-select v-model="form.conversion_status" class="w-full">
              <el-option v-for="option in statusOptions" :key="option.value" :label="option.label" :value="option.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="负责人">
            <el-input v-model="form.owner_name" maxlength="80" placeholder="例如：小李" />
          </el-form-item>
          <el-form-item label="下次跟进时间">
            <el-date-picker
              v-model="form.next_follow_up_at"
              type="datetime"
              class="!w-full"
              value-format="YYYY-MM-DDTHH:mm:ss"
              placeholder="选择提醒日期和时间"
            />
          </el-form-item>
        </div>
        <el-form-item label="最近沟通记录">
          <el-input v-model="form.message_content" type="textarea" :rows="3" maxlength="1000" show-word-limit />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveLead">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="importResultVisible" title="导入结果" width="560px">
      <el-alert
        :type="importResult.skipped ? 'warning' : 'success'"
        :title="`成功导入 ${importResult.imported} 条，跳过 ${importResult.skipped} 条`"
        :closable="false"
        show-icon
      />
      <div v-if="importResult.errors.length" class="mt-4 max-h-64 overflow-auto rounded-xl bg-slate-50 p-4 text-sm leading-7 text-slate-600">
        <p v-for="error in importResult.errors" :key="error">{{ error }}</p>
      </div>
      <template #footer><el-button type="primary" @click="importResultVisible = false">知道了</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from "element-plus";
import { apiFetch, getJson } from "../utils/api";

interface LeadRecord {
  id: number;
  lead_nickname: string;
  contact_details: string | null;
  source_platform: string;
  conversion_status: string;
  owner_name: string | null;
  next_follow_up_at: string | null;
  message_content: string;
  notes: string | null;
  updated_at: string;
}

interface LeadStats {
  total: number;
  new: number;
  following_up: number;
  won: number;
  overdue: number;
}

interface ImportResult {
  imported: number;
  skipped: number;
  errors: string[];
}

interface LeadForm {
  lead_nickname: string;
  contact_details: string;
  source_platform: string;
  conversion_status: string;
  owner_name: string;
  next_follow_up_at: string | null;
  message_content: string;
  notes: string;
}

const statusOptions = [
  { value: "new", label: "新线索" },
  { value: "contacted", label: "已联系" },
  { value: "following_up", label: "跟进中" },
  { value: "won", label: "已成交" },
  { value: "lost", label: "已放弃" },
];
const sourceOptions = [
  { value: "manual", label: "手工整理" },
  { value: "xianyu", label: "闲鱼" },
  { value: "taobao", label: "淘宝" },
  { value: "upwork", label: "Upwork" },
  { value: "referral", label: "客户转介绍" },
  { value: "other", label: "其他" },
];

const loading = ref(false);
const saving = ref(false);
const importing = ref(false);
const leads = ref<LeadRecord[]>([]);
const stats = reactive<LeadStats>({ total: 0, new: 0, following_up: 0, won: 0, overdue: 0 });
const filters = reactive({ q: "", status: "" });
const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const formRef = ref<FormInstance>();
const fileInput = ref<HTMLInputElement>();
const importResultVisible = ref(false);
const importResult = reactive<ImportResult>({ imported: 0, skipped: 0, errors: [] });
const form = reactive<LeadForm>(emptyForm());
const rules: FormRules<LeadForm> = {
  lead_nickname: [{ required: true, message: "请填写客户名称", trigger: "blur" }],
};

const statCards = computed(() => [
  { label: "全部客户", value: stats.total, color: "text-slate-900" },
  { label: "新线索", value: stats.new, color: "text-blue-600" },
  { label: "跟进中", value: stats.following_up, color: "text-amber-600" },
  { label: "已成交", value: stats.won, color: "text-emerald-600" },
  { label: "已逾期", value: stats.overdue, color: "text-red-600" },
]);

function emptyForm(): LeadForm {
  return {
    lead_nickname: "",
    contact_details: "",
    source_platform: "manual",
    conversion_status: "new",
    owner_name: "",
    next_follow_up_at: null,
    message_content: "",
    notes: "",
  };
}

async function loadData(): Promise<void> {
  loading.value = true;
  try {
    const query = new URLSearchParams({ limit: "500" });
    if (filters.q.trim()) query.set("q", filters.q.trim());
    if (filters.status) query.set("conversion_status", filters.status);
    const [leadRows, statResult] = await Promise.all([
      getJson<LeadRecord[]>(`/v1/local-leads?${query.toString()}`),
      getJson<LeadStats>("/v1/local-leads/stats"),
    ]);
    leads.value = leadRows;
    Object.assign(stats, statResult);
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "读取客户线索失败");
  } finally {
    loading.value = false;
  }
}

function resetFilters(): void {
  filters.q = "";
  filters.status = "";
  void loadData();
}

function openCreateDialog(): void {
  editingId.value = null;
  Object.assign(form, emptyForm());
  dialogVisible.value = true;
}

function openEditDialog(lead: LeadRecord): void {
  editingId.value = lead.id;
  Object.assign(form, {
    lead_nickname: lead.lead_nickname,
    contact_details: lead.contact_details || "",
    source_platform: lead.source_platform || "manual",
    conversion_status: lead.conversion_status || "new",
    owner_name: lead.owner_name || "",
    next_follow_up_at: lead.next_follow_up_at ? lead.next_follow_up_at.slice(0, 19) : null,
    message_content: lead.message_content || "",
    notes: lead.notes || "",
  });
  dialogVisible.value = true;
}

async function saveLead(): Promise<void> {
  if (!(await formRef.value?.validate().catch(() => false))) return;
  saving.value = true;
  try {
    const payload = {
      ...form,
      contact_details: form.contact_details || null,
      owner_name: form.owner_name || null,
      notes: form.notes || null,
      is_followed: !["new", "lost"].includes(form.conversion_status),
    };
    const response = await apiFetch(editingId.value ? `/v1/local-leads/${editingId.value}` : "/v1/local-leads", {
      method: editingId.value ? "PATCH" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      const detail = (await response.json().catch(() => ({}))) as { detail?: string };
      throw new Error(detail.detail || "保存失败");
    }
    ElMessage.success(editingId.value ? "客户线索已更新" : "客户线索已新增");
    dialogVisible.value = false;
    await loadData();
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "保存失败");
  } finally {
    saving.value = false;
  }
}

async function removeLead(lead: LeadRecord): Promise<void> {
  try {
    await ElMessageBox.confirm(`确认删除“${lead.lead_nickname}”吗？`, "删除客户线索", { type: "warning" });
    const response = await apiFetch(`/v1/local-leads/${lead.id}`, { method: "DELETE" });
    if (!response.ok) throw new Error("删除失败");
    ElMessage.success("已删除");
    await loadData();
  } catch (error) {
    if (error === "cancel" || error === "close") return;
    ElMessage.error(error instanceof Error ? error.message : "删除失败");
  }
}

async function handleImportFile(event: Event): Promise<void> {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) return;
  importing.value = true;
  try {
    const body = new FormData();
    body.append("file", file);
    const response = await apiFetch("/v1/local-leads/import", { method: "POST", body }, 120000);
    const data = (await response.json().catch(() => ({}))) as ImportResult & { detail?: string };
    if (!response.ok) throw new Error(data.detail || "导入失败");
    Object.assign(importResult, data);
    importResultVisible.value = true;
    await loadData();
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "导入失败");
  } finally {
    importing.value = false;
    input.value = "";
  }
}

async function exportLeads(format: "csv" | "xlsx"): Promise<void> {
  try {
    const response = await apiFetch(`/v1/local-leads/export?format=${format}`, undefined, 120000);
    if (!response.ok) throw new Error("导出失败");
    downloadBlob(await response.blob(), `lead-tracker-export.${format}`);
    ElMessage.success("备份文件已导出");
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : "导出失败");
  }
}

function downloadTemplate(): void {
  const csv = "\ufeff客户名称,联系方式,来源,跟进状态,负责人,下次跟进时间,最近沟通,备注\n示例客户,13800000000,闲鱼,新线索,小李,2026-07-15 10:00,已确认需求,示例数据请删除\n";
  downloadBlob(new Blob([csv], { type: "text/csv;charset=utf-8" }), "客户线索导入模板.csv");
}

function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function statusLabel(value: string): string {
  return statusOptions.find((item) => item.value === value)?.label || value;
}

function statusTag(value: string): "success" | "warning" | "info" | "danger" | "primary" {
  if (value === "won") return "success";
  if (value === "following_up" || value === "contacted") return "warning";
  if (value === "lost") return "info";
  return "primary";
}

function sourceLabel(value: string): string {
  return sourceOptions.find((item) => item.value === value)?.label || value || "手工整理";
}

function formatDate(value: string | null): string {
  if (!value) return "未安排";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", { month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false });
}

function isOverdue(lead: LeadRecord): boolean {
  if (!lead.next_follow_up_at || ["won", "lost"].includes(lead.conversion_status)) return false;
  return new Date(lead.next_follow_up_at).getTime() < Date.now();
}

onMounted(loadData);
</script>
