<template>
  <div class="mx-auto max-w-4xl space-y-5">
    <section class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <p class="text-xs font-semibold tracking-[0.18em] text-blue-600">PRODUCT BOUNDARY</p>
      <h2 class="mt-2 text-xl font-semibold text-slate-900">这个工作台做什么</h2>
      <div class="mt-5 grid gap-4 md:grid-cols-2">
        <div class="rounded-xl bg-emerald-50 p-4 text-sm leading-7 text-emerald-900">
          <strong>可以做</strong>
          <p class="mt-2">手工新增客户、导入 CSV/XLSX、记录负责人和跟进时间、搜索筛选、统计和导出备份。</p>
        </div>
        <div class="rounded-xl bg-amber-50 p-4 text-sm leading-7 text-amber-900">
          <strong>不包含</strong>
          <p class="mt-2">客户抓取、平台账号登录、批量私信、自动发布、养号、群控或绕过平台限制。</p>
        </div>
      </div>
    </section>

    <section class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">导入格式</h2>
      <p class="mt-2 text-sm leading-7 text-slate-600">支持 UTF-8/GB18030 CSV 和 XLSX。第一行使用以下中文表头即可：</p>
      <div class="mt-4 flex flex-wrap gap-2">
        <span v-for="header in headers" :key="header" class="rounded-lg bg-slate-100 px-3 py-2 text-sm text-slate-700">{{ header }}</span>
      </div>
      <p class="mt-4 text-sm text-slate-500">其中“客户名称”为必填；其他列可以留空。</p>
    </section>

    <section class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 class="text-lg font-semibold text-slate-900">数据与备份</h2>
      <ul class="mt-3 list-disc space-y-2 pl-5 text-sm leading-7 text-slate-600">
        <li>工作台不会主动上传或采集客户资料。</li>
        <li>建议每周使用“导出 XLSX”制作一次独立备份。</li>
        <li>导入真实数据前先删除不需要的敏感字段，并确认你有权保存和使用这些资料。</li>
      </ul>
    </section>
  </div>
</template>

<script setup lang="ts">
const headers = ["客户名称", "联系方式", "来源", "跟进状态", "负责人", "下次跟进时间", "最近沟通", "备注"];
</script>
