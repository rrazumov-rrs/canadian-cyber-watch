import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://rrazumov-rrs.github.io",
  // Project Pages deployments live below the repository-name path.
  // Keep the trailing slash so BASE_URL can safely prefix routes and assets.
  base: "/canadian-cyber-watch/",
  trailingSlash: "always",
  output: "static"
});
