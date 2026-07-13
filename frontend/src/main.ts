import { createApp } from "vue";
import ElementPlus from "element-plus";
import { ElLoadingDirective } from "element-plus";
import zhCn from "element-plus/es/locale/lang/zh-cn";
import "element-plus/es/components/loading/style/css";
import "element-plus/es/components/message/style/css";

import App from "./App.vue";
import { bootstrapDesktopRuntime, disposeDesktopRuntime, installDesktopFetchProxy } from "./desktop/runtime";
import router from "./router";
import "./styles.css";
import "./assets/styles/main.css";

installDesktopFetchProxy();
void bootstrapDesktopRuntime().catch(() => undefined);
window.addEventListener("beforeunload", () => {
  void disposeDesktopRuntime();
});

createApp(App).use(router).use(ElementPlus, { locale: zhCn }).directive("loading", ElLoadingDirective).mount("#app");
