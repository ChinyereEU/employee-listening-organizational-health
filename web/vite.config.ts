import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";
import { pagesBase } from "./scripts/pages-base.mjs";
export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwind()],
  publicDir: false,
  base: mode === "pages" ? pagesBase : "./",
  build: {
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("/node_modules/recharts/")) return "charts";
          if (/node_modules\/(react|react-dom|scheduler)\//.test(id))
            return "react";
        },
      },
    },
  },
  server: { host: "127.0.0.1", fs: { strict: true, allow: ["."] } },
}));
