<template>
  <div class="flex h-full min-h-0 overflow-hidden bg-slate-50">
    <aside class="w-64 shrink-0 border-r border-slate-200 bg-white">
      <div class="border-b border-slate-100 px-6 py-7">
        <p class="text-xs font-semibold tracking-[0.2em] text-blue-600">LOCAL LEAD TRACKER</p>
        <h1 class="mt-3 text-xl font-bold text-slate-900">客户线索跟进工作台</h1>
        <p class="mt-2 text-sm leading-6 text-slate-500">手工整理、跟进、导入与导出</p>
      </div>

      <nav class="space-y-2 p-3">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-slate-600 transition"
          :class="route.path === item.path ? 'bg-blue-50 text-blue-700' : 'hover:bg-slate-50 hover:text-slate-900'"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="mx-4 mt-6 rounded-xl border border-emerald-100 bg-emerald-50 p-4 text-xs leading-6 text-emerald-800">
        只管理你合法获得或自行整理的客户资料，不抓取客户，不自动私信。
      </div>
    </aside>

    <div class="flex min-w-0 flex-1 flex-col">
      <header class="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-6">
        <div>
          <h2 class="text-base font-semibold text-slate-900">{{ currentTitle }}</h2>
          <p class="mt-1 text-xs text-slate-500">数据保存在本机工作台数据库中</p>
        </div>
        <div class="flex items-center gap-2 rounded-full bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-700">
          <span class="h-2 w-2 rounded-full bg-emerald-500" />
          {{ desktopShellState.backendOnline ? "本地服务正常" : "本地服务启动中" }}
        </div>
      </header>

      <main class="min-h-0 flex-1 overflow-auto p-6">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { DataBoard, Document } from "@element-plus/icons-vue";
import { useRoute } from "vue-router";
import { desktopShellState } from "../desktop/runtime";

const route = useRoute();
const menuItems = [
  { label: "客户线索", path: "/leads", icon: DataBoard },
  { label: "使用与数据说明", path: "/settings", icon: Document },
];
const currentTitle = computed(() => String(route.meta.title || "工作台"));
</script>
