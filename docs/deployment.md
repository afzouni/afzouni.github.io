# Deployment

The repository contains the approved static site and its Python build. All legacy Minimal Mistakes/Jekyll theme files, Ruby dependencies, and old workflows were removed. Git history is preserved.

GitHub Pages must use **Settings → Pages → Source → GitHub Actions**. The repository workflow builds and deploys `dist/`; a branch-based Jekyll deployment would overwrite that output. This is a repository setting, not a file in Git.

`content/settings.json` defines `https://afzouni.ir` as the canonical URL and custom domain. The build emits CNAME and `.nojekyll` into its output. DNS is managed externally.

On 2026-12-12, public DNS returned all four GitHub Pages A records for `afzouni.ir`. A certificate-verified HTTPS request routed directly to a GitHub Pages IP succeeded. The local system resolver still had stale DNS, so ordinary local resolution had not caught up. No DNS records were changed by this project.

Until the repository publishing source is switched to Actions, the custom deploy job waits for any legacy branch-publication run for the same commit to finish before deploying the built artifact. This prevents the legacy source snapshot from overwriting the final site. The compatibility wait does not change repository settings or remove old workflow history.
