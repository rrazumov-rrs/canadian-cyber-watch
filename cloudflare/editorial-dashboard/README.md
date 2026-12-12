# Private editorial dashboard (Cloudflare Worker)

This app is separate from the public Astro/GitHub Pages site. It is served only by this Worker and is designed to be protected with Cloudflare Access on its `workers.dev` hostname.

## Security model

- Enable Cloudflare Access at the Worker level before sharing or using the URL.
- Access policy: **Allow** only the editor email you configured in Cloudflare Zero Trust.
- The Worker independently validates the Cloudflare Access JWT signature, issuer, audience, expiry and email allowlist.
- GitHub credentials are Worker secrets, never browser code or committed files.
- The API can read and update only `data/research_candidates.json` in this repository.
- The UI is served with no-store and noindex headers.
- Never deploy the Worker before configuring Access and its required secrets.

## Deploy

1. In Cloudflare Dashboard, open **Workers & Pages** and select **Create application → Create Worker**. Name it `canadian-cyber-watch-editorial`.
2. In the Worker editor, upload/paste the contents of `worker.js` or connect this repository and set the root directory to `cloudflare/editorial-dashboard`. If using Git integration, set the build/deploy command to `npx wrangler deploy`.
3. Deploy once to create the Worker, then immediately open **Settings → Domains & Routes** and enable **Cloudflare Access** for the Worker. Do not share the URL until Access is enabled.
4. In **Zero Trust → Access → Applications**, confirm the Worker application has an Allow policy restricted to your exact email address. Use the one-time PIN login method if you do not use an identity provider.
5. In the Worker **Settings → Variables and Secrets**, add these as encrypted secrets:
   - `GITHUB_TOKEN`: a fine-grained GitHub token for `rrazumov-rrs/canadian-cyber-watch` with **Contents: Read and write** only. Prefer an expiry and rotate it periodically.
   - `ACCESS_TEAM_DOMAIN`: your Cloudflare Zero Trust team domain, without `https://` (for example `your-team.cloudflareaccess.com`).
   - `ACCESS_AUD`: the AUD tag shown in the Cloudflare Access application configuration.
   - `ALLOWED_EMAIL`: the single email address permitted to use this dashboard.
6. Redeploy after adding secrets.
7. Test in a private/incognito browser: unauthenticated access must redirect to Cloudflare Access; a different email must be denied; your authorized email should load the candidate queue.
8. Test one candidate decision and verify that GitHub records the change and a review-history entry. Then verify that the public site's normal deployment still succeeds.

## Local deployment from this folder

Install Wrangler and authenticate to Cloudflare, then run:

```sh
npx wrangler deploy
```

The required secrets can be set with `npx wrangler secret put SECRET_NAME`. Do not put their values in `wrangler.toml`.

## Assessment behaviour

The first version uses transparent keyword/domain rules. It suggests a destination and action, highlights evidence gaps, and assigns a rough confidence level. It does not independently browse or verify sources, and it never publishes articles or incident records. Treat recommendations as triage assistance only.

## Important operational note

The GitHub token should be fine-grained and limited to repository contents. If the repository is public, candidate data and review notes remain publicly readable in Git history. Keep private investigative notes, personal information, credentials, and confidential evidence out of the repository. For truly confidential editorial notes, add a private Cloudflare D1 database or private repository in a later phase.
