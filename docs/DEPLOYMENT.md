# Website deployment

The public site is built with Astro and deployed to GitHub Pages by `.github/workflows/deploy.yml`.

## Repository configuration

- Repository Settings → Pages → Build and deployment → Source: **GitHub Actions**.
- The workflow requires Pages write permission and Actions' OIDC deployment permission.
- Pushes to `main` trigger a build and deployment.
- A successful daily advisory-collection run also triggers a fresh website build and deployment.

## Expected public URL

https://rrazumov-rrs.github.io/canadian-cyber-watch/

## Verification checklist

1. Confirm the latest **Build and deploy site** run completes successfully.
2. Confirm the `github-pages` deployment environment has a deployment URL.
3. Open the public URL and check the home, incident tracker, advisories, and about pages.
4. Open the advisories page and verify a source link opens the issuing authority's page.

The separate daily collector can succeed even when website deployment is not yet configured. Always check the deployment workflow and public URL independently.

## Important

The website build can pass while Pages deployment fails if the repository's Pages site has not been enabled. Do not describe the website as live until a successful deployment is recorded and the public URL responds.
