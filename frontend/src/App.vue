<template>
  <div class="flex h-screen flex-col overflow-hidden bg-transparent text-slate-900">
    <CustomTitleBar v-if="desktopShellState.isDesktop" />
    <div class="min-h-0 flex-1 overflow-hidden">
      <RouterView />
    </div>

    <div v-if="desktopShellState.booting" class="fixed inset-0 z-[70] flex items-center justify-center bg-white/80 backdrop-blur-sm">
      <div class="w-[min(440px,calc(100vw-32px))] rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-xl">
        <div class="mx-auto mb-5 h-12 w-12 animate-spin rounded-full border-4 border-slate-200 border-t-blue-500" />
        <h2 class="text-xl font-semibold text-slate-900">正在启动本地服务</h2>
        <p class="mt-3 text-sm text-slate-500">{{ desktopShellState.statusMessage }}</p>
      </div>
    </div>

    <div v-if="desktopShellState.startupError" class="fixed bottom-5 right-5 z-[71] max-w-md rounded-xl border border-red-200 bg-white p-5 text-sm text-red-700 shadow-lg">
      <strong>本地服务需要修复</strong>
      <p class="mt-2 leading-6">{{ desktopShellState.startupError }}</p>
      <el-button class="mt-3" type="danger" size="small" :loading="desktopShellState.repairing" @click="handleRepair">
        一键修复
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import CustomTitleBar from "./components/CustomTitleBar.vue";
import { desktopShellState, repairSystemEngine } from "./desktop/runtime";

async function handleRepair(): Promise<void> {
  try {
    await repairSystemEngine();
  } catch (error) {
    desktopShellState.startupError = error instanceof Error ? error.message : "一键修复失败";
  }
}
</script>
