#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mechanical checks for PLAN.md acceptance criteria 4 to 17, the link check and femto's release check.

  uv run tests/static_checks.py                        every criterion and the link check
  uv run tests/static_checks.py --criteria 4,5,12      some of them
  uv run tests/static_checks.py --json out.json        also write the results as JSON
  uv run tests/static_checks.py --strict               NOT-YET counts as a failure
  uv run tests/static_checks.py --femto DIR            femto checkout for 12 and 13 (default: SOURCE's
                                                       source, then $FEMTO_REPO, then ../femto)
  uv run tests/static_checks.py --root DIR             check another checkout
  uv run tests/static_checks.py --dist DIR             check a built folder (node build.mjs --out DIR)
                                                       instead of ROOT/dist; criterion 5 builds into DIR
  uv run tests/static_checks.py --criteria links       the link check of dist/ (also in the default run)
  uv run tests/static_checks.py --criteria links --external   ... and fetch every external link once
  uv run tests/static_checks.py --criteria release --external  femto has no newer release tag than
                                                       SOURCE's version (only when named)

From tests/run.py: `import static_checks; static_checks.main(argv) -> int` (argv without the program name).

Each criterion reports PASS, FAIL or NOT-YET (with why), plus evidence lines and notes. The exit
status is 1 if any criterion fails (or, with --strict, is not yet checkable), 2 on a usage error,
and 0 otherwise. A criterion with several parts fails if any part fails, is NOT-YET if no part
fails and some part cannot run yet, and passes only when every part ran and passed.

Criteria 1 to 3 (the oracle compared with itself, the parity gates and the divergence registry) are
retired with the rest of the conversion's scaffolding, whose record is the tag conversion-final (the
owner, 2026-11-09). There are no phases any more: every criterion here always applies, and
--criteria 1, 2 or 3 is a usage error.

Browser criteria (7, 10, and the run-time parts of 15) are the harness's; this script reports them
NOT-YET with the harness command, so they are NOT-YET in the GitHub check too. 6 starts `wrangler
pages dev dist` itself.

The link check is not a numbered criterion; it runs with the others, or alone with --criteria links.
Every internal href, src and fragment in every dist page resolves (check_links: an extensionless
page URL as Pages serves it, a file in dist/, an id or <a name> in the target page's own tree,
?theme= only on /docs with one of femto's colors; a link to a page's .html name or to /docs/ fails,
since Pages redirects it), and so do dist CSS url()s and the web app manifest's icons. The site's own
links to other origins open in the same tab (same_tab_checks; PLAN.md Rules, Markup): no target and
no rel noopener or noreferrer, except in example markup criterion 13 compares with its sample (a
declarative shadow root, or a /docs article whose last element is its footer.code). External links
are listed; --external fetches each once (HEAD, then GET when HEAD fails, redirects followed; an npm
package page, www.npmjs.com/package/<name>, by its registry.npmjs.org URL, since npm's website
answers 403 to every script) and fails on any that answers 400 or more or not at all, except femto's npm and jsDelivr URLs while
they cannot answer yet, keyed to SOURCE's version (awaits_publish), which are listed: a range or
tag URL (@3, @alpha, or none) only while that version is a prerelease, and an exact-version URL
only while that version is not on npm, which --external asks registry.npmjs.org (unreachable: only
while it is a prerelease). An "Edit this section on GitHub" link (EDIT_LINK) that answers 404 fails
too, a file this branch adds included: it answers once the owner pushes main. Each run first proves the check: LINK_CONTROLS plant
six broken links in copies of dist/ (a missing asset, page and fragment, a missing fragment on the
page itself, a redirecting .html name, an unknown ?theme=), and each must fail with exactly its
planted link.

The release check runs only when named, with --external, by hand: `git
ls-remote --tags` of femto's GitHub repository lists no version tag newer than SOURCE's version, by
semver precedence. A prerelease tag counts only while SOURCE's version is a prerelease too: the site
vendors femto from release tags (the owner, 2026-11-09), so a newer release means re-vendoring.

Interpretations, where PLAN's wording leaves a choice:
- 4: "The check tools" are eslint, @eslint/css, html-validate and axe-core (PLAN criterion 4), and
  all four are required. The JS compat lint (PLAN criterion 4, checked on 2026-10-30): eslint
  10.14.0 is current, and two maintained plugins accept it, eslint-plugin-compat 7.0.2 (peer eslint
  ^9 || ^10, browserslist targets) and eslint-plugin-baseline-js 0.7.6 (peer eslint >=9.29 <11,
  Baseline targets). The check accepts COMPAT_LINT, eslint-plugin-baseline-js, because Decision 12's
  target is Baseline Widely Available, the same target @eslint/css's use-baseline checks; @eslint/js
  and globals are accepted as ESLint's own config support. Any other package fails. Pinned means an
  exact version, and optionalDependencies, peerDependencies and bundleDependencies must be empty.
  The scripts are exactly build, dev, vendor and lint: Cloudflare Pages' Git integration deploys the
  pushed commits (Decision 11, the owner, 2026-11-06), so there is no deploy script, and a script
  that runs `wrangler pages deploy` or its alias `wrangler pages publish` (DIRECT_UPLOAD) fails.
  Pages configuration (Decision 11): no file tracked or to be tracked (the index minus deletions,
  plus untracked files that are not ignored) is a _redirects, _routes.json or _worker.js at any
  depth, a folder of that name included (PAGES_FEATURES), or sits under a functions/ folder at the
  root, which Pages' build compiles into Functions; 5 holds dist/ to the same three names.
  wrangler.jsonc is there, not ignored, and the only Wrangler configuration file at the root (no
  wrangler.json, which wrangler reads in its place, and no wrangler.toml). Read as JSON with comments
  and trailing commas, a repeated key failing, it has exactly name femto-style,
  pages_build_output_dir dist (./dist and dist/ too) and a compatibility_date that is a real
  YYYY-MM-DD day. The pinned wrangler's `pages functions build-env`, run on a copy in a temporary
  folder, reads the file as Pages' build does: it must exit 0 and write pages_build_output_dir dist.
- 5: also the build's copies (build_copy_checks; G1, the owner, 2026-11-10): every site/assets/**/*.js
  in dist/ has its source's espree tokens, each on its source line, with no comment left and the same
  line count; every site/assets/**/*.css in dist/ parses with @eslint/css-tree with no error and no
  comment, keeps its line count and generates the same CSS as its source (css-tree's generate()
  drops comments); every other file the build copies from site/ (all but partials/, docs/, dot
  paths, .well-known/ aside, and the pages at the root; vendor/femto/ among them) is byte-identical
  to its source; and dist/assets/ holds no CSS or JS without a source.
- 11: the forbidden-syntax scans look at code only (comments removed, strings blanked), as femto's
  own checks do; mentions in comments are notes. Every scan (forbidden syntax, color functions,
  smooth scrolling) covers site/**/*.css outside site/vendor/, plus <style> and style="" in site
  HTML; PLAN names site/assets/css/ for the at-rules, and the site's own CSS anywhere follows the
  same rules. Decision 10's class is the class a rule `html.X`, `:root.X` or `.X` sets
  `scroll-behavior: smooth` on, where X appears in site/assets/js/docs.js; outside `@media
  (prefers-reduced-motion: no-preference)` it also needs femto's reduce-motion utility in the vendored
  dist/femto.min.css, a `*` rule under `@media (prefers-reduced-motion: reduce)` that sets
  `scroll-behavior: auto !important` (the owner, 2026-11-11). The lint part proves coverage, not only an exit status, on
  site/**/*.css and site/**/*.js outside vendor/ (PLAN names those globs). The site's other CSS
  and JS sources, which
  `npm run lint` never reads, are listed in one note: <style> and style="" in site HTML (the
  forbidden-syntax scans above read them, use-baseline does not), CSS that site JS writes
  (.style.<property> =, .style.cssText, .style.setProperty(), insertRule(), replaceSync(), a
  setAttribute("style") call), and inline scripts in site HTML (the two head scripts), which (e)
  lints in the temporary copy. (a) `npm run lint` exits 0, and its script runs eslint without --fix. (b)
  `eslint --print-config` on every such file: CSS has @eslint/css `css/use-baseline` as an error at
  `available: "widely"`; JS has rules on, among them COMPAT_LINT's `use-baseline` (under whatever
  key the config registers it) as an error at Baseline "widely". Allow lists and ignored features
  are exceptions, listed as notes. (c) A planted-violation probe in a temporary copy of the tree (the
  files a commit would hold, node_modules linked; never the repository): one file at a time, a
  feature that is Baseline newly but not widely available is appended after `/* eslint-enable */`,
  and `npm run lint` must exit non-zero and print that feature's use-baseline message once more than
  the clean copy did. The probes (CSS_PROBES, JS_PROBES) are first calibrated against the installed
  tools with a reference config, kept only if reported at "widely" and not at "newly", so the probe
  shows the level of the real run too: a lint script that skips a file, uses another config, or
  runs at "newly" fails. The JS probes are static members only, all that COMPAT_LINT reads besides
  syntax and globals: it checks no instance member, event name or option member (its README: those
  need its type-aware preset). (d) Decision 12's never-list, eslint.config.js's no-restricted-syntax
  and no-restricted-globals, is probed the same way, uncalibrated: each of NEVER_PROBES (a
  Navigation API global, scrollend as a string, a template literal and an onscrollend property,
  content-visibility, blocking="render" as an attribute and as a member, scrollIntoView({container})
  inline and through a variable, focus({preventScroll}) with a name key and a string key, and
  FontFaceSet's loadingdone event), alone, in the next site JS file in turn, must fail `npm run
  lint` with one more no-restricted-* report than the clean copy gave. A note says what neither
  probe set can show: the final review checked those members in the site's JS by hand. (e) The
  inline scripts in site HTML are written to files in the copy and linted with the copy's
  eslint.config.js as site JS (sourceType script, as the browser runs them):
  no report, and NEVER_PROBES' first planted in each must be reported. Without a lint script the
  lint part is NOT-YET.
  Exceptions in the files: an eslint-disable directive needs "-- reason"; an inline rule
  configuration comment (`/* eslint rule: [...] */`, which print-config never shows) needs one too,
  and one that configures a use-baseline rule fails outright (the level and allow lists belong in
  the config file).
- 14 and 13's No Pico: `git grep -il pico` as PLAN gives it, run once on tracked files and once with
  --untracked (new files not committed yet), and the union is compared with the list: PICO_ALLOWED's
  files, and the two folders of PICO_ALLOWED_DIRS, vendored femto and the migration eval's fixture.
- 9: declarative shadow roots (<template shadowrootmode>, the /examples mockups) are part of their
  page for the duplicate-id check (ids across shadow roots count page-wide) and their section.example
  is the example a radio or details name belongs to; ids in other <template>s are excluded. With
  --dist, html-validate is given the repository's .htmlvalidate.mjs explicitly (it would look for a
  config upward from the folder). html-validate must be shown to run: `--version` answers the pinned version, and its JSON report
  parses, names only the files given, and (exit 1) holds an error. Empty or unparsable output is a
  tool failure, never a pass. The config is `.htmlvalidate.mjs`, the only one
  html-validate can find (no other `.htmlvalidate.*`, no flat `html-validate.config.*`, no
  `.htmlvalidateignore`). It is loaded with Node and compared with the pinned html-validate's
  html-validate:recommended: it must extend that preset, and every rule it turns off or changes
  (severity or options), every element metadata change (each element of an object in `elements`,
  any metadata file but html5), every other preset and any other key but `root` needs a reason: a
  comment of at least REASON_WORDS words on the lines right above its key, or after it on the same
  line. A rule that restates the preset is a note. An inline `html-validate-` directive in a dist
  page needs a comment after `--` or `:`, html-validate's own syntax for one.
  The one-page structure (structure_checks): every link in the Elements index's cells
  (site/docs/sections/elements.html) is #<id> of a section in menu.json; every section.example
  in site/examples.html has exactly one direct, closed <details> holding <summary>HTML</summary> and
  div.code (button[data-copy-link], pre > code.language-html) and nothing else, and one header with
  exactly one button[type=button][data-copy-page] and exactly one button[type=button][data-pop-out];
  no <select multiple> or <select size> inside a declarative shadow root there has a preselected
  <option> (Firefox starts its layout before the head stylesheets apply); no element inside
  site/docs/sections/colors.html's section[data-color-modal] has tabindex, role or aria-label
  (colors.js adds them at run time); and the Media section's live <pre>s (outside a .code sample)
  hold a <code> with no class and a <samp>, so the build never highlights them.
- 8: also the shell (shell_checks): site/partials/head.html has exactly two meta[name=theme-color],
  media (prefers-color-scheme: light) and (prefers-color-scheme: dark), whose content equals, as a
  color (hex, rgb() and rgba() read to channels, compared exactly), femto's
  --femto-light-background-color and --femto-dark-background-color in css/tokens/schemes.css at the
  vendored commit, read with git (site.js may change the media at run time); site/site.webmanifest
  is valid JSON with display "browser", a non-empty id and a non-empty description; and
  site/opengraph.png's IHDR is 1200 x 630, equal to og:image:width and og:image:height in the head
  partial, and the file is at most OG_IMAGE_MAX bytes (32,000), with a non-empty og:image:alt that
  twitter:image:alt repeats. And the stylesheets
  (stylesheet_checks): each dist page's <head> links, in order and nothing else, the
  link[rel=stylesheet]s PAGE_STYLESHEETS gives it, from PLAN's Rules, CSS: femto, on /docs alone its
  responsive-spacings option and femto.colors.min.css, common.css, then but on 404 code.css and the
  page's own stylesheet (the owner, 2026-11-11). A dist page it does not list fails. And the
  structured data (structured_data_checks): on each dist page but 404 every JSON-LD block parses,
  with @context https://schema.org, one WebSite node has url https://femto.style/, every
  {"@id": …} reference names a node the page declares, and a BreadcrumbList numbers its items from
  1 and ends at the page's canonical URL.
- 11: also site_rule_checks: no file in site/assets/js sets role="group" (read as tokens:
  setAttribute("role", "group"), .role = "group", { role: "group" }, or role="group" in a string's
  markup; a comment is not code), and no dist page has role=group on an element outside example
  markup (an article on /docs and /, a section.example on /examples, a shadow root, a code sample),
  since femto styles [role=group] as its Group component. In the stylesheets under /assets/css/
  that more than one dist page links, no top-level rule's selector list holds a bare section,
  article or footer.
- 12: also fails when git ignores a vendored file (it would never be committed), whatever the
  working tree holds. Decision 4 (release_tag_checks): when SOURCE's version has no "-" (a
  release), SOURCE's tag must name v<version> and its commit must be that tag's commit in the femto
  checkout; while it is a prerelease the check says it runs only for a release.
- 13: the content checks, on the docs page; the package-name part reads every dist page and
  dist script outside dist/vendor/. A file path named pico.*css (Pico's own files, in the Migrating
  from Pico table) is listed, not looked up in vendor/femto/. A module @import relative to femto's
  css/ folder (@import "tokens/base.css", url(themes/jade.css), url(femto.css)) must name a file in
  vendor/femto/css/, so a custom module set's list goes stale loudly when femto renames a module.
  Repository links include archive/<ref>.zip and raw.githubusercontent.com. The class part also reads
  /examples' mockups (their shadow roots) and Markup samples. femto's package is FEMTO_PACKAGE, @leoherzog/femto (the owner,
  2026-10-30), and femto's package.json at the vendored commit must say so. In package contexts (a
  jsDelivr npm or combine URL, a jsDelivr package page or API URL, an unpkg URL, an npm package page
  or registry URL, an esm.sh, esm.run, Skypack, jspm or cdnjs URL, a name@version specifier, a
  package named in prose ("the femto.css package"), an install command (prose too, a backslash
  continuation joined), and in code, attributes and script strings also a dependency entry, a
  JavaScript import or require specifier, a package @import, and a CSS @import path into a package,
  `@import "femto/css/tokens/base.css"`), any name that means femto (says "femto", or is under
  "leoherzog") other than @leoherzog/femto fails, femto.css among them; so does a jsDelivr GitHub
  URL for femto. Script strings are read one by one and as runs joined with +, and JSON data blocks
  (JSON-LD's downloadUrl) by their string values. File names (femto.css, dist/femto.min.css, CSS's
  `@import url(femto.css)` and `@import "femto.css"`, a relative or absolute path, package.json)
  are not package contexts. femto has no Composer package: a composer command, a Packagist URL or an
  offer ("install ... with Composer", "see femto on Packagist") fails, except in a block (a
  paragraph, cell, code sample, attribute or script string) that also names Pico and no femto
  package, which is read as Pico's (the Migrating from Pico table) and listed as a note; a mention
  that offers nothing ("femto has no Composer package") is listed, and so is an offer its own
  clause denies ("You cannot install femto with Composer", "Nothing is listed on Packagist for
  femto"; a negation before the mention, with no clause break or "but" between them). Other packages (@picocss/pico, wrangler) are listed,
  not judged.
  The prerelease part keys femto's prerelease wording to SOURCE's version: while it is a prerelease
  (it has a "-"), Quick start keeps the paragraph that copies femto README's alpha note (it names
  "prereleases" and @<SOURCE's prerelease tag>, the tag of 3.0.0-alpha.1 being alpha) and its
  exact-version link, and no page names another prerelease tag; once it is a release, no dist page
  or script outside dist/vendor/ has any of PRERELEASE_WORDING (@alpha, @beta or @rc, "prerelease",
  "until 3.0.0 is released", "before 3.0.0 ships", "the alpha", "3.0.0-beta.N"), so the note goes
  when femto is released. The skill's prose is read the same way (skill_texts: skills/femto/SKILL.md,
  which dist/.well-known/ serves, and each eval's case.yaml, prompt.md and graders), so its sentences
  on prereleases go too. PRERELEASE_CONTROLS proves the patterns on every run: each planted text is
  found as its kind, and innocent ones (a browser's Beta channel, schema_version) are not found.
  The drift part (femto changed, so the docs must follow) reads femto's files at the vendored commit
  with git, as 12 does, and each failure names the file to change: (a) every hand-written list of
  theme colors is femto's css/themes/*.css names plus azure, the default (THEME_LISTS: the ?theme=
  script's array in site/partials/head.html, which may leave azure out; the Theme picker's swatch
  links, each with its class, label and href; the Themes table's css/themes/ files; the Colors
  section's family headers; PALETTE's families in site/assets/js/colors.js; and any array of three or
  more color names in site JS or in site HTML's inline scripts, site/assets/js/picker.js's among
  them); (b) PALETTE's SHADES, and each family's hex values and main shade, are femto.colors.css's
  --femto-color-<family>-<shade> and --femto-color-<family>, and the Colors section's swatch buttons
  are every family's shades; (c) every css/options/*.css file is named (<name>.css) in the docs
  page's main; (d) site/docs/menu.json's optional `readme` key (a string, a list of strings, or true, on a
  section) names femto README's headings: every H2 but Contributing and License is named by one,
  and every value is the exact text of an H2 or H3 there (code fences skipped). A section whose
  readme is true names its file's h1: the migration section, whose name criterion 14 keeps out of
  menu.json (vendor.mjs's review reads the keys by the same rules). (a) also reads
  site/examples.html's p[data-examples-theme] select (each option's text its value capitalized,
  azure the one selected), and the lists a reader chooses from (the select and demo.js's THEMES,
  which SWATCHES follows, with azure checked) must follow the Theme picker's swatch order; the
  Themes table and the ?theme= script's array may be in any order.
  femto's facts (femto_fact_checks), read at the vendored commit with git, each failure starting
  "drift:" and naming the file: the Tokens table's <code> tokens (site/docs/sections/tokens.html)
  are, each once, the --femto-* names declared (`--femto-x:`) in the files css/femto.css imports,
  minus every --femto-light-* and --femto-dark-* name, and a row's Pair cell is Yes exactly when
  both --femto-light-<rest> and --femto-dark-<rest> are declared; each `<p><small><code>MODULE</code>
  reads <code>T</code>, ...` line in site/docs/sections/*.html lists exactly the sorted
  var(--femto-…) names that module reads, or says "reads no tokens", and each of READS_SECTIONS has
  one; the module map's rows (site/docs/sections/modules.html) are css/femto.css's @imports in
  order, each Bytes cell (commas dropped) the file's size, each summary the first sentence of the
  file's opening comment (its lines joined, " * " dropped, whitespace collapsed, up to the first ". "
  or the comment's end), the tfoot total their sum, and the copyable list css/femto.css's @import
  lines; every element the Elements index names in a row's first cell is a type selector in some
  imported module (INHERITED_ONLY may list one femto styles only through inheritance, with its
  reason; none does); site/assets/js/demo.js's SWATCHES[i] is the 6-digit lowercase hex of
  --femto-primary-background in css/themes/<THEMES[i]>.css; and every prose count in site/ HTML
  (tags dropped) and JS that PROSE_COUNTS reads ("20 theme colors", "19 other theme colors", "19
  shades each", "On 31 shades", "380 shades", "3 options", "36 modules", "149 tokens", "58 with a
  pair", "265 custom properties" and the rest) equals the measured number.
  The example markup (markup_pair_checks): each /docs example, an <article> whose last child is
  its footer.code sample, shows the same markup as the sample, compared as femto reads it: the same
  elements, text (whitespace collapsed; the sample's "..." stands for any text or content),
  classes and attributes, but ids, names, for, href, src, alt, placeholder, list, form,
  aria-label, aria-labelledby, aria-describedby, aria-controls, loading and the site's data- hooks,
  which the live copy changes on purpose (Decision 13's prefixes, links to /docs); comments are
  dropped, and a sample that is a single <article> is compared with the live article itself. A pair
  that differs on purpose is in MARKUP_DIFFERS with its reason; an entry that names no pair fails,
  and one whose pair now matches its sample is a note. Each /examples mockup's inner shadow root, after exactly femto's link, equals its
  HTML sample, whitespace collapsed, and so does the homepage's femto off/on block with
  section.proof's sample, with no class in it. The homepage (homepage_checks): the hero's link
  snippet is Quick start's From a CDN block, /examples' <template data-starter-page> is its Starter
  template, and the homepage states no size (a number before KB, kB, KiB, MB or bytes) unless "N KB
  gzipped" with N femto.min.css's size at WIRE_GZIP_LEVEL in KB. The "Used in" lines
  (used_in_checks): every /examples#<id> link in a section names an id in site/examples.html, and
  each example a "Used in" line links holds what USED_IN says the section shows. The Pacifico subset
  (pacifico_checks): site/assets/fonts/pacifico-music-fest-mania.woff2's cmap, read from its WOFF2
  table directory and its stream inflated with Node's zlib, maps every character of the elements
  that a dist CSS file, <style> or style attribute gives a font-family or --femto-font-family
  naming Pacifico, resolved by simple_select() (tags, ids and classes, descendant and child
  combinators); a selector it cannot resolve fails.
- 15: same-origin loading, static part, which fails unless on https://femto.style: URLs that markup
  loads (src, srcset, poster, data, background, loading <link>s, SVG href and <script href>, <base
  href>, which moves every relative URL, <iframe srcdoc> documents and data: documents in an
  iframe, frame, object or embed, inline and attribute CSS, import maps and speculation rules),
  url(), @import and image-set() strings in dist CSS (not @namespace; CSS escapes decoded, as in
  url("\\68ttps://x")), web app manifest icons, and in JS (dist files, inline <script>s, on*
  attributes, javascript: URLs, percent-decoded) static and dynamic imports, importScripts(), and
  the HTML a script hands the parser (document.write() and writeln(), also with .call() and
  .apply(), insertAdjacentHTML(), innerHTML =, also as document["write"]), whose elements load like
  markup; a javascript: URL's string result is a document, so every string in it that holds markup
  is read as HTML, and so is every string in every script once any script uses an HTML sink in a
  form the check cannot follow to its argument (an alias, .bind(), Reflect.apply(), a computed or
  destructured name; html_sink_aliases). A worker's loads are in no page's Resource Timing, so every
  script started in a worker (new Worker(), new SharedWorker(), serviceWorker.register(),
  importScripts(), a worklet's addModule()) is read strictly: any absolute URL of another origin in
  it fails, and so does a worker script that cannot be found in dist/; a worker API used in any
  other form (new (Worker)(...), const W = Worker, a serviceWorker kept in a variable;
  worker_aliases) reads every script strictly. URLs are read as a browser reads them (trimmed, tabs
  and newlines dropped, a backslash as a slash; http://femto.style is another origin). JS is read as
  espree's tokens (ESLint's parser, from node_modules), so a regex is told from a division exactly;
  a script espree cannot read fails (Decision 12's JavaScript always parses) and is read with a
  heuristic tokenizer for the rest. Template literals are followed into their substitutions and
  string escapes decoded (`https:\\/\\/x`). Any other absolute URL in a JS string (any host; the
  SVG, XHTML, XLink and MathML namespace URIs excepted), and a URL whose host is built at run time,
  is a note, not judged: a string can be a fetch(), an inserted element or text a script only
  displays (the picker's CDN <link> sample), which a static read cannot tell apart. Loads made at
  run time need a browser (HARNESS_15_LOADS). Render-blocking: the only render-blocking
  scripts allowed are PLAN's two inline head scripts, the ?theme= script then the color-scheme script
  (Decisions 8 and 14): a page's inline classic scripts in <head> are none, or exactly those two in
  that order. head_script_role()
  tells them apart by content: the ?theme= script hands the parser only <link rel=stylesheet>
  elements into /vendor/femto/css/themes/, only through document.write() or writeln(); the
  color-scheme script names femtoColorScheme in a string and hands the parser no HTML. A third
  inline script in <head>, the pair reordered, one of them alone, the two merged into
  one script (Firefox then paints before the theme's stylesheet) or any other inline script there
  fails. So does a classic script (HTML's JavaScript MIME types, or a language attribute) with a
  source and neither async nor defer, an inline classic script outside <head>, a classic script
  that document.write() writes (an inline one, or one with a source and neither async nor defer; any
  string that holds a classic script once HTML is read from every string), and blocking="render" on
  any element (a Decision 12 violation); scripts in <template> or <noscript> never run on load. The
  run-time loads and the layout-shift part (the behavior mode) need a browser, so 15 stays NOT-YET
  here, like 7 and 10.
- 16: the docs as Markdown (Decision 19), read from dist/: docs/<id>.md for each section in
  menu.json and nothing else under docs/, docs-full.md their join and llms.txt docs.md; the index's
  categories and section links in menu order; each section file's h1 and its fenced blocks against
  the code samples of site/docs/sections/<id>.html, which this check parses itself; no HTML but <br>
  outside code and only absolute links; docs.html's rel="alternate" link; and _headers' Vary: Accept
  on /docs and /docs.md, its Link header naming /docs.md on /docs, its canonical Link header naming
  /docs on /docs.md, /docs/*.md, /docs-full.md and /llms.txt, and no Content-Type rule. The zone's rewrite rule is not checked: it runs
  only on femto.style (PLAN.md Risks, Markdown).
- 17: the agent skill (Decision 20). "Its frontmatter" is read by this check's own reader
  (skill_frontmatter), which knows plain one-line `key: value` lines and one nested level, under
  metadata, and fails on every other line, since the script has no YAML parser; build.mjs reads no
  more. "Names a page or a file the build wrote": a path with an extension is that file in dist/,
  never an .html name, and a path without one is a page, as criterion 6 serves it; the one pattern
  allowed is SKILL_PATTERNS'. A femto.style/<path> with no scheme is read as https. URLs on other
  origins are not judged. "Every other link" is read inline, by reference and in raw HTML, and is
  absolute when it has a scheme. "femto's classes" are the class selectors of the vendored
  dist/femto.css and dist/femto.colors.css, compared with every `.name`, every class= value and
  every code span that is exactly a class name, anywhere in SKILL.md's body. A femto file is a
  dist/… or css/… path, bare or after the package's name. The index is compared as parsed JSON with
  the object this check builds from SKILL.md (skill_index), so the build's spacing is free;
  SKILL_SCHEMA is compared as a string and never fetched. No other dist/ file has the bytes of a
  file under skills/. "The repository's files" are those tracked or to be tracked
  (effective_files), and the three files must be among them. README.md's install commands are the
  lines of its code blocks that begin with one of SKILL_COMMANDS. Of the evals the check reads only
  the .sh files' mode and the femto version, range or tag they pin (a numeric prefix passes, as in
  criterion 13); criterion 13 reads their prose for prerelease wording, and no check runs them. SKILL_CONTROLS plants each fault in a copy on every run that
  the copy passes. Production's answer is not checked (PLAN.md Risks, Agent skill).
"""

from __future__ import annotations

import argparse
import atexit
import hashlib
import html
import http.client
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, unquote_to_bytes, urljoin, urlsplit, urlunsplit

WRANGLER = "4.158.0"  # latest on npm, checked 2026-11-05; package.json's exact pin wins once it has one
HTML_VALIDATE = "11.19.0"  # latest on npm, checked 2026-11-06; same rule
MAX_LINES = 12
SITE_ORIGIN = "https://femto.style"
DOCS_URL = "https://femto.style/docs"
FEMTO_GITHUB = "github.com/leoherzog/femto"
SECTION_ID = re.compile(r"^[a-z]+(-[a-z]+)?$")
PICO_ALLOWED = (
    "LICENSE.md",
    "README.md",
    "site/partials/footer.html",
    "site/docs/sections/migration.html",
    "site/docs/sections/quick-start.html",  # its intro credits Pico CSS (the owner, 2026-11-08)
    "skills/femto/SKILL.md",  # it names what femto succeeds and links the migration section (Decision 20)
)
# femto's own files, which criterion 12 pins to its commit: its LICENSE.md and the MIT banners in its
# CSS keep Pico's copyright line (from 74e65f6e on). And the one eval whose fixture is a Pico CSS site
# to migrate (Decision 20): the build publishes nothing of the evals.
PICO_ALLOWED_DIRS = ("site/vendor/femto/", "skills/femto/evals/migrate-pico-site/")
# Criterion 17 (Decision 20): the agent skill, its marketplace file and where the build publishes it.
SKILL_NAME = "femto"
SKILL_DIR = f"skills/{SKILL_NAME}"
SKILL_SOURCE = f"{SKILL_DIR}/SKILL.md"
SKILL_EVALS = f"{SKILL_DIR}/evals"
SKILL_REPO = "leoherzog/femto.style"  # Decision 11's repository, which the installers read on GitHub
SKILL_MARKETPLACE = ".claude-plugin/marketplace.json"
SKILL_SERVED = ".well-known/agent-skills"  # in dist/: index.json and <name>/SKILL.md
# The Agent Skills Discovery draft's version, 0.2.0. Clients compare it as a string; it names no file to fetch.
SKILL_SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
PICO_SPEC = ["--", ".", ":!tests", ":!PLAN.md"]
SCRIPTS = {"build", "dev", "vendor", "lint"}  # criterion 4; no deploy script since Decision 11's change (2026-11-06)
# wrangler pages deploy, its hidden alias publish (wrangler 4.158.0 still accepts it), and either through
# a versioned package name (npx wrangler@4.158.0 pages deploy)
DIRECT_UPLOAD = re.compile(r"(?<![\w-])wrangler(?:@[\w.^~-]+)?\s+pages\s+(?:deploy|publish)(?![\w-])")
# Criteria 4 and 5: files that turn on a Pages feature Decision 11 leaves out. Pages reads _redirects,
# _routes.json and _worker.js (a file, or a folder in advanced mode) from the build output directory,
# and its Git build compiles a functions/ folder at the project's root into Functions, so any of them
# changes what production serves. The conversion's criterion 4 held _redirects and functions/ in its
# list of Remix paths; they are Decision 11's, so they stayed when that list was retired.
PAGES_FEATURES = ("_redirects", "_routes.json", "_worker.js")
PAGES_FUNCTIONS = "functions/"
# Criterion 4: wrangler.jsonc, the Pages project's configuration (Decision 11; the owner, 2026-11-09).
WRANGLER_CONFIG = "wrangler.jsonc"
WRANGLER_OTHER = ("wrangler.json", "wrangler.toml")  # wrangler 4.158.0 reads wrangler.json in its place
WRANGLER_FIELDS = {"name": "femto-style", "pages_build_output_dir": "dist", "compatibility_date": None}
WRANGLER_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
REQUIRED_DEV = {"prismjs", "wrangler"}
CHECK_TOOLS = {"eslint", "@eslint/css", "html-validate", "axe-core"}
COMPAT_LINT = "eslint-plugin-baseline-js"  # chosen on 2026-10-30 (docstring, 4); 0.7.7 on 2026-11-05
LINT_SUPPORT = {"@eslint/js", "globals", COMPAT_LINT}
SVG_NS = re.compile(r"^https?://www\.w3\.org/(2000/svg|1999/xhtml|1999/xlink|1998/Math/MathML|XML/1998/namespace)$")
EXACT_VERSION = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")
VENDORED = ("dist", "css", "LICENSE.md")
COLORS = ("amber", "azure", "blue", "cyan", "fuchsia", "green", "grey", "indigo", "jade", "lime", "orange",
          "pink", "pumpkin", "purple", "red", "sand", "slate", "violet", "yellow", "zinc")

# The Remix site's docs paths, which answer 404 since the docs became one page (criterion 6). /docs
# itself was Quick start.
KEPT_ROUTES = (
    "version-picker", "color-schemes", "rtl", "css-variables", "colors", "container", "landmarks-section",
    "grid", "overflow-auto", "typography", "link", "button", "table", "forms", "forms/input", "forms/textarea",
    "forms/select", "forms/checkboxes", "forms/radios", "forms/switch", "forms/range", "accordion", "card",
    "dropdown", "group", "loading", "modal", "nav", "progress", "tooltip",
)
DROPPED_ROUTES = ("classless", "conditional", "sass", "maintenance", "v2", "mission", "usage-scenarios", "brand", "built-with")
COLOR_ROUTES = tuple(f"version-picker/{c}" for c in COLORS if c != "azure")
# Its static Pico v1 pages, under /docs/v1/.
V1_PAGES = ("accordions", "buttons", "cards", "classless", "containers", "customization", "dropdowns", "forms", "grid",
            "loading", "modal", "navs", "progress", "rtl", "scroller", "tables", "themes", "tooltips", "typography",
            "we-love-classes")

HARNESS = {  # tests/run.py modes (tests/harness/cli.py) that the criteria below need a browser for
    7: "uv run tests/run.py behavior --target dist (Chrome and Firefox; Safari through tests/owner-safari.sh final, the owner's light and dark passes, and tests/owner-safari.sh reduced, in Light with Reduce Motion on for the prefers-reduced-motion checks, all of them light ones)",
    10: "uv run tests/run.py a11y --target dist (axe-core from node_modules on /, /examples, the 404 page, /docs and /docs?theme=jade; Chrome and Firefox, light and dark, 375 and 1300; a serious or critical violation fails)",
    15: "uv run tests/run.py behavior --target dist --checks deep-link-cold (a cold load of /docs#input: layout shift < 0.01 in Chrome, Input's heading within 2 px of its scroll-padding line in Chrome and Firefox)",
}
HARNESS_15_LOADS = ("uv run tests/run.py behavior --target dist --groups loads (its same-origin-loads and "
                    "render-blocking-scripts checks: every page's loads as the browser made them, from the pages' "
                    "performance entries and, in Chrome and Firefox, the browser's request log, where a cross-origin load "
                    "fails whatever code or markup started it; Safari's are in tests/owner-safari.sh final)")

FORBIDDEN = [
    ("@layer", re.compile(r"@layer\b", re.I)),
    ("@scope", re.compile(r"@scope\b", re.I)),
    ("if(", re.compile(r"(?<![\w-])if\(", re.I)),
    ("@function", re.compile(r"@function\b", re.I)),
    ("@mixin", re.compile(r"@mixin\b", re.I)),
    ("@apply", re.compile(r"@apply\b", re.I)),
    ("@custom-media", re.compile(r"@custom-media\b", re.I)),
    ("@container style(", re.compile(r"@container\b[^{;]*?(?<![\w-])style\(", re.I)),
]
COLOR_FUNCTION = re.compile(
    r"(?<![\w-])(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark|contrast-color)\(", re.I
)
SMOOTH = re.compile(r"(?<![\w-])scroll-behavior\s*:\s*smooth\b", re.I)
REDUCED_MOTION_OK = re.compile(r"@media\b[^{]*prefers-reduced-motion\s*:\s*no-preference", re.I)
# femto's reduce-motion utility (css/utilities/reduce-motion.css, in dist/femto.min.css): under
# prefers-reduced-motion: reduce it sets scroll-behavior: auto !important on every element, which is
# what keeps Decision 10's class from animating then (the owner, 2026-11-11).
REDUCED_MOTION = re.compile(r"@media\b[^{]*prefers-reduced-motion\s*:\s*reduce", re.I)
SCROLL_AUTO_IMPORTANT = re.compile(r"(?<![\w-])scroll-behavior\s*:\s*auto\s*!\s*important\b", re.I)
SMOOTH_SELECTOR = re.compile(r"^(?:html|:root)?\.([A-Za-z_][\w-]*)$")


# ---------------------------------------------------------------------------- results


class Result:
    def __init__(self, cid: int, title: str):
        self.id, self.title = cid, title
        self.failures: list[str] = []
        self.evidence: list[str] = []
        self.notes: list[str] = []
        self.pending: list[str] = []

    def fail(self, line: str):
        self.failures.append(line)

    def fails(self, header: str, items: list[str], what: str = "more"):
        """One failure line plus indented, capped detail lines."""
        if items:
            self.failures.append(header)
            self.failures += ["    " + i for i in capped(items, what)]

    def ok(self, line: str):
        self.evidence.append(line)

    def note(self, line: str):
        self.notes.append(line)

    def not_yet(self, why: str):
        self.pending.append(why)

    @property
    def state(self) -> str:
        return "fail" if self.failures else "not-yet" if self.pending else "pass"

    def as_dict(self) -> dict:
        return {"id": self.id, "title": self.title, "state": self.state, "why": self.pending,
                "failures": self.failures, "evidence": self.evidence, "notes": self.notes}

    def print(self):
        print(f"\n== Criterion {self.id}: {self.title}" if isinstance(self.id, int) else f"\n== {self.title}")
        print(self.state.upper())
        for prefix, lines in (("  FAIL ", self.failures), ("  why: ", self.pending), ("  ", self.evidence), ("  note: ", self.notes)):
            for line in lines:
                print(prefix + line)


def capped(items: list[str], what: str = "more") -> list[str]:
    out = list(items[:MAX_LINES])
    if len(items) > MAX_LINES:
        out.append(f"... and {len(items) - MAX_LINES} {what}")
    return out


# ---------------------------------------------------------------------------- git and files


def git(root: Path, *args: str, check: bool = False, binary: bool = False, input: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--no-optional-locks", "-C", str(root), *args], capture_output=True,
                          text=not binary, check=check, input=input)


def effective_files(root: Path) -> list[str]:
    """Files that would be tracked after committing the working tree: the index minus files
    deleted on disk, plus untracked files that are not ignored."""
    z = lambda *a: [p for p in git(root, "ls-files", "-z", *a).stdout.split("\0") if p]
    return sorted((set(z()) - set(z("--deleted"))) | set(z("--others", "--exclude-standard")))


def rel(root: Path, p: Path) -> str:
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        return str(p)


def files_under(d: Path, suffixes: tuple[str, ...], skip: tuple[Path, ...] = ()) -> list[Path]:
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.suffix.lower() in suffixes and not any(p.is_relative_to(s) for s in skip):
            out.append(p)
    return out


def read_blobs(repo: Path, shas: list[str]) -> list[bytes]:
    """Blob contents through one `git cat-file --batch` call."""
    out = git(repo, "cat-file", "--batch", binary=True, input=("\n".join(shas) + "\n").encode(), check=True).stdout
    blobs, offset = [], 0
    for sha in shas:
        eol = out.index(b"\n", offset)
        header = out[offset:eol].decode().split()
        if header[0] != sha or header[1] != "blob":
            raise RuntimeError(f"git cat-file returned {' '.join(header)} for {sha}")
        size = int(header[2])
        blobs.append(out[eol + 1 : eol + 1 + size])
        offset = eol + 1 + size + 1
    return blobs


def free_port() -> int:
    while True:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        if port != 8790:
            return port


# ---------------------------------------------------------------------------- CSS scanning


def scan_css(text: str) -> tuple[str, str, list[tuple[int, str]]]:
    """Return (code without comments, code without comments or string contents, comments).

    Comments are found outside strings; unquoted url(...) contents count as strings. Blanked text
    keeps its newlines, so offsets and line numbers stay valid."""
    no_comments, masked, comments = list(text), list(text), []

    def blank(chars: list[str], start: int, end: int):
        for k in range(start, min(end, len(chars))):
            if chars[k] != "\n":
                chars[k] = " "

    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            blank(masked, i + 1, min(j, n))
            i = j + 1
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            comments.append((i, text[i:j]))
            blank(no_comments, i, j)
            blank(masked, i, j)
            i = j
        elif text[i : i + 4].lower() == "url(" and (i == 0 or not re.match(r"[\w-]", text[i - 1])):
            j = i + 4
            while j < n and text[j] in " \t\n":
                j += 1
            if j < n and text[j] not in "\"'":
                k = text.find(")", j)
                k = n if k < 0 else k
                blank(masked, j, k)
                i = k
            else:
                i = j
        else:
            i += 1
    return "".join(no_comments), "".join(masked), comments


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def call_args(masked: str, open_paren: int) -> str:
    depth, i = 0, open_paren
    while i < len(masked):
        if masked[i] == "(":
            depth += 1
        elif masked[i] == ")":
            depth -= 1
            if depth == 0:
                return masked[open_paren + 1 : i]
        i += 1
    return masked[open_paren + 1 :]


def depth0(args: str) -> str:
    out, depth = [], 0
    for c in args:
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif depth == 0:
            out.append(c)
    return "".join(out)


def rule_preludes(masked: str) -> list[tuple[int, str]]:
    """(offset, prelude) for every block at any depth."""
    out, last = [], 0
    for i, c in enumerate(masked):
        if c in ";}":
            last = i + 1
        elif c == "{":
            prelude = masked[last:i]
            stripped = prelude.lstrip()
            out.append((last + len(prelude) - len(stripped), stripped.rstrip()))
            last = i + 1
    return out


def split_selectors(prelude: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for c in prelude:
        depth += c in "(["
        depth -= c in ")]"
        if c == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += c
    return parts + [cur.strip()]


def enclosing_blocks(masked: str, offsets: list[int]) -> dict[int, list[str]]:
    """For each offset, the preludes of the blocks around it, outermost first."""
    want, out, stack, last = sorted(set(offsets)), {}, [], 0
    k = 0
    for i, c in enumerate(masked):
        while k < len(want) and want[k] == i:
            out[i] = list(stack)
            k += 1
        if c == "{":
            stack.append(" ".join(masked[last:i].split()))
            last = i + 1
        elif c == "}":
            if stack:
                stack.pop()
            last = i + 1
        elif c == ";":
            last = i + 1
    for o in want[k:]:
        out[o] = list(stack)
    return out


CSS_ESC = r"(?:\\[0-9A-Fa-f]{1,6}[ \t\n\r\f]?|\\[^\n\r\f0-9A-Fa-f])"
CSS_IDENT = rf"(?:[\w-]|{CSS_ESC})+"


def css_unescape(s: str) -> str:
    """CSS escapes decoded as a browser decodes them (CSS Syntax 4.3.7): a backslash and 1 to 6 hex
    digits (and one following space) is that code point, a backslash before a newline in a string
    is nothing, and a backslash before any other character is that character. So
    url("\\68ttps://x") and url(https\\:\\/\\/x) are https://x."""
    def one(m: re.Match) -> str:
        e = m.group(0)[1:]
        if e[:1] in "\n\r\f":
            return ""
        h = re.match(r"[0-9A-Fa-f]{1,6}", e)
        if not h:
            return e
        cp = int(h.group(0), 16)
        return "\ufffd" if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF else chr(cp)
    return re.sub(r"\\(?:[0-9A-Fa-f]{1,6}[ \t\n\r\f]?|\r\n|[\s\S])", one, s)


def css_urls(code: str) -> list[tuple[int, str]]:
    """(offset, url) for every URL comment-free CSS loads: url(), @import "…" and the strings of
    image-set(), with CSS escapes decoded in the names (u\\72l(), @\\69mport) and in the URLs,
    as css-tree and the browser read them. The url() of @namespace names a namespace and loads
    nothing."""
    code = re.sub(rf"@{CSS_IDENT}[^;{{}}]*", lambda m: re.sub(r"[^\n]", " ", m.group(0))
                  if css_unescape(re.match(rf"@({CSS_IDENT})", m.group(0)).group(1)).lower() == "namespace" else m.group(0),
                  code)
    out = []
    for m in re.finditer(rf"(?<![\w\\-])({CSS_IDENT})\(", code):
        name = css_unescape(m.group(1)).lower()
        if name == "url":
            u = re.match(r"\s*(['\"]?)(.*?)\1\s*\)", code[m.end():], re.S)
            if u:
                out.append((m.start(), css_unescape(u.group(2)).strip()))
        elif name in ("image-set", "-webkit-image-set"):
            out += [(m.start(), css_unescape(x.group(2))) for x in re.finditer(r"([\"'])((?:\\[\s\S]|(?!\1).)*)\1",
                                                                               call_args(code, m.end() - 1))]
    for m in re.finditer(rf"@({CSS_IDENT})\s*(['\"])((?:\\[\s\S]|(?!\2).)*)\2", code):
        if css_unescape(m.group(1)).lower() == "import":
            out.append((m.start(), css_unescape(m.group(3))))
    return sorted(out)


# ---------------------------------------------------------------------------- HTML


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
IMPLIED_END = {  # start tag: (open elements it closes, elements that stop the search)
    "li": ({"li"}, {"ul", "ol", "menu"}),
    "dt": ({"dt", "dd"}, {"dl"}),
    "dd": ({"dt", "dd"}, {"dl"}),
    "option": ({"option"}, {"select", "datalist", "optgroup"}),
    "optgroup": ({"optgroup", "option"}, {"select"}),
    "tr": ({"tr", "td", "th"}, {"table", "thead", "tbody", "tfoot"}),
    "td": ({"td", "th"}, {"tr", "table"}),
    "th": ({"td", "th"}, {"tr", "table"}),
    "thead": ({"thead", "tbody", "tfoot", "tr", "td", "th"}, {"table"}),
    "tbody": ({"thead", "tbody", "tfoot", "tr", "td", "th"}, {"table"}),
    "tfoot": ({"thead", "tbody", "tfoot", "tr", "td", "th"}, {"table"}),
}
CLOSES_P = {"address", "article", "aside", "blockquote", "details", "dialog", "div", "dl", "fieldset", "figcaption",
            "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hgroup", "hr", "main",
            "menu", "nav", "ol", "p", "pre", "search", "section", "table", "ul"}
P_SCOPE = {"button", "html", "body", "table", "td", "th", "template", "object", "caption"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "line")

    def __init__(self, tag: str, attrs: dict[str, str], parent: Node | None, line: int):
        self.tag, self.attrs, self.children, self.parent, self.line = tag, attrs, [], parent, line

    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter()

    def find_all(self, *tags: str) -> list[Node]:
        return [n for n in self.iter() if n.tag in tags]

    def text(self) -> str:
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent

    def classes(self) -> list[str]:
        return self.attrs.get("class", "").split()

    def in_template(self) -> bool:
        """Inside a <template> whose content is not part of the page: any template but a declarative
        shadow root's (<template shadowrootmode>, which the parser attaches as a shadow root, as the
        /examples mockups are)."""
        return any(a.tag == "template" and "shadowrootmode" not in a.attrs for a in self.ancestors())


class TreeBuilder(HTMLParser):
    """A small tree builder: enough of HTML's tree construction for ancestry and ids."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, None, 0)
        self.stack = [self.root]

    def _attrs(self, attrs) -> dict[str, str]:
        out: dict[str, str] = {}
        for k, v in attrs:
            out.setdefault(k, v if v is not None else "")
        return out

    def _pop_to(self, index: int):
        del self.stack[index:]

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            for i in range(len(self.stack) - 1, 0, -1):
                if self.stack[i].tag == "head":
                    self._pop_to(i)
                    break
        if tag in IMPLIED_END:
            closes, stop = IMPLIED_END[tag]
            for i in range(len(self.stack) - 1, 0, -1):
                t = self.stack[i].tag
                if t in closes:
                    self._pop_to(i)
                    break
                if t in stop:
                    break
        if tag in CLOSES_P:
            for i in range(len(self.stack) - 1, 0, -1):
                t = self.stack[i].tag
                if t == "p":
                    self._pop_to(i)
                    break
                if t in P_SCOPE:
                    break
        node = Node(tag, self._attrs(attrs), self.stack[-1], self.getpos()[0])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, self._attrs(attrs), self.stack[-1], self.getpos()[0])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                self._pop_to(i)
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse_html(text: str) -> Node:
    b = TreeBuilder()
    b.feed(text)
    b.close()
    return b.root


def page_url(dist: Path, p: Path) -> str:
    """The URL path Cloudflare Pages serves an HTML file at: x.html at /x, x/index.html at /x/."""
    r = p.relative_to(dist).as_posix()[: -len(".html")]
    if r == "index":
        return "/"
    if r.endswith("/index"):
        return "/" + r[: -len("index")]
    return "/" + r


def section_target(href: str) -> str | None:
    """The fragment of a link into the docs page (#id, /docs#id or https://femto.style/docs#id)."""
    u = urlsplit(href.strip())
    if (u.scheme or u.netloc) and (u.scheme, u.netloc) != ("https", "femto.style"):
        return None
    if u.path in ("", "/docs") and u.fragment:
        return unquote(u.fragment)
    return None


def menu_ids(menu) -> list[str]:
    """Section ids from site/docs/menu.json, whatever its nesting: every object with a string "id"
    that does not itself hold a list of objects with ids (a category)."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            children = [v for v in x.values() if isinstance(v, list) and any(isinstance(i, dict) and "id" in i for i in v)]
            if isinstance(x.get("id"), str) and not children:
                out.append(x["id"])
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(menu)
    return out


# ---------------------------------------------------------------------------- context


class Context:
    def __init__(self, root: Path, femto: str | None, dist: Path | None = None):
        self.root, self.femto_arg = root, femto
        self.site, self.dist = root / "site", dist or root / "dist"
        self.dist_given = dist is not None  # --dist: a built folder of its own, which criterion 5 builds into
        self.external = False  # --external: the link check fetches external URLs
        self._pages: dict[Path, Node] = {}
        self.cache: dict[str, object] = {}

    def page(self, p: Path) -> Node:
        if p not in self._pages:
            self._pages[p] = parse_html(p.read_text(encoding="utf-8", errors="replace"))
        return self._pages[p]

    def reset_pages(self):
        self._pages.clear()

    def dist_pages(self) -> list[Path]:
        return files_under(self.dist, (".html",))

    def package(self) -> dict | None:
        p = self.root / "package.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None

    def pinned(self, name: str, default: str) -> str:
        pkg = self.package() or {}
        v = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}.get(name, "")
        return v if EXACT_VERSION.match(v) else default

    def source(self) -> dict[str, str] | None:
        p = self.site / "vendor/femto/SOURCE"
        if not p.is_file():
            return None
        out = {}
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
        return out

    def wrangler(self) -> tuple[list[str], str]:
        """The pinned wrangler, as a command and a label. It is node_modules' when that is the pinned
        version, so the GitHub check runs the tree package-lock.json pins; npx, run from a temporary
        folder, never sees node_modules and would resolve its own tree into ~/.npm/_npx."""
        version = self.pinned("wrangler", WRANGLER)
        local = self.root / "node_modules/.bin/wrangler"
        try:
            local_version = json.loads((self.root / "node_modules/wrangler/package.json").read_text(encoding="utf-8")).get("version")
        except (OSError, ValueError, AttributeError):
            local_version = None
        if local.is_file() and local_version == version:
            return [str(local)], f"node_modules' wrangler {version}"
        return ["npx", "--yes", f"wrangler@{version}"], f"npx wrangler@{version}"

    def femto_repo(self, commit: str) -> tuple[Path | None, list[str]]:
        """The first femto checkout that holds commit: --femto, SOURCE's source, $FEMTO_REPO, ../femto."""
        src = (self.source() or {}).get("source")
        tried, seen = [], set()
        for cand in (self.femto_arg, src, os.environ.get("FEMTO_REPO"), "../femto"):
            if not cand:
                continue
            path = (self.root / cand).resolve() if not os.path.isabs(cand) else Path(cand)
            if path in seen:
                continue
            seen.add(path)
            tried.append(str(path))
            if path.is_dir() and git(path, "cat-file", "-e", f"{commit}^{{commit}}").returncode == 0:
                return path, tried
        return None, tried


# ---------------------------------------------------------------------------- criteria 7, 10


def harness_only(cid: int, title: str, command: str):
    def check(ctx: Context) -> Result:
        r = Result(cid, title)
        r.not_yet(f"needs browsers: {command}")
        return r

    return check


criterion_7 = harness_only(7, "Docs behavior: the suite passes in Chrome, Firefox and Safari", HARNESS[7])
criterion_10 = harness_only(10, "Accessibility: axe-core finds no serious or critical violation", HARNESS[10])


# ---------------------------------------------------------------------------- criterion 4


def pages_feature_paths(files: list[str]) -> list[str]:
    """The paths of PAGES_FEATURES at any depth, a file or a folder (_worker.js/index.js)."""
    return [f for f in files if any(part in PAGES_FEATURES for part in f.split("/"))]


def jsonc_loads(text: str):
    """JSON with // and /* */ comments and trailing commas, as wrangler reads wrangler.jsonc. Strings
    are set aside first, so a comma or slash inside one is never touched."""
    strings: list[str] = []
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i] == '"':
            j = i + 1
            while j < n and text[j] not in '"\n':
                j += 2 if text[j] == "\\" else 1
            if j >= n or text[j] != '"':
                raise ValueError(f"an unclosed string on line {line_of(text, i)}")
            out.append(f"\0{len(strings)}\0")
            strings.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            if j < 0:
                raise ValueError(f"an unclosed /* comment on line {line_of(text, i)}")
            out.append(" ")
            i = j + 2
        else:
            out.append(text[i])
            i += 1
    code = re.sub(r",(\s*[}\]])", r"\1", "".join(out))

    def unique(pairs):  # a repeated key is read as its last value, so a reader sees two answers
        keys = [k for k, _ in pairs]
        if len(set(keys)) != len(keys):
            raise ValueError(f"key {next(k for k in keys if keys.count(k) > 1)!r} appears twice")
        return dict(pairs)

    return json.loads(re.sub(r"\0(\d+)\0", lambda m: strings[int(m.group(1))], code), object_pairs_hook=unique)


def wrangler_config(ctx: Context, r: Result, files: list[str]) -> None:
    """Criterion 4's wrangler.jsonc part (Decision 11): the file is there and committed, the only
    Wrangler configuration file, with exactly the project's name, the build output directory dist
    and a compatibility_date; and the pinned wrangler's `pages functions build-env`, which reads it as
    Pages' build does, reads pages_build_output_dir dist from it."""
    path = ctx.root / WRANGLER_CONFIG
    if not path.is_file():
        r.fail(f"{WRANGLER_CONFIG} is missing: it pins the Pages project's build output directory, dist (Decision 11)")
        return
    if WRANGLER_CONFIG not in files:
        r.fail(f"git ignores {WRANGLER_CONFIG}, so Pages' build, which reads the pushed commit, never sees it")
    others = [name for name in WRANGLER_OTHER if (ctx.root / name).exists()]
    r.fails(f"{len(others)} other Wrangler configuration file(s) at the root: {WRANGLER_CONFIG} must be the only one, since "
            "wrangler reads wrangler.json in its place and either one leaves the project's settings in two files:", others)
    try:
        data = jsonc_loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        r.fail(f"{WRANGLER_CONFIG} does not parse as JSON with comments: {e}")
        return
    if not isinstance(data, dict):
        r.fail(f"{WRANGLER_CONFIG} is not an object")
        return
    bad = []
    extra, lack = sorted(set(data) - set(WRANGLER_FIELDS)), sorted(set(WRANGLER_FIELDS) - set(data))
    if extra:
        bad.append(f"it has key(s) {', '.join(extra)}: a Pages Wrangler file here holds only {', '.join(WRANGLER_FIELDS)} "
                   "(a Workers key such as main fails Pages' build; the build command and branches stay in the dashboard)")
    if lack:
        bad.append(f"it lacks {', '.join(lack)}")
    if "name" in data and data["name"] != WRANGLER_FIELDS["name"]:
        bad.append(f"name is {data['name']!r}, not the Pages project's, {WRANGLER_FIELDS['name']!r}")
    out_dir = data.get("pages_build_output_dir")
    if "pages_build_output_dir" in data and (not isinstance(out_dir, str) or PurePosixPath(out_dir).as_posix() != "dist"):
        bad.append(f"pages_build_output_dir is {out_dir!r}, not dist (./dist and dist/ are the same)")
    date = data.get("compatibility_date")
    if "compatibility_date" in data:
        ok = isinstance(date, str) and bool(WRANGLER_DATE.match(date))
        if ok:
            try:
                time.strptime(date, "%Y-%m-%d")  # a real day: 2026-11-31 fails
            except ValueError:
                ok = False
        if not ok:
            bad.append(f"compatibility_date is {date!r}, not a YYYY-MM-DD date")
    r.fails(f"{WRANGLER_CONFIG} is not the Pages project's configuration (Decision 11):", bad)
    if not bad:
        r.ok(f"{WRANGLER_CONFIG}: name {data['name']}, pages_build_output_dir {out_dir}, compatibility_date {date}, "
             "and nothing else")
    # build-env reads the file as Pages' build does. It runs on a copy, so wrangler writes nothing into
    # the repository (its .wrangler/ folder, its log).
    wrangler, label = ctx.wrangler()
    tmp = Path(tempfile.mkdtemp(prefix="femto-style-wrangler-config-"))
    try:
        project = tmp / "project"
        project.mkdir()
        shutil.copyfile(path, project / WRANGLER_CONFIG)
        env = {**os.environ, "WRANGLER_SEND_METRICS": "false", "CI": "true", "NO_COLOR": "1", "FORCE_COLOR": "0",
               "WRANGLER_LOG_PATH": str(tmp / "wrangler-debug.log")}
        cmd = [*wrangler, "pages", "functions", "build-env", str(project), "--outfile", str(tmp / "env.json")]
        try:
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=180, env=env)
        except (OSError, subprocess.TimeoutExpired) as e:
            r.fail(f"{label} pages functions build-env did not run: {e}")
            return
        said = ANSI.sub("", proc.stdout + proc.stderr).strip()
        try:
            env_out = json.loads((tmp / "env.json").read_text(encoding="utf-8")) if proc.returncode == 0 else None
        except (OSError, ValueError):
            env_out = None
        got = env_out.get("pages_build_output_dir") if isinstance(env_out, dict) else None
        if got != "dist":
            r.fail(f"{label} pages functions build-env exited {proc.returncode} and read pages_build_output_dir "
                   f"{got!r} from {WRANGLER_CONFIG}, not dist: {' '.join(said.split())[-400:]}")
        else:
            r.ok(f"{label} pages functions build-env reads pages_build_output_dir: dist from {WRANGLER_CONFIG}, as Pages' "
                 "build does")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def criterion_4(ctx: Context) -> Result:
    # Its list of Remix paths that git must not show was retired with the conversion's scaffolding
    # (the owner, 2026-11-09). Two of its entries, _redirects and functions/, were Decision 11's, and
    # stay below with the Pages features like them.
    r = Result(4, "Packages and Pages configuration")
    files = effective_files(ctx.root)
    features = pages_feature_paths(files) + [f for f in files if f.startswith(PAGES_FUNCTIONS)]
    r.fails(f"{len(features)} file(s) tracked or to be tracked turn on a Pages feature (Decision 11: no _redirects, "
            "_routes.json, _worker.js or root functions/ folder, which Pages' build compiles into Functions):",
            sorted(set(features)), "more files")
    if not features:
        r.ok(f"none of {len(files)} files tracked or to be tracked is a _redirects, _routes.json or _worker.js, or under a "
             "root functions/ folder (Decision 11)")
    wrangler_config(ctx, r, files)
    pkg = ctx.package()
    if pkg is None:
        r.fail("package.json is missing")
        return r
    deps = pkg.get("dependencies")
    if deps:
        r.fail(f"package.json has {len(deps)} dependencies: {', '.join(sorted(deps))[:300]}")
    else:
        r.ok("package.json has no dependencies" + (" (an empty object)" if deps == {} else ""))
    for field in ("optionalDependencies", "peerDependencies", "bundleDependencies", "bundledDependencies"):
        val = pkg.get(field)
        if val:
            r.fail(f"package.json has {field}: {', '.join(sorted(val)) if isinstance(val, dict) else val}"[:300])
    dev = pkg.get("devDependencies") or {}
    missing = sorted((REQUIRED_DEV | CHECK_TOOLS) - set(dev))
    if missing:
        r.fail(f"devDependencies lack {', '.join(missing)} (prismjs, wrangler and the check tools: eslint, @eslint/css, "
               "html-validate, axe-core)")
    other = []
    for name in sorted(dev):
        if name in REQUIRED_DEV or name in CHECK_TOOLS:
            continue
        if name in LINT_SUPPORT:
            r.note(f"devDependency {name} accepted as " + ("the JS compat lint (chosen on 2026-10-30)" if name == COMPAT_LINT
                                                           else "ESLint config support"))
        else:
            other.append(name)
    r.fails(f"{len(other)} devDependencies are not prismjs, wrangler, a check tool, {COMPAT_LINT}, @eslint/js or globals:",
            other, "more packages")
    loose = [f"{k}: {v}" for k, v in sorted(dev.items()) if not EXACT_VERSION.match(str(v))]
    r.fails(f"{len(loose)} devDependencies are not pinned to an exact version:", loose, "more packages")
    if not missing and not other and not loose:
        r.ok(f"devDependencies, all pinned: {', '.join(f'{k} {v}' for k, v in sorted(dev.items()))}")
    scripts = pkg.get("scripts") or {}
    if set(scripts) != SCRIPTS:
        extra, lack = sorted(set(scripts) - SCRIPTS), sorted(SCRIPTS - set(scripts))
        r.fail(f"scripts are not exactly build, dev, vendor and lint: missing {lack or 'none'}; "
               f"extra ({len(extra)}) {', '.join(extra)[:300] or 'none'}")
    else:
        r.ok("scripts: " + ", ".join(sorted(scripts)))
    if "build" in scripts and "build.mjs" not in scripts["build"]:
        r.note(f"the build script does not run build.mjs (Decision 3): {scripts['build']!r}")
    uploads = [f"{name}: {cmd!r}"[:300] for name, cmd in sorted(scripts.items())
               if isinstance(cmd, str) and DIRECT_UPLOAD.search(cmd)]
    r.fails(f"{len(uploads)} script(s) run wrangler pages deploy or publish, a direct upload: Cloudflare Pages' Git integration "
            "deploys the pushed commits, and the repository has no deploy step (Decision 11, 2026-11-06):", uploads)
    if not uploads:
        r.ok("no script runs wrangler pages deploy or publish (Decision 11: Cloudflare Pages' Git integration deploys)")
    return r


# ---------------------------------------------------------------------------- criterion 5


def snapshot(d: Path) -> dict[str, str]:
    out = {}
    for p in sorted(d.rglob("*")):
        key = p.relative_to(d).as_posix()
        if p.is_symlink():
            out[key] = "symlink:" + os.readlink(p)
        elif p.is_file():
            out[key] = hashlib.sha256(p.read_bytes()).hexdigest()
        elif p.is_dir():
            out[key + "/"] = "dir"
    return out


# The build's copies (G1, the owner, 2026-11-10): build.mjs strips the comments from the site's own
# CSS and JavaScript, site/assets/**/*.css and *.js, and copies every other file it does not write
# as it is, vendor/femto/ among them. Each JS file in dist/assets/ must have its source's espree
# tokens (ESLint's parser), each on its source line, no comment and its line count; each CSS file
# must parse with @eslint/css-tree (@eslint/css's parser) with no error and no comment, keep its line
# count and generate the same CSS as its source (generate() drops comments and normalizes
# whitespace). espree and @eslint/css-tree come with eslint and @eslint/css, which package.json pins;
# they are not devDependencies of their own, so Node loads them from node_modules.
STRIP_CHECK_JS = r"""
const { createRequire } = require("node:module");
const { join } = require("node:path");
const fs = require("node:fs");
const req = createRequire(join(process.argv[1], "package.json"));
const espree = req("espree");
const csstree = req("@eslint/css-tree");
const lines = (t) => t.split("\n").length;
const near = (t, i) => JSON.stringify(t.slice(Math.max(0, i - 30), i + 30));
const js = (code) => {
  const ast = espree.parse(code, { ecmaVersion: "latest", sourceType: "module", tokens: true, comment: true, loc: true });
  return { tokens: ast.tokens.map((t) => [t.type, t.value, t.loc.start.line]), comments: ast.comments.length };
};
const css = (code) => {
  const errors = [];
  let comments = 0;
  const ast = csstree.parse(code, { positions: false, onParseError: (e) => errors.push(e.message), onComment: () => comments++ });
  return { out: csstree.generate(ast), errors, comments };
};
const results = JSON.parse(fs.readFileSync(0, "utf8")).map(({ name, src, dist }) => {
  const a = fs.readFileSync(src, "utf8"), b = fs.readFileSync(dist, "utf8"), problems = [];
  if (lines(a) !== lines(b)) problems.push(`${lines(a)} lines in site/, ${lines(b)} in dist/`);
  try {
    if (name.endsWith(".js")) {
      const x = js(a), y = js(b);
      const i = x.tokens.findIndex((t, k) => !y.tokens[k] || t[0] !== y.tokens[k][0] || t[1] !== y.tokens[k][1]);
      if (i !== -1 || x.tokens.length !== y.tokens.length) {
        const k = i === -1 ? x.tokens.length : i;
        problems.push(`its tokens differ from token ${k} (site/ line ${x.tokens[k]?.[2] ?? "end"}: ${JSON.stringify(x.tokens[k]?.[1] ?? null)}; ` +
          `dist/ line ${y.tokens[k]?.[2] ?? "end"}: ${JSON.stringify(y.tokens[k]?.[1] ?? null)})`);
      } else {
        const m = x.tokens.findIndex((t, k) => t[2] !== y.tokens[k][2]);
        if (m !== -1) problems.push(`token ${m}, ${JSON.stringify(x.tokens[m][1])}, moved from line ${x.tokens[m][2]} to ${y.tokens[m][2]}`);
      }
      if (y.comments) problems.push(`${y.comments} comment(s) left`);
    } else {
      const x = css(a), y = css(b);
      if (y.errors.length) problems.push(`css-tree parse errors: ${y.errors.slice(0, 2).join("; ")}`);
      if (y.comments) problems.push(`${y.comments} comment(s) left`);
      if (x.out !== y.out) {
        let i = 0;
        while (x.out[i] === y.out[i]) i++;
        problems.push(`its CSS differs, as css-tree generates it: site/ ${near(x.out, i)}, dist/ ${near(y.out, i)}`);
      }
    }
  } catch (e) {
    problems.push(`cannot be parsed: ${String((e && e.message) || e).split("\n")[0]}`);
  }
  return { name, problems };
});
process.stdout.write(JSON.stringify(results));
"""


def build_copy_checks(ctx: Context, r: Result) -> None:
    """Criterion 5: the build's copies of site/ files (STRIP_CHECK_JS): the site's own CSS and JS
    without their comments, everything else it copies byte for byte."""
    site, dist = ctx.site, ctx.dist
    own, copied = [], []
    for p in sorted(site.rglob("*")):
        if not p.is_file():
            continue
        name = p.relative_to(site).as_posix()
        # build.mjs's walk() and build(): no dot segment but .well-known/, partials/ and docs/ are its
        # inputs, and the four pages at the root are written, not copied.
        if re.search(r"(^|/)\.(?!well-known/)", name) or re.match(r"(partials|docs)/", name) or re.fullmatch(r"[^/]+\.html", name):
            continue
        (own if re.fullmatch(r"assets/.*\.(css|js)", name) else copied).append(name)
    missing = [f"dist/{n}" for n in own + copied if not (dist / n).is_file()]
    r.fails(f"{len(missing)} file(s) of site/ have no copy in dist/:", missing, "more files")
    extra = [f"dist/{p.relative_to(dist).as_posix()}" for p in files_under(dist / "assets", (".css", ".js"))
             if p.relative_to(dist).as_posix() not in own]
    r.fails(f"{len(extra)} CSS or JS file(s) in dist/assets/ have no source in site/assets/:", extra, "more files")
    changed = [f"dist/{n} differs from site/{n} (only site/assets/**/*.css and *.js lose their comments)"
               for n in copied if (dist / n).is_file() and (dist / n).read_bytes() != (site / n).read_bytes()]
    r.fails(f"{len(changed)} copied file(s) differ from their source:", changed, "more files")
    pairs = [{"name": n, "src": str(site / n), "dist": str(dist / n)} for n in own if (dist / n).is_file()]
    if not pairs:
        r.fail("no site CSS or JS in dist/assets/ to compare with site/assets/")
        return
    try:
        proc = subprocess.run(["node", "-e", STRIP_CHECK_JS, str(ctx.root)], input=json.dumps(pairs), cwd=ctx.root,
                              capture_output=True, text=True, timeout=300)
        results = json.loads(proc.stdout) if proc.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        proc, results = None, None
        r.fail(f"the comment-stripping check could not run Node: {e}")
        return
    if not isinstance(results, list):
        r.fail(f"the comment-stripping check failed (node exit {proc.returncode}; espree and @eslint/css-tree come from "
               f"node_modules: npm install): {(proc.stderr or proc.stdout).strip()[-300:]}")
        return
    bad = [f"dist/{x['name']}: {'; '.join(x['problems'])}" for x in results if x.get("problems")]
    r.fails(f"{len(bad)} site CSS or JS file(s) in dist/assets/ are not their source without its comments:", bad, "more files")
    if not missing and not extra and not changed and not bad:
        n_js = sum(1 for x in results if x["name"].endswith(".js"))
        r.ok(f"the build's {n_js} site JS and {len(results) - n_js} site CSS files in dist/assets/ are their sources without "
             "comments: the same espree tokens, each on its source line, or the same CSS as @eslint/css-tree generates it, "
             "with no comment left and the line count kept")
        r.ok(f"the {len(copied)} other files the build copies from site/ (vendor/femto/ among them) equal their sources byte "
             "for byte")


def criterion_5(ctx: Context) -> Result:
    r = Result(5, "Build output")
    root, dist = ctx.root, ctx.dist
    if not (root / "build.mjs").is_file():
        r.fail("no build.mjs")
        return r
    scripts = (ctx.package() or {}).get("scripts") or {}
    if "build" not in scripts:
        r.fail("package.json has no build script")
        return r
    trees = []
    # With --dist the two builds go to that folder (npm run build -- --out DIR), never to dist/.
    out = ["--", "--out", str(dist)] if ctx.dist_given else []
    for run in (1, 2):
        start = time.monotonic()
        proc = subprocess.run(["npm", "run", "build", "--silent", *out], cwd=root, capture_output=True, text=True, timeout=900)
        if proc.returncode != 0:
            r.fail(f"npm run build (run {run}) exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[-400:]}")
            return r
        if not dist.is_dir():
            r.fail(f"npm run build (run {run}) wrote no dist/")
            return r
        trees.append(snapshot(dist))
        r.ok(f"npm run build, run {run}: {sum(1 for k in trees[-1] if not k.endswith('/'))} files in {time.monotonic() - start:.1f} s")
    ctx.reset_pages()
    a, b = trees
    changed = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
    only = sorted(a.keys() ^ b.keys())
    r.fails(f"{len(changed)} file(s) differ between the two builds:", changed, "more files")
    r.fails(f"{len(only)} path(s) exist after only one of the two builds:", only, "more paths")
    if not changed and not only:
        r.ok("the two dist/ trees are byte-identical")
    build_copy_checks(ctx, r)
    files = [k for k in b if not k.endswith("/")]
    for prefix in ("partials/", "docs/sections/"):
        hits = [f for f in files if f.startswith(prefix)]
        r.fails(f"dist/ holds {len(hits)} file(s) from {prefix}:", hits, "more files")
    # Copies of those sources under another name.
    sources = {}
    for sub in ("partials", "docs/sections"):
        folder = ctx.site / sub
        if not folder.is_dir():
            continue
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.stat().st_size > 0:
                sources.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), rel(root, p))
    copies = [f"dist/{f} is a copy of {sources[b[f]]}" for f in files if b[f] in sources]
    r.fails(f"{len(copies)} dist/ file(s) are copies of partials or section files:", copies, "more files")
    if not any(f.startswith(("partials/", "docs/sections/")) for f in files) and not copies:
        r.ok("dist/ holds nothing from partials/ or docs/sections/")
    per_route = [f for f in files if f.startswith("docs/") and f.endswith(".html")]
    r.fails(f"dist/docs/ holds {len(per_route)} per-route page(s) (the docs are one page, Decision 2):", per_route, "more pages")
    if not per_route:
        r.ok("no per-route docs/ pages")
    # What Pages reads from the build output directory, wherever the build copied it from (criterion 4
    # reads the repository).
    features = pages_feature_paths(files)
    r.fails(f"dist/ holds {len(features)} file(s) that turn on a Pages feature (Decision 11: no _redirects, _routes.json or "
            "_worker.js):", features, "more files")
    if not features:
        r.ok("dist/ holds no _redirects, _routes.json or _worker.js (Decision 11)")
    if "docs/index.html" in files:
        r.note("dist/docs/index.html exists: Decision 11 says never write it (/docs/ must 308 to /docs)")
    return r


# ---------------------------------------------------------------------------- criterion 6

# Paths that Cloudflare Pages answers otherwise than 404 by its own rules (pretty URLs: a page's .html
# name and an index page's name redirect to the clean URL, and 404.html is an ordinary page at /404).
# Decision 11 forbids _redirects, so the site cannot change them. Criterion 6 says "any other path
# answers 404" and exempts these (PLAN.md Risks, Cloudflare: accepted by the owner, 2026-10-31); each
# is probed so that it answers exactly as recorded here (anything else fails), and listed as a note.
# path: (status, Location path or None, what Pages does)
PAGES_INHERENT = {
    "/404": (200, None, "serves dist/404.html as an ordinary page, with status 200"),
    "/404.html": (308, "/404", "redirects a page's .html name to its clean URL"),
    "/index": (308, "/", "redirects an index page's name to its folder"),
    "/index.html": (308, "/", "redirects index.html to its folder"),
    "/docs/index": (308, "/docs/", "redirects an index page's name to its folder, which then redirects to /docs"),
    # A page that exists; /docs/forms/input.html has no page, so it answers 404 (below).
    "/examples.html": (308, "/examples", "redirects a page's .html name to its clean URL"),
    # index.json is no index page, so the name finds nothing, and the folder then answers 404 (below).
    "/.well-known/agent-skills/index": (308, "/.well-known/agent-skills/", "redirects any path that ends /index to its folder"),
}


def criterion_6(ctx: Context) -> Result:
    r = Result(6, "URLs served under wrangler pages dev dist")
    dist = ctx.dist
    if not dist.is_dir():
        r.not_yet("no dist/ to serve (npm run build writes it)")
        return r
    not_found = dist / "404.html"
    if not not_found.is_file():
        r.fail("dist/404.html is missing (Decision 11: always ship a top-level 404.html)")
    pages = sorted({page_url(dist, p) for p in ctx.dist_pages() if p.relative_to(dist).as_posix() != "404.html"})
    themes = sorted(p.stem for p in (ctx.site / "vendor/femto/css/themes").glob("*.css")) or list(COLORS)
    ok_200 = {"/", "/docs"} | set(pages)
    ok_200 |= {f"/docs?theme={c}" for c in themes}
    # The files the URL inventory gives 200, each with the media type it names (Decisions 19 and 20).
    try:
        sections = menu_ids(json.loads((ctx.site / "docs/menu.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        sections = []
        r.fail("site/docs/menu.json cannot be read for the sections' Markdown URLs")
    file_200 = {"/docs.md": "text/markdown", "/llms.txt": "text/plain", "/docs-full.md": "text/markdown",
                f"/{SKILL_SERVED}/index.json": "application/json", f"/{SKILL_SERVED}/{SKILL_NAME}/SKILL.md": "text/markdown"}
    file_200 |= {f"/docs/{i}.md": "text/markdown" for i in sections}
    old = {f"/docs/{x}" for x in KEPT_ROUTES + COLOR_ROUTES}
    gone = {f"/docs/{x}" for x in DROPPED_ROUTES} | {"/docs/v1/", "/no-such-page", "/docs/no-such-section", "/assets/no-such-file.css"}
    gone |= {f"/docs/v1/{x}" for x in V1_PAGES}
    # An old route's .html name too: with no page behind it Pages has nothing to redirect to.
    gone |= old | {"/docs/forms/input.html"}
    # The folders around the skill have no index page.
    gone |= {"/.well-known/", f"/{SKILL_SERVED}/", f"/{SKILL_SERVED}/{SKILL_NAME}/"}
    ok_200 -= old
    # PLAN.md URL inventory and Owner answers 5: /demo is not built, so it is a 404.
    gone.add("/demo")
    if "/demo" in pages:
        r.fail("dist/ has a /demo page, which is not built (PLAN.md Owner answers 5: 404)")
    ok_200.discard("/demo")
    if "/examples" not in pages:
        r.note("/examples is not in dist/, so it is not expected to answer 200")
    wrangler, label = ctx.wrangler()
    tmp = Path(tempfile.mkdtemp(prefix="femto-style-wrangler-"))
    port, inspector = free_port(), free_port()
    log_path = tmp / "wrangler.log"
    cmd = [*wrangler, "pages", "dev", str(dist), "--ip", "127.0.0.1", "--port", str(port),
           "--inspector-port", str(inspector), "--persist-to", str(tmp / "state"), "--log-level", "warn",
           "--show-interactive-dev-session=false"]
    # WRANGLER_LOG_PATH keeps wrangler's debug log in the temporary folder (removed below) instead of
    # ~/Library/Preferences/.wrangler/logs.
    env = {**os.environ, "WRANGLER_SEND_METRICS": "false", "CI": "true", "NO_COLOR": "1", "FORCE_COLOR": "0",
           "WRANGLER_LOG_PATH": str(tmp / "wrangler-debug.log")}
    with open(log_path, "w") as log:
        proc = subprocess.Popen(cmd, cwd=tmp, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    try:
        deadline, ready = time.monotonic() + 180, False
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                fetch(port, "/")
                ready = True
                break
            except (OSError, http.client.HTTPException):
                time.sleep(0.5)
        if not ready:
            tail = log_path.read_text(errors="replace")[-600:] if log_path.exists() else ""
            r.fail(f"{label} pages dev did not start within 180 s: {tail.strip()}")
            return r
        r.ok(f"served dist/ with {label} pages dev on 127.0.0.1:{port}")
        body_404 = not_found.read_bytes() if not_found.is_file() else None
        bad200, bad308, bad404 = [], [], []
        for path in sorted(ok_200):
            status, location, body = fetch(port, path)
            file = page_file(dist, path)
            if status != 200:
                bad200.append(f"{path}: {status}" + (f" -> {location}" if location else ""))
            elif file is None:
                bad200.append(f"{path}: 200, but dist/ has no page for it (a fallback answered)")
            elif body != file.read_bytes():
                bad200.append(f"{path}: 200, but the body is not {rel(ctx.root, file)}")
        bad_files = []
        for path, want in sorted(file_200.items()):
            status, kind, body = fetch(port, path, "Content-Type")
            file = dist / path.lstrip("/")
            if status != 200:
                bad_files.append(f"{path}: {status}")
            elif not file.is_file() or body != file.read_bytes():
                bad_files.append(f"{path}: 200, but the body is not dist{path}")
            elif (kind or "").split(";")[0].strip().lower() != want:
                bad_files.append(f"{path}: served as {kind}, not {want}")
        r.fails(f"{len(bad_files)} file URL(s) of the URL inventory do not answer 200 with their dist/ file and its media type:",
                bad_files, "more URLs")
        if not bad_files:
            r.ok(f"{len(file_200)} file URLs answer 200 with their dist/ file and media type: the docs' Markdown ({len(sections)} "
                 "sections, docs.md, docs-full.md and llms.txt as text/plain) and the agent skill's index.json and SKILL.md")
        for path in ("/docs/", "/docs.html"):
            status, location, _ = fetch(port, path)
            target = urlsplit(location or "")
            if status != 308 or target.path != "/docs" or target.query:
                bad308.append(f"{path}: {status}" + (f" -> {location}" if location else ""))
        for path in sorted(gone):
            status, location, body = fetch(port, path)
            if status != 404:
                bad404.append(f"{path}: {status}" + (f" -> {location}" if location else ""))
            elif body_404 is not None and body != body_404:
                bad404.append(f"{path}: 404, but the body is not dist/404.html ({len(body)} bytes, 404.html has {len(body_404)})")
        bad_inherent = []
        for path, (want, want_loc, what) in PAGES_INHERENT.items():
            status, location, body = fetch(port, path)
            loc = urlsplit(location).path if location else None
            if status != want or loc != want_loc or (want == 200 and body_404 is not None and body != body_404):
                bad_inherent.append(f"{path}: {status}" + (f" -> {location}" if location else "")
                                    + f", expected {want}" + (f" -> {want_loc}" if want_loc else " with the 404.html body"))
            else:
                r.note(f"{path} answers {status}" + (f" -> {loc}" if loc else "") + f", not 404: Cloudflare Pages {what} "
                       "(Pages-inherent, PAGES_INHERENT; Decision 11 forbids _redirects; accepted in PLAN.md Risks, Cloudflare)")
        r.fails(f"{len(bad_inherent)} Pages-inherent path(s) do not answer as recorded:", bad_inherent)
        r.fails(f"{len(bad200)} page(s) do not answer 200 without a redirect:", bad200, "more pages")
        r.fails(f"{len(bad308)} of /docs/ and /docs.html do not 308 to /docs:", bad308)
        r.fails(f"{len(bad404)} path(s) do not answer 404 with the 404.html body:", bad404, "more paths")
        if not bad200:
            r.ok(f"{len(ok_200)} URLs answer 200 with no redirect ({len(pages)} pages in dist/, /docs?theme= for {len(themes)} colors)")
        if not bad308:
            r.ok("/docs/ and /docs.html answer 308 to /docs")
        if not bad404:
            r.ok(f"{len(gone)} paths answer 404 with the 404.html body (dropped routes, /docs/v1/ and its pages, unknown paths, "
                 "/demo and the old per-route docs paths)")
    finally:
        stop(proc)
        shutil.rmtree(tmp, ignore_errors=True)
    return r


def page_file(dist: Path, path: str) -> Path | None:
    """The dist/ file Pages serves for an extensionless URL path: / is index.html, /x is x.html,
    /x/ is x/index.html. The query string does not matter."""
    p = urlsplit(path).path.strip("/")
    candidates = [dist / "index.html"] if not p else [dist / f"{p}/index.html"] if path.split("?")[0].endswith("/") else [dist / f"{p}.html"]
    return next((c for c in candidates if c.is_file()), None)


def fetch(port: int, path: str, header: str = "Location") -> tuple[int, str | None, bytes]:
    """A GET's status, one response header (the redirect's target, or a file's Content-Type) and body."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        conn.request("GET", path, headers={"Accept": "text/html", "Accept-Encoding": "identity"})
        resp = conn.getresponse()
        return resp.status, resp.getheader(header), resp.read()
    finally:
        conn.close()


def stop(proc: subprocess.Popen):
    if proc.poll() is not None:
        return
    for sig, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, 5)):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(timeout=wait)
            return
        except subprocess.TimeoutExpired:
            continue


# ---------------------------------------------------------------------------- criterion 8


def head_checks(ctx: Context) -> Result:
    r = Result(8, "Head: docs.html's title, description, og:* and canonical; sitemap.xml lists only page URLs; JSON-LD")
    docs = ctx.dist / "docs.html"
    if not docs.is_file():
        r.not_yet("no dist/docs.html (npm run build writes it)")
        return r
    doc = ctx.page(docs)
    head = next(iter(doc.find_all("head")), None)
    if head is None:
        r.fail("dist/docs.html has no <head>")
        return r
    titles = head.find_all("title")
    metas = head.find_all("meta")
    links = head.find_all("link")
    found = []

    def one(label: str, values: list[str], want: str | None = None):
        values = [v.strip() for v in values]
        if len(values) != 1:
            r.fail(f"{label}: {len(values)} in docs.html's head, expected exactly one")
        elif not values[0]:
            r.fail(f"{label} is empty")
        elif want is not None and values[0] != want:
            r.fail(f"{label} is {values[0]!r}, expected {want!r}")
        else:
            found.append(f"{label} {values[0][:70]!r}")

    one("<title>", [t.text() for t in titles])
    one('<meta name="description">', [m.attrs.get("content", "") for m in metas if m.attrs.get("name", "").lower() == "description"])
    for prop in ("og:title", "og:description"):
        one(f'<meta property="{prop}">', [m.attrs.get("content", "") for m in metas if m.attrs.get("property") == prop])
    one('<meta property="og:url">', [m.attrs.get("content", "") for m in metas if m.attrs.get("property") == "og:url"], DOCS_URL)
    one('<link rel="canonical">', [l.attrs.get("href", "") for l in links if "canonical" in l.attrs.get("rel", "").lower().split()], DOCS_URL)
    for line in found:
        r.ok(line)

    sitemap = ctx.dist / "sitemap.xml"
    if not sitemap.is_file():
        r.fail("dist/sitemap.xml is missing")
        return r
    try:
        tree = ET.parse(sitemap)
    except ET.ParseError as exc:
        r.fail(f"dist/sitemap.xml is not well-formed XML: {exc}")
        return r
    locs = [(e.text or "").strip() for e in tree.iter() if e.tag.rsplit("}", 1)[-1] == "loc"]
    pages = {page_url(ctx.dist, p) for p in ctx.dist_pages() if p.relative_to(ctx.dist).as_posix() != "404.html"}
    bad = []
    for loc in locs:
        u = urlsplit(loc)
        if f"{u.scheme}://{u.netloc}" != SITE_ORIGIN or u.query or u.fragment or u.path not in pages:
            bad.append(f"{loc}: not a page URL (pages are {SITE_ORIGIN} + one of {len(pages)} served paths)")
    dups = sorted({l for l in locs if locs.count(l) > 1})
    r.fails(f"sitemap.xml lists {len(bad)} URL(s) that are not pages:", bad, "more URLs")
    if dups:
        r.fail(f"sitemap.xml lists {len(dups)} URL(s) twice: {', '.join(dups[:5])}")
    if not bad and not dups:
        r.ok(f"sitemap.xml lists {len(locs)} URLs, all pages: {', '.join(urlsplit(l).path for l in locs[:8])}" + (" ..." if len(locs) > 8 else ""))
    unlisted = sorted(pages - {urlsplit(l).path for l in locs})
    if unlisted:
        r.note(f"{len(unlisted)} pages are not in sitemap.xml: {', '.join(unlisted[:8])}" + (" ..." if len(unlisted) > 8 else ""))
    return r


OG_IMAGE_MAX = 32_000  # bytes: site/opengraph.png was 14,690 on 2026-11-09 (the home agent's limit, 32 KB)


def shell_checks(ctx: Context, r: Result) -> None:
    """Criterion 8: the head partial's two theme-color metas are femto's light and dark background
    colors, the web app manifest's fields, and the social preview image's size."""
    site = ctx.site
    head_path = site / "partials/head.html"
    head = ctx.page(head_path) if head_path.is_file() else None
    metas = [m for m in head.find_all("meta") if m.attrs.get("name", "").lower() == "theme-color"] if head else []
    src = ctx.source() or {}
    commit = src.get("commit", "")
    repo = ctx.femto_repo(commit)[0] if commit else None
    if head is None:
        r.fail("site/partials/head.html is missing")
    elif repo is None:
        r.not_yet(f"theme-color: no femto checkout holds {commit[:12] or 'SOURCE’s commit'}, so css/tokens/schemes.css cannot be "
                  "read; pass --femto DIR or set FEMTO_REPO")
    else:
        short = commit[:8]
        schemes = scan_css(femto_blobs(ctx, repo, commit, ["css/tokens/schemes.css"]).get("css/tokens/schemes.css", b"").decode("utf-8", "replace"))[0]
        bad, shown = [], []
        if len(metas) != 2:
            bad.append(f"{len(metas)} <meta name=\"theme-color\">, not 2 (one per color scheme, each with its media)")
        for scheme in ("light", "dark"):
            media = f"(prefers-color-scheme: {scheme})"
            found = [m for m in metas if collapse(m.attrs.get("media", "")).lower() == media]
            decl = re.search(rf"--femto-{scheme}-background-color\s*:\s*([^;}}]+)", schemes)
            want = decl.group(1).strip() if decl else None
            if len(found) != 1:
                bad.append(f"{len(found)} theme-color metas with media=\"{media}\", not 1")
            elif css_rgba(want) is None:
                bad.append(f"femto's css/tokens/schemes.css at {short} gives --femto-{scheme}-background-color "
                           f"{want!r}, which is not a color this check reads")
            elif not same_color(css_rgba(found[0].attrs.get("content")), css_rgba(want)):
                bad.append(f"line {found[0].line}: the {scheme} theme-color is {found[0].attrs.get('content')!r}; femto's "
                           f"--femto-{scheme}-background-color at {short} is {want!r}: set content to it")
            else:
                shown.append(f"{scheme} {found[0].attrs.get('content')!r}")
        r.fails(f"site/partials/head.html: {len(bad)} theme-color problem(s); change its <meta name=\"theme-color\"> lines:", bad)
        if not bad:
            r.ok(f"site/partials/head.html: 2 theme-color metas, (prefers-color-scheme: light) and (prefers-color-scheme: dark), "
                 f"equal femto's --femto-light-background-color and --femto-dark-background-color in css/tokens/schemes.css at "
                 f"{short}, compared as colors ({', '.join(shown)})")
    man_path = site / "site.webmanifest"
    try:
        man = json.loads(man_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        r.fail(f"site/site.webmanifest is not valid JSON: {exc}")
    else:
        bad = []
        if not isinstance(man, dict):
            bad.append("it is not a JSON object")
            man = {}
        if man.get("display") != "browser":
            bad.append(f"display is {man.get('display')!r}; it must be \"browser\" (the site is a website, not an app)")
        for key in ("id", "description"):
            if not isinstance(man.get(key), str) or not man[key].strip():
                bad.append(f"{key} is {man.get(key)!r}; give it a non-empty string")
        r.fails(f"site/site.webmanifest: {len(bad)} field problem(s):", bad)
        if not bad:
            r.ok(f"site/site.webmanifest: valid JSON with display \"browser\", id {man['id']!r} and a description "
                 f"({len(man['description'])} characters)")
    png = site / "opengraph.png"
    og = {m.attrs.get("property"): m.attrs.get("content", "") for m in (head.find_all("meta") if head else [])
          if m.attrs.get("property", "").startswith("og:image:")}
    data = png.read_bytes() if png.is_file() else b""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        r.fail("site/opengraph.png is missing or not a PNG (no signature and IHDR chunk)")
    else:
        width, height = struct.unpack(">II", data[16:24])
        bad = []
        if (width, height) != (1200, 630):
            bad.append(f"site/opengraph.png is {width} x {height}; a social preview is 1200 x 630")
        if og.get("og:image:width") != str(width) or og.get("og:image:height") != str(height):
            bad.append(f"site/partials/head.html: og:image:width and og:image:height are {og.get('og:image:width')!r} and "
                       f"{og.get('og:image:height')!r}; site/opengraph.png is {width} x {height}")
        if len(data) > OG_IMAGE_MAX:
            bad.append(f"site/opengraph.png is {len(data):,} bytes, over {OG_IMAGE_MAX:,}: compress it")
        twitter_alt = [m.attrs.get("content", "") for m in (head.find_all("meta") if head else [])
                       if m.attrs.get("name") == "twitter:image:alt"]
        if not og.get("og:image:alt", "").strip() or twitter_alt != [og.get("og:image:alt")]:
            bad.append("site/partials/head.html: og:image:alt is empty or missing, or twitter:image:alt is not one "
                       "meta with the same text")
        r.fails(f"{len(bad)} social preview problem(s):", bad)
        if not bad:
            r.ok(f"site/opengraph.png's IHDR is {width} x {height}, as og:image:width and og:image:height say, it is "
                 f"{len(data):,} bytes (at most {OG_IMAGE_MAX:,}), and og:image:alt and twitter:image:alt describe it")


# Each page's stylesheets, in its <head> and in order (PLAN.md Rules, CSS): femto, on /docs alone its
# responsive-spacings option and the color utilities (Decision 8; the owner, 2026-11-11), common.css,
# then on every page but 404 code.css and the page's own stylesheet, never another page's. The
# ?theme= script's written <link> is text in a script, not an element here.
FEMTO_SHEET = "/vendor/femto/dist/femto.min.css"
PAGE_STYLESHEETS = {
    "index.html": [FEMTO_SHEET, "/assets/css/common.css", "/assets/css/code.css", "/assets/css/landing.css"],
    "docs.html": [FEMTO_SHEET, "/vendor/femto/css/options/responsive-spacings.css", "/vendor/femto/dist/femto.colors.min.css",
                  "/assets/css/common.css", "/assets/css/code.css", "/assets/css/docs.css"],
    "examples.html": [FEMTO_SHEET, "/assets/css/common.css", "/assets/css/code.css", "/assets/css/examples.css"],
    "404.html": [FEMTO_SHEET, "/assets/css/common.css"],
}


def stylesheet_checks(ctx: Context, r: Result) -> None:
    """Criterion 8: each dist page's <head> links exactly PAGE_STYLESHEETS' stylesheets, in order."""
    bad, shown = [], []
    pages = {p.relative_to(ctx.dist).as_posix(): p for p in ctx.dist_pages()}
    for name in sorted(set(pages) | set(PAGE_STYLESHEETS)):
        want = PAGE_STYLESHEETS.get(name)
        if name not in pages:
            bad.append(f"dist/{name} is missing")
            continue
        head = next(iter(ctx.page(pages[name]).find_all("head")), None)
        got = [l.attrs.get("href", "") for l in (head.find_all("link") if head else [])
               if "stylesheet" in l.attrs.get("rel", "").lower().split() and not l.in_template()]
        if want is None:
            bad.append(f"dist/{name}: a page PAGE_STYLESHEETS does not list, linking {', '.join(got) or 'no stylesheet'}; "
                       "add it with the stylesheets PLAN.md's Rules, CSS give it")
        elif got != want:
            extra = [h for h in got if h not in want]
            missing = [h for h in want if h not in got]
            bad.append(f"site/{name} (or its partials): its <head> links {', '.join(got) or 'no stylesheet'}; it should link "
                       f"{', '.join(want)}, in that order"
                       + (f" ({', '.join(extra)} is not one of them)" if extra else "")
                       + (f" ({', '.join(missing)} is missing)" if missing else ""))
        else:
            shown.append(f"{name} {len(got)}")
    r.fails(f"{len(bad)} page(s) do not link the stylesheets PLAN.md's Rules, CSS give them:", bad)
    if not bad:
        r.ok(f"each page's <head> links its stylesheets in order ({', '.join(shown)}): femto, on /docs alone its "
             "responsive-spacings option and femto.colors.min.css, common.css, then but on 404 code.css and the page's own")


def json_ld_nodes(data) -> list[dict]:
    """Every JSON object in a JSON-LD value, nested ones included."""
    if isinstance(data, dict):
        return [data] + [n for v in data.values() for n in json_ld_nodes(v)]
    if isinstance(data, list):
        return [n for v in data for n in json_ld_nodes(v)]
    return []


def same_url(a: str, b: str) -> bool:
    """Whether two absolute URLs are one, as https://femto.style and https://femto.style/ are."""
    x, y = urlsplit(a), urlsplit(b)
    return x[:2] == y[:2] and (x.path or "/") == (y.path or "/") and x.query == y.query


def structured_data_checks(ctx: Context, r: Result) -> None:
    """Criterion 8: each dist page but 404 holds JSON-LD that parses, with the schema.org context on
    every block, the WebSite node at the homepage's URL, and every {"@id": …} reference naming a node
    of the page. A BreadcrumbList numbers its items from 1 and ends at the page's canonical URL."""
    bad, shown = [], []
    for p in ctx.dist_pages():
        name = p.relative_to(ctx.dist).as_posix()
        if name == "404.html":
            continue
        doc = ctx.page(p)
        canonical = next((l.attrs.get("href", "") for l in doc.find_all("link")
                          if "canonical" in l.attrs.get("rel", "").lower().split()), None)
        blocks = []
        for s in doc.find_all("script"):
            if s.attrs.get("type", "").lower() != "application/ld+json":
                continue
            try:
                blocks.append(json.loads(s.text()))
            except ValueError as exc:
                bad.append(f"dist/{name}:{s.line}: JSON-LD that is not valid JSON: {exc}")
                continue
            if not isinstance(blocks[-1], dict) or blocks[-1].get("@context") != "https://schema.org":
                bad.append(f"dist/{name}:{s.line}: a JSON-LD block whose @context is not \"https://schema.org\"")
        nodes = [n for b in blocks for n in json_ld_nodes(b)]
        declared = {n["@id"] for n in nodes if isinstance(n.get("@id"), str) and len(n) > 1}
        refs = sorted({n["@id"] for n in nodes if list(n) == ["@id"]} - declared)
        if refs:
            bad.append(f"dist/{name}: JSON-LD references {', '.join(refs)}, which no node of the page declares")
        sites = [n for n in nodes if n.get("@type") == "WebSite"]
        if [n.get("url") for n in sites] != [SITE_ORIGIN + "/"]:
            bad.append(f"dist/{name}: {len(sites)} JSON-LD WebSite node(s), not one with url {SITE_ORIGIN + '/'!r} "
                       "(site/partials/structured-data.html)")
        types = sorted({n["@type"] for n in nodes if isinstance(n.get("@type"), str) and n["@type"] != "ListItem"})
        for crumbs in (n for n in nodes if n.get("@type") == "BreadcrumbList"):
            items = [i for i in crumbs.get("itemListElement") or [] if isinstance(i, dict)]
            if not items or [i.get("position") for i in items] != list(range(1, len(items) + 1)):
                bad.append(f"dist/{name}: a BreadcrumbList whose positions are not 1 to {len(items)}")
            elif canonical is None or not same_url(str(items[-1].get("item", "")), canonical):
                bad.append(f"dist/{name}: the BreadcrumbList ends at {items[-1].get('item')!r}, not the page's "
                           f"canonical URL {canonical!r}")
        shown.append(f"{page_url(ctx.dist, p)} {', '.join(types)}")
    r.fails(f"{len(bad)} structured data problem(s):", bad)
    if not bad:
        r.ok(f"each page's JSON-LD parses, at https://schema.org, with one WebSite node at {SITE_ORIGIN}/ and every "
             f"@id reference declared ({'; '.join(shown)})")


def criterion_8(ctx: Context) -> Result:
    r = head_checks(ctx)
    shell_checks(ctx, r)
    stylesheet_checks(ctx, r)
    structured_data_checks(ctx, r)
    return r


# ---------------------------------------------------------------------------- criterion 9


def example_container(node: Node) -> Node | None:
    """The live example a node belongs to: on /examples its section.example (the mockup's shadow roots
    included), elsewhere its outermost article (the docs' example card, never inside another article)."""
    up = list(node.ancestors())
    return (next((a for a in up if a.tag == "section" and "example" in a.classes()), None)
            or next((a for a in reversed(up) if a.tag == "article"), None))


HTMLVALIDATE_CONFIG = ".htmlvalidate.mjs"
HTMLVALIDATE_PRESET = "html-validate:recommended"
HTMLVALIDATE_FLAT = ("html-validate.config.mjs", "html-validate.config.cjs", "html-validate.config.js",
                     "html-validate.config.mts", "html-validate.config.cts", "html-validate.config.ts")
REASON_WORDS = 5
HV_DIRECTIVE = re.compile(r"<!--\s*\[?html-validate-([\da-z-]+)(.*?)\]?\s*-->", re.S)
# Loads the config and the installed html-validate's presets; prints them as JSON.
HV_LOAD_JS = r"""
const { createRequire } = require("node:module");
const { pathToFileURL } = require("node:url");
const [config, root] = process.argv.slice(1);
const hv = createRequire(root + "/package.json")("html-validate");
import(pathToFileURL(config).href).then((m) => {
  const c = m.default ?? {};
  const preset = (hv.configPresets ?? {})[process.argv[3]];
  console.log(JSON.stringify({ config: c, preset: preset ?? null, version: hv.version ?? null }));
}).catch((e) => { console.error(String(e && e.stack || e)); process.exit(3); });
"""


def hv_rule(value) -> tuple[int, object]:
    """An html-validate rule setting as (severity 0 to 2, options or None)."""
    sev, opts = (value[0], value[1] if len(value) > 1 else None) if isinstance(value, list) else (value, None)
    sev = {"off": 0, "warn": 1, "error": 2}.get(sev, sev) if isinstance(sev, str) else sev
    return sev, opts


def js_code_and_comment(line: str) -> tuple[str, str]:
    """A line of JavaScript split at a // comment outside quotes."""
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'`":
            quote = ch
        elif line.startswith("//", i):
            return line[:i], line[i + 2:]
        i += 1
    return line, ""


def reason_above(lines: list[str], key: str, value: bool = False) -> tuple[int | None, str]:
    """The line where `key` (quoted or bare, followed by a colon; with value, a quoted string) is
    set, and its reason: the comment after it on that line, or the comment lines right above it."""
    pattern = re.compile(r"([\"'])" + re.escape(key) + r"\1" if value else
                         r"(?:([\"'])" + re.escape(key) + r"\1|(?<![\w$.-])" + re.escape(key) + r"(?![\w$-]))\s*:")
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("//", "*", "/*")):
            continue
        code, trailing = js_code_and_comment(line)
        if not pattern.search(code):
            continue
        if trailing.strip():
            return i + 1, trailing.strip()
        parts, j = [], i - 1
        while j >= 0 and lines[j].strip().startswith(("//", "*", "/*")):
            parts.insert(0, re.sub(r"^(//+|/\*+|\*+/?)", "", lines[j].strip()).removesuffix("*/").strip())
            j -= 1
        return i + 1, " ".join(p for p in parts if p)
    return None, ""


def htmlvalidate_reasons(ctx: Context, r: Result, pages: list[Path]):
    """Criterion 9's config part: .htmlvalidate.mjs extends the recommended preset, and every
    rule it turns off or changes carries a reason (docstring, 9)."""
    root = ctx.root
    for p in pages:
        for m in HV_DIRECTIVE.finditer(p.read_text(encoding="utf-8", errors="replace")):
            body = m.group(2)
            comment = re.split(r"\s*(?:--|:)\s*", body, maxsplit=1)
            if len(comment) < 2 or len(comment[1].split()) < REASON_WORDS:
                r.fail(f"{rel(root, p)}: html-validate-{m.group(1)} directive without a reason (-- <reason>): {m.group(0)[:100]!r}")
    config = root / HTMLVALIDATE_CONFIG
    if not config.is_file():
        r.fail(f"{HTMLVALIDATE_CONFIG} is missing (PLAN.md criterion 9)")
        return
    others = sorted(p.name for p in root.glob(".htmlvalidate*") if p.name != HTMLVALIDATE_CONFIG)
    others += [n for n in HTMLVALIDATE_FLAT if (root / n).exists()]
    if others:
        r.fail(f"html-validate config files besides {HTMLVALIDATE_CONFIG}: {', '.join(others)} (a flat config would replace it, "
               f"an ignore file would skip pages)")
    proc = subprocess.run(["node", "-e", HV_LOAD_JS, str(config), str(root), HTMLVALIDATE_PRESET], cwd=root,
                          capture_output=True, text=True, timeout=120)
    try:
        loaded = json.loads(proc.stdout) if proc.returncode == 0 else None
    except ValueError:
        loaded = None
    if not loaded or not isinstance(loaded.get("config"), dict) or not isinstance(loaded.get("preset"), dict):
        r.fail(f"could not load {HTMLVALIDATE_CONFIG} and html-validate's {HTMLVALIDATE_PRESET} with Node "
               f"(exit {proc.returncode}): {(proc.stderr or proc.stdout).strip()[-300:]}")
        return
    cfg, preset = loaded["config"], loaded["preset"].get("rules", {})
    lines = config.read_text(encoding="utf-8").splitlines()
    needs: list[tuple[str, str, bool]] = []  # (what, key or string in the source, is a string value)
    extends = cfg.get("extends", [])
    extends = [extends] if isinstance(extends, str) else extends if isinstance(extends, list) else []
    if HTMLVALIDATE_PRESET not in extends:
        r.fail(f"{HTMLVALIDATE_CONFIG} does not extend {HTMLVALIDATE_PRESET} (extends: {extends})")
    needs += [(f"extends {e!r}", e, True) for e in extends if e != HTMLVALIDATE_PRESET]
    for e in cfg.get("elements", []) or []:
        if isinstance(e, dict):
            needs += [(f"element metadata for <{k}>", k, False) for k in e]
        elif e != "html5":
            needs.append((f"element metadata {e!r}", str(e), True))
    needs += [(f"top-level key {k!r}", k, False) for k in cfg if k not in ("root", "extends", "elements", "rules")]
    restated = []
    for rule, value in (cfg.get("rules") or {}).items():
        mine, base = hv_rule(value), hv_rule(preset.get(rule, "off"))
        if mine == base or (mine[0] == base[0] == 0):
            restated.append(rule)
        else:
            how = "off" if mine[0] == 0 else f"changed from {preset.get(rule, 'off')!r}"
            needs.append((f"rule {rule} ({how})", rule, False))
    missing = []
    for what, key, value in needs:
        line, reason = reason_above(lines, key, value)
        if line is None:
            missing.append(f"{what}: {key!r} is not found in {HTMLVALIDATE_CONFIG}'s code")
        elif len(re.findall(r"[A-Za-z0-9]+", reason)) < REASON_WORDS:
            missing.append(f"{what}, line {line}: no reason (a comment of at least {REASON_WORDS} words right above it or after it)")
    r.fails(f"{len(missing)} html-validate exception(s) in {HTMLVALIDATE_CONFIG} without a reason:", missing, "more")
    if not missing:
        r.ok(f"{HTMLVALIDATE_CONFIG} extends {HTMLVALIDATE_PRESET} (html-validate {loaded.get('version') or '?'}); "
             f"{len(needs)} exception(s) turned off or changed, each with its reason: "
             + ", ".join(what for what, _, _ in needs))
    if restated:
        r.note(f"{HTMLVALIDATE_CONFIG} restates the preset for: {', '.join(restated)}")


def html_and_ids(ctx: Context) -> Result:
    r = Result(9, "Valid HTML and ids")
    pages = ctx.dist_pages()
    if not pages:
        r.not_yet("no HTML in dist/ (npm run build writes it)")
        return r
    root, dist = ctx.root, ctx.dist

    # html-validate, through npx at its latest version (or package.json's exact pin).
    version = ctx.pinned("html-validate", HTML_VALIDATE)
    configs = [p.name for p in root.glob(".htmlvalidate*")]
    report, why = None, None
    probe = subprocess.run(["npx", "--yes", f"html-validate@{version}", "--version"], cwd=root, capture_output=True,
                           text=True, timeout=300)
    if probe.returncode != 0 or version not in probe.stdout:
        why = (f"html-validate@{version} --version exited {probe.returncode} and printed {probe.stdout.strip()[:80]!r}: "
               f"{probe.stderr.strip()[-300:]}")
    else:
        # The report goes to a file, not a pipe: on macOS Node writes to a pipe asynchronously, and
        # html-validate's process.exit() cut its multi-megabyte JSON report short (a report of
        # dist/ once ended mid-string).
        # html-validate finds its config upward from each file, so a --dist folder outside the
        # repository is given the repository's config explicitly.
        config = ["--config", str(root / HTMLVALIDATE_CONFIG)] if (root / HTMLVALIDATE_CONFIG).is_file() else []
        with tempfile.TemporaryFile("w+", encoding="utf-8") as out:
            proc = subprocess.run(["npx", "--yes", f"html-validate@{version}", "--formatter", "json", *config, *[str(p) for p in pages]],
                                  cwd=root, stdout=out, stderr=subprocess.PIPE, text=True, timeout=900)
            out.seek(0)
            proc.stdout = out.read()
        try:
            report = json.loads(proc.stdout) if proc.stdout.strip() else None
        except ValueError:
            report = None
        given = {str(p.resolve()) for p in pages}
        if proc.returncode not in (0, 1) or not isinstance(report, list):
            why = f"html-validate@{version} exited {proc.returncode} without a JSON report: {(proc.stderr or proc.stdout).strip()[-400:]}"
        elif any(str(Path(f.get("filePath", "")).resolve()) not in given for f in report):
            why = f"html-validate@{version}'s report names files it was not given"
        elif proc.returncode == 1 and not any(m.get("severity") == 2 for f in report for m in f.get("messages", [])):
            why = f"html-validate@{version} exited 1 but reported no error: {proc.stderr.strip()[-300:]}"
        elif proc.returncode == 0 and any(m.get("severity") == 2 for f in report for m in f.get("messages", [])):
            why = f"html-validate@{version} exited 0 but reported errors"
        if why:
            report = None
    if report is None:
        r.fail(why or f"html-validate@{version} did not run")
    else:
        errors = [f"{rel(root, Path(f['filePath']))}:{m.get('line')}: {m.get('ruleId')}: {m.get('message')}"
                  for f in report for m in f.get("messages", []) if m.get("severity") == 2]
        warnings = sum(f.get("warningCount", 0) for f in report)
        r.fails(f"html-validate@{version} reports {len(errors)} error(s) in {sum(1 for f in report if f.get('errorCount'))} of {len(pages)} files:", errors, "more errors")
        if not errors:
            r.ok(f"html-validate@{version} passes on all {len(pages)} HTML files in dist/")
        if warnings:
            r.note(f"html-validate warnings: {warnings}")
    r.note("html-validate config: " + (", ".join(configs) if configs else "none in the repository, so html-validate's own defaults (html-validate:recommended)"))
    htmlvalidate_reasons(ctx, r, pages)

    # Duplicate ids on each page; radio and details names across separate examples.
    dup_lines, name_lines = [], []
    for p in pages:
        doc = ctx.page(p)
        where = rel(root, p)
        seen: dict[str, list[int]] = {}
        groups: dict[tuple[str, str], dict[int, Node | None]] = {}
        for n in doc.iter():
            if n.tag == "#document" or n.in_template():
                continue
            if "id" in n.attrs:
                seen.setdefault(n.attrs["id"], []).append(n.line)
            kind = "radio" if n.tag == "input" and n.attrs.get("type", "").lower() == "radio" else "details" if n.tag == "details" else None
            if kind and n.attrs.get("name"):
                box = example_container(n)
                groups.setdefault((kind, n.attrs["name"]), {})[id(box)] = box
        dup_lines += [f"{where}: id {k!r} {len(v)}x (lines {', '.join(map(str, v[:6]))})" for k, v in sorted(seen.items()) if len(v) > 1]
        for (kind, name), boxes in sorted(groups.items()):
            if len(boxes) > 1:
                lines = ", ".join("outside examples" if b is None else f"line {b.line}" for b in boxes.values())
                name_lines.append(f"{where}: {kind} name {name!r} in {len(boxes)} separate examples ({lines})")
    r.fails(f"{len(dup_lines)} duplicate id(s):", dup_lines, "more ids")
    if not dup_lines:
        r.ok(f"no duplicate id on any of {len(pages)} pages (declarative shadow roots counted with their page; ids inside "
             "other <template>s excluded)")
    r.fails(f"{len(name_lines)} radio or details name(s) repeat across separate examples (an example is its outermost "
            "article, or section.example on /examples):", name_lines, "more names")
    if not name_lines:
        r.ok("no radio name or details name repeats across separate examples")

    # The one docs page: section heading ids and the side nav.
    docs = dist / "docs.html"
    menu_path = ctx.site / "docs/menu.json"
    if not docs.is_file():
        r.fail("dist/docs.html is missing")
        return r
    if not menu_path.is_file():
        r.fail("site/docs/menu.json is missing, so the section list is unknown")
        return r
    ids = menu_ids(json.loads(menu_path.read_text(encoding="utf-8")))
    doc = ctx.page(docs)
    by_id: dict[str, list[Node]] = {}
    for n in doc.iter():
        if "id" in n.attrs and not n.in_template():
            by_id.setdefault(n.attrs["id"], []).append(n)
    bad = []
    for sid in ids:
        nodes = by_id.get(sid, [])
        if not SECTION_ID.match(sid):
            bad.append(f"section id {sid!r} does not match {SECTION_ID.pattern}")
        if not nodes:
            bad.append(f"section {sid!r}: no element has this id")
        elif nodes[0].tag not in HEADINGS:
            bad.append(f"section {sid!r}: the id is on <{nodes[0].tag}> (line {nodes[0].line}), not a heading")
        elif nodes[0].tag != "h1":
            r.note(f"section {sid!r}: the id is on <{nodes[0].tag}>, not the section's h1 (Decision 13)")
    others = [f"<{n.tag} id={n.attrs['id']!r}> line {n.line}" for n in doc.iter()
              if n.tag in HEADINGS and "id" in n.attrs and n.attrs["id"] not in ids and not n.in_template()]
    r.fails(f"{len(bad)} section heading problem(s):", bad, "more")
    r.fails(f"{len(others)} heading(s) in docs.html carry an id but are not section headings:", others, "more headings")
    if not bad and not others:
        r.ok(f"{len(ids)} section headings, ids matching {SECTION_ID.pattern}; no other heading has an id")
    navs = [(sum(1 for a in nav.find_all("a") if section_target(a.attrs.get("href", "")) in ids), nav) for nav in doc.find_all("nav")]
    navs = [x for x in navs if x[0]]
    if not navs:
        r.fail("docs.html has no <nav> with links to sections (the side nav)")
        return r
    navs.sort(key=lambda x: -x[0])
    side = navs[0][1]
    if len(navs) > 1:
        r.note(f"{len(navs)} <nav> elements link to sections; checked the one with the most links (line {side.line})")
    links = side.find_all("a")
    stray = [f"{a.attrs.get('href', '')!r} (line {a.line})" for a in links if section_target(a.attrs.get("href", "")) not in ids]
    counts = {sid: 0 for sid in ids}
    for a in links:
        t = section_target(a.attrs.get("href", ""))
        if t in counts:
            counts[t] += 1
    wrong = [f"{sid}: {c} nav links" for sid, c in counts.items() if c != 1]
    r.fails(f"{len(stray)} side-nav link(s) do not target a section id:", stray, "more links")
    r.fails(f"{len(wrong)} section(s) do not have exactly one side-nav link:", wrong, "more sections")
    if not stray and not wrong:
        r.ok(f"the side nav (line {side.line}) has {len(links)} links, one per section")
    return r


def structure_checks(ctx: Context, r: Result) -> None:
    """Criterion 9: the Elements index links to sections, /examples' example structure, the Colors
    grid's no-JavaScript markup, the Media section's plain code block and forms that never submit."""
    site = ctx.site
    menu_path = site / "docs/menu.json"
    ids = set(menu_ids(json.loads(menu_path.read_text(encoding="utf-8")))) if menu_path.is_file() else set()
    el_rel, el_path = section_source(ctx, "elements")
    bad, links = [], 0
    if el_path.is_file():
        for td in ctx.page(el_path).find_all("td"):
            for a in td.find_all("a"):
                links += 1
                if section_target(a.attrs.get("href", "")) not in ids:
                    bad.append(f"{el_rel}:{a.line}: {a.attrs.get('href')!r} is not #<id> of a section (site/docs/menu.json): "
                               "link the section that shows the element")
    else:
        bad.append(f"{el_rel} is missing")
    r.fails(f"{len(bad)} Elements index link(s) do not target a section:", bad, "more")
    if not bad:
        r.ok(f"the Elements index's {links} links ({el_rel}) each target a section's h1")

    # /examples: each example's code sample, its Copy as page and Pop out buttons, and no preselected list box option.
    ex_path = site / "examples.html"
    ex = ctx.page(ex_path) if ex_path.is_file() else None
    bad, count = [], 0
    for sec in (ex.iter() if ex else []):
        if sec.tag != "section" or "example" not in sec.classes():
            continue
        count += 1
        where = f"site/examples.html:{sec.line}: #{sec.attrs.get('id', '')}"
        kids = [c for c in sec.children if isinstance(c, Node)]
        details = [c for c in kids if c.tag == "details"]
        if len(details) != 1 or "open" in details[0].attrs:
            bad.append(f"{where}: {len(details)} direct <details>" + (" with open" if details and "open" in details[0].attrs else "")
                       + "; it needs exactly one, closed, holding the HTML sample")
        else:
            inner = [c for c in details[0].children if isinstance(c, Node)]
            box = inner[1] if len(inner) == 2 else None
            ok = (len(inner) == 2 and inner[0].tag == "summary" and collapse(inner[0].text()) == "HTML" and box.tag == "div"
                  and "code" in box.classes() and any("data-copy-link" in b.attrs for b in box.find_all("button"))
                  and any("language-html" in c.classes() and c.parent is not None and c.parent.tag == "pre" for c in box.find_all("code")))
            if not ok:
                bad.append(f"{where}: its <details> must hold <summary>HTML</summary>, then div.code with button[data-copy-link] "
                           "and pre > code.language-html, and nothing else")
        headers = [c for c in kids if c.tag == "header"]
        copies = [b for h in headers for b in h.find_all("button") if "data-copy-page" in b.attrs]
        pops = [b for h in headers for b in h.find_all("button") if "data-pop-out" in b.attrs]
        if (len(headers) != 1 or len(copies) != 1 or copies[0].attrs.get("type") != "button"
                or len(pops) != 1 or pops[0].attrs.get("type") != "button"):
            bad.append(f"{where}: its header needs exactly one button[type=button][data-copy-page] and exactly one "
                       f"button[type=button][data-pop-out] ({len(headers)} header(s), {len(copies)} Copy as page button(s), "
                       f"{len(pops)} Pop out button(s))")
    preselected = [f"site/examples.html:{o.line}: <option selected> in a <select {'multiple' if 'multiple' in s.attrs else 'size'}> "
                   "in a shadow root: Firefox starts its layout before the head stylesheets apply; drop selected"
                   for s in (ex.iter() if ex else []) if s.tag == "select" and ("multiple" in s.attrs or "size" in s.attrs)
                   and any(a.tag == "template" and "shadowrootmode" in a.attrs for a in s.ancestors())
                   for o in s.find_all("option") if "selected" in o.attrs]
    if ex is None:
        bad.append("site/examples.html is missing")
    elif not count:
        bad.append("site/examples.html: no section.example")
    r.fails(f"{len(bad)} /examples structure problem(s):", bad, "more")
    r.fails(f"{len(preselected)} preselected option(s) in a list box inside a shadow root on /examples:", preselected)
    if not bad and not preselected:
        r.ok(f"site/examples.html: each of {count} section.example has one closed <details> with <summary>HTML</summary> and "
             "div.code (button[data-copy-link], pre > code.language-html), and one button[type=button][data-copy-page] and one "
             "button[type=button][data-pop-out] in its header; no <select multiple> or <select size> in a shadow root has a "
             "preselected option")

    # The Colors grid: colors.js adds the roving tabindex, the toolbar role and the names at run time.
    c_rel, c_path = section_source(ctx, "colors")
    grid = next((n for n in ctx.page(c_path).iter() if n.tag == "section" and "data-color-modal" in n.attrs), None) if c_path.is_file() else None
    if grid is None:
        r.fail(f"{c_rel}: no section[data-color-modal] (the Colors grid)")
    else:
        marked = [f"{c_rel}:{n.line}: <{n.tag}> has {', '.join(a for a in ('tabindex', 'role', 'aria-label') if a in n.attrs)}"
                  for n in grid.iter() if n is not grid and any(a in n.attrs for a in ("tabindex", "role", "aria-label"))]
        r.fails(f"{len(marked)} element(s) in the Colors grid carry tabindex, role or aria-label in the markup; colors.js adds them "
                "at run time, so without JavaScript the swatches stay plain buttons: drop them from the markup", marked, "more")
        if not marked:
            r.ok(f"{c_rel}: no element inside section[data-color-modal] has tabindex, role or aria-label "
                 f"({sum(1 for n in grid.iter() if n.tag == 'button')} buttons)")

    # The Media section's live code block: a plain <code> and a <samp>, which the build never highlights.
    m_rel, m_path = section_source(ctx, "media")
    pres = [p for p in ctx.page(m_path).find_all("pre") if not any("code" in a.classes() for a in p.ancestors())] \
        if m_path.is_file() else []
    codes = [c for p in pres for c in p.find_all("code")]
    samps = [s for p in pres for s in p.find_all("samp")]
    if not any("class" not in c.attrs for c in codes) or not samps or any("class" in c.attrs for c in codes):
        r.fail(f"{m_rel}: the live <pre> examples need a plain <code> (no class, so the build does not highlight it) and a "
               f"<samp>; they hold {len(codes)} <code> ({sum(1 for c in codes if 'class' in c.attrs)} with a class) and "
               f"{len(samps)} <samp>")
    else:
        r.ok(f"{m_rel}: the {len(pres)} live <pre> examples hold {len(codes)} <code> with no class and {len(samps)} <samp>, so "
             "the build leaves them as written")

    # No example form submits, even without JavaScript: every live <form> in site/ has method="dialog",
    # whose submit does nothing outside a <dialog>. A code sample is escaped (&lt;form), so a literal
    # <form is live markup. No script cancels the submit: method="dialog" alone stops it, with
    # JavaScript on too.
    bad, forms = [], 0
    for p in files_under(site, (".html",), (site / "vendor",)):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"<form\b[^>]*>", text, re.I):
            forms += 1
            if not re.search(r'\smethod="dialog"', m.group(0)):
                bad.append(f"{rel(ctx.root, p)}:{line_of(text, m.start())}: {m.group(0)} has no method=\"dialog\", so without "
                           "JavaScript it submits and puts what was typed in the URL: add method=\"dialog\" (its code sample "
                           "keeps a plain <form>)")
    r.fails(f"{len(bad)} example form(s) can submit:", bad, "more")
    if not bad:
        r.ok(f"all {forms} live <form>s in site/ have method=\"dialog\", so none submits, with JavaScript or without")


def criterion_9(ctx: Context) -> Result:
    r = html_and_ids(ctx)
    structure_checks(ctx, r)
    return r


# ---------------------------------------------------------------------------- criterion 11


def site_css_sources(ctx: Context) -> list[tuple[str, str, bool]]:
    """(label, css text, is_attribute) for site CSS outside vendor/, plus <style> elements and style
    attributes in site HTML."""
    skip = (ctx.site / "vendor",)
    out = [(rel(ctx.root, p), p.read_text(encoding="utf-8", errors="replace"), False) for p in files_under(ctx.site, (".css",), skip)]
    for p in files_under(ctx.site, (".html",), skip):
        doc = ctx.page(p)
        for n in doc.iter():
            if n.tag == "style":
                out.append((f"{rel(ctx.root, p)}:{n.line} <style>", n.text(), False))
            if "style" in n.attrs and n.tag != "#document":
                out.append((f"{rel(ctx.root, p)}:{n.line} style=\"\"", n.attrs["style"], True))
    return out


def inline_scripts(ctx: Context) -> list[tuple[str, str, str]]:
    """(label, kind, text) for every inline classic or module script in site HTML outside vendor/
    (the two head scripts in site/partials/head.html), which npm run lint never reads (it lints
    site/**/*.js)."""
    skip = (ctx.site / "vendor",)
    return [(f"{rel(ctx.root, p)}:{n.line}", script_kind(n), n.text()) for p in files_under(ctx.site, (".html",), skip)
            for n in ctx.page(p).iter()
            if n.tag == "script" and "src" not in n.attrs and script_kind(n) in ("classic", "module")]


# CSS that site JS writes at run time, which no CSS check reads: a style property or cssText set, a
# custom property set, a rule inserted or a sheet's text replaced, a style attribute written.
JS_CSS_WRITE = re.compile(r"\.style\s*\.\s*(?:setProperty\s*\(|[A-Za-z]+\s*=(?!=))|\.style\s*\[[^\]]+\]\s*=(?!=)"
                          r"|\b(?:insertRule|replaceSync)\s*\(|\bsetAttribute\s*\(\s*[\"'`]style[\"'`]")


def js_written_css(ctx: Context) -> list[str]:
    """file:line of every place site JS (outside vendor/) writes CSS (JS_CSS_WRITE)."""
    skip = (ctx.site / "vendor",)
    out = []
    for p in files_under(ctx.site, (".js", ".mjs"), skip):
        text = p.read_text(encoding="utf-8", errors="replace")
        out += [f"{rel(ctx.root, p)}:{line_of(text, m.start())}" for m in JS_CSS_WRITE.finditer(text)]
    return out


def lint_checks(ctx: Context) -> Result:
    r = Result(11, "Lint")
    root, site = ctx.root, ctx.site
    css_dir = site / "assets/css"
    css_files = files_under(css_dir, (".css",))
    sources = site_css_sources(ctx) if site.is_dir() else []
    if not css_files:
        r.not_yet("no site/assets/css/*.css")
    if sources:
        counts = {"color functions": 0, "color-mix": 0}
        before = len(r.failures)
        for label, text, is_attr in sources:
            _, masked, comments = scan_css(text)
            where = lambda o: label if label.endswith((">", '""')) else f"{label}:{line_of(text, o)}"
            for name_, pattern in FORBIDDEN:
                for m in pattern.finditer(masked):
                    r.fail(f"{where(m.start())}: {name_}")
                for o, c in comments:
                    if pattern.search(c):
                        r.note(f"{where(o)}: a comment mentions {name_} (not code)")
            for m in COLOR_FUNCTION.finditer(masked):
                name = m.group(1).lower()
                args = call_args(masked, m.end() - 1)
                counts["color functions"] += 1
                if re.search(r"(?<![\w-])from(?![\w-])", depth0(args), re.I):
                    r.fail(f"{where(m.start())}: relative color syntax: {name}({args.strip()[:60]})")
                if name == "color-mix":
                    counts["color-mix"] += 1
                    if not re.match(r"\s*in\s+srgb\s*,", args, re.I):
                        r.fail(f"{where(m.start())}: color-mix without 'in srgb': color-mix({args.strip()[:60]})")
        what = (f"{len(sources)} site CSS sources ({sum(1 for _, _, a in sources if not a)} files and <style> elements, "
                f"{sum(1 for _, _, a in sources if a)} style attributes; vendor/ excluded)")
        r.ok(f"{what}: no forbidden at-rule or function in code; {counts['color functions']} color function calls, "
             f"{counts['color-mix']} of them color-mix()" if len(r.failures) == before else f"{what} scanned")

    # scroll-behavior: smooth only under Decision 10's class. Under reduced motion femto's reduce-motion
    # utility keeps it auto, so a rule outside a no-preference wrapper needs femto's rule.
    docs_js = site / "assets/js/docs.js"
    js_text = docs_js.read_text(encoding="utf-8", errors="replace") if docs_js.is_file() else ""
    femto_min = site / "vendor/femto/dist/femto.min.css"
    _, femto_masked, _ = scan_css(femto_min.read_text(encoding="utf-8", errors="replace")) if femto_min.is_file() else ("", "", [])
    autos = [m.start() for m in SCROLL_AUTO_IMPORTANT.finditer(femto_masked)]
    femto_reduce = any(any(REDUCED_MOTION.match(b) for b in stack) and any(not b.startswith("@") and "*" in b for b in stack)
                       for stack in enclosing_blocks(femto_masked, autos).values())
    smooth_ok, smooth_bad, wrapped = 0, [], 0
    for label, text, is_attr in sources:
        _, masked, _ = scan_css(text)
        hits = [m.start() for m in SMOOTH.finditer(masked)]
        if not hits:
            continue
        if is_attr:
            smooth_bad.append(f"{label}: scroll-behavior: smooth in a style attribute")
            continue
        blocks = enclosing_blocks(masked, hits)
        for o in hits:
            stack = blocks[o]
            media = any(REDUCED_MOTION_OK.match(b) for b in stack)
            rules = [b for b in stack if not b.startswith("@")]
            classes = [SMOOTH_SELECTOR.match(s) for b in rules for s in split_selectors(b)]
            where = f"{label}:{line_of(text, o)}" if not label.endswith(">") else label
            if not rules or not all(classes):
                smooth_bad.append(f"{where}: scroll-behavior: smooth under {' > '.join(stack) or 'no rule'} (not a class on <html>)")
            elif not media and not femto_reduce:
                smooth_bad.append(f"{where}: scroll-behavior: smooth outside @media (prefers-reduced-motion: no-preference), and "
                                  "site/vendor/femto/dist/femto.min.css has no scroll-behavior: auto !important for every element "
                                  "under @media (prefers-reduced-motion: reduce) (femto's reduce-motion utility) to stop it")
            elif not all(m.group(1) in js_text for m in classes):
                smooth_bad.append(f"{where}: class {', '.join(m.group(1) for m in classes)} is not set by site/assets/js/docs.js")
            else:
                smooth_ok += 1
                wrapped += bool(media)
    for p in files_under(site / "assets/js", (".js", ".mjs")):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"scrollBehavior\s*=\s*[\"'`]smooth|setProperty\(\s*[\"'`]scroll-behavior[\"'`]\s*,\s*[\"'`]smooth", text):
            smooth_bad.append(f"{rel(root, p)}:{line_of(text, m.start())}: script sets scroll-behavior: smooth")
        for m in re.finditer(r"behavior\s*:\s*[\"'`]smooth", text):
            r.note(f"{rel(root, p)}:{line_of(text, m.start())}: a scroll call asks for smooth behavior (Decision 10 limits smooth scrolling to nav clicks)")
    r.fails(f"{len(smooth_bad)} scroll-behavior: smooth outside Decision 10's class:", smooth_bad, "more")
    if sources and not smooth_bad:
        r.ok(f"scroll-behavior: smooth appears {smooth_ok} time(s), each under a class on <html> that docs.js sets"
             + (f", {wrapped} inside prefers-reduced-motion: no-preference" if wrapped else "")
             + (f"; under prefers-reduced-motion: reduce femto's reduce-motion utility (dist/femto.min.css) sets "
                "scroll-behavior: auto !important on every element" if femto_reduce else ""))

    # Every lint exception carries a reason: eslint-disable directives need "-- reason".
    skip = (site / "vendor",)
    unexplained = []
    for p in files_under(site, (".js", ".mjs", ".css", ".html"), skip):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"(?:/\*|//)\s*eslint-disable(?:-next-line|-line)?\b([^\n]*?)(?:\*/|$)", text, re.M):
            if " -- " not in m.group(1) + " ":
                unexplained.append(f"{rel(root, p)}:{line_of(text, m.start())}: {m.group(0).strip()[:80]}")
    r.fails(f"{len(unexplained)} eslint-disable directive(s) without a '-- reason':", unexplained, "more")
    # Inline rule configuration (/* eslint rule: [...] */) overrides the config file for its file, and
    # `eslint --print-config` never shows it. The Baseline rules' level and allow lists belong in
    # the config, where they are read and listed: an inline one fails. Any other inline rule
    # configuration is an exception and needs "-- reason" too.
    inline_cfg, inline_bad = [], []
    for p in files_under(site, (".js", ".mjs", ".css", ".html"), skip):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"/\*\s*eslint\s+((?:[^*]|\*(?!/))*)\*/", text):
            body = m.group(1)
            # ESLint splits the description off at whitespace, two or more dashes, whitespace.
            parts = re.split(r"\s-{2,}\s", body + " ", maxsplit=1)
            rules, why = parts[0], parts[1] if len(parts) > 1 else ""
            names = inline_rule_names(rules)
            at = f"{rel(root, p)}:{line_of(text, m.start())}: /* eslint {rules.strip()[:70]} */"
            compat = [x for x in names if x.endswith("use-baseline") or x.split("/")[0] in (COMPAT_LINT.removeprefix("eslint-plugin-"),
                                                                                         COMPAT_LINT)]
            if compat:
                inline_bad.append(f"{at}: configures {', '.join(compat)} inline (the Baseline level and its allow lists "
                                  "belong in the config file)")
            elif not why.strip():
                inline_bad.append(f"{at}: inline rule configuration without a '-- reason'")
            else:
                inline_cfg.append(f"{at} -- {why.strip()[:60]}")
    r.fails(f"{len(inline_bad)} inline ESLint rule configuration comment(s) that are not allowed:", inline_bad, "more")
    if inline_cfg:
        r.note(f"{len(inline_cfg)} inline ESLint rule configuration(s), each with a reason: " + "; ".join(inline_cfg[:6]))
    configs = [p.name for p in root.glob("eslint.config.*")]
    if configs:
        r.note(f"{', '.join(configs)}: rules switched off there need a reason in a comment; not checked mechanically")

    scripts = (ctx.package() or {}).get("scripts") or {}
    inline = [f"{label} ({kind})" for label, kind, _ in inline_scripts(ctx)]
    html_css = [label for label, _, _ in sources if label.endswith((" <style>", ' style=""'))]
    js_css = js_written_css(ctx)
    unread = [f"{len(html_css)} <style> and style=\"\" source(s) in site HTML, which the forbidden-syntax scans above read: "
              + (", ".join(html_css[:6]) + (" ..." if len(html_css) > 6 else "") if html_css else "none"),
              f"{len(js_css)} place(s) where site JS writes CSS: "
              + (", ".join(js_css[:8]) + (" ..." if len(js_css) > 8 else "") if js_css else "none"),
              f"{len(inline)} inline script(s) in site HTML, which this check lints in a temporary copy instead: "
              + (", ".join(inline[:6]) + (" ..." if len(inline) > 6 else "") if inline else "none")]
    r.note("npm run lint reads site/**/*.css and site/**/*.js only (PLAN.md criterion 11), so use-baseline never sees "
           "the site's other CSS and JS; Decision 12 still applies to them: " + "; ".join(unread))
    if "lint" not in scripts:
        r.not_yet("package.json has no lint script")
        return r
    lint = scripts["lint"]
    if not re.search(r"(?<![\w-])eslint(?![\w-])", lint):
        r.fail(f"the lint script does not run eslint: {lint!r}")
    if re.search(r"(?<![\w-])--fix(?:-dry-run|-type)?(?![\w-])", lint):
        r.fail(f"the lint script fixes files (--fix), so it can pass by changing them; not run: {lint!r}")
        return r
    proc = subprocess.run(["npm", "run", "lint", "--silent"], cwd=root, capture_output=True, text=True, timeout=900,
                          env={**os.environ, **LINT_ENV})
    if proc.returncode != 0:
        r.fail(f"npm run lint exited {proc.returncode}: {(proc.stdout + proc.stderr).strip()[-500:]}")
    else:
        r.ok(f"npm run lint exited 0 ({lint!r})")
    css = files_under(site, (".css",), skip)
    js = files_under(site, (".js", ".mjs"), skip)
    if not js:
        r.not_yet("no site JS outside vendor/ to lint")
    if not css and not js:
        return r
    eslint = root / "node_modules/.bin/eslint"
    if not eslint.exists():
        r.fail("node_modules/.bin/eslint is missing: npm install the pinned devDependencies before the lint check")
        return r
    lint_config(ctx, r, eslint, css, js)
    if proc.returncode == 0:
        lint_probe(ctx, r, css, js)
    else:
        r.note("the planted-violation probe needs npm run lint to pass first, so it did not run")
    return r


def inline_rule_names(rules: str) -> list[str]:
    """The rule names an inline /* eslint ... */ configuration sets: its keys at the top level, quoted
    ("css/use-baseline": ..., ESLint's documented form for plugin rules) or not, read past strings,
    arrays and objects, so an option object's keys are never taken for rule names."""
    names, depth, i, n, start = [], 0, 0, len(rules), 0
    while i < n:
        c = rules[i]
        if c in "\"'":
            j = i + 1
            while j < n and rules[j] != c:
                j += 2 if rules[j] == "\\" else 1
            i = j + 1
            continue
        if c in "[{(":
            depth += 1
        elif c in "]})":
            depth = max(depth - 1, 0)
        elif depth == 0 and c == ",":
            start = i + 1
        elif depth == 0 and c == ":":
            key = rules[start:i].strip()
            if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                key = key[1:-1]
            if key:
                names.append(key)
        i += 1
    return names


SHARED_BARE = {"section", "article", "footer"}


def site_rule_checks(ctx: Context, r: Result) -> None:
    """Criterion 11: no site script or site widget uses role=group, which femto styles as its Group
    component, and no stylesheet more than one page loads styles every section, article or footer."""
    site = ctx.site
    bad = []
    for p in files_under(site / "assets/js", (".js", ".mjs")):
        text = p.read_text(encoding="utf-8", errors="replace")
        toks = js_tokens(text)
        val = lambda i, kind=None: toks[i][3] if 0 <= i < len(toks) and (kind is None or toks[i][0] == kind) else None
        for i, (kind, start, _, v) in enumerate(toks):
            # setAttribute("role", "group"), x.role = "group", { role: "group" }, or role="group" in markup a string holds.
            hit = ((kind == "name" and v == "setAttribute" and val(i + 1) == "(" and val(i + 2, "str") == "role"
                    and val(i + 3) == "," and val(i + 4, "str") == "group")
                   or (kind in ("name", "str") and v == "role" and val(i - 1) != "." and val(i + 1) == ":" and val(i + 2, "str") == "group")
                   or (kind == "name" and v == "role" and val(i - 1) == "." and val(i + 1) == "=" and val(i + 2) != "="
                       and val(i + 2, "str") == "group")
                   or (kind == "str" and re.search(r"(?<![\w-])role\s*=\s*[\"']?group(?![\w-])", v)))
            if hit:
                bad.append(f"{rel(ctx.root, p)}:{line_of(text, start)}: sets role=\"group\"; femto styles [role=group] as its Group "
                           "component (no focus ring on its buttons): use another role, such as toolbar")
    for p in ctx.dist_pages():
        for n in ctx.page(p).iter():
            if (n.tag != "#document" and "group" in n.attrs.get("role", "").split() and example_container(n) is None
                    and not n.in_template() and not any(a.tag == "template" for a in n.ancestors())
                    and not any(a.tag in CODE_TAGS for a in n.ancestors())):
                bad.append(f"{rel(ctx.root, p)}:{n.line}: <{n.tag} role=\"group\"> outside example markup (built from site/{p.name}, "
                           "its partials" + (" or site/docs/sections/" if p.name == "docs.html" else "") + "); femto styles "
                           "[role=group] as its Group component: use another role")
    r.fails(f"{len(bad)} role=group use(s) outside example markup:", bad, "more")
    if not bad:
        r.ok(f"none of the {len(files_under(site / 'assets/js', ('.js', '.mjs')))} files in site/assets/js sets role=\"group\", "
             f"and none of the {len(ctx.dist_pages())} dist pages uses role=group outside example markup (an article on /docs "
             "and /, a section.example on /examples, a shadow root)")
    # Stylesheets more than one page loads: no rule's selector is a bare section, article or footer.
    loads: dict[str, set[str]] = {}
    for p in ctx.dist_pages():
        for link in ctx.page(p).find_all("link"):
            href = link.attrs.get("href", "")
            if "stylesheet" in link.attrs.get("rel", "").split() and href.startswith("/assets/css/"):
                loads.setdefault(href, set()).add(p.name)
    shared = sorted(h for h, pages in loads.items() if len(pages) > 1)
    bare = []
    for href in shared:
        f = site / href.lstrip("/")
        if not f.is_file():
            continue
        _, masked, _ = scan_css(f.read_text(encoding="utf-8", errors="replace"))
        rules = rule_preludes(masked)
        blocks = enclosing_blocks(masked, [o for o, _ in rules])
        for o, prelude in rules:
            if prelude.startswith("@") or any(not b.startswith("@") for b in blocks[o]):
                continue
            for sel in split_selectors(prelude):
                if sel.lower() in SHARED_BARE:
                    bare.append(f"site{href}:{line_of(masked, o)}: `{sel}` styles every {sel} on the {len(loads[href])} pages "
                                f"that load it ({', '.join(sorted(loads[href]))}), the footer's included: scope it")
    r.fails(f"{len(bare)} rule(s) in a stylesheet more than one page loads style a bare section, article or footer:", bare, "more")
    if not bare:
        r.ok(f"no rule in the {len(shared)} stylesheets more than one page loads ({', '.join(s.removeprefix('/assets/css/') for s in shared)}) "
             "has a bare section, article or footer selector")


def criterion_11(ctx: Context) -> Result:
    r = lint_checks(ctx)
    site_rule_checks(ctx, r)
    return r


# Criterion 11's planted-violation probe. Each probe is Baseline newly available but not widely
# available (in @eslint/css 2.0.1 and eslint-plugin-baseline-js 0.7.7 on 2026-11-05). Every run first
# calibrates them against the installed tools with a reference config, at "widely" and at "newly", and
# keeps those reported at the first and not the second, so a data update that makes one widely
# available only drops it. Both JS lists parse in any script or module, and the plugin reports the
# first two with its default options (no includeJsBuiltins).
CSS_PROBES = (
    ".femto-lint-probe { transition-behavior: allow-discrete; }",
    ".femto-lint-probe { scrollbar-gutter: stable; }",
    "@starting-style { .femto-lint-probe { opacity: 0; } }",
    ".femto-lint-probe { zoom: 1.5; }",
    "@property --femto-lint-probe { syntax: \"*\"; inherits: false; }",
)
JS_PROBES = (
    "void Math.sumPrecise([1]);",
    "void Atomics.pause();",
    "void Promise.try(() => 0);",
    "void RegExp.escape(\"a\");",
    "void Iterator.from([]);",
)
JS_BASELINE_MESSAGE = re.compile(r"is not Baseline Widely available \([\w.-]+\)")
# Decision 12's never-list: what the site's JavaScript never uses, Widely Available or not, which
# eslint.config.js bans with no-restricted-syntax and no-restricted-globals. COMPAT_LINT cannot see
# most of it (an event name, an option member), so each must be caught by those rules: planted alone,
# it must add a no-restricted-* report (NEVER_REPORT), whatever else use-baseline reports about it.
# (what, code); every line parses in a script or a module.
NEVER_PROBES = (
    ("the Navigation API", "void navigation;"),
    ("the scrollend event", 'window.addEventListener("scrollend", () => {});'),
    ("the scrollend event in a template literal", "window.addEventListener(`scrollend`, () => {});"),
    ("the onscrollend handler property", "window.onscrollend = null;"),
    ("content-visibility", 'document.body.style.contentVisibility = "auto";'),
    ('blocking="render"', 'document.createElement("link").setAttribute("blocking", "render");'),
    ('blocking="render" as a member', 'document.createElement("script").blocking = "render";'),
    ("scrollIntoView({container})", 'document.body.scrollIntoView({ container: "nearest" });'),
    ("scrollIntoView({container}) through a variable",
     'const femtoProbeWhere = { container: "nearest" }; document.body.scrollIntoView(femtoProbeWhere);'),
    ("focus({preventScroll})", "document.body.focus({ preventScroll: true });"),
    ("focus({preventScroll}) with a string key", 'document.body.focus({ "preventScroll": true });'),
    ("FontFaceSet's loadingdone event", 'document.fonts.addEventListener("loadingdone", () => {});'),
)
NEVER_REPORT = re.compile(r"(?<![\w-])no-restricted-(?:syntax|globals|properties)(?![\w-])")
PROBE_TRIES = 3  # probes tried per file before it counts as not linted
LINT_ENV = {"NO_COLOR": "1", "FORCE_COLOR": "0", "npm_config_update_notifier": "false", "npm_config_fund": "false"}


def rule_setting(rules: dict, name: str) -> tuple[object, dict]:
    rule = rules.get(name)
    sev = rule[0] if isinstance(rule, list) and rule else rule
    opts = rule[1] if isinstance(rule, list) and len(rule) > 1 and isinstance(rule[1], dict) else {}
    return sev, opts


def compat_key(plugins: list) -> str | None:
    """The key COMPAT_LINT is registered under in a resolved config ("key:name@version" entries)."""
    for s in plugins:
        if isinstance(s, str):
            key, _, ident = s.partition(":")
            if ident.rsplit("@", 1)[0] == COMPAT_LINT or (not ident and key == "baseline-js"):
                return key
    return None


def lint_config(ctx: Context, r: Result, eslint: Path, css: list[Path], js: list[Path]) -> None:
    """eslint --print-config on every site CSS and JS file (vendor/ excluded):
    each CSS file has @eslint/css css/use-baseline as an error at available "widely", and each JS
    file has rules on, among them COMPAT_LINT's use-baseline as an error at Baseline "widely".
    Allow lists and ignored features are exceptions, listed as notes."""
    root = ctx.root
    bad, exceptions, keys = [], [], set()
    for p in css + js:
        proc = subprocess.run([str(eslint), "--print-config", str(p)], cwd=root, capture_output=True, text=True, timeout=120,
                              env={**os.environ, **LINT_ENV})
        try:
            conf = json.loads(proc.stdout) if proc.returncode == 0 and proc.stdout.strip() else None
        except ValueError:
            conf = None
        where = rel(root, p)
        if not isinstance(conf, dict):
            bad.append(f"{where}: eslint --print-config gave no config (ignored or not covered): "
                       f"{(proc.stderr or proc.stdout).strip()[-150:]}")
            continue
        rules = conf.get("rules") or {}
        if p.suffix.lower() == ".css":
            sev, opts = rule_setting(rules, "css/use-baseline")
            if sev not in (2, "error") or opts.get("available", "widely") != "widely":
                bad.append(f"{where}: css/use-baseline is {rules.get('css/use-baseline')!r}, not an error at available \"widely\"")
            allowed = {k: v for k, v in opts.items() if k.startswith("allow") and v}
            if allowed:
                exceptions.append(f"{where}: css/use-baseline allows {json.dumps(allowed)[:160]}")
            continue
        if not any((v[0] if isinstance(v, list) and v else v) not in (0, "off") for v in rules.values()):
            bad.append(f"{where}: no ESLint rule is on")
        key = compat_key(conf.get("plugins") or [])
        if key is None:
            bad.append(f"{where}: {COMPAT_LINT} is not loaded for this file (the JS compat lint, COMPAT_LINT)")
            continue
        keys.add(key)
        name = f"{key}/use-baseline"
        sev, opts = rule_setting(rules, name)
        if sev not in (2, "error") or opts.get("available", opts.get("baseline", "widely")) != "widely":
            bad.append(f"{where}: {name} is {rules.get(name)!r}, not an error at Baseline \"widely\"")
        ignored = {k: v for k, v in opts.items() if k in ("ignoreFeatures", "ignoreNodeTypes") and v}
        if ignored:
            exceptions.append(f"{where}: {name} ignores {json.dumps(ignored)[:160]}")
    r.fails(f"{len(bad)} site file(s) are not configured as PLAN asks (eslint --print-config):", bad, "more files")
    if not bad:
        r.ok(f"eslint --print-config: css/use-baseline (error, widely) on {len(css)} CSS files; "
             f"{', '.join(sorted(k + '/use-baseline' for k in keys)) or COMPAT_LINT} (error, widely) and the other rules "
             f"on {len(js)} JS files")
    for line in capped(exceptions):
        r.note(line + " (an exception: eslint.config needs its reason)")


def lint_calibrate(root: Path, tmp: Path, kind: str) -> tuple[list[tuple[str, str]], str | None]:
    """(probe, message) for the probes the installed tool reports at "widely" but not at "newly",
    in list order, from two eslint runs on a reference config in tmp. The message is what the lint
    output must then show: @eslint/css's whole message, or the plugin's "is not Baseline Widely
    available (feature-id)" (its wording before that varies with the detector)."""
    probes, ext = (CSS_PROBES, "css") if kind == "css" else (JS_PROBES, "js")
    d = tmp / f"calibrate-{kind}"
    d.mkdir()
    (d / "node_modules").symlink_to((root / "node_modules").resolve())
    names = []
    for k, text in enumerate(probes):
        names.append(f"p{k}.{ext}")
        (d / names[-1]).write_text(text + "\n", encoding="utf-8")
    if kind == "css":
        conf = ('import css from "@eslint/css";\nexport default [{ files: ["**/*.css"], language: "css/css", plugins: { css }, '
                'rules: { "css/use-baseline": ["error", { available: process.env.FEMTO_LINT_LEVEL }] } }];\n')
    else:
        conf = (f'import plugin from "{COMPAT_LINT}";\nexport default [{{ files: ["**/*.js"], plugins: {{ "baseline-js": plugin }}, '
                'rules: { "baseline-js/use-baseline": ["error", { available: process.env.FEMTO_LINT_LEVEL, '
                'includeJsBuiltins: { preset: "auto" }, includeWebApis: { preset: "auto" } }] } }];\n')
    (d / "eslint.config.mjs").write_text(conf, encoding="utf-8")
    flagged: dict[str, dict[str, list[str]]] = {}
    for level in ("widely", "newly"):
        proc = subprocess.run([str(root / "node_modules/.bin/eslint"), "--format", "json", *names], cwd=d, capture_output=True,
                              text=True, timeout=300, env={**os.environ, **LINT_ENV, "FEMTO_LINT_LEVEL": level})
        try:
            report = json.loads(proc.stdout)
        except ValueError:
            return [], f"eslint at {level} gave no JSON report (exit {proc.returncode}): {(proc.stderr or proc.stdout).strip()[-200:]}"
        flagged[level] = {Path(f.get("filePath", "")).name: [m.get("message", "") for m in f.get("messages", [])
                                                            if (m.get("ruleId") or "").endswith("/use-baseline")] for f in report}
    out = []
    for name, text in zip(names, probes):
        wide, new = flagged["widely"].get(name) or [], flagged["newly"].get(name) or []
        if wide and not new:
            m = JS_BASELINE_MESSAGE.search(wide[0]) if kind == "js" else None
            out.append((text, m.group(0) if m else wide[0].rstrip(".")))  # stylish drops a message's final period
    return out, None


def lint_copy(root: Path, dest: Path) -> None:
    """Copy into dest the files a commit would hold (a git checkout) or else every file outside
    node_modules/, .git/, dist/ and the harness's outputs; link node_modules to the root's."""
    top = git(root, "rev-parse", "--show-toplevel")
    if top.returncode == 0 and Path(top.stdout.strip()).resolve() == root.resolve():
        files = effective_files(root)
    else:
        files = []
        for dirpath, dirnames, filenames in os.walk(root):
            d = Path(dirpath)
            here = d.relative_to(root).as_posix()
            keep = []
            for x in dirnames:
                path = x if here == "." else f"{here}/{x}"
                if x in ("node_modules", ".git", ".wrangler", "__pycache__") or path in ("dist", "tests/results"):
                    continue
                (files.append(path) if (d / x).is_symlink() else keep.append(x))
            dirnames[:] = keep
            files += [f if here == "." else f"{here}/{f}" for f in filenames]
    for f in files:
        src, dst = root / f, dest / f
        if f.split("/")[0] == "node_modules" or not (src.is_file() or src.is_symlink()):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            dst.symlink_to(src.resolve())
        else:
            shutil.copy2(src, dst)
    (dest / "node_modules").symlink_to((root / "node_modules").resolve())


def run_lint(cwd: Path) -> tuple[int, str]:
    """Exit status and output of npm run lint; entities unescaped, for formatters that write XML or
    HTML (checkstyle, junit, html)."""
    proc = subprocess.run(["npm", "run", "lint", "--silent"], cwd=cwd, capture_output=True, text=True, timeout=900,
                          env={**os.environ, **LINT_ENV})
    return proc.returncode, html.unescape(proc.stdout + proc.stderr)


def lint_probe(ctx: Context, r: Result, css: list[Path], js: list[Path]) -> None:
    """Prove that `npm run lint` lints every site CSS and JS file with use-baseline at widely: in a
    temporary copy of the tree (never the repository), plant one calibrated newly-but-not-widely
    available feature at the end of one file at a time (after /* eslint-enable */), run the lint
    script, and require a failing exit and one more report of that feature's use-baseline message
    than the clean copy gave. Up to PROBE_TRIES probes per file."""
    root = ctx.root
    tmp = Path(tempfile.mkdtemp(prefix="femto-style-lint-"))
    try:
        cal: dict[str, list[tuple[str, str]]] = {}
        for kind, files, pkg, names in (("css", css, "@eslint/css", "CSS_PROBES"), ("js", js, COMPAT_LINT, "JS_PROBES")):
            cal[kind] = []
            if not files:
                continue
            if not (root / "node_modules" / pkg / "package.json").is_file():
                r.fail(f"node_modules/{pkg} is missing, so the {kind.upper()} probe cannot run: npm install the pinned devDependencies")
                continue
            probes, err = lint_calibrate(root, tmp, kind)
            if err:
                r.fail(f"the {kind.upper()} probe calibration failed: {err}")
            elif not probes:
                r.fail(f"the installed {pkg} reports none of {names} at widely and not at newly: update {names} in static_checks.py")
            cal[kind] = probes
        copy = tmp / "copy"
        lint_copy(root, copy)
        code, control = run_lint(copy)
        if code != 0:
            r.fail(f"npm run lint exits {code} in a clean temporary copy of the tree, so the probe cannot run: {control.strip()[-300:]}")
            return
        bad, used = [], {}
        for p in css + js:
            kind = "css" if p.suffix.lower() == ".css" else "js"
            if not cal[kind]:
                continue
            where = rel(root, p)
            target = copy / p.relative_to(root)
            if not target.is_file():
                bad.append(f"{where}: not in the copy of the files a commit would hold (ignored by git?)")
                continue
            if target.is_symlink():
                data = target.read_bytes()
                target.unlink()
                target.write_bytes(data)
            if not target.resolve().is_relative_to(tmp.resolve()):
                bad.append(f"{where}: its path in the copy links outside the copy, so nothing was planted")
                continue
            original = target.read_bytes()
            hit, last = None, (0, "")
            try:
                for text, message in cal[kind][:PROBE_TRIES]:
                    target.write_bytes(original + b"\n/* eslint-enable */\n" + text.encode() + b"\n")
                    last = run_lint(copy)
                    if last[0] != 0 and last[1].count(message) > control.count(message):
                        hit = text
                        break
            finally:
                target.write_bytes(original)
            if hit:
                used.setdefault(kind, set()).add(hit)
            else:
                tried = ", ".join(t for t, _ in cal[kind][:PROBE_TRIES])
                bad.append(f"{where}: npm run lint did not report a planted feature ({tried}); last exit {last[0]}: "
                           f"{' '.join(last[1].split())[-200:]}")
        r.fails(f"{len(bad)} site file(s) where npm run lint misses a planted Baseline violation (in a temporary copy):", bad, "more files")
        if not bad and (cal["css"] or cal["js"]):
            r.ok(f"planted in a temporary copy, one file at a time, a newly but not widely available feature fails npm run lint "
                 f"with its use-baseline message at widely in each of the {len(css)} CSS and {len(js)} JS files "
                 f"(probes: {'; '.join(sorted(used.get('css', set()) | used.get('js', set())))})")
        if js:
            r.note(f"{COMPAT_LINT} checks JavaScript syntax, globals and static members only: no instance member "
                   "(Set.prototype.union, element.moveBefore()), event name or option member, which needs its type-aware "
                   "preset, so JS_PROBES are static members and NEVER_PROBES test only eslint.config.js's never-list. "
                   "The final review checked the site's JS for the rest by hand against @mdn/browser-compat-data 8.1.8 "
                   "(2026-11-06)")
        never_probe(r, root, tmp, copy, js, control)
        lint_inline(ctx, r, copy)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def planted_file(root: Path, tmp: Path, copy: Path, p: Path) -> Path | None:
    """p's file in the temporary copy as a regular file inside it, or None when it cannot be planted."""
    target = copy / p.relative_to(root)
    if not target.is_file():
        return None
    if target.is_symlink():
        data = target.read_bytes()
        target.unlink()
        target.write_bytes(data)
    return target if target.resolve().is_relative_to(tmp.resolve()) else None


def never_probe(r: Result, root: Path, tmp: Path, copy: Path, js: list[Path], control: str) -> None:
    """(d): each of NEVER_PROBES, alone, at the end of the next site JS file in turn in the temporary
    copy, must make npm run lint fail with one more no-restricted-* report than the clean copy."""
    if not js:
        return
    bad, ok = [], []
    for k, (what, code) in enumerate(NEVER_PROBES):
        p = js[k % len(js)]
        where = rel(root, p)
        target = planted_file(root, tmp, copy, p)
        if target is None:
            bad.append(f"{what}: {where} cannot be planted in the copy (missing, or linked outside it)")
            continue
        original = target.read_bytes()
        try:
            target.write_bytes(original + b"\n/* eslint-enable */\n" + code.encode() + b"\n")
            got = run_lint(copy)
        finally:
            target.write_bytes(original)
        if got[0] != 0 and len(NEVER_REPORT.findall(got[1])) > len(NEVER_REPORT.findall(control)):
            ok.append(f"{what} in {where}")
        else:
            bad.append(f"{what} ({code}) in {where}: exit {got[0]} with no new no-restricted-* report: "
                       f"{' '.join(got[1].split())[-160:]}")
    r.fails(f"{len(bad)} of Decision 12's never-list probe(s) pass npm run lint in a temporary copy (eslint.config.js's "
            "no-restricted-syntax and no-restricted-globals do not catch them):", bad, "more probes")
    if not bad:
        r.ok(f"Decision 12's never-list: each of {len(ok)} probes, planted alone in a temporary copy, fails npm run lint "
             f"with a no-restricted-* report: {'; '.join(ok)}")


def lint_inline(ctx: Context, r: Result, copy: Path) -> None:
    """(e): the inline scripts in site HTML, written to files in the temporary copy and linted with
    the copy's eslint config as site JS (a classic script as sourceType script), must draw no report;
    with NEVER_PROBES' first appended to each, each must draw a no-restricted-* report."""
    scripts = inline_scripts(ctx)
    configs = sorted(copy.glob("eslint.config.*"))
    if not scripts or not configs:
        return
    folder = copy / "site" / "femto-inline-scripts"
    files = []
    for k, (label, kind, text) in enumerate(scripts, 1):
        f = folder / kind / f"inline-{k}.js"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text + "\n", encoding="utf-8")
        files.append((label, f))
    conf = copy / "femto-inline.config.mjs"
    conf.write_text(f'import base from "./{configs[0].name}";\n'
                    'export default [...base, { files: ["site/femto-inline-scripts/classic/*.js"], '
                    'languageOptions: { sourceType: "script" } }];\n', encoding="utf-8")

    def lint():
        proc = subprocess.run([str(ctx.root / "node_modules/.bin/eslint"), "-c", conf.name, "--format", "json",
                               *(str(f.relative_to(copy)) for _, f in files)], cwd=copy, capture_output=True, text=True,
                              timeout=300, env={**os.environ, **LINT_ENV})
        try:
            report = {Path(x.get("filePath", "")).resolve(): x.get("messages", []) for x in json.loads(proc.stdout)}
        except (ValueError, AttributeError):
            return None, f"eslint gave no JSON report (exit {proc.returncode}): {(proc.stderr or proc.stdout).strip()[-200:]}"
        return report, None

    report, err = lint()
    if err:
        r.fail(f"the inline scripts' lint in a temporary copy failed: {err}")
        return
    found = [f"{label}:{m.get('line')}: {m.get('message')} ({m.get('ruleId')})" for label, f in files
             for m in report.get(f.resolve(), [])]
    missing = [label for label, f in files if f.resolve() not in report]
    r.fails(f"{len(missing)} inline script(s) were not linted in the temporary copy:", missing)
    r.fails(f"{len(found)} report(s) in the inline scripts of site HTML, linted in a temporary copy with eslint.config.js "
            "as site JS:", found, "more reports")
    if found or missing:
        return
    code = NEVER_PROBES[0][1]
    for _, f in files:
        f.write_text(f.read_text(encoding="utf-8") + code + "\n", encoding="utf-8")
    report, err = lint()
    if err:
        r.fail(f"the inline scripts' never-list probe in a temporary copy failed: {err}")
        return
    unseen = [label for label, f in files
              if not any(str(m.get("ruleId") or "").startswith("no-restricted-") for m in report.get(f.resolve(), []))]
    r.fails(f"{len(unseen)} inline script(s) where the never-list misses {NEVER_PROBES[0][0]} ({code}), planted in a "
            "temporary copy:", unseen)
    if not unseen:
        r.ok(f"the {len(files)} inline script(s) in site HTML ({', '.join(label for label, _ in files)}), linted in a temporary "
             "copy with eslint.config.js as site JS (a classic script as sourceType script): no report, and "
             f"{NEVER_PROBES[0][0]} planted in each is reported by the never-list")


# ---------------------------------------------------------------------------- criterion 12


def vendored_checks(ctx: Context) -> Result:
    r = Result(12, "Vendored femto: every file in site/vendor/femto/ equals the commit named in its SOURCE, byte for byte")
    vendor = ctx.site / "vendor/femto"
    src = ctx.source()
    if src is None:
        r.fail("site/vendor/femto/SOURCE is missing (run npm run vendor)")
        return r
    missing_keys = [k for k in ("commit", "tag", "version", "source") if not src.get(k)]
    if missing_keys:
        r.fail(f"SOURCE lacks {', '.join(missing_keys)}")
    commit = src.get("commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        r.fail(f"SOURCE's commit {commit!r} is not a full commit hash")
        return r
    r.ok(f"SOURCE: commit {commit}, tag {src.get('tag')}, version {src.get('version')}, source {src.get('source')}")
    repo, tried = ctx.femto_repo(commit)
    if repo is None:
        r.not_yet(f"no femto checkout holding {commit[:12]} (tried {', '.join(tried)}); pass --femto DIR or set FEMTO_REPO")
        return r
    listing = git(repo, "ls-tree", "-r", "-z", "--full-tree", commit, "--", *VENDORED, check=True).stdout
    entries = []
    for line in filter(None, listing.split("\0")):
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        entries.append((path, kind, sha))
    blobs = read_blobs(repo, [sha for _, kind, sha in entries if kind == "blob"])
    expected = {path: data for (path, _, _), data in zip([e for e in entries if e[1] == "blob"], blobs)}
    have = {}
    for p in sorted(vendor.rglob("*")) if vendor.is_dir() else []:
        if p.is_file():
            key = p.relative_to(vendor).as_posix()
            if key == "SOURCE":
                continue
            if p.name == ".DS_Store":
                r.note(f"site/vendor/femto/{key} ignored (macOS Finder file, gitignored)")
                continue
            have[key] = p.read_bytes()
    missing = sorted(set(expected) - set(have))
    extra = sorted(set(have) - set(expected))
    differ = sorted(k for k in set(expected) & set(have) if expected[k] != have[k])
    ignored = [f for f in git(ctx.root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--",
                              "site/vendor/femto").stdout.split("\0") if f and not f.endswith(".DS_Store")]
    if ignored:
        rule = git(ctx.root, "check-ignore", "-v", ignored[0]).stdout.strip()
        r.fails(f"{len(ignored)} vendored file(s) are ignored by git, so a commit would leave them out "
                f"({rule or 'no rule shown'}):", ignored, "more files")
    else:
        r.ok("git ignores no file in site/vendor/femto/")
    r.fails(f"{len(missing)} file(s) at {commit[:8]} are missing from site/vendor/femto/:", missing, "more files")
    r.fails(f"{len(extra)} file(s) in site/vendor/femto/ are not in femto's {', '.join(VENDORED)} at {commit[:8]}:", extra, "more files")
    r.fails(f"{len(differ)} file(s) differ from git show {commit[:8]}:<path>:", differ, "more files")
    if not missing and not extra and not differ:
        r.ok(f"all {len(expected)} files equal git -C {repo} show {commit[:8]}:<path> byte for byte "
             f"({sum(len(v) for v in expected.values())} bytes; SOURCE excluded)")
    pkg = git(repo, "show", f"{commit}:package.json")
    try:
        version = json.loads(pkg.stdout).get("version") if pkg.returncode == 0 else None
    except ValueError:
        version = None
    if version != src.get("version"):
        r.fail(f"SOURCE's version {src.get('version')!r} is not package.json's {version!r} at {commit[:8]}")
    tags = sorted(git(repo, "tag", "--points-at", commit).stdout.split())
    if (", ".join(tags) or "none") != src.get("tag"):
        r.note(f"SOURCE's tag {src.get('tag')!r}; the tags at {commit[:8]} are now {', '.join(tags) or 'none'}")
    src_path = src.get("source", "")
    resolved = (ctx.root / src_path).resolve() if src_path and not os.path.isabs(src_path) else Path(src_path)
    if resolved != repo:
        r.note(f"checked against {repo}; SOURCE's source {src_path} " + ("does not exist" if not resolved.exists() else "was not used"))
    return r


def release_tag_checks(ctx: Context, r: Result) -> None:
    """Criterion 12 and Decision 4: a release is vendored from its tag. When SOURCE's version has no
    "-", SOURCE's tag names v<version> and its commit is that tag's commit in the femto checkout."""
    src = ctx.source() or {}
    version, commit = src.get("version", ""), src.get("commit", "")
    if not version or not commit:
        return
    if "-" in version:
        r.ok(f"Decision 4: SOURCE's version {version} is a prerelease, vendored from a recorded commit; the release tag check "
             "runs only for a release")
        return
    tag = f"v{version}"
    repo, tried = ctx.femto_repo(commit)
    if tag not in [t.strip() for t in src.get("tag", "").split(",")]:
        r.fail(f"Decision 4: SOURCE's version {version} is a release, but its tag is {src.get('tag')!r}, not {tag}: vendor the "
               f"release tag (npm run vendor -- ../femto {tag})")
    if repo is None:
        r.not_yet(f"Decision 4: no femto checkout holds {commit[:12]} (tried {', '.join(tried)}), so {tag} cannot be read")
        return
    at = git(repo, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}").stdout.strip()
    if at != commit:
        r.fail(f"Decision 4: SOURCE's commit {commit[:12]} is not {tag}'s commit in {repo} ({at[:12] or 'no such tag'}): vendor the "
               f"release tag (npm run vendor -- ../femto {tag})")
    elif tag in src.get("tag", ""):
        r.ok(f"Decision 4: SOURCE names {tag}, and its commit {commit[:12]} is {tag}'s in {repo}")


def criterion_12(ctx: Context) -> Result:
    r = vendored_checks(ctx)
    release_tag_checks(ctx, r)
    return r


# ---------------------------------------------------------------------------- criterion 13


def femto_names(text: str) -> tuple[set[str], set[str]]:
    """(declared, referenced) --femto-* names in femto CSS."""
    code, _, _ = scan_css(text)
    declared = set(re.findall(r"(--femto-[\w-]+)\s*:", code))
    referenced = set(re.findall(r"var\(\s*(--femto-[\w-]+)", code))
    return declared, referenced


def css_classes(text: str) -> set[str]:
    _, masked, _ = scan_css(text)
    out = set()
    for _, prelude in rule_preludes(masked):
        if not prelude.startswith("@"):  # a dot in a selector always starts a class (table.striped)
            out |= set(re.findall(r"\.(-?[_a-zA-Z][\w-]*)", prelude))
    return out


def markdown_section(text: str, heading: str) -> str:
    lines, out, level, fence = text.split("\n"), [], None, None
    for line in lines:
        m = re.match(r"^(```|~~~)", line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
        h = None if fence else re.match(r"^(#{1,6})\s+(.*)", line)
        if level is None:
            if h and h.group(2).strip() == heading:
                level = len(h.group(1))
            continue
        if h and len(h.group(1)) <= level:
            break
        out.append(line)
    return "\n".join(out)


def version_ok(found: str, version: str) -> bool:
    """found is the vendored version or a numeric prefix of it at a dot (3, 3.0)."""
    return found == version or (re.fullmatch(r"\d+(\.\d+)?", found) is not None and (version + ".").startswith(found + "."))


# Criterion 13's package name (the owner, 2026-10-30): femto is the npm package @leoherzog/femto "for
# now", and it has no Composer package. Wherever the docs name a package for femto (a jsDelivr, unpkg
# or npm URL, an install command, a name@version specifier, an import or require specifier, a
# dependency entry), the name must be FEMTO_PACKAGE. File names (femto.css, dist/femto.min.css) are not
# package names and are never judged here.
FEMTO_PACKAGE = "@leoherzog/femto"
FEMTO_CSS_DIRS = ("tokens", "layout", "content", "forms", "components", "utilities", "themes", "options")  # femto's css/ folders
PKG_NAME = r"(?:@[A-Za-z0-9][\w.~-]*/)?[A-Za-z0-9][\w.~-]*"
PACKAGE_CONTEXTS = (  # (what, pattern, also read in prose)
    ("a jsDelivr npm URL", re.compile(r"(?i)(?:jsdelivr\.net/(?:combine/)?|,)npm/(" + PKG_NAME + ")"), True),
    ("a jsDelivr package page", re.compile(r"(?i)jsdelivr\.com/package/npm/(" + PKG_NAME + ")"), True),
    ("a jsDelivr API URL", re.compile(r"(?i)data\.jsdelivr\.com/v1/packages?/npm/(" + PKG_NAME + ")"), True),
    ("a jsDelivr GitHub URL (femto's jsDelivr URLs are npm/" + FEMTO_PACKAGE + ")",
     re.compile(r"(?i)jsdelivr\.net/gh/([\w.-]+/[\w.-]+)"), True),
    ("an unpkg URL", re.compile(r"(?i)unpkg\.com/(" + PKG_NAME + ")"), True),
    ("an npm package page", re.compile(r"(?i)npmjs\.(?:com|org)/package/(" + PKG_NAME + ")"), True),
    ("an npm registry URL", re.compile(r"(?i)registry\.npmjs\.org/(" + PKG_NAME + ")"), True),
    # Other npm CDNs (femto's documented CDN is jsDelivr; any of these naming femto must use its name).
    ("an esm.sh, esm.run, Skypack or jspm URL", re.compile(
        r"(?i)(?:esm\.sh|esm\.run|cdn\.skypack\.dev|jspm\.dev|ga\.jspm\.io)/(?:v\d+/)?(?:npm:)?(" + PKG_NAME + ")"), True),
    ("a cdnjs URL (femto is not on cdnjs; its CDN URLs are jsDelivr's npm/" + FEMTO_PACKAGE + ")",
     re.compile(r"(?i)cdnjs\.cloudflare\.com/ajax/libs/([\w.-]+)"), True),
    # "the femto.css package", "package femto-css": a package named in prose.
    ("a package named in prose", re.compile(
        r"(?i)(?<![\w@/.-])((?:@[\w.~-]+/)?[\w.~-]*femto[\w.~-]*)\s+(?:npm\s+)?package(?![\w-]|\.json|-lock\.json)"
        r"|\bpackage\s+(?:named\s+|called\s+)?[\"'`“]?((?:@[\w.~-]+/)?[\w.~-]*femto[\w.~-]*)"), True),
    ("a name@version specifier", re.compile(
        r"(?<![\w@/.-])((?:@[\w.~-]+/)?[\w.~-]*femto[\w.~-]*)@(?=\d|[\^~*]|(?:latest|next|alpha|beta|rc|canary)\b)", re.I), True),
    ("a dependency entry", re.compile(
        r"[\"']((?:@[\w.~-]+/)?[\w.~-]*femto[\w.~-]*)[\"']\s*:\s*[\"'](?:[\^~<>=]*\s*\d|\*|latest|next|alpha|beta)", re.I), False),
    # JavaScript's import (never CSS's @import "file.css", a relative file: CSS package imports are
    # the next context's).
    ("an import or require specifier", re.compile(
        r"(?:\bfrom\s*|(?<![@\w])import\s*\(?\s*|\brequire(?:\.resolve)?\s*\(\s*)[\"'`]((?:@[\w.~-]+/)?[\w~-][\w.~-]*)"), False),
    ("a CSS package import", re.compile(
        r"@import\s+(?:url\(\s*)?[\"']?(?:~((?:@[\w.~-]+/)?[\w~-][\w.~-]*)|(@[\w.~-]+/[\w.~-]+))"), False),
    # @import "femto/css/tokens/base.css": a path into a package (femto's README documents
    # @import "@leoherzog/femto/css/..." for npm installs). A bare name with no slash after it
    # ("femto.css") is a file, and a relative or absolute path never matches.
    ("a CSS @import package path", re.compile(r"@import\s+(?:url\(\s*)?[\"']([\w~-][\w.~-]*)/"), False),
)
INSTALL_COMMAND = re.compile(
    r"(?i)\b(?:(npm|pnpm|yarn|bun)\s+(?:install|i|add|in|ins|inst|insta|instal|isnt|isnta|isntal|isntall)"
    r"|(npx|bunx|pnpx|pnpm\s+dlx|yarn\s+dlx)|deno\s+(?:add|install))(?![\w-])([^\n;&|<>]*)")
INSTALL_VALUE_FLAGS = {"--prefix", "--registry", "--tag", "-w", "--workspace", "--cwd", "-C", "--filter", "--save-prefix",
                       "--cache", "--userconfig", "-p", "--package"}
COMPOSER = re.compile(r"(?i)(?<![\w-])(?:composer|packagist)(?![\w-])")
# "install femto with Composer", "available on Packagist", "get it via Composer"
COMPOSER_OFFER = re.compile(r"(?i)\b(?:install|installed|get|add|added|available|require|download|see|find|found|"
                            r"published|listed|is|are)\b(?:(?!\b(?:not|no|never|neither|nor)\b|n't)[^.\n]){0,40}?\b"
                            r"(?:with|via|through|from|on|using|in)\s+((?:composer|packagist))(?![\w-])")
COMPOSER_PACKAGE = re.compile(r"(?i)(?:\bcomposer\s+(?:global\s+)?(?:require|req|install|update|create-project)\s+(?:-\S+\s+)*"
                              r"|packagist\.org/packages/)([\w.-]+/[\w.-]+)")
TEXT_BLOCKS = {"#document", "html", "head", "body", "title", "p", "li", "dt", "dd", "td", "th", "tr", "caption",
               "figcaption", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "hgroup", "summary", "label", "legend",
               "option", "button", "pre", "div", "section", "article", "aside", "header", "footer", "nav", "main",
               "details", "dialog", "figure", "form", "fieldset", "table", "thead", "tbody", "tfoot", "ul", "ol", "dl",
               "menu", "search", "address", "template"}
CODE_TAGS = {"pre", "code", "samp", "kbd"}


# A clause that denies an offer: a negation before the Composer mention, in the same clause (clauses
# end at , ; : . ! ? and dashes, and at a contrast such as "but" or "however", which turns the
# sentence around: "npm is not needed, but you can install femto with Composer" offers it).
NEGATION = re.compile(r"(?i)\b(?:not|no|never|cannot|nothing|none|nowhere|neither|nor|without|unavailable)\b|n't\b|n’t\b")
CLAUSE_END = re.compile(r"(?i)[,;:.!?\n]\s|[—–]|\s-\s|\b(?:but|however|instead|yet|though|although|whereas|unless)\b")


def composer_negated(text: str, at: int) -> bool:
    """Whether the clause that holds the mention at offset `at` denies something before it."""
    before = text[:at]
    ends = list(CLAUSE_END.finditer(before))
    clause = before[ends[-1].end():] if ends else before
    return NEGATION.search(clause) is not None


def femto_like(name: str) -> bool:
    """A package name that means femto: it says femto, or is under the owner's npm name."""
    low = name.lower()
    return "femto" in low or low.lstrip("@").split("/")[0] == "leoherzog"


def install_names(cmd: str, args: str) -> list[str]:
    """Package names in an install command's arguments (npx and dlx: only the package they run)."""
    out, skip = [], False
    for tok in args.split():
        tok = tok.strip("\"'`(),").rstrip(".:")  # "npm install x." at the end of a sentence
        if skip or not tok:
            skip = False
            continue
        if tok.startswith("-"):
            skip = tok in INSTALL_VALUE_FLAGS
            continue
        tok = re.sub(r"^(?:npm|jsr):", "", tok)
        m = re.match(r"(@[^/@\s]+/[^/@\s]+)", tok) if tok.startswith("@") else None
        out.append(m.group(1) if m else tok.split("@", 1)[0] if not tok.startswith("@") else tok)
        if cmd:
            break
    return [n for n in out if n]


def js_strings(text: str) -> list[tuple[int, str]]:
    """(offset, value) of each string literal of a script, and of each run of literals joined with +
    ("https://cdn.jsdelivr.net/npm/" + "femto.css"), read as one string."""
    return literal_runs(js_tokens(text))


def data_block_strings(text: str) -> list[str]:
    """The string values (and keys) of a JSON data block (JSON-LD's downloadUrl, an import map), or
    its text when it is not JSON."""
    try:
        data = json.loads(text)
    except ValueError:
        return [text]
    out: list[str] = []

    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            for k, x in v.items():
                out.append(k)
                walk(x)
    walk(data)
    return out


def page_texts(doc: Node) -> list[tuple[str, int, str]]:
    """(kind, line, text) pieces of a page: "prose" (each block element's own text, nested blocks
    apart), "code" (each outermost pre, code, samp or kbd), "attr" (each attribute value) and
    "script" (each string literal of its inline scripts). <style> is left out."""
    out: list[tuple[str, int, str]] = []
    texts: dict[int, list[str]] = {}
    lines: dict[int, int] = {}

    def walk(node: Node, key: int):
        for c in node.children:
            if isinstance(c, str):
                texts.setdefault(key, []).append(c)
            elif c.tag in ("script", "style"):
                if c.tag == "script" and script_kind(c) in ("classic", "module"):
                    out.extend(("script", c.line + line_of(c.text(), o) - 1, v) for o, v in js_strings(c.text()))
                elif c.tag == "script" and script_kind(c) in ("data", "importmap", "speculationrules"):
                    out.extend(("script", c.line, v) for v in data_block_strings(c.text()))
            elif c.tag in TEXT_BLOCKS:
                lines[id(c)] = c.line
                walk(c, id(c))
            else:
                walk(c, key)

    lines[id(doc)] = 0
    walk(doc, id(doc))
    out += [("prose", lines[k], "".join(v)) for k, v in texts.items() if "".join(v).strip()]
    for n in doc.iter():
        if n.tag in CODE_TAGS and not any(a.tag in CODE_TAGS for a in n.ancestors()):
            out.append(("code", n.line, n.text()))
        out += [("attr", n.line, v) for k, v in n.attrs.items() if v and k not in ("class", "id", "style")]
    return out


def package_findings(where: str, pieces: list[tuple[str, int, str]], bad: list[str], notes: list[str], others: set[str]):
    for kind, line, text in pieces:
        at = lambda o: f"{where}:{line + text.count(chr(10), 0, o)}" if line else where
        found: list[tuple[str, str, int]] = []
        for what, pattern, in_prose in PACKAGE_CONTEXTS:
            if kind == "prose" and not in_prose:
                continue
            for m in pattern.finditer(text):
                name = next(g for g in m.groups() if g is not None).rstrip(".")
                if what.startswith(("an import or require", "a CSS @import package path")) and not femto_like(name):
                    continue  # a local module or folder name, not a package
                found.append((what, name, m.start()))
        # Install commands, in prose too ("npm install femto.css"), a line continued with a backslash
        # read as one line (the same length, so offsets stay valid).
        joined = re.sub(r"\\\r?\n", lambda m: " " * len(m.group(0)), text)
        for m in INSTALL_COMMAND.finditer(joined):
            found += [("an install command", n, m.start()) for n in install_names(m.group(2) or "", m.group(3))]
        for what, name, o in found:
            if name == FEMTO_PACKAGE:
                continue
            if what == "a package named in prose" and name.lower() == "femto":
                continue  # "the femto package": femto itself, informally, not a package name
            if femto_like(name):
                hint = " (femto.css is a file name; the package is " + FEMTO_PACKAGE + ")" if name.lower() == "femto.css" else ""
                line_ = f"{at(o)}: {what} names {name!r}, not {FEMTO_PACKAGE}{hint}"
                if line_ not in bad:
                    bad.append(line_)
            else:
                others.add(name)
        # Composer: femto has none. A composer command, a Packagist URL or "install ... with Composer"
        # offers one and fails, unless it is Pico's (next to Pico, naming no femto package). A
        # sentence that only mentions Composer ("femto has no Composer package") is listed.
        femto_composer = {m.start() for m in COMPOSER_PACKAGE.finditer(text) if femto_like(m.group(1))}
        commands = {m.start() for m in COMPOSER_PACKAGE.finditer(text)}
        verbs = {m.start(1) for m in COMPOSER_OFFER.finditer(text)}
        pico = re.search(r"(?i)pico", text) is not None
        for m in COMPOSER.finditer(text):
            excerpt = " ".join(text[max(0, m.start() - 40):m.end() + 40].split())
            near_cmd = {o for o in commands if m.start() - 60 <= o <= m.end()}
            near = near_cmd | {o for o in verbs if m.start() - 60 <= o <= m.end()}
            negated = composer_negated(text, m.start())
            if pico and not (near & femto_composer):  # Pico's, unless it names femto
                line_ = f"{at(m.start())}: Composer next to Pico, read as Pico's package: …{excerpt}…"
                (notes if line_ not in notes else []).append(line_)
            elif near_cmd or (near and not negated):
                # A composer command or Packagist URL offers a package whatever the sentence says; an
                # install verb does unless its clause denies it ("You cannot install femto with Composer").
                line_ = f"{at(m.start())}: offers {m.group(0)}, but femto has no Composer package: …{excerpt}…"
                if line_ not in bad:
                    bad.append(line_)
            elif near:
                line_ = f"{at(m.start())}: says femto is not on {m.group(0)} (a negated sentence, not an offer): …{excerpt}…"
                (notes if line_ not in notes else []).append(line_)
            else:
                line_ = f"{at(m.start())}: mentions {m.group(0)} (femto has no Composer package; not an install offer): …{excerpt}…"
                (notes if line_ not in notes else []).append(line_)


def package_checks(ctx: Context, r: Result, repo: Path | None, commit: str):
    """Criterion 13: femto's package name and no Composer package, on every dist page and dist script
    (site/vendor/ copies excluded)."""
    dist = ctx.dist
    skip = (dist / "vendor",)
    bad: list[str] = []
    notes: list[str] = []
    others: set[str] = set()
    pages = files_under(dist, (".html",), skip)
    scripts = files_under(dist, (".js", ".mjs"), skip)
    for p in pages:
        package_findings(rel(ctx.root, p), page_texts(ctx.page(p)), bad, notes, others)
    for p in scripts:
        text = p.read_text(encoding="utf-8", errors="replace")
        package_findings(rel(ctx.root, p), [("script", line_of(text, o), v) for o, v in js_strings(text)], bad, notes, others)
    if repo is not None and commit:
        shown = git(repo, "show", f"{commit}:package.json")
        try:
            name = json.loads(shown.stdout).get("name") if shown.returncode == 0 else None
        except ValueError:
            name = None
        if name != FEMTO_PACKAGE:
            r.fail(f"femto's package.json at {commit[:8]} names {name!r}, not {FEMTO_PACKAGE} (the owner's name for now): ask the owner")
        if git(repo, "cat-file", "-e", f"{commit}:composer.json").returncode == 0:
            r.note(f"femto at {commit[:8]} still has a composer.json, but the owner says femto has no Composer package")
    r.fails(f"{len(bad)} place(s) name femto's package other than {FEMTO_PACKAGE}, or a Composer package:", bad, "more")
    if not bad:
        r.ok(f"{len(pages)} pages and {len(scripts)} scripts in dist/: every package name for femto is {FEMTO_PACKAGE}, "
             "and nothing names a Composer package")
    for line_ in capped(notes):
        r.note(line_)
    if others:
        r.note(f"other packages named (not femto, not judged): {', '.join(sorted(others)[:12])}" + (" ..." if len(others) > 12 else ""))


def content_checks(ctx: Context, r: Result) -> None:
    dist, vendor = ctx.dist, ctx.site / "vendor/femto"
    docs = dist / "docs.html"
    if not docs.is_file():
        r.not_yet("no dist/docs.html (npm run build writes it)")
        return
    src = ctx.source() or {}
    version, commit, tag = src.get("version", ""), src.get("commit", ""), src.get("tag", "none")
    doc = ctx.page(docs)
    main = next(iter(doc.find_all("main")), None) or next(iter(doc.find_all("body")), doc)
    text = main.text()
    attr_text = "\n".join(v for n in main.iter() for k, v in n.attrs.items() if k in ("href", "src", "content", "value"))

    # 1. Custom properties.
    declared, referenced = set(), set()
    for f in ("dist/femto.css", "dist/femto.colors.css"):
        if (vendor / f).is_file():
            d, ref = femto_names((vendor / f).read_text(encoding="utf-8"))
            declared |= d
            referenced |= ref
    if not declared:
        r.fail("site/vendor/femto/dist/femto.css is missing, so the --femto-* names cannot be checked")
    site_declared = set()
    for p in files_under(ctx.site / "assets/css", (".css",)):
        site_declared |= femto_names(p.read_text(encoding="utf-8", errors="replace"))[0]
    used = {}
    for m in re.finditer(r"--femto-[\w-]*", text):
        nxt = text[m.end() : m.end() + 1]
        used.setdefault((m.group(0), (nxt != "" and nxt in "<*{[") or m.group(0).endswith("-")), m.start())
    bad_names = []
    for (name, prefix), _ in sorted(used.items()):
        if prefix:
            stem = name.rstrip("-")
            if not any(d.startswith(stem) for d in declared | referenced):
                bad_names.append(f"{name}… (pattern): no femto name starts with it")
        elif name in declared:
            continue
        elif name in referenced:
            r.note(f"{name} is read by femto but declared nowhere in it (set by the page's script)")
        elif name in site_declared:
            bad_names.append(f"{name}: a site-internal token, not femto's")
        else:
            bad_names.append(f"{name}: declared in neither femto.css nor femto.colors.css")
    r.fails(f"{len(bad_names)} --femto-* name(s) in the docs are not femto's:", bad_names, "more names")
    if not bad_names and declared:
        r.ok(f"{len(used)} distinct --femto-* names in the docs, all femto's")

    # 2. Files and URLs.
    paths, bad_paths = set(), []
    blob = text + "\n" + attr_text
    for m in re.finditer(re.escape(FEMTO_PACKAGE) + r"(?:@[^/\s\"'<>]+)?/([^\s\"'<>,)]+)", blob):
        if not re.search(r"(?:npmjs\.(?:com|org)/package|jsdelivr\.com/package/npm|data\.jsdelivr\.com/v1/packages?/npm)/$",
                         blob[max(0, m.start() - 40):m.start()]):  # a package page or API URL: not a file path
            paths.add(m.group(1).rstrip(".:;!?"))  # a sentence's end is not part of the path
    for m in re.finditer(r"(?<![\w./@-])((?:dist|css)/[\w./<>*-]+\.css)\b", blob):
        paths.add(m.group(1))
    # A module path relative to femto's css/ folder, as a custom module set or a layered import
    # writes it (@import "tokens/base.css", @import url(themes/jade.css) layer(femto)): names a file
    # in css/. Only femto's own folders and femto.css are read this way, never the reader's files.
    modules = set()
    for m in re.finditer(r"@import\s+(?:url\(\s*)?[\"']?(?:\./)?((?:(?:" + "|".join(FEMTO_CSS_DIRS) + r")/[\w./-]+|femto(?:\.colors)?)\.css)\b", text):
        modules.add(m.group(1))
    pico_files = sorted(p for p in paths if re.search(r"(?:^|/)pico\.[\w.]*css$", p))
    for p in sorted(paths):
        if re.search(r"[<>*{]", p) or p in pico_files:
            continue
        if not (vendor / p).is_file():
            bad_paths.append(f"{p}: not a file in site/vendor/femto/")
    for p in sorted(modules):
        if not (vendor / "css" / p).is_file():
            bad_paths.append(f"@import {p}: not a module in site/vendor/femto/css/")
    if pico_files:
        r.note(f"{len(pico_files)} path(s) name Pico's own files, not femto's (the Migrating from Pico section's table), so "
               "they are not looked up in site/vendor/femto/: " + ", ".join(pico_files))
    refs, nlinks = set(), 0
    for m in re.finditer(re.escape(FEMTO_GITHUB) + r"/(?:blob|tree|raw|commit|archive)/(?:refs/(?:heads|tags)/)?([^/\s\"'<>#?]+)", blob):
        refs.add(re.sub(r"\.(?:zip|tar\.gz)$", "", m.group(1)))
        nlinks += 1
    for m in re.finditer(r"raw\.githubusercontent\.com/leoherzog/femto/([^/\s\"'<>#?]+)", blob):
        refs.add(m.group(1))
        nlinks += 1
    for ref in sorted(refs):
        if not ((len(ref) >= 7 and commit.startswith(ref)) or ref in tag.split(", ")):
            bad_paths.append(f"{FEMTO_GITHUB}/…/{ref}: not the vendored commit {commit[:8]} or tag {tag}")
    r.fails(f"{len(bad_paths)} femto file path(s), URL(s) or repository link(s) do not match the vendored femto:", bad_paths, "more")
    if not bad_paths:
        r.ok(f"{len(paths) - len(pico_files)} femto paths, {len(modules)} module @imports relative to css/ and {nlinks} "
             f"repository links ({', '.join(sorted(x[:8] for x in refs)) or 'no ref'}) match site/vendor/femto/ and SOURCE")

    # 3. Classes in example markup.
    femto_css = (vendor / "dist/femto.css").read_text(encoding="utf-8") if (vendor / "dist/femto.css").is_file() else ""
    colors_css = (vendor / "dist/femto.colors.css").read_text(encoding="utf-8") if (vendor / "dist/femto.colors.css").is_file() else ""
    femto_classes, color_classes = css_classes(femto_css), css_classes(colors_css)
    repo, _ = ctx.femto_repo(commit) if commit else (None, [])
    readme = git(repo, "show", f"{commit}:README.md").stdout if repo else ""
    if not readme:
        r.not_yet("femto's README at the vendored commit is not available (no femto checkout), so classes are unchecked")
    else:
        section = markdown_section(readme, "Classes and attributes")
        listed = set()
        for span in re.findall(r"`([^`]+)`", section):
            listed |= set(re.findall(r"(?<![\w-])\.([A-Za-z_][\w-]*)", span))
            for cls in re.findall(r"class=\"([^\"]*)\"", span):
                listed |= set(cls.split())
        example_classes: dict[str, str] = {}
        # The docs page's examples and HTML samples, and /examples' mockups (their declarative
        # shadow roots included) and samples: the example markup femto's classes are used in.
        scopes = [("docs.html", main)]
        if (dist / "examples.html").is_file():
            ex = ctx.page(dist / "examples.html")
            scopes.append(("examples.html", next(iter(ex.find_all("main")), None) or ex))
        for name, scope in scopes:
            for n in scope.iter():
                if n.tag != "#document" and example_container(n) is not None:
                    for c in n.classes():
                        example_classes.setdefault(c, f"{name}:{n.line}")
            for code in scope.find_all("code"):
                if re.search(r"language-(html|markup|jsx)", code.attrs.get("class", "")):
                    for cls in re.findall(r"class=\"([^\"]*)\"", code.text()):
                        for c in cls.split():
                            example_classes.setdefault(c, f"{name}:{code.line}")
        unlisted = [f".{c} ({where})" for c, where in sorted(example_classes.items())
                    if c in femto_classes and c not in listed and c not in color_classes]
        r.fails(f"{len(unlisted)} femto class(es) in example markup are not in README 'Classes and attributes' or femto.colors.css:", unlisted, "more classes")
        if not unlisted:
            r.ok(f"{len(example_classes)} classes in example markup (docs.html and /examples); every femto one is listed in the "
                 "README or is a color utility")
        site_only = sorted(c for c in example_classes if c not in femto_classes and c not in color_classes)
        if site_only:
            r.note(f"{len(site_only)} example classes femto does not style (site classes): {', '.join(site_only[:10])}" + (" ..." if len(site_only) > 10 else ""))

    # 4. Version strings.
    page_text = (next(iter(doc.find_all("body")), doc)).text()
    found, bad_versions = set(), []
    for m in re.finditer(re.escape(FEMTO_PACKAGE) + r"@(\d[\w.-]*)", page_text + "\n" + "\n".join(
            v for n in doc.iter() for v in n.attrs.values())):
        found.add(m.group(1).rstrip("."))
    for m in re.finditer(r"\bfemto(?:\.css)?\s+v?(\d+(?:\.\d+){0,2}(?:-[0-9A-Za-z.]+)?)", page_text, re.I):
        found.add(m.group(1).rstrip("."))
    for m in re.finditer(r"(?<![\w.])v?(\d+\.\d+\.\d+-[0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)", page_text):
        found.add(m.group(1))
    for v in sorted(found):
        if not version_ok(v, version):
            bad_versions.append(f"{v}: not {version} (SOURCE)")
    r.fails(f"{len(bad_versions)} femto version string(s) do not match SOURCE:", bad_versions)
    if not bad_versions:
        r.ok(f"femto version strings in docs.html ({', '.join(sorted(found)) or 'none'}) match SOURCE's {version}")

    # 5. The package name, and no Composer package (the owner, 2026-10-30).
    package_checks(ctx, r, repo, commit)

    # 6. No Pico: criterion 14's grep.
    hits, bad = pico_grep(ctx)
    r.fails(f"git grep -il pico lists {len(bad)} file(s) outside the allowed places:", bad, "more files")
    if not bad:
        r.ok("git grep -il pico lists only allowed places")

    # 7. femto's prerelease wording follows SOURCE's version.
    prerelease_checks(ctx, r, doc, version)

    # 8. The examples show their samples' markup; the homepage and /examples follow Quick start; the
    # "Used in" lines; the Pacifico subset.
    markup_pair_checks(ctx, r)
    homepage_checks(ctx, r)
    used_in_checks(ctx, r)
    pacifico_checks(ctx, r)

    # 9. Drift: the docs follow femto's files at the vendored commit.
    if repo is None:
        held = commit[:12] or "SOURCE's commit"
        r.not_yet(f"drift: no femto checkout holds {held}, so the docs cannot be compared with femto's files; pass --femto DIR "
                  "or set FEMTO_REPO")
    else:
        drift_checks(ctx, r, repo, commit, readme, main)
        femto_fact_checks(ctx, r, repo, commit)


# ---------------------------------------------------------------------------- criterion 13: prerelease wording

# femto's prerelease wording, as Quick start copies it from femto README's alpha note: a prerelease
# dist-tag (@alpha, in prose or in a package URL), the word prerelease, a release still to come
# ("until 3.0.0 is released", "before 3.0.0 ships"), the alpha as a thing to load ("load the alpha",
# "a later alpha") and a prerelease version by its number ("3.0.0-beta.N").
PRERELEASE_TAG = re.compile(r"(?:(?<![\w.@/-])|(?<=femto))@(alpha|beta|rc)\b", re.I)
PRERELEASE_WORDING = (
    ("a prerelease dist-tag", PRERELEASE_TAG),
    ("the word prerelease", re.compile(r"\bpre-?releases?\b", re.I)),
    ("a release still to come",
     re.compile(r"\b(?:until|once|before)\s+v?\d+\.\d+\.\d+\s+(?:is\s+(?:out|released|published)|ships|lands)\b", re.I)),
    ("an alpha, beta or release candidate to use",
     re.compile(r"\b(?:the|this|a later|is in)\s+(?:alpha|beta|release candidate)\b(?!\s+(?:channel|value|component))", re.I)),
    ("a prerelease version", re.compile(r"(?<![\w.])v?\d+\.\d+\.\d+-(?:alpha|beta|rc)\b", re.I)),
)
# The check proves its patterns on every run: each text here must be found as the kind it names, or,
# with None, not at all. The first ones are the skill's and its evals' wording at 3.0.0-beta.2; the
# innocent ones are a browser's channel, an eval's schema_version, a release's own number and femto's
# release notes.
PRERELEASE_CONTROLS = (
    ("npm install @leoherzog/femto@beta", "a prerelease dist-tag"),
    ("(@beta or 3.0.0-beta.N)", "a prerelease dist-tag"),
    ("While femto is in prerelease, Quick start says what to load", "the word prerelease"),
    ("Quick start's note on prereleases is the usual remedy", "the word prerelease"),
    ("Until 3.0.0 is released, @3 does not resolve", "a release still to come"),
    ("a version\n  that resolves before 3.0.0 ships, followed by", "a release still to come"),
    ("a version that resolves before 3.0.0 is released", "a release still to come"),
    ("since a later beta may rename things", "an alpha, beta or release candidate to use"),
    ("load the beta by its version", "an alpha, beta or release candidate to use"),
    ("pinned to 3.0.0-beta.N", "a prerelease version"),
    ("Chrome Beta and Firefox Beta, and the beta channel of Safari", None),
    ('schema_version: "1.1"', None),
    ("femto 3.0.0 is released under the MIT license, and @3 names it", None),
    ("the alpha value of a color, and the release notes", None),
    ("someone@beta.example and https://cdn.jsdelivr.net/npm/@beta/pkg", None),
)


def section_of(doc: Node, sid: str) -> Node | None:
    """The docs page's <section> around a section's h1#<sid>: the one that is a child of #content (each
    section file, as build.mjs wraps it), else the nearest section."""
    head = next((n for n in doc.iter() if n.attrs.get("id") == sid and not n.in_template()), None)
    if head is None:
        return None
    sections = [a for a in head.ancestors() if a.tag == "section"]
    return next((a for a in sections if a.parent is not None and a.parent.attrs.get("id") == "content"),
                sections[0] if sections else None)


def skill_texts(root: Path) -> list[Path]:
    """The skill's prose, which criterion 13 reads for femto's prerelease wording: SKILL.md, which the
    site also serves under dist/.well-known/ byte for byte (criterion 17), and each eval's case.yaml,
    prompt.md and graders. An eval's files/ are a project's files, whose pins criterion 17 holds."""
    evals = root / SKILL_EVALS
    cases = sorted(d for d in evals.iterdir() if d.is_dir()) if evals.is_dir() else []
    files = [root / SKILL_SOURCE]
    for case in cases:
        files += [case / "case.yaml", case / "prompt.md", *sorted((case / "graders").glob("*.md"))]
    return [p for p in files if p.is_file()]


def prerelease_wording(pieces: list[tuple[str, str]], tag: str = "") -> tuple[list[str], list[str]]:
    """(each place a text has PRERELEASE_WORDING, those of them that are a dist-tag other than @<tag>).
    A piece is (where, text); a where that ends with ":" is a file, and gets the match's line."""
    hits, stale, seen = [], [], set()
    for where, text in pieces:
        for what, pattern in PRERELEASE_WORDING:
            for m in pattern.finditer(text):
                at = f"{where}{line_of(text, m.start())}" if where.endswith(":") else where
                if (at, what, m.group(0).lower()) in seen:  # a code sample's text is also its block's prose
                    continue
                seen.add((at, what, m.group(0).lower()))
                line = f"{at}: {what}: …{' '.join(text[max(0, m.start() - 40):m.end() + 40].split())}…"
                hits.append(line)
                if pattern is PRERELEASE_TAG and m.group(1).lower() != tag:
                    stale.append(line)
    return hits, stale


def prerelease_checks(ctx: Context, r: Result, doc: Node, version: str) -> None:
    """Criterion 13: femto's prerelease wording follows SOURCE's version (docstring, 13)."""
    dist = ctx.dist
    skip = (dist / "vendor",)
    # The controls: each text of PRERELEASE_CONTROLS is found as its kind, or not at all.
    wrong = []
    for text, kind in PRERELEASE_CONTROLS:
        found = [h.split(": ", 2)[1] for h in prerelease_wording([("control", text)])[0]]
        if (kind is None and found) or (kind is not None and kind not in found):
            wrong.append(f"{text!r}: {'found as ' + ', '.join(found) if found else 'not found'}; expected "
                         f"{kind or 'nothing'}")
    r.fails(f"{len(wrong)} of the prerelease wording's controls (PRERELEASE_CONTROLS) are read wrongly, so the check "
            "proves nothing:", wrong)
    if not wrong:
        planted = sum(1 for _, kind in PRERELEASE_CONTROLS if kind)
        r.ok(f"controls: PRERELEASE_WORDING finds each of {planted} planted texts as its kind, and nothing in "
             f"{len(PRERELEASE_CONTROLS) - planted} innocent ones")
    pieces: list[tuple[str, str]] = []  # (where, text)
    for p in files_under(dist, (".html",), skip):
        pieces += [(f"{rel(ctx.root, p)}:{line}", text) for _, line, text in page_texts(ctx.page(p))]
    for p in files_under(dist, (".js", ".mjs"), skip):
        text = p.read_text(encoding="utf-8", errors="replace")
        pieces += [(f"{rel(ctx.root, p)}:{line_of(text, o)}", v) for o, v in js_strings(text)]
    skill = skill_texts(ctx.root)
    pieces += [(f"{rel(ctx.root, p)}:", p.read_text(encoding="utf-8", errors="replace")) for p in skill]
    tag = re.split(r"[.\d]", version.split("-", 1)[1], maxsplit=1)[0].lower() if "-" in version else ""  # alpha
    hits, stale = prerelease_wording(pieces, tag)
    if not tag:
        r.fails(f"{len(hits)} place(s) keep femto's prerelease wording, but SOURCE's version {version} is a release: delete the "
                "prerelease note from site/docs/sections/quick-start.html and the 'Until it is released' paragraphs from "
                f"theme-picker.html and migration.html, and reword {SKILL_SOURCE} and the evals' case.yaml, prompt.md and "
                "graders, wherever these are (README.md, When femto 3.0.0 is released):", list(dict.fromkeys(hits)), "more")
        if not hits:
            r.ok(f"SOURCE's version {version} is a release, and no page or script, nor the skill's {len(skill)} text files "
                 f"({SKILL_SOURCE}, the evals' case.yaml, prompt.md and graders), has femto's prerelease wording")
        return
    r.fails(f"{len(stale)} prerelease dist-tag(s) are not SOURCE's @{tag} ({version}): change them to @{tag}:", stale, "more")
    quick = section_of(doc, "quick-start")
    if quick is None:
        r.fail("docs.html has no Quick start section (h1#quick-start), so femto's prerelease note cannot be found")
        return
    note = [p for p in quick.find_all("p") if re.search(r"\bprereleases?\b", p.text(), re.I) and f"@{tag}" in p.text().lower()]
    pinned = f"{FEMTO_PACKAGE}@{version}" in quick.text()
    if not note:
        r.fail(f"SOURCE's version {version} is a prerelease, but Quick start has no paragraph naming prereleases and @{tag}: "
               "keep femto README's alpha note in site/docs/sections/quick-start.html")
    if not pinned:
        r.fail(f"Quick start does not name {FEMTO_PACKAGE}@{version}, the exact version to load while {version} is a "
               "prerelease (site/docs/sections/quick-start.html)")
    if note and pinned and not stale:
        r.ok(f"SOURCE's version {version} is a prerelease: Quick start keeps femto's prerelease note (line {note[0].line}) "
             f"and {FEMTO_PACKAGE}@{version}, and every dist-tag is @{tag}")


# ---------------------------------------------------------------------------- criterion 13: drift from femto

# The hand-written lists of theme colors (docstring, 13, drift (a)), by the source file to change.
THEME_LISTS = ("site/partials/head.html", "site/docs/sections/theme-picker.html", "site/docs/sections/themes.html",
               "site/docs/sections/colors.html", "site/assets/js/colors.js", "site/assets/js/picker.js", "site/examples.html")
# The lists a reader chooses a theme color from, which follow the Theme picker's swatch order (drift
# (a), order); the Themes table, a file reference, and the ?theme= script's array may be alphabetical.
README_UNDOCUMENTED = ("Contributing", "License")  # README H2s no docs section has to name (vendor.mjs too)
# colors.js's PALETTE literal, by its shape, which this drift check reads (build.mjs reads femto.colors.css).
PALETTE_FAMILY = re.compile(r'^ {2}(\w+): \["(\d+)",\n([^\]]*)\],$', re.M)


def string_arrays(text: str) -> list[tuple[int, list[str]]]:
    """(offset, values) of each array literal in a script whose items are all string literals."""
    toks, out = js_tokens(text), []
    for i, t in enumerate(toks):
        if t[0] != "punct" or t[3] != "[":
            continue
        values, j = [], i + 1
        while j < len(toks) and toks[j][0] == "str":
            values.append(toks[j][3])
            j += 1
            if j < len(toks) and toks[j][0] == "punct" and toks[j][3] == ",":
                j += 1
            else:
                break
        if values and j < len(toks) and toks[j][0] == "punct" and toks[j][3] == "]":
            out.append((t[1], values))
    return out


def readme_headings(text: str) -> list[tuple[int, str]]:
    """(level, text) of each H2 and H3 in a README, as vendor.mjs's readme() reads them: a fenced code
    block's lines are never headings, and a closing #s run is dropped."""
    out, fence = [], None
    for line in text.split("\n"):
        if fence:
            close = re.match(r"^ {0,3}(`{3,}|~{3,})[ \t]*$", line)
            if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= len(fence):
                fence = None
            continue
        opened = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opened:
            fence = opened.group(1)
            continue
        m = re.match(r"^ {0,3}(#{2,3})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$", line)
        if m and m.group(2):
            out.append((len(m.group(1)), m.group(2)))
    return out


def drift_checks(ctx: Context, r: Result, repo: Path, commit: str, readme: str, main: Node) -> None:
    """Criterion 13: the docs follow femto's files at the vendored commit (docstring, 13, drift)."""
    root, site, short = ctx.root, ctx.site, commit[:8]
    tree = [p for p in git(repo, "ls-tree", "-r", "--name-only", "--full-tree", commit, "--", "css").stdout.split("\n") if p]
    themes = sorted(PurePosixPath(p).stem for p in tree if PurePosixPath(p).parent.as_posix() == "css/themes" and p.endswith(".css"))
    options = sorted(PurePosixPath(p).stem for p in tree if PurePosixPath(p).parent.as_posix() == "css/options" and p.endswith(".css"))
    colors = set(themes) | {"azure"}

    # (a) Hand-written lists of theme colors: (file, what, colors in order, may it leave azure out).
    lists: list[tuple[str, str, list[str], bool]] = []
    shapes: list[str] = []  # a list whose shape the check expects and cannot find

    def scripts_of(path: str) -> list[tuple[str, int, str]]:  # (where, line, script) for a JS file or HTML's inline scripts
        p = root / path
        if not p.is_file():
            return []
        if p.suffix == ".js":
            return [(path, 1, p.read_text(encoding="utf-8", errors="replace"))]
        return [(f"{path}:{n.line}", n.line, n.text()) for n in parse_html(p.read_text(encoding="utf-8", errors="replace")).iter()
                if n.tag == "script" and "src" not in n.attrs and script_kind(n) in ("classic", "module")]

    js_files = [rel(root, p) for p in files_under(site, (".js", ".mjs"), (site / "vendor",))]
    html_files = [rel(root, p) for p in files_under(site, (".html",), (site / "vendor",))]
    known = colors | set(COLORS)
    for path in js_files + html_files:
        for where, line0, text in scripts_of(path):
            for o, values in string_arrays(text):
                if sum(v in known for v in values) >= 3:
                    lists.append((path, f"the array at line {line0 + line_of(text, o) - 1}", values, True))
    if not any(path == "site/partials/head.html" for path, _, _, _ in lists):
        shapes.append("site/partials/head.html: no array of color names in an inline script (the ?theme= script's colors)")

    def page(path: str) -> Node | None:
        p = root / path
        return parse_html(p.read_text(encoding="utf-8", errors="replace")) if p.is_file() else None

    bad: list[str] = []
    picker = page("site/docs/sections/theme-picker.html")
    box = next((n for n in picker.iter() if "data-version-picker" in n.attrs), None) if picker else None
    if box is None:
        shapes.append("site/docs/sections/theme-picker.html: no element with data-version-picker (the swatch links)")
    else:
        found = []
        for a in box.find_all("a"):
            c = next((x.removeprefix("femto-background-") for x in a.classes() if re.fullmatch(r"femto-background-[a-z]+", x)), None)
            if c is None:
                continue
            found.append(c)
            want = "/docs#theme-picker" if c == "azure" else f"/docs?theme={c}#theme-picker"
            if a.attrs.get("href") != want or a.attrs.get("aria-label") != c.capitalize():
                bad.append(f"site/docs/sections/theme-picker.html:{a.line}: the {c} swatch has href {a.attrs.get('href')!r} and "
                           f"aria-label {a.attrs.get('aria-label')!r}; it needs {want!r} and {c.capitalize()!r}")
        lists.append(("site/docs/sections/theme-picker.html", "the swatch links", found, False))
    # The Themes table: a row per color, its swatch and name, then its file in css/themes/ (azure's
    # may say it is built in instead, as femto's README does).
    table = page("site/docs/sections/themes.html")
    rows = [tr for tr in table.find_all("tr") if any(x.startswith("femto-background-") for sp in tr.find_all("span")
                                                     for x in sp.classes())] if table else []
    if not rows:
        shapes.append("site/docs/sections/themes.html: no table row with a femto-background-<color> swatch (the colors)")
    else:
        found = []
        for tr in rows:
            c = next(x.removeprefix("femto-background-") for sp in tr.find_all("span") for x in sp.classes()
                     if x.startswith("femto-background-"))
            cells = [" ".join(td.text().split()) for td in tr.find_all("td")]
            found.append(c)
            want = f"css/themes/{c}.css"
            if cells[:1] != [c.capitalize()] or not (cells[1:2] == [want] or (c == "azure" and cells[1:2] == ["Built in"])):
                bad.append(f"site/docs/sections/themes.html:{tr.line}: the {c} row reads {' | '.join(cells)!r}; it needs "
                           f"{c.capitalize()!r} and {want!r}" + (" or 'Built in'" if c == "azure" else ""))
        lists.append(("site/docs/sections/themes.html", "the table of colors and their css/themes/ files", found, False))
    grid = page("site/docs/sections/colors.html")
    families = [a for a in grid.iter() if "family" in a.classes()] if grid else []
    grid_shades: dict[str, list[str]] = {}
    if not families:
        shapes.append("site/docs/sections/colors.html: no .family (the palette's families)")
    else:
        found = []
        for art in families:
            head = next(iter(art.find_all("header")), None)
            c = next((x.removeprefix("femto-background-") for x in (head.classes() if head else [])
                      if re.fullmatch(r"femto-background-[a-z]+", x)), None)
            if c is None:
                bad.append(f"site/docs/sections/colors.html:{art.line}: a family whose header has no femto-background-<color> class")
                continue
            found.append(c)
            if " ".join(head.text().split()) != c.capitalize():
                bad.append(f"site/docs/sections/colors.html:{head.line}: the {c} family's header reads {head.text().strip()!r}, "
                           f"not {c.capitalize()!r}")
            odd = []
            for b in art.find_all("button"):
                m = next((re.fullmatch(rf"femto-background-{c}-(\d+)", x) for x in b.classes()
                          if re.fullmatch(rf"femto-background-{c}-\d+", x)), None)
                if m is None or b.text().strip() != m.group(1):
                    odd.append(str(b.line))
                    continue
                grid_shades.setdefault(c, []).append(m.group(1))
            if odd:
                bad.append(f"site/docs/sections/colors.html: {len(odd)} of the {c} family's swatch buttons are not "
                           f"femto-background-{c}-<shade> showing their shade (lines {', '.join(odd[:6])}"
                           + (" ..." if len(odd) > 6 else "") + ")")
        lists.append(("site/docs/sections/colors.html", "the family headers", found, False))
    # /examples' theme select: each option's text its name capitalized, azure selected.
    ordered: list[tuple[str, str, list[str]]] = []
    ex = page("site/examples.html")
    holder = next((n for n in ex.iter() if "data-examples-theme" in n.attrs), None) if ex else None
    select = next(iter(holder.find_all("select")), None) if holder else None
    if select is None:
        shapes.append("site/examples.html: no select in p[data-examples-theme] (the theme select)")
    else:
        options_ = select.find_all("option")
        found = [o.attrs.get("value", "") for o in options_]
        for o in options_:
            if collapse(o.text()) != o.attrs.get("value", "").capitalize():
                bad.append(f"site/examples.html:{o.line}: the theme select's {o.attrs.get('value')!r} option reads "
                           f"{collapse(o.text())!r}, not {o.attrs.get('value', '').capitalize()!r}")
        chosen = [o.attrs.get("value") for o in options_ if "selected" in o.attrs]
        if chosen != ["azure"]:
            bad.append(f"site/examples.html:{select.line}: the theme select has {', '.join(map(str, chosen)) or 'no option'} "
                       "selected; azure, the default, must be the one option selected")
        lists.append(("site/examples.html", "the theme select's options", found, False))
        ordered.append(("site/examples.html", "the theme select's options", found))
    demo_path = "site/assets/js/demo.js"
    demo = (root / demo_path).read_text(encoding="utf-8", errors="replace") if (root / demo_path).is_file() else ""
    at = re.search(r"\bconst THEMES\s*=\s*\[", demo)
    themes_js = next((v for o, v in string_arrays(demo) if at and o == at.end() - 1), None)
    if themes_js is None:
        shapes.append(f"{demo_path}: no `const THEMES = [...]` array of strings (the homepage's swatches)")
    else:
        ordered.append((demo_path, "THEMES (and SWATCHES, which follows it)", themes_js))
        if not re.search(r"\.checked\s*=\s*\w+\s*===\s*[\"']azure[\"']", demo):
            bad.append(f"{demo_path}: no swatch is checked for azure, the default (`radio.checked = color === \"azure\"`)")
    js_path = "site/assets/js/colors.js"
    js = (root / js_path).read_text(encoding="utf-8", errors="replace") if (root / js_path).is_file() else ""
    shades_m = re.search(r"^const SHADES = (\[[^\]]*\]);$", js, re.M)
    palette = [(m.group(1), m.group(2), re.findall(r'"([\da-f]{6}) ', m.group(3)), line_of(js, m.start()))
               for m in PALETTE_FAMILY.finditer(js)]
    if not shades_m or not palette:
        shapes.append(f"{js_path}: no SHADES array or PALETTE families in the shape the drift check reads (`  <name>: [\"<main>\",`)")
    else:
        lists.append((js_path, "PALETTE's families", [f for f, _, _, _ in palette], False))
    for path in THEME_LISTS:
        if not any(p == path for p, _, _, _ in lists) and not any(s.startswith(path) for s in shapes) and path != "site/assets/js/picker.js":
            shapes.append(f"{path}: no list of theme colors found")
    for path, what, found, omit in lists:
        dups = sorted({c for c in found if found.count(c) > 1})
        lack = sorted(colors - set(found) - ({"azure"} if omit else set()))
        extra = sorted(set(found) - colors)
        if lack or extra or dups:
            bad.append(f"{path}: {what} " + "; ".join(x for x in (
                f"lacks {', '.join(lack)}" if lack else "", f"has {', '.join(extra)}, not in femto's css/themes/" if extra else "",
                f"repeats {', '.join(dups)}" if dups else "") if x)
                + f" (femto {short}: {', '.join(sorted(colors))})")
    reference = next((f for p, w, f, _ in lists if p == "site/docs/sections/theme-picker.html"), None)
    misordered = [f"{path}: {what} run {', '.join(found)}; list them in the Theme picker's swatch order "
                  f"(site/docs/sections/theme-picker.html): {', '.join(reference)}"
                  for path, what, found in ordered if reference and sorted(found) == sorted(reference) and found != reference]
    r.fails(f"drift: {len(misordered)} list(s) a reader chooses a theme color from are not in the Theme picker's order:", misordered)
    if reference and not misordered:
        which = "; ".join(p.removeprefix("site/") + ": " + w for p, w, _ in ordered)
        r.ok(f"drift: {len(ordered)} lists a reader chooses a theme color from follow the Theme picker's {len(reference)} swatches "
             f"in order ({which}), with azure the one selected or checked, and the select's options named by their color, "
             "capitalized")
    r.fails(f"drift: {len(shapes)} hand-written list(s) of theme colors not found where the check reads them; update the "
            "file or THEME_LISTS' readers:", shapes)
    r.fails(f"drift: {len(bad)} hand-written list(s) of theme colors do not match femto's css/themes/ at {short} plus azure; "
            "change the file named:", bad, "more")
    if not bad and not shapes:
        r.ok(f"drift: {len(lists)} hand-written lists of theme colors equal femto's {len(colors)} at {short} ("
             + "; ".join(f"{p.removeprefix('site/')}: {w}" for p, w, _, _ in lists) + ")")

    # (b) PALETTE's hex values and the Colors grid's shades are femto.colors.css's.
    css_path = next((p for p in ("css/femto.colors.css", "dist/femto.colors.css")
                     if git(repo, "cat-file", "-e", f"{commit}:{p}").returncode == 0), None)
    css = git(repo, "show", f"{commit}:{css_path}").stdout if css_path else ""
    code, _, _ = scan_css(css)
    shaded = {(m.group(1), m.group(2)): m.group(3).lower()
              for m in re.finditer(r"--femto-color-([a-z]+)-(\d+)\s*:\s*(#[0-9a-fA-F]{6})\b", code)}
    main_hex = {m.group(1): m.group(2).lower() for m in re.finditer(r"--femto-color-([a-z]+)\s*:\s*(#[0-9a-fA-F]{6})\b", code)}
    bad = []
    if not shaded:
        bad.append(f"femto's femto.colors.css at {short} has no --femto-color-<family>-<shade>: #rrggbb values")
    elif shades_m and palette:
        try:
            shades = [str(x) for x in json.loads(shades_m.group(1))]
        except ValueError:
            shades = []
        femto_families = list(dict.fromkeys(f for f, _ in shaded))
        femto_shades = {f: [s for g, s in shaded if g == f] for f in femto_families}
        want_shades = sorted({s for v in femto_shades.values() for s in v}, key=int)
        if sorted(shades, key=lambda x: int(x) if x.isdigit() else -1) != want_shades:
            bad.append(f"{js_path}: SHADES is {', '.join(shades)}; femto.colors.css's shades are {', '.join(want_shades)}")
        else:
            for family, main_shade, hexes, line in palette:
                where = f"{js_path}:{line}: PALETTE.{family}"
                if family not in femto_shades:
                    continue  # (a) names it
                if len(hexes) != len(shades):
                    bad.append(f"{where} has {len(hexes)} colors, not {len(shades)}")
                    continue
                wrong = [f"{s} is #{h}, femto's {shaded[(family, s)]}" for s, h in zip(shades, hexes)
                         if (family, s) in shaded and f"#{h}" != shaded[(family, s)]]
                if wrong:
                    bad.append(f"{where}: " + "; ".join(wrong[:4]) + (f"; and {len(wrong) - 4} more" if len(wrong) > 4 else ""))
                main_color = shaded.get((family, main_shade))
                if main_hex.get(family) and main_color != main_hex[family]:
                    bad.append(f"{where}: its main shade {main_shade} is {main_color}, but femto's --femto-color-{family} is "
                               f"{main_hex[family]} (" + ", ".join(s for (f, s), h in shaded.items()
                                                                  if f == family and h == main_hex[family]) + ")")
            order = [f for f, _, _, _ in palette if f in femto_families]
            if order != [f for f in femto_families if f in order]:
                r.note(f"drift: {js_path}: PALETTE's families are not in femto.colors.css's order ({', '.join(femto_families)})")
        for family, got in sorted(grid_shades.items()):
            want = femto_shades.get(family)
            if want is not None and sorted(got, key=int) != sorted(want, key=int):
                lack, extra = sorted(set(want) - set(got), key=int), sorted(set(got) - set(want), key=int)
                bad.append(f"site/docs/sections/colors.html: the {family} family's swatches "
                           + "; ".join(x for x in (f"lack {', '.join(lack)}" if lack else "",
                                                   f"have {', '.join(extra)}, not femto's" if extra else "",
                                                   "repeat a shade" if len(got) != len(set(got)) else "") if x)
                           + f" (femto.colors.css: {len(want)} shades)")
    r.fails(f"drift: {len(bad)} palette value(s) differ from femto's {css_path or 'femto.colors.css'} at {short}; change the "
            "file named:", bad, "more")
    if not bad and shaded and palette:
        r.ok(f"drift: {js_path}'s PALETTE ({len(palette)} families, {sum(len(h) for _, _, h, _ in palette)} hex values and "
             f"each main shade) and the Colors grid's {sum(len(v) for v in grid_shades.values())} swatches equal femto's "
             f"{css_path} at {short}")

    # (c) Every option file is named in the docs page.
    text = main.text()
    unnamed = [f"css/options/{o}.css" for o in options if not re.search(rf"(?<![\w-]){re.escape(o)}\.css\b", text)]
    r.fails(f"drift: {len(unnamed)} of femto's css/options/ files at {short} are named nowhere in docs.html's main; describe "
            "each in site/docs/sections/options.html:", unnamed)
    if options and not unnamed:
        r.ok(f"drift: all {len(options)} of femto's option files at {short} are named in docs.html ({', '.join(options)})")
    elif not options:
        r.note(f"drift: femto has no css/options/*.css at {short}")

    # (d) site/docs/menu.json's readme keys name femto README's headings.
    heads = readme_headings(readme)
    texts = {t for _, t in heads}
    menu_path = site / "docs/menu.json"
    try:
        menu = json.loads(menu_path.read_text(encoding="utf-8"))
        sections = [s for c in menu.get("categories", []) for s in c.get("sections", [])]
    except (OSError, ValueError, AttributeError) as exc:
        r.fail(f"drift: site/docs/menu.json cannot be read for its readme keys: {exc}")
        return
    names: dict[str, list[str]] = {}
    bad = []
    for s in sections:
        key = s.get("readme")
        if key is True:
            # readme true: the migration section names its file's h1, since criterion 14 keeps that
            # name out of menu.json (vendor.mjs's readmeNames(), the same rule).
            f = site / "docs/sections" / f"{s.get('id')}.html"
            h1 = next(iter(parse_html(f.read_text(encoding="utf-8")).find_all("h1")), None) if f.is_file() else None
            keys = [" ".join(h1.text().split())] if h1 is not None else []
            if h1 is None:
                bad.append(f"section {s.get('id')!r}: readme is true, but site/docs/sections/{s.get('id')}.html has no h1 to name")
        elif key is None:
            keys = []
        elif isinstance(key, str) or (isinstance(key, list) and key and all(isinstance(k, str) for k in key)):
            keys = [key] if isinstance(key, str) else key
        else:
            bad.append(f"section {s.get('id')!r}: readme is {key!r}, not true, a heading's text or a list of them")
            keys = []
        for k in keys:
            names.setdefault(k, []).append(f"#{s.get('id')}")
    stale = [f"{k!r} ({', '.join(ids)})" for k, ids in names.items() if k not in texts]
    unnamed = [t for level, t in heads if level == 2 and t not in README_UNDOCUMENTED and t not in names]
    if not any("readme" in s for s in sections):
        r.fail("drift: no section in site/docs/menu.json has a readme key, so femto README's headings are unmapped: give each "
               "section that describes a README section its heading's text (\"readme\": \"Themes\")")
    r.fails(f"drift: {len(bad)} readme key(s) in site/docs/menu.json are not true, a string or a list of strings:", bad)
    r.fails(f"drift: {len(stale)} readme key(s) in site/docs/menu.json name no H2 or H3 of femto's README at {short}; change "
            "them to its headings' exact text:", stale, "more")
    r.fails(f"drift: {len(unnamed)} H2(s) of femto's README at {short} are named by no section's readme key in "
            "site/docs/menu.json; name each in a section, or write a section for it:", unnamed, "more")
    if names and not stale and not unnamed and not bad:
        r.ok(f"drift: every README H2 at {short} but {' and '.join(README_UNDOCUMENTED)} is named by a section's readme key, "
             f"and all {len(names)} names are README headings")


# ---------------------------------------------------------------------------- criterion 13: what the site states about femto

# The facts the docs state about femto's files at the vendored commit (docstring, 13, femto's facts):
# the Tokens table and its counts, each section's "reads" line, the module map, the Elements index,
# the homepage's swatches and the prose counts. Each is read from femto's files with git, as the
# drift checks are, and each failure line starts with "drift:" and names the file to change.


def femto_blobs(ctx: Context, repo: Path, commit: str, paths: list[str]) -> dict[str, bytes]:
    """femto's files at commit, by path from femto's root, read with one git cat-file call; a path
    that is not there is left out."""
    cache = ctx.cache.setdefault(f"blobs:{repo}:{commit}", {})
    want = [p for p in dict.fromkeys(paths) if p not in cache]
    if want:
        shas: dict[str, str] = {}
        for line in filter(None, git(repo, "ls-tree", "-z", "--full-tree", commit, "--", *want).stdout.split("\0")):
            meta, path = line.split("\t", 1)
            _, kind, sha = meta.split()
            if kind == "blob":
                shas[path] = sha
        for path, data in zip(shas, read_blobs(repo, list(shas.values())) if shas else []):
            cache[path] = data
        for p in want:
            cache.setdefault(p, None)
    return {p: cache[p] for p in paths if cache.get(p) is not None}


CSS_NAMED = {"white": (255.0, 255.0, 255.0, 1.0), "black": (0.0, 0.0, 0.0, 1.0)}


def css_rgba(value: str | None) -> tuple[float, float, float, float] | None:
    """A CSS color as (r, g, b, alpha), from a hex color, rgb() or rgba() (commas or spaces, numbers
    or percentages) or white or black; None for anything else (light-dark(), var())."""
    v = (value or "").strip().lower()
    if v in CSS_NAMED:
        return CSS_NAMED[v]
    m = re.fullmatch(r"#([0-9a-f]{3,8})", v)
    if m:
        h = m.group(1)
        h = "".join(c * 2 for c in h) if len(h) in (3, 4) else h
        if len(h) not in (6, 8):
            return None
        parts = [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]
        return (float(parts[0]), float(parts[1]), float(parts[2]), parts[3] / 255 if len(parts) == 4 else 1.0)
    m = re.fullmatch(r"rgba?\((.*)\)", v)
    parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p] if m else []
    if len(parts) not in (3, 4):
        return None
    out = []
    for i, p in enumerate(parts):
        try:
            out.append(float(p[:-1]) * (2.55 if i < 3 else 0.01) if p.endswith("%") else float(p))
        except ValueError:
            return None
    return (out[0], out[1], out[2], out[3] if len(out) == 4 else 1.0)


def same_color(a, b) -> bool:
    return a is not None and b is not None and all(abs(x - y) < 1e-6 for x, y in zip(a, b))


def contrast(a, b) -> float:
    """WCAG 2's contrast ratio of two opaque colors."""
    def lum(c):
        ch = [x / 255 for x in c[:3]]
        ch = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def type_selectors(prelude: str) -> set[str]:
    """The element names a selector list matches by type: identifiers that are not a class, an id, a
    pseudo-class or an attribute (a pseudo-class argument such as :lang(ar) adds a harmless name)."""
    s = re.sub(r"\[[^\]]*\]", "", prelude)
    return {m.group(1).lower() for m in re.finditer(r"(?<![\w.#:\\-])([a-zA-Z][a-zA-Z0-9-]*)(?![\w(-])", s)}


def femto_facts(ctx: Context, repo: Path, commit: str) -> dict:
    """What the docs state about femto, measured at commit: css/femto.css's @import list and lines,
    each module's size, opening sentence, tokens read and type selectors, the tokens declared, the
    theme and option files, each theme's --femto-primary-background, and femto.colors.css's shades."""
    key = f"facts:{repo}:{commit}"
    if key in ctx.cache:
        return ctx.cache[key]
    tree = [p for p in git(repo, "ls-tree", "-r", "--name-only", "--full-tree", commit, "--", "css").stdout.split("\n") if p]
    in_dir = lambda d: sorted(PurePosixPath(p).stem for p in tree if PurePosixPath(p).parent.as_posix() == d and p.endswith(".css"))
    themes, options = in_dir("css/themes"), in_dir("css/options")
    entry = femto_blobs(ctx, repo, commit, ["css/femto.css"]).get("css/femto.css", b"").decode("utf-8", "replace")
    code = scan_css(entry)[0]
    imports = re.findall(r"""@import\s+(?:url\(\s*)?["']([^"']+)["']""", code)
    blobs = femto_blobs(ctx, repo, commit, [f"css/{p}" for p in imports] + [f"css/themes/{t}.css" for t in themes]
                        + ["css/femto.colors.css"])
    modules = {p: blobs[f"css/{p}"] for p in imports if f"css/{p}" in blobs}
    declared: set[str] = set()
    reads, summary, types = {}, {}, {}
    for p, data in modules.items():
        text = data.decode("utf-8", "replace")
        plain, masked, _ = scan_css(text)
        declared |= set(re.findall(r"(--femto-[\w-]+)\s*:", plain))
        reads[p] = sorted(set(re.findall(r"var\(\s*(--femto-[\w-]+)", plain)))
        for _, prelude in rule_preludes(masked):
            if not prelude.startswith("@"):
                for name in type_selectors(prelude):
                    types.setdefault(name, set()).add(p)
        # The first sentence of the file's opening comment: its lines joined with their " * "
        # prefixes removed, whitespace collapsed, up to the first ". " or the comment's end.
        m = re.match(r"\s*/\*!?(.*?)\*/", text, re.S)
        body = " ".join(" ".join(re.sub(r"^\s*\*(?!/) ?", "", line) for line in m.group(1).split("\n")).split()) if m else ""
        cut = body.find(". ")
        summary[p] = body if cut < 0 else body[:cut + 1]
    tokens = sorted(d for d in declared if not re.match(r"--femto-(?:light|dark)-", d))
    paired = sorted(d for d in tokens if f"--femto-light-{d[8:]}" in declared and f"--femto-dark-{d[8:]}" in declared)
    primary = {}
    for t in themes:
        m = re.search(r"--femto-primary-background\s*:\s*([^;}]+)", scan_css(blobs.get(f"css/themes/{t}.css", b"").decode("utf-8", "replace"))[0])
        primary[t] = m.group(1).strip() if m else None
    colors = scan_css(blobs.get("css/femto.colors.css", b"").decode("utf-8", "replace"))[0]
    shaded = {(m.group(1), m.group(2)): m.group(3) for m in re.finditer(r"--femto-color-([a-z]+)-(\d+)\s*:\s*(#[0-9a-fA-F]{3,8})\b", colors)}
    light = css_rgba(next(iter(re.findall(r"--femto-color-light\s*:\s*([^;}]+)", colors)), None))
    # The shades whose .femto-background-<family>-<shade> sets femto's light text color with a
    # contrast below 4.5:1 (the Colors section's "On 31 shades" sentence).
    low = sorted(f"{f}-{s}" for f, s, which in re.findall(
        r"\.femto-background-([a-z]+)-(\d+)\s*\{[^}]*?(?<![\w-])color\s*:\s*var\(\s*--femto-color-(light|dark)\s*\)", colors)
        if which == "light" and light and (f, s) in shaded and contrast(light, css_rgba(shaded[(f, s)])) < 4.5)
    families = list(dict.fromkeys(f for f, _ in shaded))
    shades = sorted({s for _, s in shaded}, key=int)
    facts = {"imports": imports, "import_lines": [l.strip() for l in code.split("\n") if l.strip().startswith("@import")],
             "sizes": {p: len(d) for p, d in modules.items()}, "summary": summary, "reads": reads, "types": types,
             "declared": declared, "tokens": tokens, "paired": paired,
             "pair_props": sorted(d for d in declared if re.match(r"--femto-(?:light|dark)-", d)),
             "themes": themes, "options": options, "primary": primary, "families": families, "shades": shades,
             "swatches": len(shaded), "low_contrast": low}
    ctx.cache[key] = facts
    return facts


def section_source(ctx: Context, sid: str) -> tuple[str, Path]:
    return f"site/docs/sections/{sid}.html", ctx.site / "docs/sections" / f"{sid}.html"


def code_after(text: str, heading: str) -> str | None:
    """The unescaped text of the first <code class="language-…"> after <h2>heading</h2> in raw HTML."""
    m = re.search(rf"<h2>{re.escape(heading)}</h2>", text)
    c = re.compile(r'<code class="language-[\w-]+">(.*?)</code>', re.S).search(text, m.end()) if m else None
    return html.unescape(c.group(1)) if c else None


TEMPLATE_TAG = re.compile(r"<(/?)template\b[^>]*>", re.I)


def inner_root(text: str, start: int) -> tuple[int, int] | None:
    """The raw markup of the second, nested declarative shadow root after offset start, as the
    homepage's block and /examples' mockups write it (div > template > div > template): (start, end)."""
    outer = TEMPLATE_TAG.search(text, start)
    inner = TEMPLATE_TAG.search(text, outer.end()) if outer and not outer.group(1) else None
    if not inner or inner.group(1):
        return None
    depth = 0
    for m in TEMPLATE_TAG.finditer(text, inner.start()):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return inner.end(), m.start()
    return None


def collapse(s: str) -> str:
    return " ".join(s.split())


# Criterion 13: a docs example (an <article> whose last child is its footer.code sample) and the
# markup its sample shows are compared as femto reads them (markup_projection): the same elements
# and text, the same classes, and the same attributes but those that only name or link things, which
# the live copy changes on purpose: Decision 13 prefixes its ids and names with the section's id,
# a few of its links go to /docs (the Tooltip example's, the Theme picker's), its fields carry labels
# and placeholders a sample leaves out (the Color schemes and Theme picker forms'), and the site's
# data- hooks bind its widgets; a live <form> also has method="dialog", which its sample leaves
# out (structure_checks: no example form submits). Comments are dropped, and a
# sample's "..." stands for any text or any content. A pair that differs in what femto styles,
# on purpose, is listed here with the reason: (section file, the article's aria-label): reason.
MARKUP_NOT_COMPARED = {"id", "name", "for", "href", "src", "alt", "placeholder", "list", "form", "aria-label", "aria-labelledby",
                       "aria-describedby", "aria-controls", "loading"}
FEMTO_DATA_ATTRS = {"data-theme", "data-tooltip", "data-placement"}  # the data- attributes femto reads
MARKUP_DIFFERS = {
    ("checkboxes", "Indeterminate checkbox example"): "the sample sets indeterminate with an inline script; docs.js sets it here",
    ("css-variables", "CSS variables example"): "the sample sets the tokens on :root; the live copy scopes them to #css-var-example, or they would restyle the page",
    ("media", "Inline SVG example"): "the sample also shows <video>, <audio> and <iframe>, which would load media files from another origin (criterion 15)",
}
ELLIPSIS = ("...", "…")


def markup_projection(nodes: list, live: bool = False) -> list:
    """The nodes as femto reads them. live: they are the live copy, whose <form>s have the
    method="dialog" their samples leave out."""
    out: list = []
    for c in nodes:
        if isinstance(c, str):
            t = collapse(c)
            if t:
                if out and out[-1][0] == "#text":
                    out[-1] = ("#text", out[-1][1] + " " + t)
                else:
                    out.append(("#text", t))
            continue
        attrs = []
        for k, v in c.attrs.items():
            if k in MARKUP_NOT_COMPARED or (k.startswith("data-") and k not in FEMTO_DATA_ATTRS):
                continue
            if live and c.tag == "form" and k == "method" and v == "dialog":
                continue
            v = " ".join(sorted(v.split())) if k == "class" else re.sub(r"\s*([:;])\s*", r"\1", collapse(v)).rstrip(";") if k == "style" else collapse(v)
            attrs.append((k, v))
        out.append((c.tag, tuple(sorted(attrs)), markup_projection(c.children, live)))
    return out


def markup_difference(live: list, shown: list, path: str = "") -> str | None:
    """Where the live projection first differs from the sample's, or None."""
    if len(shown) == 1 and shown[0][0] == "#text" and shown[0][1] in ELLIPSIS:
        return None
    if len(live) != len(shown):
        names = lambda xs: ", ".join(f"<{x[0]}>" if x[0] != "#text" else "text" for x in xs[:6]) + (" ..." if len(xs) > 6 else "")
        return f"{path or 'the top'}: {len(live)} node(s) live ({names(live)}), {len(shown)} in the sample ({names(shown)})"
    for a, b in zip(live, shown):
        if a[0] != b[0]:
            return f"{path or 'the top'}: <{a[0]}> live, <{b[0]}> in the sample"
        if a[0] == "#text":
            pattern = ".*".join(re.escape(x) for x in re.split(r"\.\.\.|…", b[1]))
            if not re.fullmatch(pattern, a[1]):
                return f"{path or 'the top'}: the text {a[1][:50]!r} live, {b[1][:50]!r} in the sample"
            continue
        if a[1] != b[1]:
            return f"{path}/{a[0]}: attributes {dict(a[1])} live, {dict(b[1])} in the sample"
        d = markup_difference(a[2], b[2], f"{path}/{a[0]}")
        if d:
            return d
    return None


ARTICLE_TAG = re.compile(r"<(/?)article\b[^>]*>", re.I)
CODE_FOOTER = re.compile(r'<footer class="code\b[^"]*"[^>]*>.*?</footer>', re.S)
HTML_SAMPLE = re.compile(r'<code class="language-html">(.*?)</code>', re.S)
FEMTO_LINK = '<link rel="stylesheet" href="/vendor/femto/dist/femto.min.css">'
LIVE_FORM_METHOD = re.compile(r'(<form\b[^>]*?) method="dialog"')  # a live form's method, which its sample leaves out


def markup_pair_checks(ctx: Context, r: Result) -> None:
    """Criterion 13: every live example shows the markup its sample shows (MARKUP_DIFFERS), on /docs and
    on /examples, and the homepage's block shows its sample's markup."""
    bad, pairs, listed, seen = [], 0, 0, set()
    strip = lambda s: re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for p in files_under(ctx.site / "docs/sections", (".html",)):
        text, sid = p.read_text(encoding="utf-8", errors="replace"), p.stem
        for m in CODE_FOOTER.finditer(text):
            if not re.match(r"\s*</article>", text[m.end():]):
                continue
            depth, start = 0, None
            for a in reversed(list(ARTICLE_TAG.finditer(text, 0, m.start()))):
                if a.group(1):
                    depth += 1
                elif depth == 0:
                    start = a
                    break
                else:
                    depth -= 1
            sample = HTML_SAMPLE.search(m.group(0))
            if start is None or sample is None:
                continue
            pairs += 1
            label = re.search(r'aria-label="([^"]*)"', start.group(0))
            key = (sid, label.group(1) if label else "")
            where = f"site/docs/sections/{sid}.html:{line_of(text, start.start())}"
            shown = parse_html(strip(html.unescape(sample.group(1)))).children
            live = parse_html(strip(text[start.end():m.start()])).children
            if len(shown) == 1 and isinstance(shown[0], Node) and shown[0].tag == "article":
                # The sample is the card itself: compare it with the live article, its sample left out.
                art = parse_html(strip(text[start.start():m.start()]) + "</article>").children
                live = [n for n in art if isinstance(n, Node)][:1]
            d = markup_difference(markup_projection(live, live=True), markup_projection(shown))
            if key in MARKUP_DIFFERS:
                listed += 1
                seen.add(key)
                if d is None:
                    r.note(f"{where}: the {key[1]!r} pair is in MARKUP_DIFFERS but now matches its sample; drop its entry")
            elif d:
                bad.append(f"{where}: <article aria-label={key[1]!r}>: {d}; make the live example and its footer.code sample "
                           "show the same markup, or list the pair in MARKUP_DIFFERS with the reason")
    stale = sorted(set(MARKUP_DIFFERS) - seen)
    bad += [f"site/docs/sections/{s}.html: MARKUP_DIFFERS lists a pair {a!r} the section no longer has; drop its entry"
            for s, a in stale]
    # /examples: each mockup's frame names its section's id (the window bar's address), and its inner
    # shadow root, after femto's link, is its HTML sample's markup.
    ex_path = ctx.site / "examples.html"
    ex_pairs = 0
    if ex_path.is_file():
        text = ex_path.read_text(encoding="utf-8", errors="replace")
        for sec in re.finditer(r'<section class="example" id="([\w-]+)"', text):
            at = text.find(f'<div data-example="{sec.group(1)}">', sec.end())
            span = inner_root(text, at) if at >= 0 else None
            sample = HTML_SAMPLE.search(text, span[1]) if span else None
            where = f"site/examples.html:{line_of(text, sec.start())}: #{sec.group(1)}"
            if not span or not sample:
                bad.append(f"{where}: no div[data-example=\"{sec.group(1)}\"] > template > div > template mockup, its value the "
                           "section's id, with an HTML sample after it")
                continue
            body = LIVE_FORM_METHOD.sub(r"\1", text[span[0]:span[1]])
            link = re.match(r"\s*(<link\b[^>]*>)", body)
            ex_pairs += 1
            if not link or link.group(1) != FEMTO_LINK:
                bad.append(f"{where}: the inner shadow root starts with {link.group(1) if link else 'no <link>'}, not {FEMTO_LINK}")
            elif collapse(body[link.end():]) != collapse(html.unescape(sample.group(1))):
                a, b = collapse(body[link.end():]), collapse(html.unescape(sample.group(1)))
                i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
                bad.append(f"{where}: the mockup's markup after femto's link and its HTML sample differ at {a[max(0, i - 30):i + 40]!r} "
                           f"against {b[max(0, i - 30):i + 40]!r}; change both the same way")
    # The homepage's femto off/on block: the inner shadow root after its link, and section.proof's sample.
    home_path = ctx.site / "index.html"
    if home_path.is_file():
        text = home_path.read_text(encoding="utf-8", errors="replace")
        at = text.find("<div data-femto-demo>")
        span = inner_root(text, at) if at >= 0 else None
        proof = re.search(r'<section class="proof">.*?</section>', text, re.S)
        sample = HTML_SAMPLE.search(proof.group(0)) if proof else None
        if not span or not sample:
            bad.append("site/index.html: no div[data-femto-demo] > template > div > template block, or no HTML sample in section.proof")
        else:
            body = LIVE_FORM_METHOD.sub(r"\1", text[span[0]:span[1]])
            link = re.match(r"\s*(<link\b[^>]*>)", body)
            live = body[link.end():] if link else body
            classed = [n for n in parse_html(live).iter() if n.tag != "#document" and "class" in n.attrs]
            if not link or link.group(1) != FEMTO_LINK:
                bad.append(f"site/index.html:{line_of(text, span[0])}: the block's inner shadow root starts with "
                           f"{link.group(1) if link else 'no <link>'}; it must be exactly {FEMTO_LINK}")
            elif collapse(live) != collapse(html.unescape(sample.group(1))):
                bad.append(f"site/index.html:{line_of(text, span[0])}: the femto off/on block's markup after its link differs from "
                           "section.proof's code sample (whitespace collapsed); change both the same way")
            if classed:
                bad.append(f"site/index.html: the block's markup gives {len(classed)} element(s) a class (<{classed[0].tag}> "
                           f"class={classed[0].attrs['class']!r}); its heading says it needs no classes")
    r.fails(f"{len(bad)} live example(s) do not show the markup their code sample shows:", bad, "more")
    if not bad:
        r.ok(f"{pairs} /docs examples and their footer.code samples show the same elements, text, classes and attributes "
             f"({pairs - listed} compared, {listed} in MARKUP_DIFFERS; ids, names, links, labels, placeholders, the site's data- hooks "
             f"and the live forms' method=\"dialog\" are not compared), {ex_pairs} /examples mockups equal their HTML samples after femto's link, and the homepage's "
             "block equals section.proof's sample after exactly femto's link, with no class")


def homepage_checks(ctx: Context, r: Result) -> None:
    """Criterion 13: the homepage's link snippet is Quick start's "From a CDN" block, /examples' starter
    page is Quick start's Starter template, and the homepage states no size for femto, or the measured
    one."""
    qs_rel, qs = section_source(ctx, "quick-start")
    qs_text = qs.read_text(encoding="utf-8", errors="replace") if qs.is_file() else ""
    bad = []
    cdn, starter = code_after(qs_text, "From a CDN"), code_after(qs_text, "Starter template")
    home_path = ctx.site / "index.html"
    home = ctx.page(home_path) if home_path.is_file() else None
    hero = next((n for n in home.iter() if n.tag == "section" and "hero" in n.classes()), None) if home else None
    hook = next((n for n in hero.iter() if "hook" in n.classes()), None) if hero else None
    box = next((n for n in hook.iter() if "code" in n.classes()), None) if hook else None
    snippet = next((c for pre in box.find_all("pre") for c in pre.find_all("code")), None) if box else None
    if cdn is None:
        bad.append(f"{qs_rel}: no code block after <h2>From a CDN</h2>")
    elif snippet is None:
        bad.append("site/index.html: no section.hero .hook .code pre code (the hero's link snippet)")
    elif snippet.text() != cdn:
        bad.append(f"site/index.html:{snippet.line}: the hero's snippet is {snippet.text()[:90]!r}; Quick start's From a CDN block "
                   f"({qs_rel}) is {cdn[:90]!r}: make them the same")
    ex_path = ctx.site / "examples.html"
    tpl = next((n for n in ctx.page(ex_path).iter() if n.tag == "template" and "data-starter-page" in n.attrs), None) if ex_path.is_file() else None
    if starter is None:
        bad.append(f"{qs_rel}: no code block after <h2>Starter template</h2>")
    elif tpl is None:
        bad.append("site/examples.html: no <template data-starter-page> (the Copy as page template)")
    elif tpl.text() != starter:
        a, b = tpl.text(), starter
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        bad.append(f"site/examples.html:{tpl.line}: <template data-starter-page> differs from Quick start's Starter template "
                   f"({qs_rel}) at {a[max(0, i - 30):i + 30]!r} against {b[max(0, i - 30):i + 30]!r}: copy the block's text")
    # The homepage states no size for femto but its measured one, which follows a re-vendor: a number
    # with a size unit fails, unless it is "N KB gzipped" with N femto.min.css's gzip size at
    # WIRE_GZIP_LEVEL, in KB.
    sizes = []
    if home_path.is_file():
        prose = collapse(html.unescape(re.sub(r"<[^>]*>", " ", home_path.read_text(encoding="utf-8", errors="replace"))))
        minified = ctx.site / "vendor/femto/dist/femto.min.css"
        for m in re.finditer(r"\b(\d+(?:[.,]\d+)?)\s*(KB|kB|KiB|MB|bytes)\b([^.]{0,40})", prose):
            sentence = prose[prose.rfind(".", 0, m.start()) + 1:m.end()].strip()
            if minified.is_file() and "gzip" in m.group(3).lower() and m.group(2) in ("KB", "kB"):
                want = round(gzip_size(minified.read_bytes()) / 1000)
                if float(m.group(1).replace(",", "")) == want:
                    sizes.append(f"{m.group(1)} {m.group(2)} gzipped")
                    continue
                bad.append(f"site/index.html: {sentence[-120:]!r} states femto's size; dist/femto.min.css is {want} KB "
                           f"gzipped at level {WIRE_GZIP_LEVEL}: drop the size, or make it {want} KB")
            else:
                bad.append(f"site/index.html: {sentence[-120:]!r} states a size; the homepage states none but femto's measured "
                           "gzip size (\"N KB gzipped\"), which follows the vendored file: drop it")
    r.fails(f"{len(bad)} homepage or /examples text(s) do not follow Quick start or femto's measured size:", bad)
    if not bad:
        r.ok(f"the hero's link snippet (site/index.html) is Quick start's From a CDN block, /examples' <template "
             f"data-starter-page> is its Starter template, and the homepage states "
             + (f"femto's measured size ({', '.join(sizes)})" if sizes else "no size (a number followed by KB, kB, KiB, MB or bytes)"))


# Criterion 13: the "Used in ... examples" lines. Each linked /examples mockup holds what the section
# shows: (section id: (what, the test on a mockup element)).
USED_IN = {
    "accordion": ("details that is not .dropdown", lambda n: n.tag == "details" and "dropdown" not in n.classes()),
    "button": ("button", lambda n: n.tag == "button"),
    "card": ("article", lambda n: n.tag == "article"),
    "checkboxes": ("input[type=checkbox] that is not a switch",
                   lambda n: n.tag == "input" and n.attrs.get("type") == "checkbox" and n.attrs.get("role") != "switch"),
    "dropdown": ("details.dropdown", lambda n: n.tag == "details" and "dropdown" in n.classes()),
    "forms": ("form", lambda n: n.tag == "form"),
    "grid": (".grid", lambda n: "grid" in n.classes()),
    "group": ("[role=group] or [role=search]", lambda n: n.attrs.get("role") in ("group", "search")),
    "input": ("a text-like input", lambda n: n.tag == "input" and n.attrs.get("type", "text") not in
              ("checkbox", "radio", "range", "hidden", "submit", "button", "reset")),
    "link": ("a", lambda n: n.tag == "a"),
    "loading": ("[aria-busy=true]", lambda n: n.attrs.get("aria-busy") == "true"),
    "media": ("figure, img, svg, video, audio, iframe or pre", lambda n: n.tag in ("figure", "img", "svg", "video", "audio", "iframe", "pre")),
    "modal": ("dialog", lambda n: n.tag == "dialog"),
    "nav": ("nav", lambda n: n.tag == "nav"),
    "overflow-auto": (".overflow-auto", lambda n: "overflow-auto" in n.classes()),
    "progress": ("progress", lambda n: n.tag == "progress"),
    "radios": ("input[type=radio]", lambda n: n.tag == "input" and n.attrs.get("type") == "radio"),
    "range": ("input[type=range]", lambda n: n.tag == "input" and n.attrs.get("type") == "range"),
    "select": ("select", lambda n: n.tag == "select"),
    "switch": ("input[role=switch]", lambda n: n.tag == "input" and n.attrs.get("role") == "switch"),
    "table": ("table", lambda n: n.tag == "table"),
    "textarea": ("textarea", lambda n: n.tag == "textarea"),
    "tooltip": ("[data-tooltip]", lambda n: "data-tooltip" in n.attrs),
    "typography": ("a heading or a p", lambda n: n.tag in HEADINGS or n.tag == "p"),
}


def used_in_checks(ctx: Context, r: Result) -> None:
    """Criterion 13: every /examples#<id> link in a docs section names an id in examples.html, and each
    example a "Used in" line links holds what its section shows (USED_IN)."""
    ex_path = ctx.site / "examples.html"
    if not ex_path.is_file():
        r.fail("site/examples.html is missing")
        return
    ex = ctx.page(ex_path)
    ids = {n.attrs["id"] for n in ex.iter() if "id" in n.attrs and not n.in_template()}
    mockups = {}
    for sec in ex.iter():
        if sec.tag == "section" and "example" in sec.classes() and sec.attrs.get("id"):
            box = next((n for n in sec.iter() if "data-example" in n.attrs), None)
            mockups[sec.attrs["id"]] = [n for n in box.iter() if n is not box and n.tag != "link"] if box else []
    bad, links, lines = [], 0, 0
    for p in files_under(ctx.site / "docs/sections", (".html",)):
        sid, doc = p.stem, ctx.page(p)
        for a in doc.find_all("a"):
            m = re.fullmatch(r"/examples#([\w-]+)", a.attrs.get("href", ""))
            if not m:
                continue
            links += 1
            if m.group(1) not in ids:
                bad.append(f"site/docs/sections/{sid}.html:{a.line}: /examples#{m.group(1)} names no id in site/examples.html")
        for para in doc.find_all("p"):
            if not collapse(para.text()).startswith("Used in"):
                continue
            lines += 1
            if sid not in USED_IN:
                bad.append(f"site/docs/sections/{sid}.html:{para.line}: a Used in line in a section USED_IN has no test for; add one")
                continue
            what, test = USED_IN[sid]
            for a in para.find_all("a"):
                m = re.fullmatch(r"/examples#([\w-]+)", a.attrs.get("href", ""))
                if m and m.group(1) in mockups and not any(test(n) for n in mockups[m.group(1)]):
                    bad.append(f"site/docs/sections/{sid}.html:{a.line}: the {m.group(1)} example has no {what}; link an example "
                               "that uses it")
    r.fails(f"{len(bad)} link(s) from the docs to /examples do not hold:", bad, "more")
    if not bad:
        r.ok(f"{links} /examples#<id> links in the docs sections name ids in site/examples.html, and each example linked from "
             f"the {lines} Used in lines holds what its section shows (USED_IN)")


# The site's prose counts that derive from femto, across site/ (outside vendor/), each phrase with
# the measured number it states. They are matched in order, so a phrase an earlier one matched is
# not read again: (the phrase, its pattern, the measure or measures it may state).
PROSE_COUNTS = (
    ("N other theme colors", r"\b(?P<n>\d+) other theme colou?rs\b", ("other_themes",)),
    ("N theme colors", r"\b(?P<n>\d+) theme colou?rs\b", ("themes",)),
    ("N color names", r"\b(?P<n>\d+) colou?r names\b", ("themes",)),
    ("The N colors", r"\bThe (?P<n>\d+) colou?rs\b", ("themes",)),
    ("N families", r"\b(?P<n>\d+) (?:colou?r )?families\b", ("themes",)),
    ("N swatches", r"\b(?P<n>\d+) swatch(?:es)?\b", ("themes", "swatches")),
    ("N shades each", r"\b(?:in )?(?P<n>\d+) shades each\b", ("shades",)),
    ("On N shades (white text below 4.5:1)", r"\bOn (?P<n>\d+) shades\b", ("low_contrast",)),
    ("N shades, N shade buttons, N colors (the palette)", r"\b(?P<n>\d+) (?:shades|shade buttons|colou?rs)\b", ("swatches",)),
    ("N options", r"\b(?P<n>\d+) options\b", ("options",)),
    ("N modules, N @import lines, N files instead of one", r"\b(?P<n>\d+) (?:modules|@import lines|files instead of one)\b", ("modules",)),
    ("N (tokens) with a pair", r"\b(?P<n>\d+)(?: tokens)? with a pair\b", ("paired",)),
    ("N tokens", r"\b(?P<n>\d+) tokens\b", ("tokens",)),
    ("N pair properties", r"\b(?P<n>\d+) pair properties\b", ("pair_props",)),
    ("N custom properties", r"\b(?P<n>\d+) custom properties\b", ("properties",)),
)


def prose_count_checks(ctx: Context, r: Result, facts: dict, short: str) -> None:
    measured = {"themes": len(set(facts["themes"]) | {"azure"}), "other_themes": len(set(facts["themes"]) | {"azure"}) - 1,
                "shades": len(facts["shades"]), "swatches": facts["swatches"], "low_contrast": len(facts["low_contrast"]),
                "options": len(facts["options"]), "modules": len(facts["imports"]), "tokens": len(facts["tokens"]),
                "paired": len(facts["paired"]), "pair_props": len(facts["pair_props"]),
                "properties": len(facts["tokens"]) + len(facts["pair_props"])}
    bad, found = [], {}
    skip = (ctx.site / "vendor",)
    for p in files_under(ctx.site, (".html", ".js", ".mjs"), skip):
        text = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix == ".html":
            text = html.unescape(re.sub(r"<[^>]*>", " ", text))
        text = collapse(text.replace(" ", " "))
        taken: list[tuple[int, int]] = []
        for label, pattern, keys in PROSE_COUNTS:
            # A number in a longer one ("5,421") or a noun in a path ("tokens/base.css") is not a count.
            for m in re.finditer(r"(?<![\d,.])" + pattern + r"(?![\w/-]|\.\w)", text):
                if any(a < m.end() and m.start() < b for a, b in taken):
                    continue
                taken.append(m.span())
                n = int(m.group("n"))
                found[label] = found.get(label, 0) + 1
                if n not in [measured[k] for k in keys]:
                    want = " or ".join(str(measured[k]) for k in keys)
                    bad.append(f"{rel(ctx.root, p)}: {m.group(0)!r} ({label}): femto at {short} has {want}; change the number")
    r.fails(f"drift: {len(bad)} prose count(s) in site/ differ from femto at {short}; change the file named:", bad, "more")
    if not bad:
        r.ok(f"drift: {sum(found.values())} prose counts in site/ equal femto at {short} ("
             + "; ".join(f"{label}: {found.get(label, 0)}" for label, _, _ in PROSE_COUNTS) + ")")


def femto_fact_checks(ctx: Context, r: Result, repo: Path, commit: str) -> None:
    """Criterion 13: the Tokens table, the "reads" lines, the module map, the Elements index, the
    homepage's swatches and the prose counts follow femto's files at the vendored commit."""
    facts, short, site = femto_facts(ctx, repo, commit), commit[:8], ctx.site
    if not facts["imports"]:
        r.fail(f"drift: femto's css/femto.css at {short} has no @import lines, so its modules are unknown")
        return
    tokens, paired = set(facts["tokens"]), set(facts["paired"])

    # The Tokens table: each token once, its Pair cell Yes exactly when it has a light and a dark token.
    rel_path, path = section_source(ctx, "tokens")
    bad, rows = [], []
    if not path.is_file():
        bad.append(f"{rel_path} is missing")
    else:
        for tr in ctx.page(path).find_all("tr"):
            tds = tr.find_all("td")
            code = next(iter(tds[0].find_all("code")), None) if tds else None
            if code is not None and len(tds) >= 2:
                rows.append((code.text().strip(), collapse(tds[1].text()), tr.line))
        listed = [t for t, _, _ in rows]
        lack, extra = sorted(tokens - set(listed)), sorted(set(listed) - tokens)
        dups = sorted({t for t in listed if listed.count(t) > 1})
        if lack:
            bad.append(f"{rel_path}: the Tokens table lacks {len(lack)} token(s) femto declares: {', '.join(lack[:8])}"
                       + (" ..." if len(lack) > 8 else "") + "; add a row for each")
        if extra:
            bad.append(f"{rel_path}: the Tokens table lists {', '.join(extra[:8])}, which no module css/femto.css imports declares "
                       "(or a light or dark pair token); drop or rename the row")
        if dups:
            bad.append(f"{rel_path}: the Tokens table lists {', '.join(dups)} more than once")
        for t, cell, line in rows:
            want = "Yes" if t in paired else "No"
            if t in tokens and cell != want:
                bad.append(f"{rel_path}:{line}: {t}'s Pair cell is {cell!r}; it is {want!r}, since femto declares "
                           + ("both" if want == "Yes" else "not both") + f" --femto-light-{t[8:]} and --femto-dark-{t[8:]}")
    r.fails(f"drift: {len(bad)} Tokens table problem(s) against femto at {short}:", bad, "more")
    if not bad:
        r.ok(f"drift: the Tokens table ({rel_path}) lists femto's {len(tokens)} tokens at {short}, each once (the --femto-* names "
             f"declared in the {len(facts['imports'])} files css/femto.css imports, but the {len(facts['pair_props'])} "
             f"--femto-light-* and --femto-dark-* ones), its Pair cell Yes for exactly the {len(paired)} with both")

    # The "reads" lines: <code>MODULE</code> reads <code>T</code>, ... in each section.
    bad, count, covered = [], 0, {}
    for p in files_under(site / "docs/sections", (".html",)):
        text = p.read_text(encoding="utf-8", errors="replace")
        for small in re.finditer(r"<p><small>(.*?)</small></p>", text, re.S):
            for m in re.finditer(r"<code>([\w-]+/[\w-]+\.css)</code> reads ([^.]*)\.", small.group(1)):
                count += 1
                module, where = m.group(1), f"site/docs/sections/{p.name}:{line_of(text, small.start())}"
                covered.setdefault(p.stem, []).append(module)
                names = re.findall(r"<code>(--femto-[\w-]+)</code>", m.group(2))
                if module not in facts["reads"]:
                    bad.append(f"{where}: {module} is not a module css/femto.css imports at {short}")
                    continue
                want = facts["reads"][module]
                if m.group(2).strip() == "no tokens" and not want:
                    continue
                if names != want:
                    lack, extra = sorted(set(want) - set(names)), sorted(set(names) - set(want))
                    bad.append(f"{where}: the line for {module} " + "; ".join(x for x in (
                        f"lacks {', '.join(lack)}" if lack else "", f"has {', '.join(extra)}, which it does not read" if extra else "",
                        "is not sorted or repeats a name" if not lack and not extra else "",
                        "says it reads no tokens" if m.group(2).strip() == "no tokens" and want else "") if x)
                        + f"; list exactly the var(--femto-…) names femto's {module} reads at {short}, sorted"
                        + (" (it reads none: say 'reads no tokens')" if not want else ""))
    missing = [f"site/docs/sections/{s}.html" for s in READS_SECTIONS if s not in covered]
    r.fails(f"drift: {len(bad)} 'reads' line(s) differ from what femto's modules read at {short}:", bad, "more")
    r.fails(f"drift: {len(missing)} component section(s) have no '<code>MODULE</code> reads ...' line; add one for its module:", missing)
    if not bad and not missing:
        r.ok(f"drift: {count} 'reads' lines in {len(covered)} sections list exactly the var(--femto-…) names their module reads "
             f"at {short}, sorted; each of the {len(READS_SECTIONS)} component sections has one")

    # The module map: rows in css/femto.css's order, sizes, opening sentences, the total, the copy list.
    rel_path, path = section_source(ctx, "modules")
    bad = []
    if not path.is_file():
        bad.append(f"{rel_path} is missing")
    else:
        doc = ctx.page(path)
        rows = [tr for body in doc.find_all("tbody") for tr in body.find_all("tr") if tr.find_all("td")]
        names = [collapse(next(iter(tr.find_all("td")[0].find_all("code")), Node("code", {}, None, 0)).text()) for tr in rows]
        if names != facts["imports"]:
            bad.append(f"{rel_path}: the module rows are {len(names)} ({', '.join(names[:4])} ...); css/femto.css imports "
                       f"{len(facts['imports'])} at {short}, in this order: {', '.join(facts['imports'][:4])} ...; list them so")
        total = 0
        for tr, name in zip(rows, names):
            tds = tr.find_all("td")
            cell = tds[0].children
            br = next((i for i, c in enumerate(cell) if isinstance(c, Node) and c.tag == "br"), None)
            text = collapse("".join(c if isinstance(c, str) else c.text() for c in cell[br + 1:])) if br is not None else ""
            size = collapse(tds[1].text()).replace(",", "") if len(tds) > 1 else ""
            want_size = facts["sizes"].get(name)
            total += int(size) if size.isdigit() else 0
            if want_size is None:
                continue
            if size != str(want_size):
                bad.append(f"{rel_path}:{tr.line}: {name} is {size or 'no'} bytes in the table; femto's file is {want_size:,} at {short}")
            if text != facts["summary"][name]:
                bad.append(f"{rel_path}:{tr.line}: {name}'s summary reads {text[:70]!r}; the first sentence of its opening comment "
                           f"at {short} is {facts['summary'][name][:70]!r}: copy it")
        foot = next((collapse(td.text()) for f in doc.find_all("tfoot") for td in f.find_all("td")), "")
        want_total = sum(facts["sizes"].values())
        if foot.replace(",", "") != str(want_total):
            bad.append(f"{rel_path}: the tfoot total is {foot or 'missing'}; the {len(facts['sizes'])} modules are {want_total:,} bytes at {short}")
        copy = next((c.text() for c in doc.find_all("code") if "language-css" in c.classes() and "@import" in c.text()), None)
        if copy is None or [l.strip() for l in copy.split("\n") if l.strip()] != facts["import_lines"]:
            bad.append(f"{rel_path}: the copyable @import list is not css/femto.css's {len(facts['import_lines'])} @import lines at "
                       f"{short}; copy them, in order")
    r.fails(f"drift: {len(bad)} module map problem(s) against femto's css/femto.css at {short}:", bad, "more")
    if not bad:
        r.ok(f"drift: the module map ({rel_path}) lists css/femto.css's {len(facts['imports'])} @imports at {short} in order, each "
             f"with its size and its opening comment's first sentence, a total of {sum(facts['sizes'].values()):,} bytes, and the "
             f"copyable list is its {len(facts['import_lines'])} @import lines")

    # The Elements index: every element a row is about is a type selector in some femto module.
    rel_path, path = section_source(ctx, "elements")
    bad, named = [], []
    if path.is_file():
        for tr in ctx.page(path).find_all("tr"):
            tds = tr.find_all("td")
            if not tds:
                continue
            first = [m.group(1) for c in tds[0].find_all("code") if (m := re.fullmatch(r"<([a-z][a-z0-9]*)>", c.text().strip()))]
            if re.search(r"<h1>\s+to\s+<h6>", collapse(tds[0].text())):
                first += ["h2", "h3", "h4", "h5"]
            for name in first:
                if name in named:
                    continue
                named.append(name)
                if name not in facts["types"] and name not in INHERITED_ONLY:
                    bad.append(f"{rel_path}:{tr.line}: <{name}> is a type selector in no module css/femto.css imports at {short}; "
                               "drop its row, or list it in INHERITED_ONLY with the reason")
    else:
        bad.append(f"{rel_path} is missing")
    r.fails(f"drift: {len(bad)} element(s) in the Elements index femto does not style by name at {short}:", bad, "more")
    if not bad:
        r.ok(f"drift: the {len(named)} elements the Elements index ({rel_path}) names in its first column are each a type "
             f"selector in a module css/femto.css imports at {short}" + (f" ({len(INHERITED_ONLY)} in INHERITED_ONLY)" if INHERITED_ONLY else ""))

    # The homepage's swatches: demo.js's SWATCHES[i] is THEMES[i]'s --femto-primary-background.
    js_path = "site/assets/js/demo.js"
    js = (ctx.root / js_path).read_text(encoding="utf-8", errors="replace") if (ctx.root / js_path).is_file() else ""
    themes_m = re.search(r"\bconst THEMES\s*=\s*\[([^\]]*)\]", js)
    swatch_m = re.search(r"\bconst SWATCHES\s*=\s*\(((?:\s*\+?\s*\"[^\"]*\")+)\s*\)\s*\.split\(\s*\"\s\"\s*\)", js)
    bad = []
    if not themes_m or not swatch_m:
        bad.append(f"{js_path}: no `const THEMES = [...]` and `const SWATCHES = (\"...\" + \"...\").split(\" \")` (the shape this check reads)")
    else:
        themes = re.findall(r"\"([a-z]+)\"", themes_m.group(1))
        swatches = "".join(re.findall(r"\"([^\"]*)\"", swatch_m.group(1))).split()
        if len(swatches) != len(themes):
            bad.append(f"{js_path}: SWATCHES has {len(swatches)} colors and THEMES {len(themes)}; give each theme its swatch")
        for i, (theme, hexa) in enumerate(zip(themes, swatches)):
            rgba = css_rgba(facts["primary"].get(theme))
            want = "".join(f"{round(x):02x}" for x in rgba[:3]) if rgba else None
            if want is None:
                bad.append(f"{js_path}: THEMES[{i}] {theme!r} has no css/themes/{theme}.css with a --femto-primary-background color at {short}")
            elif hexa != want:
                bad.append(f"{js_path}: SWATCHES[{i}] is {hexa!r}; {theme}'s --femto-primary-background at {short} is #{want}")
    r.fails(f"drift: {len(bad)} homepage swatch(es) differ from femto's themes at {short}:", bad, "more")
    if not bad:
        r.ok(f"drift: {js_path}'s {len(swatches)} SWATCHES are, in THEMES' order, each theme's --femto-primary-background in "
             f"css/themes/<color>.css at {short}, as 6-digit lowercase hex")

    prose_count_checks(ctx, r, facts, short)


# Criterion 13: the component sections that each have a "<code>MODULE</code> reads ..." line.
READS_SECTIONS = ("accordion", "card", "checkboxes", "container", "dropdown", "forms", "grid", "group", "input", "landmarks",
                  "link", "loading", "media", "modal", "nav", "overflow-auto", "progress", "range", "tooltip", "typography",
                  "button", "table")
# Criterion 13: elements the Elements index may name though femto styles them only through
# inheritance, never as a type selector: (element: reason). None today.
INHERITED_ONLY: dict[str, str] = {}

# Criterion 13: the Pacifico subset covers what the site draws in it. WOFF2's known table tags, by
# the index its table directory gives (W3C WOFF2, 5.1); only cmap, glyf and loca matter here.
WOFF2_TAGS = ("cmap head hhea hmtx maxp name OS/2 post cvt  fpgm glyf loca prep CFF  VORG EBDT EBLC gasp hdmx kern LTSH "
              "PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB EBSC JSTF MATH CBDT CBLC COLR CPAL SVG  sbix acnt avar bdat bloc bsln "
              "cvar fdsc feat fmtx fvar gvar hsty just lcar mort morx opbd prop trak Zapf Silf Glat Gloc Feat Sill")
WOFF2_TAG_LIST = [WOFF2_TAGS[i:i + 4] for i in range(0, len(WOFF2_TAGS), 5)]
BROTLI_INFLATE_JS = r"""
const zlib = require("node:zlib");
const chunks = [];
process.stdin.on("data", (d) => chunks.push(d));
process.stdin.on("end", () => process.stdout.write(zlib.brotliDecompressSync(Buffer.concat(chunks))));
"""


def woff2_cmap(data: bytes) -> set[int]:
    """The code points a WOFF2 font maps to a glyph, from its cmap (format 4 or 12), its table stream
    inflated with Node's zlib (Python's stdlib has no Brotli)."""
    if data[:4] != b"wOF2":
        raise ValueError("not a WOFF2 file (no wOF2 signature)")
    flavor, _, num_tables, _, _, compressed = struct.unpack(">IIHHII", data[4:24])
    if flavor == 0x74746366:
        raise ValueError("a font collection, which this reader does not read")
    pos, tables = 48, []

    def base128(o: int) -> tuple[int, int]:
        v = 0
        for _ in range(5):
            b = data[o]
            o += 1
            v = (v << 7) | (b & 0x7F)
            if not b & 0x80:
                return v, o
        raise ValueError("a bad UIntBase128 in the table directory")

    for _ in range(num_tables):
        flags = data[pos]
        pos += 1
        if flags & 0x3F == 63:
            tag = data[pos:pos + 4].decode("latin-1")
            pos += 4
        else:
            tag = WOFF2_TAG_LIST[flags & 0x3F].strip()
        length, pos = base128(pos)
        if (flags >> 6 != 3) if tag in ("glyf", "loca") else (flags >> 6 != 0):
            length, pos = base128(pos)
        tables.append((tag, length))
    stream = subprocess.run(["node", "-e", BROTLI_INFLATE_JS], input=data[pos:pos + compressed], capture_output=True, check=True).stdout
    at = 0
    for tag, length in tables:
        if tag == "cmap":
            cmap = stream[at:at + length]
            break
        at += length
    else:
        raise ValueError("no cmap table")
    covered: set[int] = set()
    _, count = struct.unpack(">HH", cmap[:4])
    for i in range(count):
        platform, encoding, offset = struct.unpack(">HHI", cmap[4 + 8 * i:12 + 8 * i])
        fmt = struct.unpack(">H", cmap[offset:offset + 2])[0]
        if fmt == 4 and (platform, encoding) in ((3, 1), (0, 3), (0, 4)):
            seg = struct.unpack(">H", cmap[offset + 6:offset + 8])[0] // 2
            arr = lambda k: struct.unpack(f">{seg}H", cmap[offset + 14 + 2 * seg * k + (2 if k else 0):offset + 14 + 2 * seg * (k + 1) + (2 if k else 0)])
            ends, starts, deltas, ranges = arr(0), arr(1), arr(2), arr(3)
            range_at = offset + 16 + 6 * seg
            for s in range(seg):
                for c in range(starts[s], ends[s] + 1):
                    if c == 0xFFFF:
                        continue
                    if ranges[s] == 0:
                        g = (c + deltas[s]) & 0xFFFF
                    else:
                        o = range_at + 2 * s + ranges[s] + 2 * (c - starts[s])
                        g = struct.unpack(">H", cmap[o:o + 2])[0]
                        g = (g + deltas[s]) & 0xFFFF if g else 0
                    if g:
                        covered.add(c)
        elif fmt == 12:
            groups = struct.unpack(">I", cmap[offset + 12:offset + 16])[0]
            for k in range(groups):
                start, end, glyph = struct.unpack(">III", cmap[offset + 16 + 12 * k:offset + 28 + 12 * k])
                covered |= {c for c in range(start, end + 1) if glyph + c - start}
    return covered


PACIFICO_FONT = "site/assets/fonts/pacifico-music-fest-mania.woff2"


def simple_select(doc: Node, selector: str) -> list[Node] | None:
    """The elements a selector of compounds (a tag, #ids, .classes) joined by descendant or child
    combinators matches in doc; None for any other selector, which a static read does not resolve."""
    compounds = []
    for comb, comp in re.findall(r"\s*(>)?\s*([^\s>]+)", selector.strip()):
        m = re.fullmatch(r"([a-z][a-z0-9-]*|\*)?((?:[#.][\w-]+)*)", comp)
        if not m or not comp:
            return None
        compounds.append((comb or " ", m.group(1), re.findall(r"#([\w-]+)", m.group(2)), re.findall(r"\.([\w-]+)", m.group(2))))
    if not compounds:
        return None

    def fits(n, c) -> bool:
        return (n.tag != "#document" and c[1] in (None, "*", n.tag) and all(n.attrs.get("id") == i for i in c[2])
                and all(x in n.classes() for x in c[3]))

    def at(n, i) -> bool:
        if not fits(n, compounds[i]):
            return False
        if i == 0:
            return True
        if compounds[i][0] == ">":
            return n.parent is not None and at(n.parent, i - 1)
        return any(at(a, i - 1) for a in n.ancestors())

    return [n for n in doc.iter() if at(n, len(compounds) - 1)]


def pacifico_checks(ctx: Context, r: Result) -> None:
    """Criterion 13: site/assets/fonts/'s Pacifico subset maps every character the site draws in it:
    the text of every element a site CSS rule (a file, a <style>, a style attribute) gives a font-family
    or --femto-font-family naming Pacifico, on every dist page."""
    font = ctx.root / PACIFICO_FONT
    pages = ctx.dist_pages()
    if not font.is_file():
        r.fail(f"{PACIFICO_FONT} is missing (the @font-face at the top of site/assets/css/docs.css loads it)")
        return
    try:
        covered = woff2_cmap(font.read_bytes())
    except (ValueError, IndexError, struct.error, subprocess.CalledProcessError) as exc:
        r.fail(f"{PACIFICO_FONT}: its cmap cannot be read: {exc}")
        return
    sources = [(rel(ctx.root, p), p.read_text(encoding="utf-8", errors="replace"), None) for p in files_under(ctx.dist / "assets/css", (".css",))]
    for p in pages:
        for n in ctx.page(p).iter():
            if n.tag == "style" and not n.in_template():
                sources.append((f"{rel(ctx.root, p)}:{n.line} <style>", n.text(), None))
            elif "style" in n.attrs and n.tag != "#document":
                sources.append((f"{rel(ctx.root, p)}:{n.line} style=\"\"", n.attrs["style"], n))
    selectors, unresolved, elements = [], [], []
    for label, text, owner in sources:
        plain, masked, _ = scan_css(text)
        for m in re.finditer(r"(?<![\w-])((?:--femto-)?font(?:-family)?)\s*:\s*([^;}]*)", plain):
            if "pacifico" not in m.group(2).lower():
                continue
            if owner is not None:
                elements.append(owner)
                selectors.append(f"{label}")
                continue
            rules = [b for b in enclosing_blocks(masked, [m.start()])[m.start()] if not b.startswith("@")]
            for sel in (split_selectors(rules[-1]) if rules else []):
                selectors.append(f"{sel} ({label})")
                if not pages or simple_select(ctx.page(pages[0]), sel) is None:
                    unresolved.append(f"{sel} ({label})")
                    continue
                elements += [x for p in pages for x in simple_select(ctx.page(p), sel)]
    if unresolved:
        r.fail(f"{PACIFICO_FONT}: {len(unresolved)} selector(s) naming Pacifico cannot be resolved statically ({'; '.join(unresolved[:4])}); "
               "write them as tags, ids and classes joined by spaces or >, or teach simple_select() the form")
        return
    if not selectors:
        r.note(f"no site CSS names Pacifico, so {PACIFICO_FONT} draws nothing")
        return
    if not elements:
        r.fail(f"{PACIFICO_FONT}: no element on any dist page matches the rules naming Pacifico ({'; '.join(selectors[:4])}); "
               "fix the selector, or drop the rule and the font")
        return
    text = collapse(" ".join(n.text() for n in elements))
    missing = sorted({c for c in text if ord(c) not in covered})
    r.fails(f"{PACIFICO_FONT} lacks {len(missing)} character(s) the site draws in Pacifico ({text[:60]!r}); subset the font "
            "again with them, under a new file name (the @font-face at the top of site/assets/css/docs.css):",
            [f"{c!r} U+{ord(c):04X}" for c in missing], "more")
    if not missing:
        r.ok(f"{PACIFICO_FONT} maps all {len(set(text))} distinct characters of the {len(elements)} element(s) the site draws in "
             f"Pacifico ({text[:60]!r}; from {', '.join(selectors[:3])}); its cmap has {len(covered)} code points")


def criterion_13(ctx: Context) -> Result:
    r = Result(13, "Content: the content checks pass, and the docs follow femto at the vendored commit")
    content_checks(ctx, r)
    return r


# ---------------------------------------------------------------------------- criterion 14


def pico_allowed(path: str) -> bool:
    return path in PICO_ALLOWED or path.startswith(PICO_ALLOWED_DIRS)


def pico_grep(ctx: Context) -> tuple[list[str], list[str]]:
    if "pico" not in ctx.cache:
        tracked = git(ctx.root, "grep", "-il", "pico", *PICO_SPEC).stdout.split("\n")
        untracked = git(ctx.root, "grep", "-il", "--untracked", "pico", *PICO_SPEC).stdout.split("\n")
        hits = sorted({h for h in tracked + untracked if h})
        ctx.cache["pico"] = (hits, [h for h in hits if not pico_allowed(h)], len([h for h in tracked if h]))
    hits, bad, _ = ctx.cache["pico"]
    return hits, bad


def criterion_14(ctx: Context) -> Result:
    r = Result(14, "No Pico: git grep -il pico lists only the allowed files")
    hits, bad = pico_grep(ctx)
    r.ok(f"git grep -il pico -- . ':!tests' ':!PLAN.md': {ctx.cache['pico'][2]} tracked files; "
         f"{len(hits)} with --untracked")
    r.fails(f"{len(bad)} file(s) outside the allow-list mention pico:", bad, "more files")
    allowed = [h for h in hits if pico_allowed(h)]
    r.ok("allowed files that mention pico: " + (", ".join(allowed) if allowed else "none"))
    return r


# ---------------------------------------------------------------------------- criterion 15


NON_LOADING_RELS = {"canonical", "alternate", "author", "bookmark", "external", "help", "license", "me", "next",
                    "nofollow", "noopener", "noreferrer", "opener", "prev", "search", "tag", "privacy-policy", "terms-of-service"}
RESOURCE_ATTRS = {"script": ("src", "href", "xlink:href"), "img": ("src", "srcset"), "source": ("src", "srcset"),
                  "video": ("src", "poster"), "audio": ("src",), "track": ("src",), "iframe": ("src",), "frame": ("src",),
                  "embed": ("src",), "object": ("data",), "use": ("href", "xlink:href"),
                  # <image> is SVG's image (href), and in HTML the parser turns <image src> into <img src>
                  "image": ("src", "srcset", "href", "xlink:href"),
                  "feimage": ("href", "xlink:href"), "body": ("background",), "table": ("background",),
                  "td": ("background",), "th": ("background",)}  # background: the legacy attribute loads an image
# HTML's JavaScript MIME type essence strings: a <script> with any of these types is a classic script.
JS_MIME = {"application/ecmascript", "application/javascript", "application/x-ecmascript", "application/x-javascript",
           "text/ecmascript", "text/javascript", "text/javascript1.0", "text/javascript1.1", "text/javascript1.2",
           "text/javascript1.3", "text/javascript1.4", "text/javascript1.5", "text/jscript", "text/livescript",
           "text/x-ecmascript", "text/x-javascript"}
PLACEHOLDER = "\ue000"  # what a static read cannot know: a template substitution, a variable between literals
URL_STRIP = "".join(chr(c) for c in range(0x21))  # C0 controls and space, which URL parsing trims


def script_kind(n: Node) -> str:
    """How a browser treats a <script> (HTML's "prepare the script element"): "classic", "module",
    "importmap", "speculationrules", or "data" (a data block, never run)."""
    t = n.attrs.get("type")
    if t is None:
        lang = n.attrs.get("language")
        if not lang:
            return "classic"
        t = "text/" + lang
    t = t.strip(" \t\n\f\r").lower()
    if t == "" or t in JS_MIME:
        return "classic"
    return t if t in ("module", "importmap", "speculationrules") else "data"


def inert(n: Node) -> bool:
    """Inside <template> or <noscript>: a script there never runs on load (scripting on)."""
    return any(a.tag in ("template", "noscript") for a in n.ancestors())


def same_origin(url: str) -> bool | None:
    """True for a same-origin URL, None for https://femto.style itself (same origin once deployed),
    False otherwise. The URL is read as a browser reads it: leading and trailing spaces and controls
    are trimmed, tabs and newlines inside it dropped, and in an http(s) or relative URL a backslash
    is a slash, so `\\\\host/x` is protocol-relative. http://femto.style is another origin (the
    scheme differs, and the browser blocks it as mixed content)."""
    url = re.sub(r"[\t\n\r]", "", url.strip(URL_STRIP))
    if not url or url.startswith("#"):
        return True
    m = re.match(r"([A-Za-z][A-Za-z0-9+.-]*):", url)
    scheme = m.group(1).lower() if m else ""
    if scheme in ("", "http", "https", "ws", "wss", "ftp", "file"):
        url = url.replace("\\", "/")
    if url.startswith("//") or scheme in ("http", "https"):
        u = urlsplit(url)
        try:
            port = u.port
        except ValueError:
            return False
        return None if scheme in ("", "https") and u.hostname == "femto.style" and port in (None, 443) else False
    return scheme in ("", "data", "blob", "about", "javascript")


def built_host(url: str) -> bool:
    """An absolute URL whose host is built at run time (holds a PLACEHOLDER)."""
    m = re.match(r"\s*(?:[A-Za-z][\w+.-]*:)?[/\\]{2}([^/\\?#]*)", url)
    return bool(m and PLACEHOLDER in m.group(1))


def shown_url(url: str) -> str:
    return url.replace(PLACEHOLDER, "${…}")[:100]


def srcset_urls(value: str) -> list[str]:
    return [c.strip().split()[0] for c in value.split(",") if c.strip()]


def json_urls(data, kind: str) -> list[str]:
    """The URLs an import map maps to (its keys only name what is mapped) or that speculation rules
    prefetch or prerender."""
    out: list[str] = []
    if not isinstance(data, dict):
        return out
    if kind == "importmap":
        scopes = data.get("scopes") if isinstance(data.get("scopes"), dict) else {}
        for m in [data.get("imports"), *scopes.values()]:
            if isinstance(m, dict):
                out += [v for v in m.values() if isinstance(v, str)]
    else:
        for key in ("prefetch", "prerender"):
            for rule in data.get(key) or []:
                if isinstance(rule, dict) and isinstance(rule.get("urls"), list):
                    out += [u for u in rule["urls"] if isinstance(u, str)]
    return out


# Elements whose URL is a document: a data: URL there is a document of its own, whose markup loads
# what it names (an <img> or CSS url() data: SVG is an image, which loads nothing).
DATA_DOCUMENT_ATTRS = {"iframe": ("src",), "frame": ("src",), "object": ("data",), "embed": ("src",)}
DATA_DOCUMENT_TYPES = {"text/html", "application/xhtml+xml", "image/svg+xml", "text/xml", "application/xml"}


def data_document(url: str) -> str | None:
    """The markup of a data: URL whose type is a document type (HTML, XHTML, SVG, XML), decoded
    (base64 or percent-encoding), or None."""
    u = re.sub(r"[\t\n\r]", "", url.strip(URL_STRIP))
    m = re.match(r"(?i)data:([^,]*),(.*)\Z", u, re.S)
    if not m:
        return None
    params = [x.strip().lower() for x in m.group(1).split(";")]
    if (params[0] or "text/plain") not in DATA_DOCUMENT_TYPES:
        return None
    body = unquote_to_bytes(m.group(2))
    if "base64" in params[1:]:
        import base64
        try:
            body = base64.b64decode(re.sub(rb"[\s]", b"", body) + b"===", validate=False)
        except ValueError:
            return None
    return body.decode("utf-8", "replace")


def markup_urls(doc: Node) -> list[tuple[int, str, str]]:
    """(line, url, what) for every URL the markup itself loads: loading <link>s, src, srcset,
    poster, data and SVG href attributes, <base href> (every relative URL resolves against it),
    <iframe srcdoc> documents and data: documents (an iframe, frame, object or embed whose data: URL
    is HTML, XHTML, SVG or XML), CSS in <style> and style="", and the URLs of import maps and
    speculation rules. <template> content counts: a script clones it into the page."""
    out: list[tuple[int, str, str]] = []
    for n in doc.iter():
        tag, attrs = n.tag, n.attrs
        if tag == "#document":
            continue
        if tag == "base" and "href" in attrs:
            out.append((n.line, attrs["href"], "<base href>"))
        elif tag == "link":
            rels = set(attrs.get("rel", "").lower().split())
            if not (rels and rels <= NON_LOADING_RELS):
                if "href" in attrs:
                    out.append((n.line, attrs["href"], f"<link rel=\"{attrs.get('rel', '')}\">"))
                out += [(n.line, u, "<link imagesrcset>") for u in srcset_urls(attrs.get("imagesrcset", ""))]
        elif tag == "input" and attrs.get("type", "").lower() == "image" and "src" in attrs:
            out.append((n.line, attrs["src"], "<input type=image src>"))
        elif tag in RESOURCE_ATTRS:
            for a in RESOURCE_ATTRS[tag]:
                if a in attrs:
                    out += [(n.line, u, f"<{tag} {a}>") for u in (srcset_urls(attrs[a]) if a.endswith("srcset") else [attrs[a]])]
        if tag == "iframe" and "srcdoc" in attrs:
            out += [(n.line, u, f"{w} in <iframe srcdoc>") for _, u, w in markup_urls(parse_html(attrs["srcdoc"]))]
        for a in DATA_DOCUMENT_ATTRS.get(tag, ()):
            doc_text = data_document(attrs.get(a, ""))
            if doc_text is not None:
                out += [(n.line, u, f"{w} in a data: document (<{tag} {a}>)") for _, u, w in markup_urls(parse_html(doc_text))]
        if tag == "style":
            out += [(n.line, u, "a URL in <style>") for _, u in css_urls(scan_css(n.text())[0])]
        if "style" in attrs:
            out += [(n.line, u, "a URL in style=\"\"") for _, u in css_urls(scan_css(attrs["style"])[0])]
        if tag == "script" and script_kind(n) in ("importmap", "speculationrules"):
            kind = script_kind(n)
            try:
                data = json.loads(n.text())
            except ValueError:
                data = None
            out += [(n.line, u, f"<script type=\"{kind}\">") for u in json_urls(data, kind)]
    return out


# The homepage's size for femto is on the wire: gzip at the level Cloudflare Pages serves at, not
# gzip's maximum. Measured on 2026-11-09 with curl -s -H 'Accept-Encoding:
# gzip' -H 'Accept: text/html' | wc -c on /docs: https://femto.style/docs, the 646,012-byte build of
# 776cce2 plus the zone's 367-byte analytics beacon, was served as 55,386 bytes, and
# https://femto-style.pages.dev/docs, the build byte for byte, as 55,086. Node's zlib (24.22) gives
# the build 55,754 bytes at level 7 and 54,858 at 8, and the femto.style page 56,038 and 55,143.
# Pages serves between those levels on both hosts, so the check compresses at the closest level
# that is not smaller than what it serves, level 7. Node does it, so the size follows the pinned
# .node-version, not the zlib that a Python build carries.
WIRE_GZIP_LEVEL = 7
GZIP_SIZE_JS = r"""
const zlib = require("node:zlib");
const chunks = [];
process.stdin.on("data", (d) => chunks.push(d));
process.stdin.on("end", () => {
  const out = zlib.gzipSync(Buffer.concat(chunks), { level: Number(process.argv[1]) });
  process.stdout.write(String(out.length));
});
"""


def gzip_size(data: bytes) -> int:
    """data's size gzipped as Pages serves it (WIRE_GZIP_LEVEL)."""
    proc = subprocess.run(["node", "-e", GZIP_SIZE_JS, str(WIRE_GZIP_LEVEL)], input=data, capture_output=True, check=True)
    return int(proc.stdout)


# JavaScript, read as tokens (js_tokens: espree; js_tokens_heuristic: the fallback's keyword sets).
JS_EXPR_KEYWORDS = {"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw", "case", "do",
                    "else", "yield", "await", "extends", "default"}
# After the ) that closes the head of one of these, a statement starts: a slash there opens a regex
# (`if (ok) /"/.test(s)`), where after any other ) it is a division.
JS_CONTROL_HEADS = {"if", "for", "while", "with"}
JS_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}
JS_SPACE = " \t\n\r\f\v\u00a0\ufeff\u2028\u2029"
# parseFromString's document is inert, but its nodes load once a script moves them into the page.
HTML_SINK_CALLS = {"write", "writeln", "insertAdjacentHTML", "createContextualFragment", "setHTMLUnsafe", "setHTML",
                   "parseFromString"}
HTML_SINK_PROPS = {"innerHTML", "outerHTML", "srcdoc"}  # an iframe's srcdoc is a document of its own
# An absolute URL in a string: http(s)://host, or //host at the start of the string or after a
# quote, a parenthesis, "=", "," or a space (a protocol-relative URL in a quoted attribute). Any
# host: dotted, localhost, an IP address, a port.
ABS_URL = re.compile(r"(?:(?<![\w.+-])(?i:https?|wss?):|^|(?<=[\"'(=\s,]))[/\\]{2}[^\s/\\\"'`<>?#)]+[^\s\"'`<>)]*", re.M)


def js_unescape(body: str) -> str:
    out, i, n = [], 0, len(body)
    while i < n:
        c = body[i]
        if c != "\\" or i + 1 >= n:
            out.append(c)
            i += 1
            continue
        e = body[i + 1]
        if e == "x" and re.fullmatch(r"[0-9A-Fa-f]{2}", body[i + 2:i + 4]):
            out.append(chr(int(body[i + 2:i + 4], 16)))
            i += 4
        elif e == "u" and body[i + 2:i + 3] == "{" and re.match(r"[0-9A-Fa-f]{1,6}\}", body[i + 3:]):
            j = body.index("}", i + 3)
            out.append(chr(min(int(body[i + 3:j], 16), 0x10FFFF)))
            i = j + 1
        elif e == "u" and re.fullmatch(r"[0-9A-Fa-f]{4}", body[i + 2:i + 6]):
            out.append(chr(int(body[i + 2:i + 6], 16)))
            i += 6
        elif e == "\r":
            i += 3 if body[i + 2:i + 3] == "\n" else 2
        elif e in "\n\u2028\u2029":
            i += 2
        else:
            out.append(JS_ESCAPES.get(e, e))
            i += 2
    return "".join(out)


# JavaScript is read with espree, ESLint's own parser (installed with eslint, a devDependency): a
# full parse gives exact tokens, so a slash is a regular expression or a division as the engine reads
# it (`{} / 2 + import("x")` is a division, then an import). One node process serves every script
# of a run. A script espree cannot parse is read with the heuristic tokenizer below and reported.
ESPREE = Path(__file__).resolve().parents[1] / "node_modules" / "espree" / "dist" / "espree.cjs"
_ESPREE_SERVER = r"""
const espree = require(process.argv[1]);
const rl = require("readline").createInterface({ input: process.stdin });
const modes = [{ sourceType: "module" }, { sourceType: "script" }, { sourceType: "commonjs" }];
rl.on("line", (line) => {
  const { code } = JSON.parse(line);
  let out = null, err = null;
  for (const m of modes) {
    try {
      const ast = espree.parse(code, Object.assign({ ecmaVersion: "latest", tokens: true, range: true }, m));
      out = ast.tokens.map((t) => [t.type, t.range[0], t.range[1], t.value]);
      break;
    } catch (e) { if (err === null) err = String((e && e.message) || e); }
  }
  process.stdout.write(JSON.stringify(out ? { tokens: out } : { error: err }) + "\n");
});
"""
_espree = {"proc": None, "why": None}
JS_UNPARSED: dict[str, str] = {}  # the first 80 characters of a script espree could not read -> why


def _espree_stop():
    proc = _espree["proc"]
    if proc is not None and proc.poll() is None:
        try:
            proc.stdin.close()
            proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            proc.kill()


def espree_tokens(text: str) -> list | None:
    """espree's tokens of a script, [type, start, end, value]; None when it cannot read the script (the
    reason goes to JS_UNPARSED) or cannot run."""
    if _espree["why"] is not None:
        JS_UNPARSED.setdefault(" ".join(text.split())[:80], _espree["why"])
        return None
    proc = _espree["proc"]
    if proc is None or proc.poll() is not None:
        if not ESPREE.is_file():
            _espree["why"] = f"espree is not installed ({ESPREE.relative_to(ESPREE.parents[3])}: npm install)"
            return espree_tokens(text)
        try:
            proc = subprocess.Popen(["node", "-e", _ESPREE_SERVER, str(ESPREE)], stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1)
        except OSError as e:
            _espree["why"] = f"node cannot run: {e}"
            return espree_tokens(text)
        _espree["proc"] = proc
        atexit.register(_espree_stop)
    try:
        proc.stdin.write(json.dumps({"code": text}) + "\n")
        proc.stdin.flush()
        res = json.loads(proc.stdout.readline() or "null")
    except (OSError, ValueError) as e:
        _espree["why"] = f"the espree process failed: {e}"
        return espree_tokens(text)
    if not isinstance(res, dict) or "tokens" not in res:
        JS_UNPARSED.setdefault(" ".join(text.split())[:80], (res or {}).get("error") if isinstance(res, dict) else "no answer")
        return None
    return res["tokens"]


def js_tokens(text: str) -> list[tuple[str, int, int, str]]:
    """(kind, start, end, value) for each token of JavaScript source, comments and spaces left out.
    Kinds: "str" (a string literal, or a whole template literal at its opening backtick, with its
    escapes decoded and each substitution as PLACEHOLDER; the substitution's own tokens follow it),
    "name" (identifiers and keywords, escapes decoded), "num", "regex" and "punct" (one character).
    From espree's exact tokens; js_tokens_heuristic() for a script espree cannot read."""
    raw = espree_tokens(text)
    if raw is None:
        return js_tokens_heuristic(text)
    toks: list[tuple[str, int, int, str]] = []
    open_tpl: list[tuple[int, list[str]]] = []  # open template literals: (token index, chunks so far)
    for typ, start, end, v in raw:
        if typ == "Template":
            body = v[1:]
            closed = body.endswith("`")
            chunk = js_unescape(body[:-1] if closed else body[:-2])
            if v.startswith("`"):
                if closed:
                    toks.append(("str", start, end, chunk))
                else:
                    open_tpl.append((len(toks), [chunk]))
                    toks.append(("str", start, end, ""))
            elif open_tpl:
                idx, chunks = open_tpl[-1]
                chunks.append(chunk)
                if closed:
                    open_tpl.pop()
                    toks[idx] = ("str", toks[idx][1], end, PLACEHOLDER.join(chunks))
        elif typ == "String":
            toks.append(("str", start, end, js_unescape(v[1:-1])))
        elif typ == "Punctuator":
            toks += [("punct", start + i, start + i + 1, c) for i, c in enumerate(v)]
        elif typ == "RegularExpression":
            toks.append(("regex", start, end, text[start:end]))
        elif typ == "Numeric":
            toks.append(("num", start, end, v))
        else:  # Keyword, Identifier, Boolean, Null, PrivateIdentifier
            toks.append(("name", start, end, v))
    for idx, chunks in open_tpl:
        toks[idx] = ("str", toks[idx][1], len(text), PLACEHOLDER.join(chunks))
    return toks


def js_tokens_heuristic(text: str) -> list[tuple[str, int, int, str]]:
    """js_tokens() without a parser: enough of the lexical grammar to keep comments out, to tell a
    regular expression from a division in the common cases (after a keyword such as `return` a slash
    opens a regex), to follow a template literal into its substitutions, and to decode string
    escapes (`https:\\/\\/x` is `https://x`). Used only for a script espree cannot read."""
    toks: list[tuple[str, int, int, str]] = []
    opened: list[tuple[int, int]] = []  # open substitutions: (brace depth at "${", template token index)
    chunks: dict[int, list[str]] = {}  # template token index: its text so far
    state = {"depth": 0, "subst": False}
    parens: list[bool] = []  # open ( : whether it opens the head of if, for, while or with
    control_close: set[int] = set()  # token indices of the ) that close such a head

    def keyword_at(k: int, words) -> bool:
        """Token k is one of words as a keyword, not a property name (x.if, x?.default)."""
        return (0 <= k < len(toks) and toks[k][0] == "name" and toks[k][3] in words
                and not (k and toks[k - 1][0] == "punct" and toks[k - 1][3] == "."))
    i, n = 0, len(text)

    def add(tok: tuple[str, int, int, str]):
        toks.append(tok)
        state["subst"] = False

    def template(start: int, idx: int) -> int:
        j = start
        while j < n and text[j] != "`" and not text.startswith("${", j):
            j += 2 if text[j] == "\\" else 1
        chunks[idx].append(js_unescape(text[start:min(j, n)]))
        if j < n and text[j] != "`":
            opened.append((state["depth"], idx))
            state["subst"] = True
            return j + 2
        toks[idx] = ("str", toks[idx][1], min(j + 1, n), PLACEHOLDER.join(chunks.pop(idx)))
        return j + 1

    def regex_allowed() -> bool:
        if state["subst"] or not toks:
            return True
        kind, _, _, v = toks[-1]
        if kind == "name":
            return keyword_at(len(toks) - 1, JS_EXPR_KEYWORDS)
        if kind == "punct" and v == ")":
            return len(toks) - 1 in control_close
        if kind != "punct" or v == "]":
            return False
        if v in "+-" and len(toks) >= 3 and toks[-2][3] == v and toks[-2][2] == toks[-1][1] and (
                toks[-3][0] in ("name", "num", "str") or toks[-3][3] in ")]"):
            return False  # after a postfix ++ or --
        return True

    while i < n:
        c = text[i]
        if c in JS_SPACE:
            i += 1
        elif text.startswith("//", i) or (i == 0 and text.startswith("#!")):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            add(("str", i, min(j + 1, n), js_unescape(text[i + 1:min(j, n)])))
            i = j + 1
        elif c == "`":
            idx = len(toks)
            add(("str", i, i + 1, ""))
            chunks[idx] = []
            i = template(i + 1, idx)
        elif c == "}" and opened and opened[-1][0] == state["depth"]:
            i = template(i + 1, opened.pop()[1])
        elif c == "/" and regex_allowed():
            j, cls = i + 1, False
            while j < n and text[j] != "\n":
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "[":
                    cls = True
                elif text[j] == "]":
                    cls = False
                elif text[j] == "/" and not cls:
                    break
                j += 1
            j += 1
            while j < n and (text[j].isalnum() or text[j] in "_$"):
                j += 1
            add(("regex", i, min(j, n), text[i:j]))
            i = j
        elif c.isalpha() or c in "_$#\\" or ord(c) > 127:
            j = i + 1
            while j < n and (text[j].isalnum() or text[j] in "_$\\" or (ord(text[j]) > 127 and text[j] not in JS_SPACE)):
                j += 1
            name = text[i:j]
            add(("name", i, j, js_unescape(name) if "\\" in name else name))
            i = j
        elif c.isdigit() or (c == "." and text[i + 1:i + 2].isdigit()):
            j = i + 1
            while j < n and (text[j].isalnum() or text[j] in "._"):
                j += 1
            add(("num", i, j, text[i:j]))
            i = j
        else:
            if c == "{":
                state["depth"] += 1
            elif c == "}":
                state["depth"] = max(state["depth"] - 1, 0)
            elif c == "(":
                parens.append(keyword_at(len(toks) - 1, JS_CONTROL_HEADS)
                              or (keyword_at(len(toks) - 1, {"await"}) and keyword_at(len(toks) - 2, {"for"})))
            elif c == ")" and parens and parens.pop():
                control_close.add(len(toks))
            add(("punct", i, i + 1, c))
            i += 1
    for idx in list(chunks):  # an unterminated template
        toks[idx] = ("str", toks[idx][1], n, PLACEHOLDER.join(chunks.pop(idx)))
    return toks


def js_imports(toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str]]:
    """(offset, specifier) of every `import … from "x"`, `export … from "x"`, `import "x"` and
    `import("x…")` whose specifier is (or starts with) a literal string."""
    out = []
    for k, (kind, start, _, v) in enumerate(toks):
        if kind != "name" or v not in ("import", "from") or (k and toks[k - 1][:1] == ("punct",) and toks[k - 1][3] == "."):
            continue
        j = k + 1
        if v == "import" and j < len(toks) and toks[j][0] == "punct" and toks[j][3] == "(":
            j += 1
            while j < len(toks) and toks[j][0] == "punct" and toks[j][3] == "(":  # import(("x"))
                j += 1
        if j < len(toks) and toks[j][0] == "str":
            out.append((start, toks[j][3]))
    return out


def join_literals(text: str, toks: list[tuple[str, int, int, str]], a: int, stop_comma: bool) -> str:
    """The string an expression starting at token a builds: literals joined by + are joined, and
    anything else becomes one PLACEHOLDER. It ends at ), ] or } closing an outer bracket, at ; (and
    , when stop_comma), or where a new statement starts on the next line."""
    parts: list[str] = []
    depth = 0
    for k in range(a, len(toks)):
        kind, start, _, v = toks[k]
        if kind == "punct":
            if v in "([{":
                depth += 1
            elif v in ")]}":
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0 and (v == ";" or (v == "," and stop_comma)):
                break
        elif k > a and depth == 0 and toks[k - 1][0] != "punct" and "\n" in text[toks[k - 1][2]:start]:
            break
        if kind == "str":
            parts.append(v)
        elif not (kind == "punct" and v == "+") and parts and parts[-1] != PLACEHOLDER:
            parts.append(PLACEHOLDER)
    return "".join(parts)


def js_html_writes(text: str, toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str, str]]:
    """(offset, html, sink) for literal HTML that a script hands to the HTML parser: document.write()
    and writeln(), insertAdjacentHTML(), createContextualFragment(), setHTMLUnsafe(), and
    assignments to innerHTML or outerHTML. Elements in it load what they name, as in the page's own
    markup; text a script only displays (textContent) is not HTML and is not read here."""
    out = []
    for k, (kind, start, _, v) in enumerate(toks):
        if kind == "str" and v in HTML_SINK_CALLS | HTML_SINK_PROPS and 0 < k and k + 1 < len(toks) \
                and toks[k - 1][3] == "[" and toks[k + 1][3] == "]" and toks[k - 1][0] == toks[k + 1][0] == "punct":
            # document["write"](...), el["innerHTML"] = ...: read as the dotted forms
            toks = toks[:k - 1] + [("punct", toks[k - 1][1], toks[k - 1][2], "."), ("name", start, toks[k][2], v)] \
                + toks[k + 2:]
            return js_html_writes(text, toks)
        if kind != "name" or k + 1 >= len(toks) or toks[k + 1][0] != "punct":
            continue
        nxt = toks[k + 1][3]
        if v in HTML_SINK_CALLS and nxt == "." and k + 3 < len(toks) and toks[k + 2][3] in ("call", "apply") \
                and toks[k + 3][3] == "(":
            # document.write.call(document, "<x>") and .apply(document, ["<x>"]): the arguments after
            # the first (insertAdjacentHTML: after the second).
            a = arg_start(toks, k + 4, 1 + (v == "insertAdjacentHTML"))
            if a is None:
                continue
            if toks[k + 2][3] == "apply" and toks[a][0] == "punct" and toks[a][3] == "[":
                a += 1
            markup = join_literals(text, toks, a, stop_comma=False)
            if "<" in markup:
                out.append((start, markup, v))
            continue
        if v == "setAttribute" and nxt == "(" and k + 2 < len(toks) and toks[k + 2][0] == "str" \
                and toks[k + 2][3].lower() in ("srcdoc", "innerhtml"):
            a = arg_start(toks, k + 2, 1)  # el.setAttribute("srcdoc", "<x>")
            if a is not None:
                markup = join_literals(text, toks, a, stop_comma=True)
                if "<" in markup:
                    out.append((start, markup, "srcdoc"))
            continue
        if v in HTML_SINK_CALLS and nxt == "(":
            a = k + 2
            if v == "insertAdjacentHTML":  # the second argument
                depth = 0
                while a < len(toks) and not (toks[a][3] == "," and toks[a][0] == "punct" and depth == 0):
                    depth += toks[a][3] in "([{" if toks[a][0] == "punct" else 0
                    depth -= toks[a][3] in ")]}" if toks[a][0] == "punct" else 0
                    if depth < 0:
                        break
                    a += 1
                if depth < 0 or a >= len(toks):
                    continue
                a += 1
            markup = join_literals(text, toks, a, stop_comma=False)
        elif v in HTML_SINK_PROPS and k and toks[k - 1][3] == "." and nxt in "=+":
            a = k + 2
            if nxt == "+":
                if not (a < len(toks) and toks[a][3] == "=" and toks[a][1] == toks[k + 1][2]):
                    continue
                a += 1
            elif a < len(toks) and toks[a][3] == "=" and toks[a][1] == toks[k + 1][2]:
                continue  # == or ===: a comparison
            markup = join_literals(text, toks, a, stop_comma=True)
        else:
            continue
        if "<" in markup:
            out.append((start, markup, v))
    return out


def arg_start(toks: list[tuple[str, int, int, str]], a: int, skip: int) -> int | None:
    """The token index of a call's argument after `skip` arguments, from the token after its "(";
    None when the call has fewer."""
    depth = 0
    while skip and a < len(toks):
        t = toks[a]
        if t[0] == "punct" and t[3] in "([{":
            depth += 1
        elif t[0] == "punct" and t[3] in ")]}":
            if depth == 0:
                return None
            depth -= 1
        elif t[0] == "punct" and t[3] == "," and depth == 0:
            skip -= 1
        a += 1
    return a if a < len(toks) and not (toks[a][0] == "punct" and toks[a][3] == ")") else None


def literal_runs(toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str]]:
    """(offset, value) of each string literal, and of each run of literals joined with +."""
    out = [(t[1], t[3]) for t in toks if t[0] == "str"]
    k = 0
    while k < len(toks):
        if toks[k][0] != "str":
            k += 1
            continue
        j, parts = k, [toks[k][3]]
        while j + 2 < len(toks) and toks[j + 1][:1] == ("punct",) and toks[j + 1][3] == "+" and toks[j + 2][0] == "str":
            j += 2
            parts.append(toks[j][3])
        if len(parts) > 1:
            out.append((toks[k][1], "".join(parts)))
        k = j + 1
    return out


def sink_uses(toks: list[tuple[str, int, int, str]], names: set[str], followed) -> list[tuple[int, str]]:
    """(offset, name) of every mention of one of names that followed(k) does not accept as a form the
    check reads: an identifier, or a string (a computed access such as x["write"], a name joined at
    run time from literals) equal to one of them."""
    out = []
    for k, (kind, start, _, v) in enumerate(toks):
        if kind == "name" and v in names and not followed(k):
            out.append((start, v))
    for o, v in literal_runs(toks):
        if v in names:
            k = next((i for i, t in enumerate(toks) if t[1] == o), -1)
            # x["write"](...) and x["innerHTML"] = ... are read as their dotted forms
            if not (k > 0 and toks[k - 1][3] == "[" and k + 1 < len(toks) and toks[k + 1][3] == "]" and followed(k)):
                out.append((o, v))
    return out


def html_sink_aliases(toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str]]:
    """Uses of an HTML sink the check cannot follow to its argument: document.write and writeln,
    insertAdjacentHTML, createContextualFragment, setHTML(Unsafe), DOMParser's parseFromString and
    innerHTML, outerHTML or srcdoc anywhere but in a direct call (with .call or .apply too) or a
    direct assignment: an alias (const w = document.write), .bind(), Reflect.apply(), destructuring, a
    computed name. Then any string in any script may reach the HTML parser."""
    calls, props = HTML_SINK_CALLS, HTML_SINK_PROPS

    def followed(k):
        j = k + 1 if toks[k][0] == "name" else k + 2  # past x["name"]'s ]
        if j >= len(toks):
            return False
        nxt = toks[j][3]
        if toks[k][3] in calls:
            return nxt == "(" or (nxt == "." and j + 2 < len(toks) and toks[j + 1][3] in ("call", "apply")
                                  and toks[j + 2][3] == "(")
        if toks[k][3] in props:
            # an assignment the check reads, or a read (getting innerHTML never parses anything)
            return not (nxt == "." and j + 1 < len(toks) and toks[j + 1][3] in ("call", "apply", "bind"))
        return True
    return sink_uses(toks, calls | props, followed)


WORKER_NAMES = {"Worker", "SharedWorker", "serviceWorker", "importScripts", "addModule", "audioWorklet", "paintWorklet",
                "layoutWorklet", "animationWorklet"}


def worker_aliases(toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str]]:
    """Uses of a worker or worklet API in a form js_workers() does not read (new (Worker)(url), const
    W = Worker, const sw = navigator.serviceWorker; sw.register(url), "serviceWorker" in navigator):
    then the check cannot tell which scripts run in a worker."""
    def followed(k):
        if toks[k][0] != "name":
            return False
        v = toks[k][3]
        nxt = toks[k + 1][3] if k + 1 < len(toks) else ""
        if v in ("Worker", "SharedWorker"):
            dotted = k and toks[k - 1][3] == "."
            return nxt == "(" and k > 0 and (toks[k - 1][3] == "new" or (dotted and k >= 3 and toks[k - 3][3] == "new"))
        if v == "serviceWorker":
            return nxt == "." and k + 3 < len(toks) and toks[k + 2][3] == "register" and toks[k + 3][3] == "("
        if v == "importScripts":
            return nxt == "("
        if v == "addModule":
            return nxt == "(" and k > 0 and toks[k - 1][3] == "."
        return nxt == "." and k + 3 < len(toks) and toks[k + 2][3] == "addModule" and toks[k + 3][3] == "("
    return sink_uses(toks, WORKER_NAMES, followed)


WORKER_CTORS = {"Worker", "SharedWorker"}


def js_workers(text: str, toks: list[tuple[str, int, int, str]]) -> list[tuple[int, str, str, str]]:
    """(offset, what, url, base) for every script a script starts in a worker: new Worker(url),
    new SharedWorker(url), navigator.serviceWorker.register(url), and each importScripts() argument.
    base is "script" for new URL("x", import.meta.url) (relative to the script's own file), else
    "document". A URL that is not literal holds PLACEHOLDER."""
    out = []
    for k, (kind, start, _, v) in enumerate(toks):
        if kind != "name" or k + 1 >= len(toks) or toks[k + 1][3] != "(" or toks[k + 1][0] != "punct":
            continue
        dotted = k and toks[k - 1][0] == "punct" and toks[k - 1][3] == "."
        if v in WORKER_CTORS and k and (toks[k - 1][3] == "new" or (dotted and k >= 3 and toks[k - 3][3] == "new")):
            what = f"new {v}()"
        elif v == "register" and dotted and k >= 2 and toks[k - 2][3] == "serviceWorker":
            what = "serviceWorker.register()"
        elif v == "addModule" and dotted:
            what = "a worklet's addModule()"
        elif v == "importScripts" and not dotted:
            a, depth = k + 2, 0
            args = [a]
            while a < len(toks):
                t = toks[a]
                if t[0] == "punct" and t[3] in "([{":
                    depth += 1
                elif t[0] == "punct" and t[3] in ")]}":
                    if depth == 0:
                        break
                    depth -= 1
                elif t[0] == "punct" and t[3] == "," and depth == 0:
                    args.append(a + 1)
                a += 1
            out += [(start, "importScripts()", join_literals(text, toks, x, stop_comma=True), "script") for x in args
                    if x < len(toks) and not (toks[x][0] == "punct" and toks[x][3] == ")")]
            continue
        else:
            continue
        a = k + 2
        if a + 2 < len(toks) and toks[a][3] == "new" and toks[a + 1][3] == "URL" and toks[a + 2][3] == "(":
            out.append((start, what, join_literals(text, toks, a + 3, stop_comma=True), "script"))
        else:
            out.append((start, what, join_literals(text, toks, a, stop_comma=True), "document"))
    return out


def js_scan(text: str, where: str, base_line: int, cross: list[str], shown: list[str], label: str = "",
            blocking: list[str] | None = None, workers: list | None = None, strict: str | bool = False,
            markup: str | None = None):
    """Criterion 15's static read of JavaScript: a dist file, an inline <script>, an event handler
    attribute or a javascript: URL. A static or dynamic import() of another origin, and HTML handed
    to the parser (document.write() and writeln(), with .call() and .apply() too, innerHTML,
    insertAdjacentHTML(), ...) whose elements load from another origin, go to `cross`. Any other
    absolute URL in a string goes to `shown`: it may be a fetch(), an inserted element or text a
    script only displays (a code sample), which a static read cannot tell apart, so the harness's
    network log decides (Resource Timing and CSP reports per dist document). A URL whose host is
    built at run time is listed too.

    markup (a reason) reads every string that holds markup as HTML written into the page: in a
    javascript: URL, whose string result is the frame's document, and in every script once any script
    uses an HTML sink in a form the check cannot follow to its argument (html_sink_aliases()).

    A script that document.write() or writeln() writes runs as if it were in the markup: a classic
    one without async or defer goes to `blocking`. Scripts started in a worker go to `workers`
    ((where, line, what, url, base)): a worker keeps its own network log, which no page can read,
    so criterion_15 reads the worker script itself with strict set (to the reason), where every
    absolute URL of another origin in a string fails (`cross`) instead of being listed."""
    toks = js_tokens(text)
    line = lambda o: base_line + line_of(text, o) - 1
    judged: set[str] = set()

    def show(o: int, what: str, url: str):
        entry = f"{where}:{line(o)}: {label}{what}{shown_url(url)}"
        if entry not in shown:
            shown.append(entry)

    def written_html(o: int, html_text: str, sink: str, how: str):
        written = parse_html(html_text)
        if blocking is not None and sink in ("write", "writeln", "*"):
            for n in written.iter():
                if n.tag != "script" or script_kind(n) != "classic" or inert(n):
                    continue
                src = next((n.attrs[a] for a in ("src", "href", "xlink:href") if a in n.attrs), None)
                if src is None:
                    blocking.append(f"{where}:{line(o)}: {label}an inline classic script that {how}")
                elif "async" not in n.attrs and "defer" not in n.attrs:
                    blocking.append(f"{where}:{line(o)}: {label}<script src={shown_url(src)!r}> that {how}, without "
                                    "async or defer")
        for _, url, what in markup_urls(written):
            if same_origin(url) is False:
                judged.add(url)
                if built_host(url):
                    show(o, f"writes {what} (host built at run time) ", url)
                else:
                    cross.append(f"{where}:{line(o)}: {label}{what} {shown_url(url)} in HTML that {how}")

    for o, spec in js_imports(toks):
        if same_origin(spec) is False:
            judged.add(spec)
            if built_host(spec):
                show(o, "imports (host built at run time) ", spec)
            else:
                cross.append(f"{where}:{line(o)}: {label}imports {shown_url(spec)}")
    done: set[int] = set()
    for o, html_text, sink in js_html_writes(text, toks):
        done.add(o)
        written_html(o, html_text, sink, f"document.{sink}() writes" if sink in ("write", "writeln") else
                     f"the script hands to {sink}")
    if markup:
        for o, v in literal_runs(toks):
            if re.search(r"<[A-Za-z!/]", v) and o not in done:
                written_html(o, v, "*", f"may reach the HTML parser ({markup})")
    for o, what, url, base in js_workers(text, toks):
        judged.add(url)
        if same_origin(url) is False and not built_host(url):
            cross.append(f"{where}:{line(o)}: {label}{what} loads {shown_url(url)}")
        elif workers is not None:
            workers.append((where, line(o), what, url, base))
        elif PLACEHOLDER in url or same_origin(url) is False:
            cross.append(f"{where}:{line(o)}: {label}{what} with a URL built at run time ({shown_url(url)}): a worker's "
                         "loads are in its own network log, which the harness cannot read, so its script must be a "
                         "file the static check can read")
    for kind, o, _, v in toks:
        if kind != "str":
            continue
        for m in ABS_URL.finditer(v):
            url = m.group(0)
            if SVG_NS.match(url) or same_origin(url) is not False or any(url in j or j in url for j in judged):
                continue
            if strict:
                why = strict if isinstance(strict, str) else "a script that runs in a worker"
                cross.append(f"{where}:{line(o)}: {label}{shown_url(url)} in {why} (a worker's loads are not in the "
                             "page's Resource Timing, so any absolute URL of another origin fails)")
            else:
                show(o, "", url)


def worker_scripts(root: Path, dist: Path, workers: list, cross: list[str]) -> list[str]:
    """Read every script started in a worker strictly (js_scan strict): the harness reads only the
    page's and its frames' Resource Timing, never a worker's, so a worker script's cross-origin URLs
    fail here, and so does a worker script this check cannot find (a URL built at run time, a
    blob: worker, a missing file). A relative URL resolves against the page (or, for new URL(x,
    import.meta.url) and importScripts(), the calling script), or else the site root. Returns the
    files read."""
    done: list[str] = []
    queue = list(workers)
    while queue:
        where, line, what, url, base = queue.pop(0)
        u = url.strip(URL_STRIP)
        so = same_origin(u)
        if PLACEHOLDER in u or so is not True or u.lower().startswith(("data:", "blob:", "javascript:")):
            cross.append(f"{where}:{line}: {what} starts {shown_url(u) or '(empty)'}, a worker script this check cannot read "
                         "(a worker's loads are in its own network log, which the harness cannot read either)")
            continue
        path = re.split(r"[?#]", u.replace("\\", "/"), maxsplit=1)[0]
        here = PurePosixPath("/" + where.split(":")[0].removeprefix(rel(root, dist)).lstrip("/"))
        cands = []
        if path.startswith("/"):
            cands.append(path)
        else:
            cands += [str(PurePosixPath(here.parent, path)), "/" + path]
        found = None
        for c in cands:
            norm = os.path.normpath(c).lstrip("/")
            f = dist / norm
            if f.is_file() and dist.resolve() in f.resolve().parents:
                found = f
                break
        if found is None:
            cross.append(f"{where}:{line}: {what} starts {shown_url(u)}, which is not a file in dist/ (tried "
                         f"{', '.join(cands)}): a worker script this check cannot read")
            continue
        name = rel(root, found)
        if name in done:
            continue
        done.append(name)
        more: list = []
        js_scan(found.read_text(encoding="utf-8", errors="replace"), name, 1, cross, [], "", None, more, strict=True)
        queue += more
    return done


def manifest_urls(data) -> list[str]:
    """Icon and screenshot URLs of a web app manifest, which the browser fetches."""
    if not isinstance(data, dict):
        return []
    items = [*(data.get("icons") or []), *(data.get("screenshots") or [])]
    for sc in data.get("shortcuts") or []:
        if isinstance(sc, dict):
            items += sc.get("icons") or []
    return [i["src"] for i in items if isinstance(i, dict) and isinstance(i.get("src"), str)]


# One <link rel=stylesheet> into femto's themes/, as the ?theme= script writes it. js_html_writes()
# reads a template substitution (${theme}) as PLACEHOLDER, and its tokens add one after the literal.
THEME_LINK = re.compile(r"""^\s*<link\s(?=[^>]*\brel\s*=\s*["']?stylesheet["'\s>])[^>]*\bhref\s*=\s*["']?/vendor/femto/css/"""
                        r"""themes/[^>]*>[\s\ue000]*$""", re.I)
HEAD_SCRIPTS = ("theme", "scheme")  # criterion 15: the ?theme= script, then the color-scheme script
HEAD_SCRIPT_NAMES = {"theme": "the ?theme= script", "scheme": "the color-scheme script",
                     "both": "one script that does both (the ?theme= document.write and femtoColorScheme)",
                     "other": "another script"}


def head_script_role(text: str) -> str:
    """Which of criterion 15's two inline head scripts an inline classic script in <head> is (PLAN.md
    Decisions 8 and 14): "theme", the ?theme= script, which hands the parser HTML, and only through
    document.write() or writeln(), and only <link rel=stylesheet> elements into
    /vendor/femto/css/themes/; "scheme", the color-scheme script, which names its storage key
    femtoColorScheme in a string and hands the parser no HTML; "both" for one script that is both
    (the single script of before the split, which lets Firefox paint before the theme's stylesheet);
    "other" for anything else."""
    toks = js_tokens(text)
    writes = js_html_writes(text, toks)
    theme = bool(writes) and all(sink in ("write", "writeln") and THEME_LINK.match(markup) for _, markup, sink in writes)
    scheme = any(kind == "str" and v == "femtoColorScheme" for kind, _, _, v in toks)
    if theme and scheme:
        return "both"
    if theme:
        return "theme"
    return "scheme" if scheme and not writes else "other"


def criterion_15(ctx: Context) -> Result:
    r = Result(15, "Performance (static parts; run-time loads and layout shift are the harness's)")
    pages = ctx.dist_pages()
    if not pages:
        r.not_yet("no HTML in dist/ (npm run build writes it)")
        r.not_yet(f"loads made at run time (scripts, inserted elements) need a browser: {HARNESS_15_LOADS}")
        r.not_yet(f"layout shift and landing position need a browser: {HARNESS[15]}")
        return r
    root, dist = ctx.root, ctx.dist
    cross, femto_abs, blocking, heads, shown = [], 0, [], 0, []
    # The inline head scripts a page may have: the ?theme= script, then the color-scheme script.
    expected = HEAD_SCRIPTS
    expected_text = "two inline head scripts, the ?theme= script then the color-scheme script"
    workers: list = []  # (where, line, what, url, base): scripts started in a worker, read strictly below
    JS_UNPARSED.clear()
    # Every piece of JavaScript of the site, first, so that a use of an HTML sink or a worker API the
    # check cannot follow, in any of them, changes how all of them are read: (text, where, line,
    # label, javascript: URL).
    sources: list[tuple[str, str, int, str, bool]] = []
    for p in pages:
        doc = ctx.page(p)
        where = rel(root, p)
        for n in doc.iter():
            if n.tag == "#document":
                continue
            for a, v in n.attrs.items():
                if a.startswith("on") and v.strip():
                    sources.append((v, where, n.line, f"<{n.tag} {a}> ", False))
                elif a in ("href", "src", "action", "formaction", "data") and \
                        re.sub(r"[\t\n\r]", "", v.strip(URL_STRIP)).lower().startswith("javascript:"):
                    # A javascript: URL runs its percent-decoded text; a string result becomes the
                    # frame's (or, on a click, the page's) document.
                    body = unquote(re.sub(r"[\t\n\r]", "", v.strip(URL_STRIP)).split(":", 1)[1])
                    sources.append((body, where, n.line, f"<{n.tag} {a}=\"javascript:\"> ", True))
            if n.tag == "script" and script_kind(n) in ("classic", "module") and \
                    not any(a in n.attrs for a in ("src", "href", "xlink:href")):
                sources.append((n.text(), where, n.line, "", False))
    for p in files_under(dist, (".js", ".mjs")):
        sources.append((p.read_text(encoding="utf-8", errors="replace"), rel(root, p), 1, "", False))
    sink_alias, worker_alias = [], []
    for text, where, line0, label, _ in sources:
        toks = js_tokens(text)
        sink_alias += [f"{where}:{line0 + line_of(text, o) - 1}: {label}{v}" for o, v in html_sink_aliases(toks)]
        worker_alias += [f"{where}:{line0 + line_of(text, o) - 1}: {label}{v}" for o, v in worker_aliases(toks)]
    markup_why = (f"{sink_alias[0]} uses an HTML sink in a form this check cannot follow" if sink_alias else None)
    for text, where, line0, label, jsurl in sources:
        js_scan(text, where, line0, cross, shown, label, blocking, workers,
                markup=markup_why or ("a javascript: URL's string result is a document" if jsurl else None))
    for p in pages:
        doc = ctx.page(p)
        where = rel(root, p)
        head = next(iter(doc.find_all("head")), None)
        inline_head: list[tuple[int, str]] = []  # (line, head_script_role) of each inline classic script in <head>
        for n in doc.iter():
            if n.tag == "#document":
                continue
            if "blocking" in n.attrs and "render" in n.attrs["blocking"].lower().split():
                blocking.append(f"{where}:{n.line}: <{n.tag} blocking=\"render\"> (render-blocking; Decision 12 rules "
                                "blocking=\"render\" out)")
            if n.tag != "script":
                continue
            kind = script_kind(n)
            src = next((n.attrs[a] for a in ("src", "href", "xlink:href") if a in n.attrs), None)  # SVG's <script href>
            if kind != "classic" or inert(n):
                continue
            if src is not None:
                if "async" not in n.attrs and "defer" not in n.attrs:
                    blocking.append(f"{where}:{n.line}: <script src={src!r}> without async or defer")
            elif head is not None and head in n.ancestors():
                inline_head.append((n.line, head_script_role(n.text())))
            else:
                blocking.append(f"{where}:{n.line}: an inline classic script outside <head>")
        # A page has no inline classic script in <head>, or exactly the two, in this order: a third
        # one, a reordered pair, one of them alone, the two merged into one or any other script fails.
        if inline_head and tuple(role for _, role in inline_head) != expected:
            found = ", ".join(f"line {line}: {HEAD_SCRIPT_NAMES[role]}" for line, role in inline_head)
            blocking.append(f"{where}: {len(inline_head)} inline classic script(s) in <head> ({found}), expected the "
                            + expected_text)
        heads += bool(inline_head) and tuple(role for _, role in inline_head) == expected
        for line, url, what in markup_urls(doc):
            so = same_origin(url)
            if so is False:
                cross.append(f"{where}:{line}: {what} {url.strip()[:100]}"
                             + (" (every relative URL on the page resolves against it)" if what == "<base href>" else ""))
            elif so is None:
                femto_abs += 1
    for p in files_under(dist, (".css",)):
        code, _, _ = scan_css(p.read_text(encoding="utf-8", errors="replace"))
        for o, url in css_urls(code):
            if same_origin(url) is False:
                cross.append(f"{rel(root, p)}:{line_of(code, o)}: {url[:100]}")
    for p in files_under(dist, (".webmanifest", ".json")):
        if p.suffix.lower() == ".json" and p.name.lower() != "manifest.json":
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            r.fail(f"{rel(root, p)}: not valid JSON, so its icon URLs cannot be read")
            continue
        cross += [f"{rel(root, p)}: icon {u[:100]}" for u in manifest_urls(data) if same_origin(u) is False]
    worker_files = worker_scripts(root, dist, workers, cross)
    if worker_alias:
        # A worker or worklet started in a form the check cannot follow: any script may run in it, so
        # every script is read as a worker script.
        why = f"a script of a site whose worker use the check cannot follow ({worker_alias[0]})"
        for text, where, line0, label, _ in sources:
            js_scan(text, where, line0, cross, [], label, None, None, strict=why)
        worker_files = list(dict.fromkeys(worker_files + [w for _, w, _, _, _ in sources]))
    cross = list(dict.fromkeys(cross))  # a worker script is also read as a dist script
    shown = [x for x in shown if x.split(":")[0] not in worker_files]  # judged strictly instead
    r.fails(f"{len(cross)} cross-origin resource(s) in markup, CSS, manifests, JS imports, HTML that JS writes or worker "
            "scripts:", cross, "more")
    if JS_UNPARSED:
        r.fails(f"{len(JS_UNPARSED)} script(s) that espree (ESLint's parser, ecmaVersion latest) cannot read, so their "
                "regular expressions and divisions are only told apart by a heuristic (Decision 12's JavaScript parses):",
                [f"{why}: {head}" for head, why in JS_UNPARSED.items()], "more")
    if worker_files:
        r.note(f"{len(worker_files)} worker script(s) read strictly (a worker's loads are not in the page's Resource Timing): "
               + ", ".join(worker_files[:MAX_LINES]))
    if worker_alias:
        r.note(f"{len(worker_alias)} use(s) of a worker API in a form the check cannot follow, so every script was read as "
               "a worker script: " + "; ".join(worker_alias[:4]))
    if sink_alias:
        r.note(f"{len(sink_alias)} use(s) of an HTML sink in a form the check cannot follow, so every string that holds "
               "markup was read as HTML written into the page: " + "; ".join(sink_alias[:4]))
    if not cross:
        r.ok(f"{len(pages)} pages: no cross-origin resource in their markup, CSS or manifest, and no cross-origin import, "
             "worker script or element in HTML their JS hands to the parser (document.write, innerHTML and the other "
             "sinks, javascript: URLs" + (", every string that holds markup" if sink_alias else "") + ")")
    if shown:
        r.note(f"{len(shown)} absolute URL(s) in JavaScript strings, listed for review and not judged here: a string may be a "
               "fetch(), an inserted element or text a script only displays; whether one loads is the harness's "
               "network log (" + HARNESS_15_LOADS + "):")
        for line in shown[:MAX_LINES]:
            r.note("  " + line)
        if len(shown) > MAX_LINES:
            r.note(f"  ... {len(shown) - MAX_LINES} more")
    if femto_abs:
        r.note(f"{femto_abs} resource URLs are absolute https://femto.style/ URLs (same origin once deployed, not under wrangler)")
    r.fails(f"{len(blocking)} render-blocking script(s) besides the {expected_text}:", blocking, "more")
    if not blocking:
        r.ok(("the only render-blocking scripts are the " if len(expected) > 1 else "the only render-blocking script is the ")
             + f"{expected_text} ({heads} of {len(pages)} pages have " + ("them)" if len(expected) > 1 else "it)"))

    r.not_yet(f"loads made at run time (scripts, inserted elements) need a browser: {HARNESS_15_LOADS}")
    r.not_yet(f"layout shift and landing position need a browser: {HARNESS[15]}")
    return r


# ---------------------------------------------------------------------------- the link check

# The link check of dist/. Every internal href, src and fragment in every dist page resolves: the
# page exists under the URL inventory (an extensionless page URL, as Cloudflare Pages serves dist/),
# the asset exists in dist/, and #<id> is an element's id (or an <a name>) in the target page's own
# tree (a fragment never reaches into a shadow root). CSS url()s and @imports in dist CSS and the web
# app manifest's icons are internal links too. External links are listed; with --external each one
# is fetched once (HEAD, then GET when HEAD fails; redirects followed) and a failure fails the check,
# except femto's npm and jsDelivr URLs while SOURCE's version keeps them from answering
# (awaits_publish), which are listed; an edit link to a file not on GitHub's main fails. The check
# proves itself on every run: LINK_CONTROLS plant a broken link of each kind in a copy of dist/, and
# each must fail with exactly its planted link.
LINK_ATTRS = {"a": ("href",), "area": ("href",), "link": ("href",), "script": ("src", "href", "xlink:href"),
              "img": ("src", "srcset"), "source": ("src", "srcset"), "video": ("src", "poster"), "audio": ("src",),
              "track": ("src",), "iframe": ("src",), "embed": ("src",), "object": ("data",), "form": ("action",),
              "button": ("formaction",), "input": ("src", "formaction"), "use": ("href", "xlink:href"),
              "image": ("href", "xlink:href"), "q": ("cite",), "blockquote": ("cite",), "ins": ("cite",), "del": ("cite",)}
META_URL_PROPS = {"og:url", "og:image", "og:image:url", "og:image:secure_url", "twitter:image", "twitter:url"}
NOT_LINKS = ("mailto:", "tel:", "data:", "blob:", "javascript:", "about:", "sms:")
# femto's npm and jsDelivr URLs: a CDN file or combine URL, a jsDelivr API URL or package page, an npm
# package page. Each names femto's package once or more, with a version after @ (or /v/ on npm), or none.
FEMTO_NPM_HOSTS = re.compile(r"^https://(?:cdn\.jsdelivr\.net/(?:npm|combine)/|data\.jsdelivr\.com/v1/packages?/npm/|"
                             r"www\.jsdelivr\.com/package/npm/|(?:www\.)?npmjs\.com/package/)")
FEMTO_NPM_SPEC = re.compile(re.escape(FEMTO_PACKAGE) + r"(?:@([^/,?#\s]+)|/v/([^/?#\s]+))?(?![\w.-])")
NPM_REGISTRY = "https://registry.npmjs.org/" + FEMTO_PACKAGE.replace("/", "%2f")


def femto_specs(url: str) -> list[str] | None:
    """The versions one of femto's npm or jsDelivr URLs names ("" for none: a package page, a bare
    package URL), or None for any other URL."""
    if not FEMTO_NPM_HOSTS.match(url):
        return None
    return [m.group(1) or m.group(2) or "" for m in FEMTO_NPM_SPEC.finditer(url)] or None


def awaits_publish(url: str, version: str, published: bool | None) -> str | None:
    """Why one of femto's npm or jsDelivr URLs cannot answer yet, or None when it must answer. The
    exemption is keyed to SOURCE's version (the owner, 2026-11-09): a range or tag URL (@3, @alpha or
    none) only while that version is a prerelease, since jsDelivr and npm skip prereleases for @3; an
    exact-version URL only while that version is not on npm (published False; None, the registry
    did not answer: only while it is a prerelease). Any other exact version must answer."""
    specs = femto_specs(url)
    for spec in specs or []:
        if EXACT_VERSION.match(spec):
            if spec == version and published is False:
                return f"{version} is not on npm yet (registry.npmjs.org)"
            if spec == version and published is None and "-" in version:
                return f"{version} is a prerelease, and registry.npmjs.org did not say whether it is on npm"
        elif "-" in version:
            return (f"{'@' + spec if spec else 'no version'}: a range or tag URL, which answers once femto is released, and "
                    f"SOURCE's version {version} is a prerelease")
    return None


def npm_versions(timeout: float = 20.0) -> set[str] | None:
    """The versions of femto's package on npm: none when the registry has no such package (404), or
    None when it does not answer."""
    import urllib.error
    import urllib.request
    req = urllib.request.Request(NPM_REGISTRY, headers={"Accept": "application/vnd.npm.install-v1+json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            data = json.loads(res.read())
        return set((data.get("versions") or {}) if isinstance(data, dict) else {})
    except urllib.error.HTTPError as e:
        return set() if e.code == 404 else None
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException):
        return None


LINK_CONTROLS = (  # (name, page, planted markup, the link the failure must name)
    ("a missing asset", "index.html", '<a href="/assets/no-such-file.css">x</a>', "/assets/no-such-file.css"),
    ("a missing page", "index.html", '<a href="/no-such-page">x</a>', "/no-such-page"),
    ("a missing fragment on another page", "index.html", '<a href="/docs#no-such-section">x</a>', "/docs#no-such-section"),
    ("a missing fragment on the page itself", "docs.html", '<a href="#no-such-id">x</a>', "#no-such-id"),
    ("a redirecting page name", "index.html", '<a href="/examples.html">x</a>', "/examples.html"),
    ("an unknown ?theme=", "index.html", '<a href="/docs?theme=bogus#grid">x</a>', "/docs?theme=bogus#grid"),
)


def json_strings(data) -> list[str]:
    """Every string in a JSON value but JSON-LD's @id values, which name nodes and need not resolve."""
    if isinstance(data, str):
        return [data]
    if isinstance(data, dict):
        return [s for k, v in data.items() if k != "@id" for s in json_strings(v)]
    if isinstance(data, list):
        return [s for v in data for s in json_strings(v)]
    return []


def page_links(doc: Node) -> list[tuple[int, str, str]]:
    """(line, what, url) of every URL a page links to or loads: LINK_ATTRS, the og: and twitter: URL
    metas, and the absolute URLs in JSON-LD but its @id node names. Declarative shadow roots and
    other templates included; code samples are text, not links."""
    out = []
    for n in doc.iter():
        if n.tag == "#document":
            continue
        for a in LINK_ATTRS.get(n.tag, ()):
            if a in n.attrs:
                v = n.attrs[a]
                for u in (srcset_urls(v) if a == "srcset" else [v]):
                    out.append((n.line, f"<{n.tag} {a}>", u))
        key = n.attrs.get("property") or n.attrs.get("name") or ""
        if n.tag == "meta" and key.lower() in META_URL_PROPS:
            out.append((n.line, f"<meta {key}>", n.attrs.get("content", "")))
        if n.tag == "script" and n.attrs.get("type", "").lower() == "application/ld+json":
            try:
                data = json.loads(n.text())
            except ValueError:
                continue
            out += [(n.line, "JSON-LD", s) for s in json_strings(data) if re.match(r"^https?://", s)]
    return out


def fragment_targets(doc: Node) -> set[str]:
    """The ids and <a name>s a fragment can scroll to: the page's own tree, outside every template
    (a declarative shadow root's ids are not the document's)."""
    out = set()
    for n in doc.iter():
        if n.tag == "#document" or any(a.tag == "template" for a in n.ancestors()):
            continue
        if "id" in n.attrs:
            out.add(n.attrs["id"])
        if n.tag == "a" and "name" in n.attrs:
            out.add(n.attrs["name"])
    return out


def link_check(dist: Path, shown_root: Path, colors: list[str]) -> tuple[list[str], list[str], dict[str, list[str]], int]:
    """Check every internal link of dist/: (failures, evidence, {external URL: [where]}, links checked)."""
    pages = {page_url(dist, p): p for p in files_under(dist, (".html",)) if p.relative_to(dist).as_posix() != "404.html"}
    docs: dict[Path, Node] = {}
    targets: dict[Path, set[str]] = {}

    def doc_of(p: Path) -> Node:
        if p not in docs:
            docs[p] = parse_html(p.read_text(encoding="utf-8", errors="replace"))
        return docs[p]

    def ids_of(p: Path) -> set[str]:
        if p not in targets:
            targets[p] = fragment_targets(doc_of(p))
        return targets[p]

    def all_ids_of(p: Path | None) -> set[str]:
        return {n.attrs["id"] for n in doc_of(p).iter() if "id" in n.attrs} if p is not None else set()

    failures: list[str] = []
    external: dict[str, list[str]] = {}
    checked = 0

    def check(where: str, what: str, url: str, base: str, page: Path | None):
        nonlocal checked
        raw = re.sub(r"[\t\n\r]", "", url.strip(URL_STRIP))
        if not raw or raw.lower().startswith(NOT_LINKS):
            return
        if what in ("<use href>", "<use xlink:href>", "<image href>", "<image xlink:href>") and raw.startswith("#"):
            # An SVG reference to an element of its own tree (a shadow root's included), not a link.
            checked += 1
            if raw[1:] not in all_ids_of(page):
                failures.append(f"{where}: {what} {raw}: no element with id {raw[1:]!r} on the page")
            return
        if raw.startswith("#") and page is not None:
            # A fragment of the document itself: 404.html is served at every missing URL, so its own
            # links (the skip link) name no path to look up.
            checked += 1
            frag = unquote(raw[1:])
            if frag and frag != "top" and not frag.startswith(":~:") and frag not in ids_of(page):
                failures.append(f"{where}: {what} {raw}: {rel(shown_root, page)} has no element with id {frag!r}")
            return
        full = urljoin(base, raw.replace("\\", "/"))
        u = urlsplit(full)
        if u.scheme not in ("http", "https"):
            return
        if f"{u.scheme}://{u.netloc}" != SITE_ORIGIN:
            external.setdefault(urlunsplit((u.scheme, u.netloc, u.path, u.query, "")), []).append(where)
            return
        checked += 1
        shown = raw if len(raw) <= 90 else raw[:87] + "..."
        path = unquote(u.path) or "/"
        target = pages.get(path)
        if target is None:
            file = dist / path.lstrip("/")
            if path.endswith("/") and pages.get(path.rstrip("/")):
                failures.append(f"{where}: {what} {shown}: Cloudflare Pages redirects {path} (308) to {path.rstrip('/')}; "
                                "link the clean URL")
            elif file.is_file() and file.suffix == ".html":
                failures.append(f"{where}: {what} {shown}: Cloudflare Pages redirects {path} (308) to "
                                f"{page_url(dist, file)}; link the clean URL")
            elif not file.is_file():
                failures.append(f"{where}: {what} {shown}: no page or file at {path} in dist/")
            elif u.fragment and file.suffix != ".svg":
                failures.append(f"{where}: {what} {shown}: a fragment on a file that has none ({path})")
            return
        if u.query:
            q = {k: v for k, v in [kv.partition("=")[::2] for kv in u.query.split("&")]}
            if path == "/docs" and set(q) <= {"theme"} and q.get("theme") in colors:
                pass
            else:
                failures.append(f"{where}: {what} {shown}: the query ?{u.query} is not one {path} reads"
                                + (" (/docs reads only ?theme= with one of femto's 20 colors)" if path == "/docs" else ""))
        frag = unquote(u.fragment)
        if frag and frag != "top" and not frag.startswith(":~:") and frag not in ids_of(target):
            failures.append(f"{where}: {what} {shown}: {rel(shown_root, target)} has no element with id {frag!r}")

    for path, p in sorted(pages.items()) + [("/404", dist / "404.html")]:
        if not p.is_file():
            continue
        where_file = rel(shown_root, p)
        base = SITE_ORIGIN + path
        doc = doc_of(p)
        bases = [n.attrs["href"] for n in doc.find_all("base") if "href" in n.attrs]
        if bases:
            base = urljoin(base, bases[0])
        for line, what, url in page_links(doc):
            check(f"{where_file}:{line}", what, url, base, p)
    for p in files_under(dist, (".css",)):
        code, _, _ = scan_css(p.read_text(encoding="utf-8", errors="replace"))
        base = SITE_ORIGIN + "/" + p.relative_to(dist).as_posix()
        for o, url in css_urls(code):
            check(f"{rel(shown_root, p)}:{line_of(code, o)}", "url()", url, base, None)
    for p in files_under(dist, (".webmanifest",)):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            failures.append(f"{rel(shown_root, p)}: not valid JSON")
            continue
        base = SITE_ORIGIN + "/" + p.relative_to(dist).as_posix()
        for url in manifest_urls(data) + ([data["start_url"]] if isinstance(data, dict) and isinstance(data.get("start_url"), str) else []):
            check(rel(shown_root, p), "manifest", url, base, None)
    evidence = [f"{checked} internal links in {len(pages) + 1} pages, the dist CSS and the web app manifest resolve"] if not failures else []
    return failures, evidence, external, checked


def fetch_external(url: str, timeout: float = 20.0) -> tuple[bool, str]:
    """HEAD, then GET when HEAD fails, following redirects: (answered below 400, what happened)."""
    import urllib.error
    import urllib.request
    # A browser's User-Agent: some hosts (Figma) answer 403 to a script's. npm's website answers 403
    # to a script whatever it sends, so fetch_link asks npm's registry for a package page.
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                             "Chrome/140.0.0.0 Safari/537.36 (femto.style link check)",
               "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "en"}
    last = ""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                if method == "GET":
                    res.read(1024)
                final = res.geturl()
                return True, f"{method} {res.status}" + (f" via {final}" if final != url else "")
        except urllib.error.HTTPError as e:
            last = f"{method} {e.code}"
        except (urllib.error.URLError, OSError, http.client.HTTPException, ValueError) as e:
            last = f"{method} {type(e).__name__}: {getattr(e, 'reason', e)}"
    return False, last


# A package's page on npm's website, with or without a version (/v/<version>). www.npmjs.com is behind
# a bot check that answers 403 to every script, a browser's User-Agent included (seen 2026-12-18), so
# its pages are judged by npm's registry, which serves the same packages and versions to scripts.
NPM_PAGE = re.compile(r"^https://(?:www\.)?npmjs\.com/package/((?:@[^/?#\s]+/)?[^/?#\s@][^/?#\s]*)(?:/v/([^/?#\s]+))?/?(?:[?#].*)?$")


def npm_registry_url(url: str) -> str | None:
    """The registry URL that says whether an npm package page exists: registry.npmjs.org/<package>,
    a scope's / as %2f, with /<version> for a version's page. None for any other URL."""
    m = NPM_PAGE.match(url)
    if not m:
        return None
    return "https://registry.npmjs.org/" + m.group(1).replace("/", "%2f") + (f"/{m.group(2)}" if m.group(2) else "")


def fetch_link(url: str) -> tuple[bool, str]:
    """fetch_external for one external link, an npm package page by its registry URL."""
    registry = npm_registry_url(url)
    if registry is None:
        return fetch_external(url)
    ok, what = fetch_external(registry)
    return ok, f"{what} at {registry} (npm's registry: www.npmjs.com answers 403 to scripts)"


# A link to a file on the site repository's main branch: the edit links build.mjs writes, and the footer's.
EDIT_LINK = re.compile(r"^https://github\.com/leoherzog/femto\.style/blob/main/(.+)$")


def compared_example(node: Node) -> bool:
    """Whether a node is example markup criterion 13 compares with its sample: inside a declarative
    shadow root (the /examples mockups, the homepage's femto block) or another <template>, or inside a
    /docs example, an <article> whose last element is its footer.code sample."""
    for a in node.ancestors():
        if a.tag == "template":
            return True
        if a.tag == "article":
            last = next((c for c in reversed(a.children) if isinstance(c, Node)), None)
            if last is not None and last.tag == "footer" and "code" in last.classes():
                return True
    return False


def same_tab_checks(ctx: Context, r: Result) -> None:
    """The link check: the site's own links to other origins open in the same tab, with no target and
    no rel noopener or noreferrer (PLAN.md Rules, Markup; G8, the owner, 2026-11-10). Example markup
    criterion 13 compares with its sample (compared_example) keeps whatever femto's examples have."""
    bad, own, exempt = [], 0, 0
    for p in ctx.dist_pages():
        for a in ctx.page(p).find_all("a"):
            u = urlsplit(a.attrs.get("href", "").strip())
            if u.scheme not in ("http", "https") or f"{u.scheme}://{u.netloc}" == SITE_ORIGIN:
                continue
            if compared_example(a):
                exempt += 1
                continue
            own += 1
            rels = {x.lower() for x in a.attrs.get("rel", "").split()} & {"noopener", "noreferrer"}
            if "target" in a.attrs or rels:
                bad.append(f"{rel(ctx.root, p)}:{a.line}: <a href={a.attrs.get('href')!r}>"
                           + (f" target={a.attrs['target']!r}" if "target" in a.attrs else "")
                           + (f" rel {', '.join(sorted(rels))}" if rels else "")
                           + ": drop them, so it opens in the same tab")
    r.fails(f"{len(bad)} of the site's own link(s) to other origins open another tab or set rel noopener or noreferrer "
            "(PLAN.md Rules, Markup):", bad, "more links")
    if not bad:
        r.ok(f"the site's {own} links to other origins open in the same tab: no target and no rel noopener or noreferrer"
             + (f" ({exempt} in example markup criterion 13 compares with its sample not judged)" if exempt else ""))


def check_links(ctx: Context) -> Result:
    r = Result("links", "Link check of dist/: internal links, assets and fragments resolve; external links listed")
    dist = ctx.dist
    if not (dist / "index.html").is_file():
        r.not_yet("no dist/ (npm run build writes it)")
        return r
    colors = sorted(p.stem for p in (ctx.site / "vendor/femto/css/themes").glob("*.css")) or list(COLORS)
    colors = sorted(set(colors) | {"azure"})
    failures, evidence, external, checked = link_check(dist, ctx.root, colors)
    r.fails(f"{len(failures)} internal link(s) do not resolve:", failures, "more links")
    for line in evidence:
        r.ok(line)
    same_tab_checks(ctx, r)
    # The controls: each planted link must fail, alone, in a copy of dist/.
    tmp = Path(tempfile.mkdtemp(prefix="femto-style-links-"))
    try:
        base = tmp / "clean"
        shutil.copytree(dist, base, symlinks=True)
        clean = set(link_check(base, base, colors)[0])
        passed = []
        for name, page, markup, link in LINK_CONTROLS:
            copy = tmp / re.sub(r"\W+", "-", name)
            shutil.copytree(base, copy, symlinks=True)
            f = copy / page
            text = f.read_text(encoding="utf-8")
            f.write_text(text.replace("</body>", markup + "</body>", 1), encoding="utf-8")
            new = [x for x in link_check(copy, copy, colors)[0] if x.split(": ", 1)[-1] not in {c.split(": ", 1)[-1] for c in clean}]
            if len(new) == 1 and f" {link}:" in new[0]:
                passed.append(name)
            else:
                r.fail(f"control '{name}' ({markup} in {page}) did not fail with exactly its link: {new[:3]}")
        if len(passed) == len(LINK_CONTROLS):
            r.ok(f"controls: {len(passed)} of {len(LINK_CONTROLS)} planted links fail as intended in a copy of dist/ "
                 f"({', '.join(passed)})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ext = sorted(external)
    hosts = sorted({urlsplit(u).netloc for u in ext})
    r.ok(f"{len(ext)} distinct external URLs on {len(hosts)} hosts ({', '.join(hosts[:10])}" + (" ..." if len(hosts) > 10 else "") + ")")
    if not ctx.external:
        r.note("external links not fetched (--external fetches each once): " + "; ".join(ext[:MAX_LINES])
               + (f"; ... {len(ext) - MAX_LINES} more" if len(ext) > MAX_LINES else ""))
        return r
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=8) as pool:
        answers = dict(zip(ext, pool.map(fetch_link, ext)))
    version = (ctx.source() or {}).get("version", "")
    versions = npm_versions() if any(femto_specs(u) for u in ext) else None
    published = None if versions is None else version in versions
    if any(femto_specs(u) for u in ext):
        r.note(f"{NPM_REGISTRY}: " + ("did not answer" if versions is None else
                                       f"{len(versions)} version(s) on npm; SOURCE's {version} is "
                                       + ("published" if published else "not published")))
    bad, pending, good = [], [], 0
    for u in ext:
        ok, what = answers[u]
        if ok:
            good += 1
        elif why := awaits_publish(u, version, published):
            pending.append(f"{u}: {what} (first seen {external[u][0]}): {why}")
        elif m := EDIT_LINK.match(u):
            # An "Edit this section on GitHub" link (build.mjs writes one per section) or another link
            # to a file on GitHub's main that does not answer: it fails, since a reader who follows it
            # gets a 404. A file this branch adds answers once the owner pushes main (Decision 11).
            path = unquote(m.group(1))
            bad.append(f"{u}: {what}: {path} is not on GitHub's main" + (
                " yet; it answers once the owner pushes main (Decision 11)" if (ctx.root / path).is_file() else
                f" or in this tree; fix the link's file (site/docs/menu.json's section id for an edit link, build.mjs writes it)"))
        else:
            bad.append(f"{u}: {what} (linked from {external[u][0]}" + (f" and {len(external[u]) - 1} more" if len(external[u]) > 1 else "") + ")")
    r.fails(f"{len(bad)} external link(s) fail (HEAD, then GET, redirects followed):", bad, "more")
    by_registry = [u for u in ext if npm_registry_url(u)]
    r.ok(f"{good} of {len(ext)} external URLs answer below 400" + (
        f" ({len(by_registry)} npm package page(s) asked of registry.npmjs.org: {', '.join(by_registry)})" if by_registry else ""))
    if pending:
        r.note(f"{len(pending)} external URL(s) cannot answer yet, by SOURCE's version; not judged:")
        for line in capped(pending):
            r.note("  " + line)
    return r


# ---------------------------------------------------------------------------- the release check

FEMTO_REMOTE = "https://github.com/leoherzog/femto"
SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


def semver_key(v: str) -> tuple | None:
    """A sort key in semver precedence for a version or a v-prefixed tag (v2.0.0-rc1), or None. A
    release sorts after its prereleases; prerelease identifiers compare numerically when numeric,
    and lexically after any numeric one otherwise."""
    m = SEMVER.match(v)
    if not m:
        return None
    pre = m.group(4)
    ids = tuple((0, int(x), "") if x.isdigit() else (1, 0, x) for x in pre.split(".")) if pre else None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), (1,) if ids is None else (0, ids))


def check_release(ctx: Context) -> Result:
    """femto has no release tag newer than SOURCE's version (docstring: the release check)."""
    r = Result("release", "femto has no release tag newer than SOURCE's version")
    version = (ctx.source() or {}).get("version", "")
    ours = semver_key(version)
    if ours is None:
        r.fail(f"SOURCE's version {version!r} is not a semver version")
        return r
    if not ctx.external:
        r.not_yet(f"asks GitHub for femto's tags (git ls-remote --tags {FEMTO_REMOTE}): run it by hand with "
                  "--criteria release --external")
        return r
    try:
        proc = subprocess.run(["git", "ls-remote", "--tags", "--refs", FEMTO_REMOTE], capture_output=True, text=True,
                              timeout=120, check=False, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except subprocess.TimeoutExpired:
        r.fail(f"git ls-remote --tags {FEMTO_REMOTE} did not answer within 120 s")
        return r
    if proc.returncode != 0:
        r.fail(f"git ls-remote --tags {FEMTO_REMOTE} exited {proc.returncode}: {proc.stderr.strip()[-300:]}")
        return r
    tags = [line.split("refs/tags/", 1)[1] for line in proc.stdout.splitlines() if "refs/tags/" in line]
    keyed = [(t, semver_key(t)) for t in tags]
    versions = [(t, k) for t, k in keyed if k is not None]
    # From a release, only a newer release counts: the site vendors femto from release tags (the
    # owner, 2026-11-09). From a prerelease, any newer tag does, the next prerelease included.
    newer = sorted(((t, k) for t, k in versions if k > ours and (k[3] == (1,) or "-" in version)), key=lambda x: x[1])
    r.fails(f"femto has {len(newer)} release tag(s) newer than SOURCE's version {version}: vendor the newest with npm run "
            f"vendor -- ../femto {newer[-1][0] if newer else ''}, then follow its review of the docs:",
            [t for t, _ in reversed(newer)], "more tags")
    if not newer:
        newest = max(versions, key=lambda x: x[1])[0] if versions else "none"
        r.ok(f"{len(tags)} tags at {FEMTO_REMOTE}; the newest version tag, {newest}, is not newer than SOURCE's {version}")
    others = [t for t, k in keyed if k is None]
    if others:
        r.note(f"{len(others)} tag(s) that are not versions, not compared: {', '.join(others[:MAX_LINES])}")
    return r


# ---------------------------------------------------------------------------- criterion 16

MD_ORIGIN = "https://femto.style"
MD_FENCE = re.compile(r"^(`{3,})([\w-]*)\n(.*?)\n\1$", re.M | re.S)


def md_prose(text: str) -> str:
    """A Markdown file without its fenced code blocks and code spans."""
    return re.sub(r"(`+)(?!`).+?(?<!`)\1(?!`)", "", MD_FENCE.sub("", text))


def criterion_16(ctx: Context) -> Result:
    """The docs as Markdown (Decision 19), read from dist/ and compared with the section files, which
    this check parses itself (parse_html), never through build.mjs or markdown.mjs."""
    r = Result(16, "Markdown")
    site, dist = ctx.site, ctx.dist
    if not dist.is_dir():
        r.not_yet("no dist/ (npm run build writes it)")
        return r
    try:
        categories = json.loads((site / "docs/menu.json").read_text(encoding="utf-8"))["categories"]
        ids = [s["id"] for c in categories for s in c["sections"]]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        r.fail(f"site/docs/menu.json cannot be read for its categories and sections: {exc}")
        return r

    def read(name: str) -> str | None:
        f = dist / name
        return f.read_text(encoding="utf-8") if f.is_file() else None

    # (a) The files: one per section, the index twice and the whole.
    want = {f"docs/{i}.md" for i in ids}
    have = {p.relative_to(dist).as_posix() for p in (dist / "docs").rglob("*") if p.is_file()} if (dist / "docs").is_dir() else set()
    r.fails(f"{len(want - have)} section(s) have no Markdown file in dist/docs/:", sorted(want - have), "more files")
    r.fails(f"dist/docs/ holds {len(have - want)} file(s) that are not a section's Markdown:", sorted(have - want), "more files")
    index, whole = read("docs.md"), read("docs-full.md")
    for name, text in (("docs.md", index), ("docs-full.md", whole), ("llms.txt", read("llms.txt"))):
        if text is None:
            r.fail(f"dist/{name} is missing")
    if want - have or have - want or index is None or whole is None:
        return r
    files = {i: read(f"docs/{i}.md") for i in ids}
    if read("llms.txt") not in (None, index):
        r.fail("dist/llms.txt is not dist/docs.md byte for byte")
    if whole != "\n".join(files[i] for i in ids):
        r.fail("dist/docs-full.md is not the section files in menu order, joined by one newline")
    else:
        r.ok(f"dist/docs/ holds one Markdown file for each of the {len(ids)} sections and nothing else; docs-full.md is all "
             "of them in menu order, and llms.txt is docs.md")

    # (b) The index: the docs page's description, then each category with its sections' links, in menu order.
    docs = ctx.page(dist / "docs.html") if (dist / "docs.html").is_file() else None
    description = next((m.attrs.get("content", "") for m in docs.find_all("meta") if m.attrs.get("name") == "description"), None) if docs else None
    lines = index.split("\n")
    bad = []
    if lines[0] != "# femto":
        bad.append(f"line 1 is {lines[0]!r}, not '# femto'")
    if description is None or f"> {description}" not in lines:
        bad.append(f"no line is the docs page's description as a quote: > {description}")
    found = []
    for line in lines[1:]:
        if m := re.fullmatch(r"## (.+)", line):
            found.append(("category", m.group(1)))
        elif m := re.match(r"- \[.+?\]\((\S+?)\)(?:: \S.*)?$", line):
            found.append(("section", m.group(1)))
        elif line.startswith(("-", "#")):
            bad.append(f"a line that is neither a category nor a section's link: {line[:80]!r}")
    wanted = [x for c in categories for x in [("category", c["title"]), *(("section", f"{MD_ORIGIN}/docs/{s['id']}.md") for s in c["sections"])]]
    if found != wanted:
        at = next((i for i, (a, b) in enumerate(zip(found, wanted)) if a != b), min(len(found), len(wanted)))
        bad.append(f"its categories and section links are not menu.json's, in order: item {at + 1} is "
                   f"{found[at] if at < len(found) else None}, expected {wanted[at] if at < len(wanted) else None}")
    if f"]({MD_ORIGIN}/docs-full.md)" not in index:
        bad.append(f"no link to {MD_ORIGIN}/docs-full.md")
    r.fails("dist/docs.md is not the index of the sections:", bad)
    if not bad:
        r.ok(f"docs.md opens with '# femto' and the docs page's description, links docs-full.md, and lists menu.json's "
             f"{len(categories)} categories and {len(ids)} sections in order, each section linked at {MD_ORIGIN}/docs/<id>.md")

    # (c) Each section file: its h1, and exactly the section's code samples, in order.
    source = ctx.source() or {}
    bad, blocks = [], 0
    for i in ids:
        src = (site / "docs/sections" / f"{i}.html").read_text(encoding="utf-8")
        src = re.sub(r"\{\{(version|commit)\}\}", lambda m: html.escape(source.get(m.group(1), "")), src)
        doc = parse_html(src)
        h1 = next((" ".join(n.text().split()) for n in doc.find_all("h1")), "")
        first = files[i].split("\n", 1)[0]
        if md_prose(first).replace("\\", "") != md_prose(f"# {h1}").replace("\\", "") or not first.startswith("# "):
            bad.append(f"dist/docs/{i}.md: line 1 is {first!r}, not the section's h1, {h1!r}")
        samples = [(next(c[9:] for c in n.classes() if c.startswith("language-")), n.text().removesuffix("\n"))
                   for n in doc.find_all("code") if any(c.startswith("language-") for c in n.classes())]
        fences = [(m.group(2), m.group(3)) for m in MD_FENCE.finditer(files[i])]
        blocks += len(fences)
        if fences != samples:
            at = next((k for k, (a, b) in enumerate(zip(fences, samples)) if a != b), min(len(fences), len(samples)))
            bad.append(f"dist/docs/{i}.md has {len(fences)} fenced block(s) and site/docs/sections/{i}.html {len(samples)} code "
                       f"sample(s); the first difference is block {at + 1}")
    r.fails(f"{len(bad)} section file(s) do not open with their h1 or do not hold exactly their section's code samples:", bad, "more")
    if not bad:
        r.ok(f"each section file opens with its h1, and its fenced blocks are its section's code samples, language and text, "
             f"in order ({blocks} in all)")

    # (d) No markup left over, and every link absolute, the docs' own to a section's file.
    bad = []
    for name, text in [("docs.md", index), *((f"docs/{i}.md", files[i]) for i in ids)]:
        prose = md_prose(text)
        tags = sorted(set(re.findall(r"(?<!\\)<(?!br>)[A-Za-z/!][^>\n]{0,30}", prose)))
        if tags:
            bad.append(f"dist/{name}: HTML outside code: {', '.join(tags[:4])}")
        if "{{" in text:
            bad.append(f"dist/{name}: an unfilled {{{{placeholder}}}}")
        for url in re.findall(r"\]\(([^)\s]*)\)", prose):
            u = urlsplit(url)
            if u.scheme not in ("http", "https") or not u.netloc:
                bad.append(f"dist/{name}: the link {url!r} is not absolute")
            elif url.startswith(f"{MD_ORIGIN}/docs/") and url.removeprefix(f"{MD_ORIGIN}/") not in want:
                bad.append(f"dist/{name}: the link {url!r} names no section's file")
            elif url.startswith(f"{MD_ORIGIN}/docs#"):
                bad.append(f"dist/{name}: the link {url!r} goes to the HTML page, not the section's file")
    r.fails(f"{len(bad)} problem(s) in the Markdown files' prose and links:", bad, "more")
    if not bad:
        r.ok("outside code the Markdown files hold no HTML but <br>, no unfilled placeholder, and only absolute links, "
             "each link into the docs naming a section's file")

    # (e) How an agent finds it: the docs page's alternate link, and Vary on the two negotiated paths.
    alternates = [n for n in (docs.find_all("link") if docs else []) if "alternate" in n.attrs.get("rel", "").split()]
    if [(n.attrs.get("type"), n.attrs.get("href")) for n in alternates] != [("text/markdown", "/docs.md")]:
        r.fail('dist/docs.html does not have exactly one <link rel="alternate">, type text/markdown, href /docs.md')
    else:
        r.ok('docs.html links its Markdown: <link rel="alternate" type="text/markdown" href="/docs.md">')
    headers = (site / "_headers").read_text(encoding="utf-8") if (site / "_headers").is_file() else ""
    rules: dict[str, list[str]] = {}
    path = None
    for line in headers.splitlines():
        if line.strip() and not line.startswith("#"):
            if line[0] in " \t":
                rules.setdefault(path, []).append(" ".join(line.split()).lower())
            else:
                path = line.strip()
    no_vary = [p for p in ("/docs", "/docs.md") if "vary: accept" not in rules.get(p, [])]
    r.fails("site/_headers does not send Vary: Accept on:", no_vary)
    typed = sorted(p for p, lines in rules.items() if any(x.startswith("content-type:") for x in lines))
    r.fails("site/_headers sets a Content-Type, which would also reach the 404 page under that path (Pages types .md "
            "files itself):", typed)
    link = 'link: </docs.md>; rel="alternate"; type="text/markdown"'
    if link not in rules.get("/docs", []):
        r.fail(f"site/_headers does not send /docs the header {link!r}")
    # Search engines read a canonical Link header on a non-HTML file, and then index the page instead.
    canonical = f'link: <{DOCS_URL}>; rel="canonical"'
    uncanonical = [p for p in ("/docs.md", "/docs/*.md", "/docs-full.md", "/llms.txt") if canonical not in rules.get(p, [])]
    r.fails(f"site/_headers does not send the header {canonical!r} on:", uncanonical)
    if not no_vary and not typed and link in rules.get("/docs", []) and not uncanonical:
        r.ok("_headers sends Vary: Accept on /docs and /docs.md, a Link header naming /docs.md on /docs, a canonical "
             "Link header naming /docs on each Markdown file, and sets no Content-Type")
    return r


# ---------------------------------------------------------------------------- criterion 17

SKILL_FIELDS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")  # the Agent Skills specification's
SKILL_PATTERNS = {"/docs/<id>.md"}  # the one URL pattern the skill may give: a section's file (criterion 16)
SKILL_URL = re.compile(r"https?://[^\s)`\"'|\]*]+")
SKILL_BARE = re.compile(r"(?<![\w./@:-])femto\.style(/[^\s)`\"'|\]*]*)")  # the site's host with a path and no scheme
SKILL_KEY = re.compile(r"^([a-z][a-z-]*):(?: (.*))?$")
SKILL_PIN = re.compile(re.escape(FEMTO_PACKAGE) + r"(?:@|\"\s*:\s*\")([^\s\"'/,;)]+)")
SKILL_COMMANDS = ("npx skills add ", "gh skill install ", "/plugin marketplace add ", "/plugin install ")


def skill_installs(marketplace: str) -> list[str]:
    """README.md's install commands: GitHub's three routes and the site's own index."""
    return [f"npx skills add {SKILL_REPO}", f"npx skills add {SITE_ORIGIN}", f"gh skill install {SKILL_REPO} {SKILL_NAME}",
            f"/plugin marketplace add {SKILL_REPO}", f"/plugin install {SKILL_NAME}@{marketplace}"]


def skill_urls(text: str) -> set[str]:
    """The URLs SKILL.md writes, without the Markdown around them: closing punctuation, and the > of an
    autolink, which is kept only as the end of a <pattern>. A femto.style/<path> with no scheme is
    read as https."""
    out = set()
    for m in [*SKILL_URL.finditer(text), *SKILL_BARE.finditer(text)]:
        url = m.group().rstrip(".,;:!?")
        if url.endswith(">") and (text[:m.start()].endswith("<") or "<" not in url):
            url = url[:-1].rstrip(".,;:!?")
        out.add(url if "://" in url else f"https://{url}")
    return out


def skill_frontmatter(text: str) -> tuple[dict, list[str]]:
    """SKILL.md's YAML frontmatter, read as the subset this check understands and nothing more: `key:
    value` lines whose value is a plain one-line scalar, and one level of two-space-indented `key:
    value` lines under a key with no value. Any other line is a problem."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, ["it does not open with a --- frontmatter block"]
    data: dict = {}
    bad, parent = [], None
    for n, line in enumerate(m.group(1).split("\n"), 2):
        nested = line.startswith("  ") and not line.startswith("   ")
        k = SKILL_KEY.match(line[2:] if nested else line)
        if not k or (nested and parent is None) or (nested and k.group(2) is None):
            bad.append(f"line {n}: not a `key: value` line this check reads: {line[:60]!r}")
            continue
        key, value = k.group(1), k.group(2)
        into = data[parent] if nested else data
        if key in into:
            bad.append(f"line {n}: {key} appears twice")
        if value is not None and (value[:1] in "-?:,[]{}#&*!|>'\"%@`" or ": " in value or " #" in value or value.endswith(":")
                                  or value != value.strip() or "\t" in value or not value):
            bad.append(f"line {n}: {key}'s value is not a plain YAML scalar (a quote, an indicator, `: ` or ` #` changes how YAML reads it)")
        if nested:
            into[key] = value
        elif value is None:
            data[key], parent = {}, key
        else:
            data[key], parent = value, None
    return data, bad


def json_strict(text: str):
    """JSON as a client parses it, except that a repeated key fails."""
    def unique(pairs):
        keys = [k for k, _ in pairs]
        if len(set(keys)) != len(keys):
            raise ValueError(f"key {next(k for k in keys if keys.count(k) > 1)!r} appears twice")
        return dict(pairs)

    return json.loads(text, object_pairs_hook=unique)


def skill_index(name: str, description: str, data: bytes) -> dict:
    """The discovery index for one skill-md skill, as the Agent Skills Discovery draft 0.2.0 has it."""
    return {"$schema": SKILL_SCHEMA, "skills": [{"name": name, "type": "skill-md", "description": description,
                                                 "url": f"/{SKILL_SERVED}/{SKILL_NAME}/SKILL.md",
                                                 "digest": "sha256:" + hashlib.sha256(data).hexdigest()}]}


def skill_check(root: Path, dist: Path, files: list[str], classes: set[str]) -> tuple[list[str], list[str]]:
    """Criterion 17's failures and evidence. root holds the skill, the marketplace file, README.md and
    site/vendor/femto/; dist is the build; files are the repository's files under skills/ and
    .claude-plugin/; classes are vendored femto's."""
    bad: list[str] = []
    ok: list[str] = []
    src = root / SKILL_SOURCE
    if not src.is_file():
        return [f"{SKILL_SOURCE} is missing"], ok
    data = src.read_bytes()
    text = data.decode("utf-8", errors="replace")

    # (a) Where it lives: one skill with its license and its evals, and the marketplace file alone.
    before = len(bad)
    keep = (SKILL_SOURCE, f"{SKILL_DIR}/LICENSE.md", SKILL_MARKETPLACE)
    bad += [f"{f}: not a file of the skill: skills/ holds only {SKILL_SOURCE}, its LICENSE.md and its evals/, and .claude-plugin/ "
            "only marketplace.json (a manifest or a package.json beside either would make a plugin of more than the skill)"
            for f in files if f not in keep and not f.startswith(f"{SKILL_EVALS}/")]
    bad += [f"{f} is missing, or git ignores it" for f in keep if f not in files or not (root / f).is_file()]
    if len(bad) == before:
        ok.append(f"skills/ holds {SKILL_SOURCE}, its LICENSE.md and {sum(f.startswith(SKILL_EVALS + '/') for f in files)} eval "
                  f"files, and .claude-plugin/ only marketplace.json")

    # (b) The frontmatter, by the Agent Skills specification.
    meta, problems = skill_frontmatter(text)
    name, description = meta.get("name"), meta.get("description")
    problems += [f"{k} is not a field of the Agent Skills specification ({', '.join(SKILL_FIELDS)})" for k in meta if k not in SKILL_FIELDS]
    problems += [f"{k} has no one-line value: only metadata nests" for k, v in meta.items() if isinstance(v, dict) and k != "metadata"]
    if not isinstance(name, str) or name != SKILL_NAME or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append(f"name is {name!r}, not its folder's name, {SKILL_NAME!r}")
    if not isinstance(description, str) or not 1 <= len(description) <= 1024:
        problems.append(f"description is missing, or not 1 to 1024 characters ({len(description) if isinstance(description, str) else 0})")
    license_file = root / SKILL_DIR / "LICENSE.md"
    if meta.get("license") != "MIT":
        problems.append(f"license is {meta.get('license')!r}, not 'MIT' (Decision 20)")
    if license_file.is_file() and not license_file.read_text(encoding="utf-8", errors="replace").startswith("MIT License\n"):
        problems.append(f"{SKILL_DIR}/LICENSE.md does not open with 'MIT License', the license SKILL.md names")
    repository = meta.get("metadata", {}).get("repository") if isinstance(meta.get("metadata"), dict) else None
    if repository != f"https://github.com/{SKILL_REPO}":
        problems.append(f"metadata.repository is {repository!r}, not 'https://github.com/{SKILL_REPO}'")
    bad += [f"{SKILL_SOURCE}: {p}" for p in problems]
    if not problems:
        ok.append(f"{SKILL_SOURCE}: its frontmatter is plain `key: value` lines with the specification's fields: name {name!r}, as "
                  f"its folder, a description of {len(description)} characters, license MIT with its text beside it, and "
                  f"metadata.repository on GitHub at {SKILL_REPO}")

    # (c) Every femto.style URL names a page or a file the build wrote, and it links nothing beside itself.
    before = len(bad)
    body = text.split("\n---\n", 1)[1] if text.startswith("---\n") and "\n---\n" in text else text
    pages = {page_url(dist, p): p for p in files_under(dist, (".html",)) if p.relative_to(dist).as_posix() != "404.html"}
    urls = sorted(skill_urls(text))
    own = [u for u in urls if urlsplit(u).hostname == "femto.style" or (urlsplit(u).hostname or "").endswith(".femto.style")]
    for url in own:
        u = urlsplit(url)
        path = unquote(u.path) or "/"
        if f"{u.scheme}://{u.netloc}" != SITE_ORIGIN:
            bad.append(f"{SKILL_SOURCE}: {url}: not at {SITE_ORIGIN}")
        elif path in SKILL_PATTERNS and not u.query and not u.fragment:
            continue
        elif "<" in url:
            bad.append(f"{SKILL_SOURCE}: {url}: a URL pattern this check does not know (SKILL_PATTERNS)")
        elif u.query:
            bad.append(f"{SKILL_SOURCE}: {url}: has a query")
        elif path in pages:
            if u.fragment and unquote(u.fragment) not in fragment_targets(parse_html(pages[path].read_text(encoding="utf-8"))):
                bad.append(f"{SKILL_SOURCE}: {url}: dist/{pages[path].relative_to(dist).as_posix()} has no id for #{u.fragment}")
        elif ".." in path.split("/") or path.endswith(("/", ".html")) or u.fragment or not (dist / path.lstrip("/")).is_file():
            bad.append(f"{SKILL_SOURCE}: {url}: no page or file at {path}{'#' + u.fragment if u.fragment else ''} in dist/")
    if f"{SITE_ORIGIN}/docs.md" not in own:
        bad.append(f"{SKILL_SOURCE}: it does not name {SITE_ORIGIN}/docs.md, the index an agent fetches first")
    plain = MD_FENCE.sub("", body)
    slugs = {re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", h.strip().lower())) for h in re.findall(r"^#{1,6} (.+)$", plain, re.M)}
    prose = md_prose(body)
    targets = re.findall(r"\]\(\s*<?([^)\s>]*)>?(?:\s[^)]*)?\)", prose)  # inline, with or without a title
    targets += re.findall(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)", prose, re.M)  # a reference definition
    targets += re.findall(r"(?:href|src)=[\"']([^\"']*)[\"']", prose)  # raw HTML
    for target in targets:
        if not re.match(r"[a-z][a-z0-9+.-]*:", target) and not (target.startswith("#") and target[1:] in slugs):
            bad.append(f"{SKILL_SOURCE}: the link ({target}) is neither absolute nor one of its own headings: the site serves "
                       "SKILL.md alone, with no file beside it")
    if len(bad) == before:
        ok.append(f"{SKILL_SOURCE}: its {len(own)} {SITE_ORIGIN} URLs each name a page or a file in dist/, {SITE_ORIGIN}/docs.md "
                  f"among them ({len(urls) - len(own)} URLs on other origins not judged), and its other links are its own headings")

    # (d) It lists none of femto's names: no custom property, no class, and no package but femto's.
    before = len(bad)
    props = sorted(set(re.findall(r"--femto-[\w*-]*", text)) - {"--femto-*"})
    if props:
        bad.append(f"{SKILL_SOURCE}: it names {', '.join(props)}: the skill lists none of femto's custom properties, which the "
                   "docs hold (only the pattern --femto-*)")
    code = " ".join(m.group(3) for m in MD_FENCE.finditer(body)) + " " + " ".join(re.findall(r"`([^`\n]+)`", plain))
    written = set(re.findall(r"(?<![\w/.>-])\.(-?[_a-zA-Z][\w-]*)", code))
    written |= {c for v in re.findall(r"class=[\"']([^\"']*)[\"']", code) for c in v.split()}
    # femto's own classes are looked for in every spelling, anywhere in the body, code or not.
    loose = set(re.findall(r"\.(-?[_a-zA-Z][\w-]*)", body)) | set(re.findall(r"class=([\w-]+)", body)) | set(re.findall(r"`([^`\n]+)`", body))
    loose |= {c for v in re.findall(r"class=[\"']([^\"']*)[\"']", body) for c in v.split()}
    named = sorted((written | loose) & classes)
    if named:
        bad.append(f"{SKILL_SOURCE}: it names femto's class(es) {', '.join('.' + c for c in named)}: the skill lists none of "
                   "femto's classes, which the docs hold, and the classes it calls foreign must do nothing in femto")
    paths = sorted(set(re.findall(r"(?<![\w/.@-])((?:dist|css)/[\w./-]*\.\w+)", text))
                   | set(re.findall(re.escape(FEMTO_PACKAGE) + r"(?:@[^/\s]+)?/((?:dist|css)/[\w./-]*\.\w+)", text)))
    bad += [f"{SKILL_SOURCE}: it names femto's file {p}, which site/vendor/femto/ does not hold" for p in paths
            if not (root / "site/vendor/femto" / p).is_file()]
    package_findings(SKILL_SOURCE, [("prose", 1, text)], bad, [], set())
    if len(bad) == before:
        ok.append(f"{SKILL_SOURCE}: it names no --femto- custom property but the pattern --femto-*, none of femto's "
                  f"{len(classes)} classes ({len(written)} class names it writes are other frameworks'), femto's package as "
                  f"{FEMTO_PACKAGE}, and {len(paths)} femto file(s) that site/vendor/femto/ holds")

    # (e) What the build publishes: the skill byte for byte and its index, nothing else under .well-known/,
    # and no other file of skills/ anywhere in dist/.
    before = len(bad)
    served = f"{SKILL_SERVED}/{SKILL_NAME}/SKILL.md"
    want = {f"{SKILL_SERVED}/index.json", served}
    have = {p.relative_to(dist).as_posix() for p in (dist / ".well-known").rglob("*") if p.is_file()} if (dist / ".well-known").is_dir() else set()
    bad += [f"dist/{f} is missing" for f in sorted(want - have)]
    bad += [f"dist/{f}: not a file of the skill (dist/.well-known/ holds only {', '.join(sorted(want))})" for f in sorted(have - want)]
    sources = {hashlib.sha256((root / f).read_bytes()).hexdigest(): f for f in files
               if f.startswith("skills/") and (root / f).is_file() and (root / f).stat().st_size}
    for p in sorted(dist.rglob("*")) if dist.is_dir() else []:
        f = p.relative_to(dist).as_posix()
        source = sources.get(hashlib.sha256(p.read_bytes()).hexdigest()) if p.is_file() and f != served else None
        if source:
            bad.append(f"dist/{f} is a copy of {source}: the build publishes nothing of skills/ but {SKILL_SOURCE} and its index")
    if served in have and (dist / served).read_bytes() != data:
        bad.append(f"dist/{served} is not {SKILL_SOURCE} byte for byte")
    if f"{SKILL_SERVED}/index.json" in have:
        try:
            index = json_strict((dist / SKILL_SERVED / "index.json").read_text(encoding="utf-8"))
        except ValueError as exc:
            index = None
            bad.append(f"dist/{SKILL_SERVED}/index.json is not JSON a client reads: {exc}")
        if index is not None:
            first = index["skills"][0] if isinstance(index, dict) and isinstance(index.get("skills"), list) and index["skills"] \
                and isinstance(index["skills"][0], dict) else {}
            # A name or description the frontmatter check already failed is not judged again here.
            expected = skill_index(name if isinstance(name, str) else first.get("name"),
                                   description if isinstance(description, str) else first.get("description"), data)
            if index != expected:
                got, exp = (index if isinstance(index, dict) else {}), expected
                if got.get("$schema") == exp["$schema"] and isinstance(got.get("skills"), list) and len(got["skills"]) == 1 \
                        and isinstance(got["skills"][0], dict) and set(got) == set(exp):
                    got, exp = got["skills"][0], exp["skills"][0]
                diff = sorted(k for k in set(got) | set(exp) if got.get(k) != exp.get(k))
                bad.append(f"dist/{SKILL_SERVED}/index.json is not the index of {SKILL_SOURCE} (one skill-md entry: name, type, "
                           f"description, url and the digest of its bytes, under the draft's $schema): it differs in {', '.join(diff)}")
    if len(bad) == before:
        ok.append(f"dist/.well-known/ holds {SKILL_SOURCE} byte for byte and index.json, which names it by path with its "
                  f"SHA-256 digest under {SKILL_SCHEMA}, and nothing else, and no other file in dist/ is a copy of a file under skills/")

    # (f) The marketplace file: one plugin, the skill's folder, never the repository's root.
    before = len(bad)
    market_name = None
    if (root / SKILL_MARKETPLACE).is_file():
        try:
            market = json_strict((root / SKILL_MARKETPLACE).read_text(encoding="utf-8"))
        except ValueError as exc:
            market = None
            bad.append(f"{SKILL_MARKETPLACE} is not valid JSON: {exc}")
        if market is not None:
            market = market if isinstance(market, dict) else {}
            market_name = market.get("name")
            if not isinstance(market_name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", market_name) or ".." in market_name:
                bad.append(f"{SKILL_MARKETPLACE}: name is {market_name!r}, not letters, digits, dots, hyphens and underscores")
                market_name = None
            if not isinstance(market.get("owner"), dict) or not isinstance(market["owner"].get("name"), str) or not market["owner"]["name"]:
                bad.append(f"{SKILL_MARKETPLACE}: no owner.name")
            plugins = market.get("plugins")
            if not isinstance(plugins, list) or len(plugins) != 1 or not isinstance(plugins[0], dict):
                bad.append(f"{SKILL_MARKETPLACE}: plugins is not a list of exactly one plugin")
            else:
                entry = plugins[0]
                for key, value, why in (
                        ("name", SKILL_NAME, "the skill's name"),
                        ("source", f"./{SKILL_DIR}", "the skill's folder: any wider source, the root above all, copies the "
                         "repository to each user and installs the site's packages there"),
                        ("license", "MIT", "Decision 20"),
                        ("repository", f"https://github.com/{SKILL_REPO}", "this repository")):
                    if entry.get(key) != value:
                        bad.append(f"{SKILL_MARKETPLACE}: the plugin's {key} is {entry.get(key)!r}, not {value!r} ({why})")
                if "version" in entry:
                    bad.append(f"{SKILL_MARKETPLACE}: the plugin pins version {entry['version']!r}: with no version a user gets "
                               "each commit on main, and with one a skill edit reaches nobody until it is raised")
    if len(bad) == before and market_name:
        ok.append(f"{SKILL_MARKETPLACE}: marketplace {market_name!r} with one plugin, {SKILL_NAME}, whose source is ./{SKILL_DIR}, "
                  "MIT, with no pinned version")

    # (g) README.md's install commands.
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    found = sorted({line.strip() for m in MD_FENCE.finditer(readme) for line in m.group(3).split("\n")
                    if line.strip().startswith(SKILL_COMMANDS)})
    wanted = sorted(skill_installs(market_name or ""))
    if market_name is None:  # the marketplace's name already failed: its command is not judged again
        found, wanted = ([c for c in x if not c.startswith("/plugin install ")] for x in (found, wanted))
    if found != wanted:
        bad.append("README.md's install commands are not the ones the skill installs by: "
                   + "; ".join([f"missing `{c}`" for c in wanted if c not in found] + [f"not expected `{c}`" for c in found if c not in wanted]))
    else:
        ok.append(f"README.md gives the {len(wanted)} install commands: {'; '.join(wanted)}")

    # (h) The evals: every scaffold script runs, and every femto version, range or tag one pins is SOURCE's.
    before = len(bad)
    evals = [f for f in files if f.startswith(f"{SKILL_EVALS}/")]
    cases = sorted({f.split("/")[3] for f in evals if f.count("/") >= 4})
    if not cases:
        bad.append(f"{SKILL_EVALS}/ holds no case")
    bad += [f"{f}: not executable, so the eval's scaffold skips or fails it" for f in evals
            if f.endswith(".sh") and not os.access(root / f, os.X_OK)]
    source_file = root / "site/vendor/femto/SOURCE"
    version = next(iter(re.findall(r"^version: (\S+)$", source_file.read_text(encoding="utf-8"), re.M)), None) if source_file.is_file() else None
    pins = 0
    for f in evals:
        try:
            t = (root / f).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for found_version in SKILL_PIN.findall(t):
            pins += 1
            if version is None or not version_ok(found_version, version):
                bad.append(f"{f}: it pins {FEMTO_PACKAGE} {found_version}, not SOURCE's version, {version}")
    if len(bad) == before:
        ok.append(f"{SKILL_EVALS}/ holds {len(cases)} cases ({', '.join(cases)}), every .sh among them executable, and their "
                  f"{pins} pins of {FEMTO_PACKAGE} are SOURCE's {version}")
    return bad, ok


def _put(text: str):
    return lambda old: (old or b"") + text.encode()


def _sub(pattern: str, repl: str):
    return lambda old: re.sub(pattern.encode(), repl.encode(), old or b"", count=1, flags=re.M)


# Each control plants one fault in one file of a copy that passes, and criterion 17 must then fail with
# exactly one failure, which holds the phrase. A fault in the source is published into the copy's dist/
# as the build would, so only the fault itself fails. None edits SKILL.md's prose or changes its
# description's length, and the README control edits only a whole command line: each appends, or
# matches the file's structure. {case} is the first eval case.
# (name, the file under the copy, its new bytes from its old bytes or None, or the path of the file in
# the copy whose bytes it gets, the phrase)
SKILL_CONTROLS = (
    ("a file beside SKILL.md", f"{SKILL_DIR}/package.json", _put("{}\n"), f"{SKILL_DIR}/package.json: not a file of the skill"),
    ("a plugin manifest at the root", ".claude-plugin/plugin.json", _put('{"name": "femto"}\n'), ".claude-plugin/plugin.json: not a file"),
    ("a name that is not its folder's", SKILL_SOURCE, _sub(r"^name: .*$", "name: femto-css"), "name is 'femto-css'"),
    ("a description YAML reads otherwise", SKILL_SOURCE, _sub(r"^(description: \S+) \S", r"\1: "), "not a plain YAML scalar"),
    ("another repository in its metadata", SKILL_SOURCE, _sub(r"^  repository: .*$", "  repository: https://github.com/leoherzog/femto"),
     "metadata.repository is 'https://github.com/leoherzog/femto'"),
    ("a scheme-less URL that names no file", SKILL_SOURCE, _put("\nfemto.style/docs/no-such-section.md\n"), "/docs/no-such-section.md: no page or file"),
    ("a URL that names no file", SKILL_SOURCE, _put("\nhttps://femto.style/docs/no-such-section.md\n"), "/docs/no-such-section.md: no page or file"),
    ("a page's .html name", SKILL_SOURCE, _put("\nhttps://femto.style/examples.html\n"), "/examples.html: no page or file"),
    ("a link to a file beside it", SKILL_SOURCE, _put("\n[The license](LICENSE.md)\n"), "the link (LICENSE.md)"),
    ("one of femto's custom properties", SKILL_SOURCE, _put("\n`--femto-primary`\n"), "it names --femto-primary"),
    ("one of femto's classes", SKILL_SOURCE, _put("\n`.secondary`\n"), "femto's class(es) .secondary"),
    ("a served copy that differs", f"dist/{SKILL_SERVED}/{SKILL_NAME}/SKILL.md", _put("\n"), "byte for byte"),
    ("an index with another digest", f"dist/{SKILL_SERVED}/index.json", _sub(r'"sha256:[0-9a-f]{4}', '"sha256:0000'), "it differs in digest"),
    ("the skill's license published", "dist/skill-license.md", f"{SKILL_DIR}/LICENSE.md", f"dist/skill-license.md is a copy of {SKILL_DIR}/LICENSE.md"),
    ("a stale file under .well-known/", f"dist/{SKILL_SERVED}/old/SKILL.md", _put("old\n"), "old/SKILL.md: not a file of the skill"),
    ("the repository's root as the plugin", SKILL_MARKETPLACE, _sub(r'"source": "[^"]*"', '"source": "./"'), "the plugin's source is './'"),
    ("an install command for another repository", "README.md", _sub(r"^npx skills add leoherzog/\S+$", "npx skills add leoherzog/femto"),
     "not expected `npx skills add leoherzog/femto`"),
    ("an eval that installs femto by a tag", f"{SKILL_EVALS}/{{case}}/files/control-tag.txt", _put(f"npm install {FEMTO_PACKAGE}@latest\n"),
     "it pins @leoherzog/femto latest"),
    ("an eval that pins another femto", f"{SKILL_EVALS}/{{case}}/files/control-pin.txt", _put(f"npm install {FEMTO_PACKAGE}@0.0.1\n"),
     "it pins @leoherzog/femto 0.0.1"),
)


def criterion_17(ctx: Context) -> Result:
    """The agent skill (Decision 20), held to the build: skills/femto/, .claude-plugin/marketplace.json
    and README.md's install commands, against dist/, site/vendor/femto/ and the Agent Skills
    specification. The check reads SKILL.md's frontmatter itself, never through build.mjs."""
    r = Result(17, "Agent skill")
    root, dist = ctx.root, ctx.dist
    if not dist.is_dir():
        r.not_yet("no dist/ (npm run build writes it)")
        return r
    files = [f for f in effective_files(root) if f.startswith(("skills/", ".claude-plugin/"))]
    classes: set[str] = set()
    for sheet in ("dist/femto.css", "dist/femto.colors.css"):
        if (ctx.site / "vendor/femto" / sheet).is_file():
            classes |= css_classes((ctx.site / "vendor/femto" / sheet).read_text(encoding="utf-8"))
        else:
            r.fail(f"site/vendor/femto/{sheet} is missing, so femto's classes cannot be read")
    bad, ok = skill_check(root, dist, files, classes)
    r.fails(f"{len(bad)} problem(s) with the agent skill:", bad, "more")
    for line in ok:
        r.ok(line)
    if SKILL_SOURCE not in files or not (root / SKILL_SOURCE).is_file():
        return r
    # The controls: a copy of the skill's files and dist/, whose .well-known/ is written from the
    # copy's source, so a fault in the real dist/ never hides or doubles a control.
    tmp = Path(tempfile.mkdtemp(prefix="femto-style-skill-"))
    try:
        for f in [*files, "README.md"]:
            if (root / f).is_file():
                (tmp / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / f, tmp / f)
        (tmp / "site").mkdir()
        (tmp / "site/vendor").symlink_to(ctx.site / "vendor", target_is_directory=True)
        shutil.copytree(dist, tmp / "dist", symlinks=True)

        def listing() -> list[str]:
            return sorted(p.relative_to(tmp).as_posix() for d in ("skills", ".claude-plugin") for p in (tmp / d).rglob("*") if p.is_file())

        def publish():
            data = (tmp / SKILL_SOURCE).read_bytes()
            meta, _ = skill_frontmatter(data.decode("utf-8", errors="replace"))
            folder = tmp / "dist" / SKILL_SERVED
            shutil.rmtree(tmp / "dist/.well-known", ignore_errors=True)
            (folder / SKILL_NAME).mkdir(parents=True)
            (folder / SKILL_NAME / "SKILL.md").write_bytes(data)
            index = skill_index(meta.get("name") or "", meta.get("description") or "", data)
            (folder / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")

        publish()
        base = skill_check(tmp, tmp / "dist", listing(), classes)[0]
        if base and bad:
            r.note("controls not run: the skill fails, and each control needs a copy that passes")
            return r
        if base:
            r.fail(f"the controls' copy fails where the skill passes: {[x[:160] for x in base[:3]]}")
            return r
        case = next(iter(sorted(p.name for p in (tmp / SKILL_EVALS).iterdir() if p.is_dir())), "none") if (tmp / SKILL_EVALS).is_dir() else "none"
        passed = []
        for name, where, edit, phrase in SKILL_CONTROLS:
            target = tmp / where.format(case=case)
            old = target.read_bytes() if target.is_file() else None
            made = next((p for p in reversed(target.parents) if not p.exists()), None)
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                new_bytes = (tmp / edit).read_bytes() if isinstance(edit, str) else edit(old)
                target.write_bytes(new_bytes)
                if not where.startswith("dist/"):
                    publish()
                new = skill_check(tmp, tmp / "dist", listing(), classes)[0]
            finally:
                if old is None:
                    target.unlink(missing_ok=True)
                else:
                    target.write_bytes(old)
                if made is not None:
                    shutil.rmtree(made, ignore_errors=True)
                publish()
            if new_bytes != old and len(new) == 1 and phrase in new[0]:
                passed.append(name)
            else:
                r.fail(f"control '{name}' (planted in {where.format(case=case)}) did not fail with exactly its fault, "
                       f"{phrase!r}: {[x[:160] for x in new[:3]]}")
        if len(passed) == len(SKILL_CONTROLS):
            r.ok(f"controls: {len(passed)} of {len(SKILL_CONTROLS)} planted faults fail as intended, each alone, in a copy "
                 f"({', '.join(passed)})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return r


# ---------------------------------------------------------------------------- main


CHECKS = {4: criterion_4, 5: criterion_5, 6: criterion_6, 7: criterion_7, 8: criterion_8, 9: criterion_9,
          10: criterion_10, 11: criterion_11, 12: criterion_12, 13: criterion_13, 14: criterion_14, 15: criterion_15, 16: criterion_16,
          17: criterion_17,
          "links": check_links, "release": check_release}
NAMED_ONLY = {"release"}  # runs only when --criteria names it: it asks GitHub, so it runs by hand
RETIRED = {1, 2, 3}  # the conversion's parity criteria (the owner, 2026-11-09)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="static_checks.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--criteria", help="comma-separated criterion numbers, 4 to 17, 'links' for the link check and "
                                           "'release' for femto's release check (default: 4 to 17 and links)")
    parser.add_argument("--external", action="store_true", help="the link check also fetches every external URL once")
    parser.add_argument("--json", metavar="FILE", help="also write the results to FILE as JSON")
    parser.add_argument("--strict", action="store_true", help="count NOT-YET as a failure")
    parser.add_argument("--femto", metavar="DIR", help="femto checkout for criteria 12 and 13")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]), help="repository root")
    parser.add_argument("--dist", metavar="DIR", help="the built site to check instead of ROOT/dist (node build.mjs --out DIR); "
                                                       "criterion 5 then builds into DIR")
    try:  # argparse exits on --help and usage errors; return its code instead, for run.py
        args = parser.parse_args(argv)
        names = [x for x in CHECKS if isinstance(x, str)]
        try:
            ids = ([x.strip() if x.strip() in names else int(x) for x in dict.fromkeys(args.criteria.split(",")) if x.strip()]
                   if args.criteria else [x for x in CHECKS if x not in NAMED_ONLY])
        except ValueError:
            parser.error(f"--criteria takes numbers, 'links' and 'release': {args.criteria!r}")
        retired = [i for i in ids if i in RETIRED]
        if retired:
            parser.error(f"criteria {', '.join(map(str, retired))}: criteria 1 to 3 were retired with the conversion's "
                         "parity harness (the owner, 2026-11-09); their record is the tag conversion-final")
        unknown = [i for i in ids if i not in CHECKS]
        if unknown:
            parser.error(f"unknown criteria: {unknown}")
        ids = sorted(i for i in ids if isinstance(i, int)) + [x for x in names if x in ids]
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    root = Path(args.root).resolve()
    ctx = Context(root, args.femto, Path(args.dist).resolve() if args.dist else None)
    ctx.external = args.external
    print(f"femto.style static checks: {root}" + (f", dist {ctx.dist}" if args.dist else ""))
    results = []
    for i in ids:
        try:
            res = CHECKS[i](ctx)
        except Exception as exc:  # a crashed check is a failed check
            res = Result(i, f"Criterion {i}" if isinstance(i, int) else f"The {i} check")
            res.fail(f"check crashed: {type(exc).__name__}: {exc}")
        results.append(res)
        res.print()
    counts = {s: sum(1 for x in results if x.state == s) for s in ("pass", "fail", "not-yet")}
    print(f"\nSUMMARY: {counts['pass']} PASS, {counts['fail']} FAIL, {counts['not-yet']} NOT-YET")
    if args.json:
        out = {"root": str(root), "strict": args.strict,
               "summary": counts, "criteria": [x.as_dict() for x in results]}
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return 1 if counts["fail"] or (args.strict and counts["not-yet"]) else 0


if __name__ == "__main__":
    sys.exit(main())
