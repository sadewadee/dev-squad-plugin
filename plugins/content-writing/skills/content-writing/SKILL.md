---
name: content-writing
description: Use when producing a blog article end-to-end (keyword research, content brief, writing, images, publish, deploy, post-publish validation) or when auditing articles that are already live (classify pages, decide keep/update/consolidate/prune, re-measure).

---

# Article Production & Content Audit Flow

## Purpose

This skill covers two workflows that feed into each other:

| Flow | Goal | When to use |
|---|---|---|
| **Production** | Add a new article, from keyword research through post-publish validation | There is a new topic or keyword to write about |
| **Audit** | Decide what to do about articles that **already exist** | On a schedule (quarterly for an active site), or when traffic drops without an obvious cause |

An audit is not a slower version of production. Its goal is not to add articles, but to
reach one explicit decision per URL. Do not run the full production flow for a page that
actually just needs a better title and meta description.

The flow below is written generically — it is not tied to one brand or one site. The
mapping to this repository is in **Repo context** at the bottom.

## Diagram

```mermaid
flowchart TD
    subgraph P["PRODUCTION FLOW"]
        A["1. Keyword Research & Validation\nvolume + SD to shortlist\nSERP analysis for the final call"] --> B["2. Content Brief\nsearch intent, competitor analysis,\ncontent gaps, winning outline,\nkeyword plan, meta tags,\nE-E-A-T, internal links"]
        B --> C["3. Writing the Article\ndraft follows the outline & word targets\nnatural, concise title"]
        C --> D1["4a. Thumbnail\ncopy the approved brand template\nchange only the title text\npreview → approval → export"]
        C --> D2["4b. Supporting Images\ngenerate fresh per section\nuser picks the candidate → export"]
        D1 --> E["5. Publish to the CMS\npost/update, slug, category,\nSEO meta, featured image"]
        D2 --> E
        E --> F["6. Sync, Build & Deploy\nCMS → sync layer → build\nmigrate media to CDN/object storage\nverify no CMS URL leaked"]
        F --> G["7. Post-Publish Validation\ntitle, description, canonical, schema\ntest redirects, request recrawl\nrecord the performance baseline"]
        G --> H["8. Evaluation\nday 14 / 30 / 60"]
    end

    subgraph AU["CONTENT AUDIT FLOW"]
        I["1. Set Scope & Pull Data\nSearch Console 3 months + Analytics\nsitemap / URL list"] --> J["2. Classify Pages\nwinner, page-1-no-clicks,\ndecaying, zombie, cannibalization"]
        J --> K["3. Technical Audit per URL\nindex status, canonical, schema,\nCore Web Vitals, mobile,\nbroken links, images"]
        K --> L["4. On-Page & Content Audit\nintent match, depth vs competitors,\naccuracy & stale claims, heading structure,\nmeta, internal links, E-E-A-T"]
        L --> M["5. Re-check the SERP\nhas intent shifted?\ndid the winning content type change?\nAI Overview / PAA appearing?"]
        M --> N["6. Decision per URL\nkeep / update / consolidate\n/ rewrite / prune"]
        N --> O["7. Execution\nsave a revision first\nthen apply the fix"]
        O --> Q["8. Re-measure\nday 14 / 30 / 60\ncompare against the baseline"]
    end

    H -.->|"article enters the audit cycle\nafter 3–6 months"| I
    N -.->|"updates / rewrites re-enter\nat brief & writing"| B
    O -.->|"fixes ship through\nthe same pipeline"| E
```

## MCP servers used

| MCP / server | Role | Tools most often used | Used in |
|---|---|---|---|
| **Keyword & SERP research** (Ubersuggest, DataForSEO, or similar) | Volume, Search Difficulty, CPC, SERP contents, competitor data, backlinks, site audit | `keyword_overview`, `match_keywords`, `serp_analysis`, `domain_overview`, `domain_keywords`, `content_ideas`, `backlink_opportunity`, `site_audit` | Production 1–2; Audit 1, 4, 5 |
| **Search Console** | Source of truth for search performance: position, clicks, impressions, CTR, index status, sitemaps | `get_search_analytics`, `get_advanced_search_analytics`, `inspect_url_enhanced`, `compare_search_periods` | Production 1, 7, 8; Audit 1–3, 8 |
| **Analytics (GA4)** | Post-click behavior: engagement, navigation paths, conversions | page reports, events, conversions | Production 8; Audit 1, 2, 8 |
| **Tag Manager** | Tags, triggers, variables for conversion tracking | read/write tags & triggers | tracking setup, not per-article |
| **CMS (WordPress MCP)** | Read/write articles, SEO meta, categories, media, revisions | `wp_get_post`, `wp_create_post`, `wp_update_post`, `wp_update_seo_meta`, `wp_add_post_terms`, `wp_set_featured_image`, `wp_get_post_revisions`, `wp_upload_media_from_url` | Production 5; Audit 6–7 |
| **Design (Canva)** | Thumbnail from the brand template + per-section supporting images | `copy-design`, `start-editing-transaction`, `perform-editing-operations`, `get-design-thumbnail`, `commit-editing-transaction`, `generate-design`, `create-design-from-candidate`, `export-design` | Production 4 |
| **Redirect manager** (e.g. Redirection) | 301 redirects when a slug changes or articles are merged | `redirection_create_redirect`, `redirection_list_redirects` | Audit 6–7; Production 5 when the slug changes |
| **Web search / fetch** | Verify technical claims against official documentation, read competitor pages | search + fetch | Production 2–3; Audit 4 |

Data-source rule: use Search Console for **real** performance numbers (position, clicks,
impressions, CTR) and the keyword tool for **market** numbers (volume, SD, CPC). Never swap
them — traffic estimates from a keyword tool can mislead, and Search Console has no market
volume data.

## Part A — Production Flow

### 1. Keyword Research & Validation

Volume and Search Difficulty only **shortlist candidates**. What decides whether a keyword
can be won is **what is actually in the SERP** — always run a SERP analysis before writing a
recommendation.

What to look at in the SERP analysis:

- **The content type that ranks.** If nine of ten results are tools, the intent is "give me
  a tool", not "explain it to me". Any article loses before it is written.
- **The weakest competitor's authority** that still made page 1. A small domain in there
  means the gap is real.
- **Click distribution.** If position 1 absorbs more than 70% of clicks, positions 5–10 mean
  almost nothing commercially.
- **SERP features** — AI Overview, People Also Ask, featured snippet, local pack. These
  dictate the answer format to write for, not just article length.

Output of this stage: a list of validated keywords together with the SERP reasoning, not
just a volume table.

### 2. Content Brief

The brief structure that has worked:

1. **Search Intent** — intent type, who the reader is, which format the SERP rewards.
2. **Competitor Analysis** — a table of the top 5 competitors: URL, main H2s, estimated word
   count, score, and each one's primary gap.
3. **Content Gaps and Opportunities** — ordered by impact, competitive advantage, and effort.
4. **Winning Outline** — H1, slug, target word count, keyword plan (primary, secondary,
   semantic terms), then a per-section outline with word targets and instructions
   (strengthen / add / restructure / remove).
5. **Recommended Meta Tags** — title and meta description with character counts.
6. **Unique Angle and Information Gain** — what makes this article more than a longer version
   of the competition. Ideally original data or original testing.
7. **E-E-A-T Requirements** — author/reviewer, official sources to cite, claims to avoid,
   first-party screenshots.
8. **Internal Linking Opportunities** — anchor + target URL + which section it belongs in.
9. **Implementation Plan** — execution steps through post-publish validation.

Save the brief as a new month-stamped file. Never overwrite an old brief, so strategy shifts
stay traceable.

**The brief is a hard gate, not a formality.** No article body, rewrite, or
transplanted section reaches the CMS before its brief exists. A keyword-research
or cluster-level document does not count as the brief, even when it already
contains a link map: the brief is where that map gets turned into concrete
placement decisions for this specific article. This rule exists because on
10 Sep 2026 three drafts were executed without one, and all three shipped
broken in different ways: one had only 2 links and no contact CTA despite its
research doc containing the full link map; one had 51 headings with a 41-item
TOC that read as spam; one had 4 empty H2s and no comparison table. The
research was fine; the missing step was translating it into an outline before
writing.

Minimum brief contents before any draft is written:

| Section | Must specify |
|---|---|
| Winning outline | Per-section H2/H3 plan with word targets; expected total heading count and approximate TOC length. No heading may sit above an empty or sub-80-word block. |
| Internal link map | Every link: anchor text + target URL + which section it sits in. Includes links to sibling articles in the same cluster, not just product pages. |
| CTA plan | Which product page the funnel targets, where the commercial nudge sits (usually end of the practical section + after conclusion), and the contact channel (WhatsApp/ticket) with number or URL. |
| Image plan | Thumbnail text + supporting images: what each shows, placement, source (template copy / Pexels / first-party screenshot / HTML-to-image). |
| Message and conversion plan | Target reader and knowledge level; immediate problem and desired result; primary objection or friction; available first-party evidence and official sources; honest next action and CTA result; whether the article uses AIDA, PAS, SCQA, or PEEL/TEEL locally, and why. |

This is not a request for generic marketing copy. It prevents heading, benefit, objection, and
CTA decisions from being invented during drafting.

For transplants and consolidations, the brief additionally lists, per source
article, which sections move across as-is, which get condensed, and which are
dropped — never a raw copy-paste of the whole source body.

### 3. Writing the Article

Before drafting, load `references/copywriting-quality.md` (next to this file) and use it as the writing-quality checklist. The content brief remains the source of truth for intent, outline, links, CTA, images, and evidence.

- **Do not start writing without the brief from step 2.** If no brief file exists
  for this article, go back and write it. A draft that exists before its brief
  is a draft written against nothing: its headings, link placement, and CTA will
  be invented on the fly, which is exactly how thin sections and missing CTAs
  ship. If the brief turns out to be wrong once writing starts, revise the brief
  first, then the draft.
- Select the writing framework before drafting. Match it to reader intent and article format; do not flatten every article into a generic explanatory structure.
- **AIDA (Attention → Interest → Desire → Action)** is the default for copywriting, sales pages, product-led listicles, and content intended to drive a click or purchase. For an SEO listicle, keep the listicle as the main structure and apply AIDA inside the opening, each item, and the CTA: attract attention, explain useful details, show fit/value, then give the next action.
- **PAS (Problem → Agitate → Solution)** is for pain-led sales emails, paid-social ads, and conversion content.
- **Hero's Journey** is for personal-brand, inspirational, and transformation narratives—not factual platform comparisons unless the article is explicitly a story.
- **Three-Act Structure** is for dramatic narratives, video scripts, and long-form storytelling—not straightforward SEO listicles.
- **SCQA (Situation → Complication → Question → Answer)** is for business articles, proposals, reports, and professional educational arguments.
- **PEEL/TEEL (Point → Evidence → Explanation → Link)** is for academic, analytical, and evidence-heavy writing.

Select the framework deliberately, in this order:

1. Identify the reader's desired action from the brief.
2. Choose the outer page format from the SERP and the brief.
3. Choose one local framework for the opening, practical section, or CTA.
4. Record the choice and reason in the draft notes or the brief.
5. Do not apply AIDA to every paragraph, and do not use PAS to manufacture anxiety in a neutral tutorial.

Negative use: do not use SCQA for a plain SEO tutorial or listicle, since it belongs to business
writing, proposals, reports, and professional arguments. Do not use PEEL/TEEL unless the article
really is evidence-heavy or analytical; a practical how-to listicle is not an academic essay.

Detailed heuristics for each framework live in the reference file above rather than being
duplicated here.
- For SEO listicles, preserve the recognizable shape: answer-first opening → summary table → numbered H3 items with a consistent mini-structure → practical sections → FAQ → conclusion/CTA. Do not merge several list items into one broad heading merely to meet a length limit. Length is a consequence of complete intent coverage, not a target to hit or a budget to spend: there is no narrow target range, and a soft ceiling of roughly 2,500 words is the only guide. When a listicle runs long, first check whether every item genuinely needs its own entry. Reduce the item count or split into linked articles only when the coverage itself is padding, never merely to keep the draft inside a round number.

- Follow the outline and per-section word targets from the brief.
- The title must be **natural and informative**. Do not force a raw keyword phrase into the
  headline. A structure like `Topic: What It Does and How It Works` beats awkwardly welding
  keyword connectors into the title. Keep the exact-match keyword in the focus-keyword field
  if it is useful for SEO.
- Know where the page's title tag comes from. If the frontend reads the CMS post title (not
  the SEO plugin's title), then that post title is what shows in the SERP — watch its length,
  including any site suffix appended automatically.
- Every important answer must stand on its own, because AI Overviews and featured snippets
  lift fragments, not whole articles.
- **Every substantive H2 and H3 must be followed by at least 80 words of useful prose before
  the next heading.** A heading is not a label for an empty or thin block: the opening text
  should briefly answer the section's question, include the relevant context or keyword
  naturally, and tell the reader what they will learn. This is especially important for
  generative-engine and AI-engine retrieval, which often extracts a heading together with its
  nearest passage. Cover the topic's intent completely first; length follows from that, with a
  soft ceiling of roughly 2,500 words and no narrow target range. Split the topic into two or
  more mutually linked articles only when the sections themselves are padding, not to keep the
  draft inside a round number, and never split a spoke out purely to manage length. Compressing
  sections into thin fragments is not an acceptable way to stay short. Utility headings such as
  a table of contents may be exempt, but must not be used as a substitute for substantive
  sections.
- **Section headings must be concise and descriptive.** Do not prefix a heading with editorial
  labels such as `Ringkasan:`, `Kesimpulan:`, or `Daftar:` when the topic itself is sufficient.
  For example, use `10 platform untuk jual gambar AI`, not `Ringkasan: 10 platform untuk jual
  gambar AI`. Explain the purpose in the paragraph below the heading instead. This rule applies
  to all current and future articles, including rewrites.
- **Never use an em dash (`—`, U+2014) in article prose.** It is a recurring AI-writing tell
  and reads as templated. Use a period to split into two sentences, a comma for a light join,
  or parentheses for a true aside: a paired em dash bracketing a parenthetical becomes
  `(...)`, a single em dash joining two clauses becomes a comma. This applies to every draft
  and every brief, not just the published body. The validator flags every em dash as a blocking
  `no-em-dash` error; run it (see "Copywriting self-review") rather than trusting a manual pass.
### Copywriting quality during drafting

- Resolve the message brief before polishing prose.
- Write a headline that is natural, specific, accurate, and benefit-aware.
- Make the lead answer-first where appropriate, and give a concrete reason to continue.
- Translate important features into reader benefits without claiming outcomes that have not been tested.
- Use the audience's actual wording naturally, without copying forum or customer text deceptively.
- Answer relevant objections near the decision point.
- Use micro-AIDA inside action-oriented sections while preserving the article's required format.
- Write CTA copy that names the action and the honest result.
- Omit urgency and social proof when no real evidence exists.

### Copywriting self-review before CMS

1. Re-read the article as the target reader and write its one-sentence promise.
2. Check every H2/H3 opening paragraph for a direct answer and useful context.
3. Mark each feature, benefit, example, proof item, objection, and CTA; remove unsupported claims.
4. Confirm the CTA describes a next step and result rather than a generic click instruction.
5. Check that the article remains useful if the reader does not buy anything.
6. Run the no-em-dash and structural checks already required by this skill.
7. If a check fails, revise the draft or the brief before publication. Do not bypass the gate to meet a word target.

Run the content-writing copy validator for the blocking structural gate:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/content-writing/scripts/validate_content_writing_copy.py" <draft.md>
```

Use `--brief` instead when the file is a planning document (an audit, research brief, or outline): those sections are legitimately headings over tables and lists, so the per-section prose floor and CTA specificity are skipped while every structural and accuracy rule still runs. Add `--strict` only when the message brief is embedded in the draft; otherwise keep the message plan in the approved brief and review advisory copy findings manually. Do not combine `--brief` with `--strict`. Resolve every error before CMS publication. Warnings require an editorial decision and must not be silently ignored.

The gate covers structure, not truth. No rule verifies that a figure is correct, so re-reading the numbers against the tool output is the primary habit and stays yours.

`stale-series` is a narrow assist, not coverage. It fires only when the document declares a collection date (ISO or the Indonesian long form) *and* quotes a period with a value bound to it in one of a few literal shapes, such as `6600 (202508)`, `202508: 6600`, or a table pairing the two. A series written any other way passes silently, and a period written as prose (`2900 pada 2025-08`) is never matched. Treat a quiet result as "nothing caught this", never as "the data is current".

- Save the draft as a separate file before it goes into the CMS, so there is an editorial
  record to compare against the published result.

### Cross-skill boundaries

- `seo-content-brief` supplies competitive structure, information gain, keyword placement, and E-E-A-T requirements.
- `seo-content` evaluates the completed content's E-E-A-T, readability, thinness, and AI citation readiness.
- `content-writing` owns copywriting quality for any repository that installs it.

These boundaries describe division of labor only; do not copy third-party skill content verbatim or modify those skills.

### 4. Adding Images

Two kinds of images with completely different processes — never mix them.

**4a. Thumbnail (featured image)**

- Always **copy** the approved brand template; never edit the original.
- Change **only the main title text**. Layout, colors, typography, logo, illustration, and
  composition stay fixed. Visual consistency across the blog index comes precisely from the
  artwork being identical.
- If the text is too long or wraps onto too many lines, **shorten the text** — do not shrink
  the font or alter the layout.
- Show a preview and wait for **explicit user approval** before committing the editing
  transaction.
- Export → upload to the media library with a correct filename, title, and alt text → set as
  the featured image → verify the featured image actually attached.

**4b. Supporting images (optional)**

- Only produce them when a section is genuinely hard to follow without a visual, or when the
  user asks. An article with no supporting images is a valid outcome; decorative filler is
  not.
- Generate them **fresh per section** — do not copy the thumbnail template, and do not reuse
  the thumbnail illustration inside the body.
- Show candidates to the user and let them choose.
- Each image gets its own filename, title, and alt text describing that image, not the
  article title.
- Confirm the placement plan (which image, under which heading) before generating anything.

Step-by-step detail for both image types lives in the `canva-thumbs` skill.

### 5. Publish to the CMS

- The article lives in the CMS, not in the frontend repo. If the repo has seed/fallback
  content, that is not the source of truth — editing it creates a second source that the next
  sync will overwrite.
- **The body must reach the CMS as HTML, not Markdown.** Drafts are written in Markdown, but
  the sync path has no Markdown step: the sync layer only allowlists HTML tags, and the
  frontend renders the stored body verbatim. Markdown pushed into the CMS therefore ships to
  the page as raw `##` and `|` table pipes. Convert the draft to HTML before it reaches the CMS.
- Save a revision before any large change, so a rollback is always possible.
- Set title, body, slug, category, excerpt/meta description, focus keyword, and featured image
  in one pass.
- If the slug changes from an existing URL, **create the 301 redirect at the same time**. Never
  remove an old URL without a redirect.

### 6. Sync, Build & Deploy

This order matters and is easy to get backwards:

1. The CMS pushes changes to the sync layer (webhook → worker → key-value store or similar).
2. Run the build. The build reads the latest content and writes static output.
3. **Then** migrate media to object storage/CDN. The migration script typically scans the
   build output, so it needs a build first. Reversed, new images 404 because their URLs were
   already rewritten to objects that do not exist yet.
4. Verify no CMS host URL leaked into the build output — the count must be zero.
5. Deploy once every asset is available.

### 7. Post-Publish Validation

- Open the production URL and check title, meta description, canonical, and structured data
  (Article, BreadcrumbList, FAQPage where applicable).
- Test the 301 redirect if the slug changed.
- Confirm internal links point at the correct production URLs, not staging.
- Request a recrawl in Search Console once the page passes these checks.
- **Record the baseline** — position, impressions, CTR, and clicks before the change. Without
  a baseline, the later evaluation has nothing to compare against.

### 8. Evaluation

Evaluate on day 14, 30, and 60. The change counts as successful when non-brand impressions
rise, average position improves, and the targeted long-tail queries start appearing in Search
Console.

## Part B — Content Audit Flow

An audit is different work from production: the goal is not to add articles, but to decide
**what to do with the articles that already exist**. Run it on a schedule (quarterly for an
active site) or when traffic drops without an obvious cause.

### 1. Set Scope & Pull Data

- Pull at least 3 months of Search Console data — 12 months is better, so seasonal trends show.
- Pull Analytics data for post-click behavior: engagement, bounce, navigation paths,
  conversions.
- Pull the full URL list from the sitemap or a crawl, so pages that never appear in Search
  Console are still counted.
- Choose an honest comparison window — compare equal periods (28 days vs the prior 28 days, or
  year-over-year), not periods of different lengths.

### 2. Classify Pages

Put every URL in exactly one category. The category drives the action — not a feeling about
article quality.

| Category | Signal in the data | Why it matters |
|---|---|---|
| **Winner** | Clicks and position stable or rising | Leave it alone. Study the pattern and replicate it. |
| **Page 1, no clicks** | High impressions, position 5–10, CTR near zero | The cheapest fix: title and meta description, not content. |
| **Almost page 1** | Position 11–20, decent impressions | The most profitable update target: a small push jumps a page. |
| **Decaying** | Clicks declining consistently over several months | Stale content or a shifted SERP. Needs a refresh, not a full rewrite. |
| **Zombie** | Very low impressions, zero clicks, for months | A consolidation or prune candidate. |
| **Cannibalization** | Two or more URLs ranking for the same query, both weak | Merge into one strong page + 301 redirect. |

### 3. Technical Audit per URL

- **Index status** — is the page actually indexed, or discovered/crawled but not indexed.
- **Canonical** — does it point at itself, and is it consistent with the version you want to
  rank.
- **Robots & meta robots** — make sure no `noindex` is left over from staging.
- **Structured data** — validate the schema in use, and make sure whatever appears in markup
  is also visible to readers (hidden FAQ content is a violation).
- **Core Web Vitals & mobile** — LCP, INP, CLS on field data, not just lab data.
- **Broken links and missing images** — including images still pointing at the CMS/staging host.
- **Redirect chains** — make sure earlier slug changes did not leave a multi-hop chain.

### 4. On-Page & Content Audit

- **Intent match** — does the page format still fit what the SERP rewards now. A perfectly
  optimized page still loses if it is the wrong page type.
- **Depth vs competitors** — compare sub-topic coverage, not word count.
- **Accuracy and stale claims** — tutorials with old menus, prices that changed, absolute
  claims that cannot be defended, statistics with no year.
- **Heading structure** — one H1, a clean H2/H3 hierarchy, no junk markup pasted in from
  another editor.
- **Meta title and description** — length, readability, and whether they promise something the
  page actually delivers.
- **Internal links** — inbound and outbound. A good page nothing links to stays weak.
- **E-E-A-T** — a credible author or reviewer, an update date, official sources, first-party
  evidence (own screenshots, own testing).
- **Thin content** — pages that do not fully answer anything. Bulk is not the fix; answering
  completely is.

### 5. Re-check the SERP

A page that used to rank can fall not because the page got worse, but because the SERP
changed. Before deciding on an action, re-run the SERP analysis for that page's main keyword
and check:

- Whether intent shifted (informational to commercial, or the reverse).
- Whether the winning content type changed (articles replaced by tools, videos, or product
  pages).
- Whether a new SERP feature is absorbing clicks — AI Overview, PAA, video carousel.
- Whether a new competitor with far higher authority moved in.

If the SERP has changed completely and this page can no longer win it, the right decision may
not be "fix it" but "retarget it to another keyword" or "consolidate".

### 6. Decision per URL

Every URL leaves the audit with exactly one explicit decision:

| Decision | When to use it | Action |
|---|---|---|
| **Keep** | Healthy performance, accurate content | Nothing. Do not touch what is working. |
| **Light update** | Page 1 with no clicks, or stale data | Fix title, description, numbers, screenshots; add the missing section. |
| **Rewrite** | Intent is unchanged but the content is far behind | Re-enter the brief and writing stages, keep the URL. |
| **Consolidate** | Two pages cannibalizing each other | Merge into the strongest, 301 the other, update internal links. |
| **Prune** | Zombie with no strategic value and no backlinks | Delete or `noindex`. If it has backlinks, redirect to a relevant page instead of deleting. |
| **Retarget** | The SERP shifted and the old keyword can no longer be won | Reposition to a narrower long-tail keyword. |

Prioritize by **potential impact divided by effort**, not by URL alphabetical order. A page at
position 11–20 with high impressions is almost always more profitable than writing a new
article from scratch.

### 7. Execution

- **Save a revision before changing anything.** It is the only way back if the change makes
  things worse.
- Apply changes according to the decision. For rewrites and large updates, re-enter the
  production flow at the brief.
- For consolidations and prunes, put the 301 redirect in place at the same time as the change —
  never leave a gap that serves a 404.
- Update internal links pointing at merged or deleted URLs.
- After publishing, follow the same build and deploy path as production, including media
  migration.

### 8. Re-measure

- Record the baseline before the change (done in stage 1) and compare on day 14, 30, and 60.
- Metrics to watch: average position, non-brand impressions, clicks, CTR, and the number of
  unique queries triggering the page.
- If a change made performance worse, the revision saved in stage 7 makes a fast rollback
  possible.
- Write down the result. The next audit gets far cheaper when there is a record of what was
  tried and what it did.

## Rules that apply to both flows

- **Never recommend a keyword without looking at its SERP.** Volume and difficulty only
  shortlist.
- **Always write down the data-collection date** in every document. Volume, SD, and position
  all change over time.
- **Never overwrite an old document.** Create a new month-stamped file so trends and strategy
  shifts stay visible.
- **Save a revision before editing content that is already live.**
- **Build first, then migrate media.** The migration script scans the build output.
- **Never invent numbers.** If a test has not been run, do not publish provisional performance
  results.
- **Use the right source for each number:** Search Console for real performance, the keyword
  tool for market data, Analytics for post-click behavior.

A content audit may use the same copywriting reference
(`references/copywriting-quality.md`, next to this file) to evaluate headline, lead,
benefit clarity, objection coverage, and CTA relevance. This does not turn the audit flow into
an automatic rewrite: the keep / light update / rewrite decision in audit stage 6 stays
authoritative.

An audit or brief that restates research numbers carries the same accuracy duty as an article
body, and the mechanical gate does not carry it for you. The validator
(`scripts/validate_content_flow_copy.py` next to this file)
does read these documents, but its numeric-claim rule is a vague-provenance heuristic: a number
followed by the words `sumber` or `data` on the same paragraph suppresses the warning, whether
or not the number is correct. It cannot tell a real measurement from a stale or mis-typed one.

So re-read every volume, difficulty, position, and authority figure against the tool output you
actually pulled, and copy it from that output rather than from memory or an earlier draft. Two
habits catch what the heuristic misses. Check that the monthly-series periods in the output match
the current date rather than a window that has already rolled over. Check that the headline
volume you quote appears in that series, not just somewhere in the document. A wrong number in a
brief propagates into the article and the outline that follows it. State the collection date next
to the figures for the same reason.

## Repo context (per-project)

The flow above is generic. This section maps it to one project's concrete paths; it is an
example, and it is the one part of the skill you must re-bind per project (or move into the
project's own CLAUDE.md / memory). The example below is from Mordenhost.

| Generic concept | In the example repo |
|---|---|
| Baseline & topic research | `docs/marketing/` — read `README.md` first; do not re-research from zero |
| Briefs & drafts | new month-stamped files in `docs/marketing/` (Markdown) |
| Draft → HTML for the CMS | `scripts/wp.py set-content <post-id> <draft.md>` auto-converts Markdown to HTML; or `python3 scripts/md_to_html.py <draft.md>` to inspect the HTML first |
| Keyword & SERP tool | MCP `ubersuggest` (`locId 2360`, `language id`) |
| Search Console | MCP `gsc-mordenhost` (`https://mordenhost.com/`) |
| Analytics | MCP `ga4-mordenhost` (`properties/278767951` — the GTM GA4 tag actually points here via measurement ID `G-NFDFG9PXR0`; `properties/367447829` is documented elsewhere as canonical but returns zero rows, verified 2026-08-31) |
| CMS | MCP `morden-wp` → `staging.mordenhost.com` |
| Images | the `canva-thumbs` skill (thumbnail template `DAHRa3QQKOE` + supporting images) |
| Image width check | `python3 scripts/check_image_width.py <post-id>` (or `--all`) — warns on any image under 1200px |
| Sync → build → deploy | webhook → Worker → KV → `npm run build` → deploy to Pages |
| Media migration | `python3 scripts/migrate_media_to_r2.py`, then `npm run media:migrate` |

Build verification commands (the last one must print `0` before deploying):

```bash
npm run build
python3 scripts/migrate_media_to_r2.py     # dry run
npm run media:migrate
grep -rlE 'staging\.mordenhost\.com/wp-content' dist | wc -l
```

Two traps specific to this repo:

- **The body must be HTML before it reaches WordPress.** Drafts are Markdown, and nothing in
  the sync path converts them — the Worker's `sanitizeHtml()` only allowlists tags, and Astro
  renders the stored body with `set:html`. Push Markdown into `post_content` and the page ships
  raw `##` and `|` pipes. `scripts/wp.py set-content` converts automatically; if you write to
  the CMS another way, run `python3 scripts/md_to_html.py` first.
- **The SERP title tag comes from the WordPress post title**, not the Yoast SEO title. Keep the
  post title short (~42 characters), because the site suffix is appended automatically.
- **Swapping a featured image does not always fire the webhook.** After changing a thumbnail,
  confirm the post's "Last modified" actually moved, or KV keeps serving the old image with no
  error anywhere.
