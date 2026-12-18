# femto Documentation

[femto.style](https://femto.style) is the documentation site of [femto](https://github.com/leoherzog/femto). It is plain HTML, CSS and JavaScript: `site/` is the source, and `npm run build` writes the site to `dist/`. `skills/femto/` holds femto's agent skill, which the build also publishes ([Agent skill](#agent-skill)). Nothing from npm ships: `dist/` is static files, and Node and npm are only needed to build, preview and check it.

[PLAN.md](PLAN.md) is the site's spec: its decisions, the acceptance criteria the checks hold, and the open risks. The site was converted from a Remix site, and the tag `conversion-final` holds the record of that conversion. Its text is written for femto 3 from femto's README.

`/docs` is one page. `build.mjs` assembles it from `site/docs/menu.json`, which orders its 43 sections in 8 categories, and one file per section in `site/docs/sections/<id>.html`. It ends each section with an "Edit this section on GitHub" link to its file, written from its id and named by the section's h1 in visually hidden text; a section file holds no edit link of its own (the build fails on one). `markdown.mjs` also writes each section as Markdown for agents, at `/docs/<id>.md`, with an index at `/docs.md` and `/llms.txt` and the whole at `/docs-full.md` (PLAN.md Decision 19); it fails the build on an element it has no rule for, so new markup in a section may need a rule there. `/examples` is `site/examples.html`: 14 examples in three chapters (Widgets, Forms and Pages), each one's markup written twice, live in a shadow root and escaped in its code sample, folded in the `<details>` under it. A static check and a behavior check fail if the two differ. Each example has a Copy as page button, which copies its markup in femto's starter template (the page's `template[data-starter-page]`), and a theme select links one of femto's `css/themes/` files into every example, with no URL parameter, unlike the docs page's `?theme=` (Decision 8). Each example's frame has a window bar with an `example.com/<id>` address, and its Pop out button shows the example alone in a modal.

## Develop

You need Node 26.13 or later (`.node-version`). First install the dependencies:

```bash
npm install
```

Next, build the site and run the development server at <http://127.0.0.1:8723>. It rebuilds on every change under `site/` or `skills/femto/`, or to `build.mjs` or `markdown.mjs`:

```bash
npm run dev
```

To build `dist/` without a server, or into another folder:

```bash
npm run build
node build.mjs --out /path/to/folder
```

The build copies the site's own CSS and JavaScript, `site/assets/**/*.css` and `*.js`, without their comments, each comment replaced by its newlines so that line numbers in `dist/` still match `site/`; femto's files in `site/vendor/femto/` are copied as they are (PLAN.md Decision 3). Their comments never ship, and the static checks fail if the strip changed anything but comments (criterion 5).

To lint the site's CSS and JavaScript:

```bash
npm run lint
```

## femto

The site serves its own copy of femto from `site/vendor/femto/`: femto's `dist/`, `css/` and `LICENSE.md`, with `SOURCE` naming the commit they came from, the tags that point at it, the refs that reach it and femto's version. It is copied from femto's git repository, from its release tags, also once femto is on npm (PLAN.md Decision 4). To vendor a release, fetch its tag into the femto checkout at `../femto` and name it:

```bash
git -C ../femto fetch --tags
npm run vendor -- ../femto v3.0.0
```

`npm run vendor` alone copies `../femto`'s `HEAD`, and `npm run vendor -- <checkout> [<commit>]` names another checkout and a commit, branch or tag. It refuses a checkout with uncommitted changes, and copies the committed files, never the working tree. A tag the checkout lacks fails with a hint to fetch the tags. The build writes `SOURCE`'s version and commit wherever a page says `{{version}}` or `{{commit}}`, so the docs' version label and their links to femto's files follow the vendored copy.

After copying, it prints what to review in the docs, from the commit the old `SOURCE` named to the new one:

- `git diff --stat` of femto's `README.md`, `CHANGELOG.md` and `css/`;
- each README H2 and H3 whose section changed, with the docs sections that name it, or "no section names it";
- the README H2s that no docs section names, and the names that match no README heading.

A docs section names the README section it covers with its `readme` key in `site/docs/menu.json`: the heading's exact text at the vendored commit. Nothing in the list fails the run. The static checks do fail on what must follow femto (criterion 13's drift and femto's facts): the theme colors, the palette, the option files, the `readme` keys, the Tokens table, each section's list of the tokens its module reads, the module map, the Elements index and the counts the prose gives.

### When femto 3.0.0 is released

In this order. Each step names the check that enforces it, or says that none does.

1. Release femto first, in its own repository: the release commit, the tag `v3.0.0` pushed to GitHub, the GitHub release, and `npm publish`. The Check workflow fetches the tag from femto's GitHub repository once `SOURCE` names a release, so a tag that exists only on your machine fails the run. No check in CI asks npm.
2. Wait for the CDN. The docs' `@3` URLs sit in code samples, which no check fetches, the external link check included, so ask jsDelivr yourself until each answers 200 and names 3.0.0:

   ```bash
   for f in dist/femto.min.css dist/femto.colors.min.css css/themes/jade.css css/options/responsive-spacings.css css/options/fixed-typography.css; do
     curl -sIL -o /dev/null -w "%{http_code} $f\n" "https://cdn.jsdelivr.net/npm/@leoherzog/femto@3/$f"
   done
   curl -sIL "https://cdn.jsdelivr.net/combine/npm/@leoherzog/femto@3/dist/femto.min.css,npm/@leoherzog/femto@3/css/themes/jade.css" | head -n 1
   curl -sIL https://cdn.jsdelivr.net/npm/@leoherzog/femto@3/dist/femto.min.css | grep -i x-jsd-version
   ```

   Until then `@3` answers 404, since jsDelivr and npm skip prereleases for a range. Do not deploy the release's docs before it answers.
3. Vendor the release tag, `git -C ../femto fetch --tags` then `npm run vendor -- ../femto v3.0.0`, and review what it prints. Criterion 12 fails unless `SOURCE`'s tag names `v3.0.0` and the vendored files equal that tag's commit.
4. Delete the three prerelease notes: the `<section>` in `site/docs/sections/quick-start.html` that begins "The `@3` links and commands in these docs work once 3.0.0 is released", with its `@beta` commands, the "Until 3.0.0 is released" paragraph in `site/docs/sections/theme-picker.html`, and the "Until 3.0.0 is released" paragraph in `site/docs/sections/migration.html`. Once `SOURCE`'s version is a release, criterion 13's prerelease wording check fails until all three are gone.
5. Update the byte counts in `site/docs/sections/modules.html` if the vendor changed a module's size: the module's row and the table's total. At femto `fdb48fef`, `components/tooltip.css` went from 5,490 to 5,696 bytes and the total from 111,096 to 111,302. Criterion 13's drift check fails on a stale count and names the row.
6. Carry any change to femto README's "Browser support" into `site/docs/sections/browser-support.html`. The vendor run lists the README sections that changed, but no check compares the browser versions, so read the two side by side.
7. Bring the skill up to the release. In `skills/femto/SKILL.md`, reword the two sentences on prereleases: "While femto is in prerelease, Quick start says what to write instead", and "Quick start's note on prereleases is the usual remedy". In the evals, change the version pinned in `skills/femto/evals/vite-brand-purple/files/package.json` and `place-femto.sh` to `SOURCE`'s, and reword `pricing-page-cdn`'s `case.yaml` ("resolves before 3.0.0 ships") and its grader `02-version-resolves.md` ("before 3.0.0 is released (@beta or 3.0.0-beta.N)"). Criterion 17 fails on the pins, and criterion 13's prerelease wording check reads `SKILL.md` and each eval's `case.yaml`, `prompt.md` and graders, so it fails on the wording. No check runs the evals: run them by hand ([Agent skill](#agent-skill)).
8. Write nothing on the site about moving from the beta. Once `SOURCE` is a release, criterion 13 fails any page, script or skill text with `@beta`, "prerelease", "the beta" or "until 3.0.0 is released", so a note for people who loaded a beta belongs in femto's release notes and `CHANGELOG.md`.
9. Build and check, then ship in the two steps of [Deploy](#deploy): `npm run build`, `uv run tests/static_checks.py` and `npm run lint`; push `dev` and wait for its Check run to pass; push the same commit to `main`. Then run the checks that ask the network, by hand: `uv run tests/static_checks.py --criteria links --external` and `uv run tests/static_checks.py --criteria release --external`. The link check asks npm's registry for the docs' link to femto's npm page, since npm's website answers 403 to every script, and no longer exempts femto's npm and jsDelivr links once `SOURCE` says 3.0.0, so it passes only after step 1. It does not prove the `@3` URLs of step 2.

## Agent skill

`skills/femto/` is an [Agent Skill](https://agentskills.io) that teaches AI coding agents to build pages with femto (PLAN.md Decision 20). It is one short file, `SKILL.md`: femto's approach, what semantic HTML is and a few rules for a framework with almost no classes. It lists none of femto's custom properties or classes. It tells agents to fetch the docs' Markdown from this site, so they always read the current docs, and criterion 17 holds every `femto.style` URL it names to the build.

Install it with the [skills CLI](https://github.com/vercel-labs/skills), from GitHub or from the site's own index:

```bash
npx skills add leoherzog/femto.style
npx skills add https://femto.style
```

With the GitHub CLI:

```bash
gh skill install leoherzog/femto.style femto
```

As a Claude Code plugin:

```
/plugin marketplace add leoherzog/femto.style
/plugin install femto@femto.style
```

The GitHub routes read `main` and copy the whole `skills/femto/` folder, its evals included. The site's route installs `SKILL.md` alone: the build publishes it at `/.well-known/agent-skills/femto/SKILL.md`, with the [Agent Skills Discovery](https://github.com/cloudflare/agent-skills-discovery-rfc) index at `/.well-known/agent-skills/index.json`, and the command needs the bare origin with its scheme. `.claude-plugin/marketplace.json` pins no version, so Claude Code users get each commit on `main` when they update.

Run the evals by hand after editing the skill:

```bash
claude plugin eval skills/femto --scaffold --allow-tools Write Edit Bash WebFetch WebSearch "WebFetch(domain:femto.style)" "WebFetch(domain:registry.npmjs.org)" "WebFetch(domain:cdn.jsdelivr.net)"
```

`--scaffold` runs each case's `place-files.sh`, and `--allow-tools` grants the tools the cases ask for and the hosts their shell commands may reach. Without them a case starts in an empty folder with read-only tools. The evals need an agent and the network, so no check runs them, and their results, in `skills/femto/evals/results/`, are gitignored.

## Tests

`tests/` holds the checks that hold the site: the static checks and a link check, which need no browser; the behavior suite, in real Chrome, Firefox and Safari on macOS; and axe-core accessibility, in Chrome and Firefox. They run with [uv](https://docs.astral.sh/uv/); [tests/README.md](tests/README.md) has the setup, every mode and every check.

```bash
uv run tests/static_checks.py                  # criteria 4 to 17's static parts, and the link check
uv run tests/run.py behavior --target dist     # criterion 7 and 15's run-time checks, in Chrome and Firefox
uv run tests/run.py a11y --target dist         # criterion 10
uv run tests/run.py rig                        # the browser mechanisms the harness relies on
```

Besides the criteria, the static checks hold the docs to femto at the vendored commit (the drift checks and femto's facts), compare every example's live markup with its code sample, keep the prerelease wording in step with `SOURCE`'s version, measure `/docs` at the compression Cloudflare Pages serves it with, and hold the agent skill to the build, to vendored femto and to the Agent Skills specification (criterion 17). `uv run tests/static_checks.py --criteria release --external` asks femto's GitHub repository for a release tag newer than `SOURCE`'s version. Safari's runs are the owner's: `tests/owner-safari.sh final` and `reduced`.

On every push and pull request, GitHub runs `.github/workflows/check.yml` on Linux: `npm ci`, `npm run build`, `npm run lint` and `uv run tests/static_checks.py`. It fetches femto at the commit `SOURCE` names into `../femto`, beside the checkout, so the vendored copy and the docs are checked against that commit. The criteria that need the browsers report NOT-YET there, and any failing criterion fails the run. The checks that ask the network, every external link and a newer femto release, run only by hand (tests/README.md). The workflow never deploys.

## Deploy

Cloudflare Pages builds and deploys the site from this repository on GitHub (PLAN.md Decision 11). Pushing `main` deploys production at <https://femto.style> (also `femto-style.pages.dev`), and pushing any other branch deploys a preview at `<branch>.femto-style.pages.dev`. There is no deploy script.

A GitHub ruleset on `main`, "main requires Check", requires the Check workflow's `check` status before `main` accepts a push (the owner, 2026-11-09; on since that day), so a change ships in two steps:

1. Push `dev`, and wait for its Check run to pass.
2. Push the same commit to `main`.

The ruleset has no bypass. Pages builds every push without waiting for the Check, so a preview of `dev` deploys at once.

`wrangler.jsonc` pins the Pages project's name and its build output directory, `dist`, so the build never serves the unbuilt `site/` again. Once a deployment has read it, its fields win over the dashboard's. Criterion 4 checks it: its three fields, and that the pinned wrangler reads `dist` from it as Pages' build does. `wrangler pages dev` reads it too, though a folder named on its command line still wins. The rest of the build settings stay in the Pages project `femto-style` in the Cloudflare dashboard:

- Framework preset: None
- Build command: `npm run build`
- Root directory: empty
- Build system version: v3
- Production branch `main`, with preview deployments for every other branch
- The project's own Web Analytics: off

Pages takes Node's version from `.node-version`: build system v3 reads the `NODE_VERSION` variable, `.node-version` or `.nvmrc`, never `package.json`'s `engines`. It installs the dependencies itself before the build. The first build after `wrangler.jsonc` arrives on `main` should log "Found wrangler.jsonc file" and `pages_build_output_dir: dist`; if it does not, the dashboard's output directory still applies. Confirm it there, with the Node the build used and whether the devDependencies, `prismjs` among them, were installed.

The site relies on Pages' own rules (PLAN.md Decision 11): Pages serves `docs.html` at `/docs` and `examples.html` at `/examples`, answers unknown paths with `404.html` and applies `_headers`, so another host needs the same rules. `site/_headers` gives the fonts in `/assets/fonts/` a year of caching, and the site's CSS and JavaScript and vendored femto (`/assets/css/*`, `/assets/js/*`, `/vendor/femto/*`) 5 minutes, so a deploy's new CSS and JavaScript reach a returning reader within 5 minutes. The HTML and everything else keep Pages' default, which revalidates on every request, so new pages show at once. On `femto.style` that holds because the zone's Browser Cache TTL is set to Respect Existing Headers (since 2026-12-18). It also sends every response HSTS (`max-age=300`, to be raised in steps) and a Content-Security-Policy that keeps other origins from framing the site and allows no `<object>` or `<base>` (PLAN.md Risks, Cloudflare), and names `/docs` as the canonical URL of each Markdown file, so search engines index the page instead. `site/robots.txt` names the sitemap that the build writes, `https://femto.style/sitemap.xml`.

Some settings of the femto.style zone act on `femto.style` but not on `femto-style.pages.dev`, and each is the owner's in the dashboard (PLAN.md Risks, Cloudflare). On 2026-11-09 production showed Email Address Obfuscation off (it rewrites the addresses on `/examples` and cannot reach the two in the mockups' shadow roots) and Always Use HTTPS on (without it `http://www.femto.style/` times out). On 2026-12-18 the owner set Browser Cache TTL to Respect Existing Headers, so production now sends `_headers`' `max-age=300` (it had sent `max-age=14400`). Keep the Pages project's own Web Analytics off, so only the zone's is left. The zone's Web Analytics stays on: its beacon is the one cross-origin script production loads, criterion 15's exception. Speed Brain's `speculation-rules` header is harmless beside the pages' own speculation rule, a `moderate` prefetch of same-origin links in `site/partials/head.html` (both Chromium only). To recheck production against a fresh build:

```bash
out="$TMPDIR/femto-live"; node build.mjs --out "$out"
for pair in /:index.html /docs:docs.html /examples:examples.html /no-such-page:404.html /sitemap.xml:sitemap.xml; do
  live=$(curl -sS "https://femto-style.pages.dev${pair%%:*}" | shasum -a 256 | cut -c1-64)
  built=$(shasum -a 256 < "$out/${pair#*:}" | cut -c1-64)
  echo "${pair%%:*} $([ "$live" = "$built" ] && echo same || echo DIFFERENT)"
done
curl -sS -H 'Accept: text/html' https://femto.style/examples | grep -c __cf_email__   # 0 with Email Address Obfuscation off
curl -sSI https://femto.style/assets/css/common.css | grep -i cache-control          # max-age=300 with Respect Existing Headers
curl -sS -o /dev/null -w '%{http_code}\n' http://www.femto.style/                     # 301 with Always Use HTTPS
```

On `femto.style` itself the pages never hash the same as the build when the request sends `Accept: text/html`, as a browser does, since the zone injects its beacon into those responses.

## License

femto.style is adapted from the [Pico CSS documentation](https://github.com/picocss/picocss.com) by [Lucas Larroche](https://lucaslarroche.com/), licensed under [CC BY-SA 4.0](https://github.com/picocss/picocss.com/blob/main/LICENSE.md), and has been changed to document [femto](https://github.com/leoherzog/femto). This adaptation is also licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); see [LICENSE.md](LICENSE.md).

Some parts keep their own licenses: femto itself, in `site/vendor/femto/`, is MIT-licensed (its [LICENSE.md](site/vendor/femto/LICENSE.md)); the agent skill, in `skills/femto/` with its marketplace file in `.claude-plugin/`, is MIT-licensed too (its [LICENSE.md](skills/femto/LICENSE.md)); the font in `site/assets/fonts/` (Pacifico, subset to the CSS variables example's heading) is under the SIL Open Font License 1.1 ([OFL.txt](site/assets/fonts/OFL.txt)); and the GitHub, npm and jsDelivr icons are [Simple Icons](https://simpleicons.org)' SVGs, under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The site's other icons, apart from femto's own logo, are Unicode characters (PLAN.md Decision 17).
