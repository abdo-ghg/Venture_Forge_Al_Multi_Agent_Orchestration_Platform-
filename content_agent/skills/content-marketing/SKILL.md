---
name: content-marketing
description: Create strategy-aligned marketing content plans, campaigns, content calendars, social posts, ad copy, email copy, and landing-page copy. Use when planning, creating, or reviewing marketing content.
metadata:
  include_tools: read_strategy_brief read_brand_brief read_marketing_brief validate_marketing_content save_markdown_file web_search save_content_calendar_to_sheets seo_keyword_research schedule_social_post
---

# Content Marketing Skill

## Purpose

Create accurate, useful marketing plans and channel-ready content. Treat `strategy-brief.md` as the primary source of truth. Use the brand and marketing briefs when their information is relevant to the requested work.

## When to use

Use this skill when the user asks for:
- A content plan or campaign idea
- A content calendar
- Social media posts or captions
- Ad copy, email copy, or landing-page copy
- Competitor or trend research for marketing
- SEO keyword research or content optimization
- A review of marketing content against the strategy or KPIs

## Required workflow

1. Read `strategy-brief.md` using `read_strategy_brief` before creating strategy-dependent content.
2. Read `brand-brief.md` and `marketing-brief.md` when the task requires brand identity, product, audience, offer, campaign, or marketing-specific details. Do not assume their contents.
3. Extract the relevant audience, objective, offer/product facts, content pillars, channels, tone of voice, constraints, and KPIs.
4. Identify missing or contradictory information. State important gaps and ask for clarification when they prevent reliable work.
5. Do not invent product features, prices, guarantees, statistics, testimonials, customer results, or claims.
6. Match each recommendation to an objective, audience segment, content pillar, channel, and relevant KPI.
7. Draft the requested deliverable in a clear, usable format.
8. Run `validate_marketing_content` on the draft when appropriate, then fix any issues it identifies.
9. If the user asks for a file, save the final Markdown using `save_markdown_file` with a descriptive `.md` filename.
10. Report what was produced and, when a file was saved, give its filename.

## Minimum content-plan fields

When creating a content plan or calendar, include:
- Date or publishing period, if requested or known
- Objective
- Audience or audience segment
- Content pillar
- Channel and format
- Topic or hook
- Key message
- CTA
- Relevant KPI
- Assumptions or missing inputs

Do not invent dates, posting frequency, or campaign duration. If the user has not specified them and they materially affect the plan, ask or state a clear assumption.

## Tool usage

### `read_strategy_brief`
Use before creating strategy-dependent marketing content. Treat its contents as the main strategic reference.

### `read_brand_brief` and `read_marketing_brief`
Use when brand identity, product details, audience information, campaign requirements, or marketing constraints are needed. If a brief conflicts with the strategy brief, report the conflict rather than silently choosing or inventing a resolution.

### `web_search`
Use when the user requests competitor research, current trends, market examples, or up-to-date external information. Separate sourced facts from interpretation. Include source links or citations in the deliverable when the search tool provides them. Do not present an old trend as current without checking its date.

### `seo_keyword_research`
Use for keyword discovery, search-intent analysis, keyword prioritization, or SEO content planning. Explain the limits of the returned metrics and do not promise rankings or traffic outcomes.

### `save_content_calendar_to_sheets`
Use only when the user asks to save or export a content calendar to Google Sheets, or explicitly approves that destination. Validate the calendar structure before saving.

### `schedule_social_post`
Use only when the user explicitly requests scheduling. Before calling it, show the final post text, destination account/channel, and scheduled date/time, then obtain explicit user approval for the actual scheduling action. Do not claim a post was scheduled unless the tool confirms success.

### `validate_marketing_content`
Use to review drafts for missing elements, strategy alignment, and unsupported-claim warnings. Treat its output as a review aid, not proof that every claim is true.

### `save_markdown_file`
Use when the user requests a downloadable or saved Markdown deliverable. Save outputs in the project's designated output directory. Never overwrite source briefs.

## Quality rules

- Treat `strategy-brief.md` as the primary strategic reference.
- Preserve the brand's specified tone of voice.
- Never fabricate product facts, proof points, testimonials, or marketing claims.
- Describe KPIs as targets or measurement criteria, not guaranteed outcomes.
- Distinguish verified facts, assumptions, and recommendations.
- Avoid generic recommendations. Explain why each recommendation fits the audience, objective, and strategy.
- Keep source briefs read-only. Write deliverables only to the designated output location.
- If the strategy brief cannot be read, do not create strategy-dependent content. Explain the issue and ask the user to provide or fix the file.
