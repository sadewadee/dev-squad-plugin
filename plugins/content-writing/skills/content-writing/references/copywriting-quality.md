# Copywriting Quality Reference

## 1. Purpose and when to load this reference

This file is the writing-quality checklist for the `content-writing` skill. It covers how to
say something well. It does not cover what to write about, which keywords to target, or
where an article gets published.

Load it at three moments:

| Moment | What you use it for |
|---|---|
| Before drafting | Resolve the message brief, pick the local framework, plan the lead and CTA |
| Before the draft is considered final | Run the final self-review checklist in section 10 |
| When updating a live article | Check the changed sections against the same checks, so an update does not reintroduce thin or vague copy |

Boundaries. The production flow in `SKILL.md` stays the authority for keyword research,
the brief gate, the heading and word rules, image production, CMS publication, and
deployment. The content brief stays the source of truth for intent, outline, internal
links, CTA target, and evidence. This reference never overrides the brief, the 80-word
rule after substantive headings, the em dash ban, the title-length guidance, the
requirement that the body be HTML before it reaches the CMS, or the E-E-A-T requirement
that first-party evidence be genuine.

Read this alongside the brief, not instead of it. If the two disagree, the brief wins and
the brief gets corrected first.

## 2. Message brief before wording

Polishing wording before the message is resolved produces fluent copy that says nothing.
Decide the message first, in one short block, then write. The message brief is not a
creative exercise; it is the list of decisions that would otherwise be invented mid-draft.

### Message brief

```markdown
### Message brief
- Reader: [specific audience and knowledge level]
- Immediate problem: [what blocks them now]
- Desired result: [what they want to accomplish]
- Main obstacle or objection: [why they may hesitate]
- Available proof: [first-party test, official source, example, or none]
- Honest next action: [the smallest useful next step]
```

Rules for filling it in:

- **Reader** is one specific person, not a demographic. "A freelance web designer who has
  never configured a DNS record" is usable. "Business owners" is not, because it does not
  change a single sentence.
- **Immediate problem** describes the situation that made them search, in their terms.
- **Desired result** is the outcome they want, not the product feature that delivers it.
- **Main obstacle or objection** is the real reason they hesitate: cost, migration risk,
  a previous bad experience, a technical unknown. Name the strongest one, not the easiest
  one to answer.
- **Available proof** is exactly what exists today. If nothing exists, write "none".
- **Honest next action** is the smallest useful step for someone at this stage. It is
  often smaller than a purchase.

**If proof is missing, it becomes a limitation or a labelled example. It never becomes an
invented statistic, testimonial, benchmark, credential, or first-hand experience.** State
what is not known, or illustrate with an example clearly marked as an example.

The message brief **complements the SEO content brief; it does not replace it.** The SEO
brief still owns search intent, the winning outline, the keyword plan, the internal link
map, the image plan, and the CTA plan. The message brief adds the reader-level reasoning
that makes those decisions concrete. When `SKILL.md` requires the brief's minimum contents
table to carry a message and conversion plan, this section is what that row is asking for.

## 3. Framework selection

Frameworks are local tools for a section, not a page template. Choose one per writing
task, record why, and move on.

**AIDA (Attention, Interest, Desire, Action)**
Use for product-led content, conversion sections, CTAs, and any article where the reader
should take a concrete next step. For a listicle, keep the listicle as the outer structure
and apply AIDA inside the opening, each item, and the closing CTA.
Do not use it to turn a neutral tutorial into a sales letter.

**PAS (Problem, Agitate, Solution)**
Use for pain-led sales emails, ads, or genuinely urgent problem-solving copy, where the
reader already feels the problem and needs a reason to act now.
Do not use it to dramatize a neutral tutorial. Manufactured anxiety in an explanatory
article reads as manipulation and costs trust.

**SCQA (Situation, Complication, Question, Answer)**
Use for business explanations and professional arguments: proposals, reports, and
educational pieces where the reader needs the reasoning, not just the conclusion.

**PEEL / TEEL (Point, Evidence, Explanation, Link)**
Use for evidence-heavy or analytical sections: a claim, the support for it, why the
support matters, and how it connects to the next point.

Selection sequence:

1. Identify the reader's desired action from the message brief.
2. Choose the outer page format from the SERP and the brief. That format is not optional.
3. Choose one framework for the opening, the practical section, or the CTA.
4. Record the choice and the reason in the draft notes or the brief.
5. Apply it locally.

**Keep the article's SERP-rewarded format as the outer structure. Apply a framework
locally rather than forcing every page into the same formula.** Do not apply AIDA to every
paragraph. Do not use PAS to manufacture urgency in a neutral tutorial. A framework that
fights the format the SERP rewards loses the page.

## 4. Audience-language research

Write in the words the audience already uses. Research beats guessing.

| Source | How to use it | Limits |
|---|---|---|
| SERP and People Also Ask | PAA questions show the phrasing and the sub-questions real searchers use. Use them to shape H2/H3 wording and to find the objections to answer. | PAA shows what is asked, not how many ask it. It is not volume data. |
| Search Console query data | When available, it is the strongest evidence of real wording: actual queries, impressions, and the long-tail phrasing that already reaches the site. Use it to choose between two phrasings. | It only shows queries with existing impressions. It is blind to a brand-new topic or vertical, so absence of data is not absence of demand. |
| Community language | Forums, Q&A sites, and community threads show how practitioners describe the problem, including the workarounds and the jargon they distrust. | A community is not the whole audience. Do not treat one loud thread as consensus. |
| Customer wording | Support tickets, chat logs, and sales conversations are the closest thing to the reader's own words. | Internal data: paraphrase, and do not quote a customer without permission. |
| Official documentation | Vendor docs and standards define the correct term for a mechanism. Use them to choose precise technical vocabulary. | Correct terminology and audience terminology are not always the same. Match the reader's level. |

Evidence limits to respect:

- Never present a handful of forum posts as a survey or a trend.
- Never attribute a quote to a customer unless it is genuine and approved.
- Never state that "most users" or "many businesses" do something without a source that
  actually measured it.
- Wording taken from real queries is used naturally. Do not stack raw query strings into
  sentences to force exact-match phrasing, and do not copy a customer's or forum author's
  text in a way that presents their words as your own finding.

## 5. Headline and lead checks

**Headline**

- Natural: it reads like a sentence a person would say.
- Specific: it names the subject and the scope, not a vague promise.
- Accurate: the article delivers what the headline implies. No bait.
- Clear about the reader's benefit or use case.
- Do not force exact-match wording. Put the exact-match keyword in the focus-keyword field
  when that is useful, and keep the headline readable.
- Follow the repo rule on title length: the SERP title tag comes from the CMS post title,
  the site suffix is appended automatically, so keep the post title short (about 42
  characters).
- Do not prefix the headline with editorial labels such as `Ringkasan:`, `Kesimpulan:`, or
  `Daftar:`.

**Lead**

- **Answer-first when the SERP calls for it.** If a featured snippet, an AI Overview, or a
  PAA block is present, the opening should answer the question directly in the first
  paragraph, before any setup.
- Then give the reader a concrete reason to continue: the specific thing they will be able
  to do, decide, or avoid by the end.
- Avoid vague drama and unsupported promises. "This changes everything" and "the secret
  nobody tells you" are neither specific nor defensible.
- Never open with an unsupported claim, a statistic with no source, or a promise the body
  does not keep.

## 6. Body-copy checks

- **Feature to benefit.** Translate each important feature into what it enables for the
  reader. The mechanism is worth one sentence; the consequence is what they act on. Do not
  claim an outcome that has not been tested.
- **Concrete examples.** Show a copyable example or a process where possible: the actual
  command, the actual field, the actual sequence of steps. A vague example is worse than a
  short one.
- **Active voice.** Prefer the actor doing the thing. Passive constructions hide who is
  responsible and read as institutional.
- **One-reader voice.** Write to one person. "Kamu" or "Anda" consistently, not a shift
  between them mid-article, and not "users" when you mean the reader.
- **Skimmability.** Short paragraphs, descriptive headings, and lists where the content is
  genuinely a list. A reader scanning only the headings should still get the argument.
- **Standalone answers.** Every important answer must stand on its own, because AI
  Overviews and featured snippets lift fragments, not whole articles. Each substantive H2
  and H3 is followed by at least 80 words of useful prose before the next heading. The
  opening lines of a section should answer that section's question, include the relevant
  keyword naturally, and say what the reader will learn.
- **Objection handling.** Answer the real objection near the decision point where it
  arises, not in a defensive block at the end. If the reader is comparing options, handle
  the comparison there. If the reader worries about migration risk, handle it in the
  migration section.
- **No fixed keyword density.** Do not optimize to fixed keyword density or a word-count
  target. Prioritize complete intent coverage and natural language. Word-count targets in
  a brief are a planning aid, not a writing goal.

## 7. Micro-AIDA section pattern

For action-oriented sections, apply this inside the section while preserving the article's
primary format:

```markdown
1. Attention: state the section's practical question or decision.
2. Interest: explain the relevant mechanism or context.
3. Desire: show the reader's concrete benefit with an example or verified evidence.
4. Action: give the next step only when it naturally follows.
```

An informational section may end after Desire when no action is appropriate. Forcing an
Action step into a purely explanatory section is how a tutorial starts to read as an ad.

This pattern does not replace the article's format. A listicle stays a listicle, a
comparison stays a comparison. Apply the pattern inside an item or a section; do not
restructure the whole page around it.

## 8. CTA checks

- **Name the action and the honest result or reason.** "Konsultasikan kebutuhan kamu" is
  weaker than naming what happens next and what the reader gets from it.
- **Use the smallest next step that fits the reader's readiness.** Someone still
  researching does not need a purchase button. The honest next action from the message
  brief is usually the right CTA for an informational article.
- **Placement.** The CTA belongs where the reader's intent naturally peaks: end of the
  practical section, and again after the conclusion. Follow the CTA plan in the brief.
- **Relevance.** The CTA must match the article's topic and the reader's stage. A hosting
  CTA in an article about writing CSS is noise.
- **Urgency requires a real deadline or constraint.** If there is no genuine deadline,
  limited capacity, or expiring condition, omit urgency entirely. Never invent scarcity,
  countdowns, or "limited slots", and never invent social proof such as customer counts or
  testimonials that do not exist.

## 9. Proof and trust safeguards

Every supporting statement is one of four kinds. Know which one you are writing.

| Kind | What it is | How to write it |
|---|---|---|
| **Evidence** | A first-party test, your own screenshot, official documentation, a measured result with a stated date. | State it as fact, and cite where it came from. |
| **Logical benefit** | A consequence you can explain from a mechanism you have described. | State it as a benefit, tied to the reason: because X works this way, Y follows. |
| **Example** | An illustration of a plausible case, not something measured. | Label it as an example or a scenario. Never let an example read as a measured result. |
| **Claim** | An assertion with no support. | Cut it, or downgrade it to a labelled example or a stated limitation. |

Rules:

- **Never invent** statistics, testimonials, urgency, outcomes, screenshots, credentials, or
  first-hand experience. If a test was not run, do not publish provisional results as if it
  had been.
- **Never promise a ranking or a performance result.** No article copy, brief, or CTA may
  imply a specific traffic, ranking, or revenue outcome.
- **Official sources** for technical claims, with the version or date where it matters.
- **First-party evidence must be genuine.** A screenshot of your own test is E-E-A-T; a
  screenshot of someone else's result presented as your own is not.
- **Stale claims** get a date or get removed. Prices, interfaces, and version-specific steps
  change.

## 10. Final self-review checklist and failure conditions

Run this before the draft is considered final. Every answer must be yes.

**Message**

- [ ] Is there a message brief, and does each line name something specific?
- [ ] Could a reader state the article's main point after reading only the lead?

**Audience language**

- [ ] Does the copy use the audience's actual wording rather than internal jargon?
- [ ] Is any claim about what the audience does or wants backed by a real source?

**Headline and lead**

- [ ] Is the headline natural, specific, and accurate to the body?
- [ ] Does the lead answer first where the SERP requires it, and give a concrete reason to
      continue?
- [ ] Is the post title within the repo's length guidance?

**Benefit clarity**

- [ ] Is each important feature translated into what it enables for the reader?
- [ ] Is there at least one copyable example or concrete process?

**Proof**

- [ ] Is every supporting statement classifiable as evidence, logical benefit, example, or
      claim?
- [ ] Is anything unverified labelled as an example or a limitation rather than asserted?
- [ ] Does any sentence promise a ranking, traffic, or revenue result? If so, remove it.

**Objections**

- [ ] Is the strongest objection answered, near the point where it arises?

**CTA**

- [ ] Does the CTA name the action and the honest result?
- [ ] Is it the smallest useful next step for this reader's stage?
- [ ] Is the urgency real, or was it removed?

**Skimmability and structure**

- [ ] Does every substantive H2 and H3 have at least 80 words of useful prose after it?
- [ ] Is the article's primary format preserved, with frameworks applied locally?
- [ ] One-reader voice, active voice, no editorial label prefixes on headings?

**Trust**

- [ ] No invented statistics, testimonials, credentials, or experience?
- [ ] No em dash (`—`) in the prose? Run `python3 scripts/strip_em_dash.py --apply <file>`
      and confirm clean rather than trusting a first read.

**Failure conditions. Any one of these blocks the draft from reaching the CMS:**

- A message that cannot be stated in one sentence.
- A headline the body does not deliver.
- A statistic, testimonial, urgency signal, or first-hand experience that is not real.
- A promise of ranking, traffic, or revenue results.
- A CTA that does not name an action or that misrepresents what happens next.
- A substantive heading followed by fewer than 80 words of useful prose.
- An em dash left in the prose.
- Proof that does not exist, presented as if it does.
