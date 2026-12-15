# Retrieval Researcher

Educational slides and code for retrieval-oriented AI research.

## Preview the slides

From the repository root:

```sh
python -m http.server --directory slides 8000
```

Open <http://localhost:8000/>.

## Publish the slides

1. Push this project to a GitHub repository with a `main` branch.
2. In **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.
3. In **Actions**, run **Deploy slides to GitHub Pages** on `main`. Later pushes to `main` deploy automatically.

Only the contents of `slides/` are published. For a GitHub project site,
`slides/index.html` is served at `https://OWNER.github.io/REPO/`, without a
`/slides/` prefix. Find the actual site URL in the workflow's deployment output.
