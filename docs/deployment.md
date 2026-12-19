# Meridian GitHub Pages runbook

GitHub Pages deployed commit `0df546934a8b3726ad165301326f2ed05e07d6ce` on December 19, 2026 at 06:34 UTC. [Open the live Meridian application](https://chinyereeu.github.io/employee-listening-organizational-health/) · [Successful deployment run](https://github.com/ChinyereEU/employee-listening-organizational-health/actions/runs/50454901057)

The production build uses the repository base path `/employee-listening-organizational-health/`. Page links use hashes, so direct links and reloads resolve through the same entry page. The standard local build uses a relative base. Host only `web/dist/`. Streamlit retains its [local installation and packaging guide](phase4.md).

## Local validation

Run from the repository root with Node 26.7.0 and Google Chrome available.

```sh
cd web
npm ci
npm run test:pages
npm run test:pages-browser
```

The browser command starts a loopback server on port 4176 with the production base path and closes it when checks finish. For interactive review, run `npm run preview:pages` and open `http://127.0.0.1:4176/employee-listening-organizational-health/`.

The workflow uses the dependency lockfile and reviewed data projection. It checks the approved input hashes, output values, compiled asset inventory and representative credential patterns. Browser checks cover navigation, direct route reload, charts, fonts and logo loading. The artifact contains seven files. These are the HTML entry, three JS bundles, CSS, original logo and local font. The published datasets are the approved aggregate projections embedded in the application bundle.

## GitHub settings for future deployments

1. Confirm the reviewed workflow is on the default branch, `main`. GitHub only accepts manual dispatches for workflows present on the default branch.
2. Under **Settings → Pages → Build and deployment**, select **GitHub Actions** as the source. The default GitHub Pages domain is sufficient. [GitHub Pages configuration](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
3. Under **Settings → Environments → github-pages**, restrict deployment to `main` and configure required reviewers if supported by the repository plan. [Deployment environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
4. Under **Actions → Meridian React Pages → Run workflow**, choose `main`. Start with **publish** unchecked. Review the workflow log and the `github-pages` artifact. The build job has read-only repository permissions. The publish job requires an explicit checked input on `main` in the canonical repository and a successful build.
5. For an approved deployment, run the workflow on `main` with **publish** checked and approve the environment if configured. Use the URL from the workflow output to check all seven routes and their browser assets. Verify HTTPS and record the deployed commit. [Pages custom workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
6. Record the deployment timestamp and commit and link to the matching GitHub release. [v2.0.0 release notes](release-v2.0.md)

The annotated `v1.0.0` tag points to the original portfolio at `40adad2`. That history includes synthetic survey records and an individual synthetic prediction CSV removed from the tracked tree in Phase 1. The Pages build includes only the reviewed aggregate projection and static assets.

## Maintenance and rollback

For each change, run the local validation, review the staged sources and build artifact, and record the revision that passes the release run. For a new aggregate release, review it jointly with earlier publications for disclosure, update the checked hashes and narrow projection explicitly, and rerun source, privacy and browser tests. Changes to the GitHub repository name or publishing domain require a matching review of the Pages base path and the deployment guard.

For rollback, identify the last known-good deployed revision in Actions. Create a corrective commit that reverts the faulty release while keeping the Pages workflow, then review it on `main`. Run a validation-only dispatch, followed by the approved publish dispatch. Verify the resulting deployment URL and commit. If publication must stop before a corrected build is ready, use **Settings → Pages → Unpublish site**, then confirm site availability matches the intended state. [GitHub Pages unpublishing](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site)
