# LIQUEUR — Profile README kit

Target: **`Liiiqueur/Liiiqueur` only**. This package does not create or modify `liiiqueur.github.io` or any other repository.

## Included files

```text
README.md
assets/lab-banner-dark.svg
assets/lab-banner-light.svg
.github/workflows/update-blog.yml
scripts/update_blog.py
```

## Apply

1. Open https://github.com/Liiiqueur/Liiiqueur.
2. Replace its root `README.md` with this package's `README.md`.
3. Upload `assets/`, `.github/workflows/`, and `scripts/`, preserving the paths.
4. Commit to the repository's default branch (`main`).

## Actions permission

In this repository, open **Settings → Actions → General → Workflow permissions**.
Select **Read and write permissions** and save.

The workflow has the job-level permission `contents: write`; no personal access token or secret is needed. It runs daily at 09:17 KST and can also be started manually under **Actions → Update latest blog posts → Run workflow**.

The Python updater uses only the standard library. It fetches the public Tistory RSS feed and updates only the text between the two `BLOG-POST-LIST` markers. If the feed fails or cannot be parsed, it exits without changing the README.

## Design and content notes

- `<picture>` switches between dark and light SVG banners using `prefers-color-scheme`.
- The banner uses large type and a single evidence-trace motif to remain legible when scaled to mobile width.
- No third-party statistics, external badge widgets, invented project URLs, or unverified counts are used.
- GitHub profile pins are managed separately in the profile UI; this package does not change them.
