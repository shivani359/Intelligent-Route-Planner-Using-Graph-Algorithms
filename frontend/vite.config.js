export default {
  esbuild: { jsx: "automatic" },
  server: { proxy: { "/route": "http://localhost:8000", "/graph": "http://localhost:8000" } },
};
