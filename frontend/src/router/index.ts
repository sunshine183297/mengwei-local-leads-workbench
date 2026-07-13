import { createRouter, createWebHistory } from "vue-router";

import MainLayout from "../layout/MainLayout.vue";
import LeadDashboardView from "../views/LeadDashboardView.vue";
import LeadSettingsView from "../views/LeadSettingsView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      component: MainLayout,
      redirect: "/leads",
      children: [
        {
          path: "leads",
          name: "leads",
          component: LeadDashboardView,
          meta: { title: "客户线索" },
        },
        {
          path: "settings",
          name: "settings",
          component: LeadSettingsView,
          meta: { title: "使用与数据说明" },
        },
      ],
    },
    { path: "/:pathMatch(.*)*", redirect: "/leads" },
  ],
});

router.afterEach((to) => {
  document.title = `客户线索跟进工作台 - ${String(to.meta.title || "工作台")}`;
});

export default router;
