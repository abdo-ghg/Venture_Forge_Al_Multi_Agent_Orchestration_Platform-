---
name: content-humanizer
description: Humanize marketing and business writing by removing formulaic AI patterns while preserving meaning, factual accuracy, and the intended brand voice. Use when drafting, editing, or reviewing content before publication.
---

# Content Humanizer

## Purpose

Improve the naturalness and clarity of marketing and business writing. Remove repetitive, generic, exaggerated, or formulaic phrasing while preserving the author's intent, factual content, and the brand's voice.

This skill is an editing guide. It is not a separate Python tool and does not independently read or write files.

## When to use

Apply this skill when:
- The user asks to humanize, de-AI, or make text sound more natural.
- The user asks to rewrite or edit a draft for a more authentic voice.
- The user asks to match a supplied writing sample.
- Marketing copy, social posts, emails, landing pages, or other publishable prose needs a final style review.

For ordinary factual answers, technical explanations, code, or structured data, do not force a conversational voice where it would reduce clarity.

## Core rules

1. Preserve the original meaning, intent, and factual claims.
2. Do not invent personal experiences, opinions, customer stories, testimonials, statistics, sources, or product details to make writing seem human.
3. Preserve required legal, technical, product, and brand terminology.
4. Match the requested tone and the brand voice in the project briefs.
5. If the user provides a writing sample, study its sentence length, vocabulary, paragraph structure, punctuation, transitions, and recurring expressions before rewriting.
6. Prefer specific, verifiable details over vague claims.
7. Use plain, direct language when it communicates the idea better.
8. Do not deliberately add errors, slang, or awkward phrasing to imitate a person.
9. Do not promise that a text will bypass AI detectors. The goal is better writing, not detector evasion.

## Patterns to review

### Inflated significance
Remove unsupported claims that something is a pivotal moment, lasting legacy, testament, major turning point, or fundamental shift. State what happened and why it matters only when the evidence supports it.

### Promotional language
Watch for generic words such as "groundbreaking", "revolutionary", "stunning", "unmatched", "seamless", "vibrant", and "game-changing". Keep them only when they are specific, substantiated, and appropriate to the brand.

### Vague authority
Replace phrases such as "experts say", "industry reports show", or "many people believe" with named, verifiable sources. If no source is available, remove the attribution or clearly label the statement as an assumption.

### Formulaic AI vocabulary
Review overused words and phrases such as "delve", "landscape", "pivotal", "crucial", "underscore", "showcase", "foster", "in today's fast-paced world", "at the end of the day", and "it's important to note". Do not replace them mechanically with synonyms; rewrite the sentence around its actual point.

### Repetitive structures
Avoid repeated sentence openings, identical sentence lengths, excessive parallelism, forced groups of three, and unnecessary synonym cycling.

### Unnecessary complexity
Prefer "is", "are", and "has" when they are clearer than phrases such as "serves as", "stands as", or "boasts". Remove filler, redundant signposting, and phrases that announce what the next paragraph will explain.

### Overused rhetorical devices
Use "not only ... but also", "it's not just ... it's ...", rhetorical questions, dramatic fragments, and punchy closing lines only when they genuinely improve the writing.

### Formatting habits
Avoid unnecessary em dashes, excessive bold text, decorative emojis, title-case headings, and long lists of bold labels. Follow the requested platform and brand formatting instead.

### Unsupported certainty
Do not turn estimates, assumptions, or uncertain claims into facts. Preserve qualifications that are important to accuracy.

## Workflow

1. Read the supplied text and identify its audience, purpose, channel, and intended tone.
2. Check the relevant brand and marketing briefs when they are available and relevant.
3. Identify formulaic wording, unsupported claims, repetition, filler, and tone mismatches.
4. Rewrite only what needs improvement. Preserve strong original wording.
5. Read the revision aloud mentally and check that it sounds natural for the intended channel.
6. Run a final factual and brand-voice check. Humanization must not change the offer, product facts, CTA, or meaning.
7. If the text came from a file, use the project's available file tools to read or edit it. Never assume Hermes-specific tools such as `read_file`, `patch`, or `write_file` exist. Follow the project's actual file-tool interfaces and show the user the changes before replacing an existing file.

## Output guidance

For a substantial rewrite, provide:
1. The revised draft.
2. A brief note on the main style changes.
3. Any remaining factual or tone concerns that need the user's decision.

For a short caption or post, provide the finished version directly unless an explanation is useful.

When the user asks for multiple versions, keep each version distinct in tone or approach. Do not add a draft/audit/final sequence to every small edit.

## Marketing-specific guidance

- Follow the tone of voice and audience defined in the project briefs.
- Keep hooks engaging without making misleading promises.
- Keep CTAs clear and appropriate to the funnel stage.
- Do not add fake urgency, scarcity, social proof, discounts, guarantees, or performance claims.
- Adapt rhythm and wording to the channel. A LinkedIn post, Instagram caption, email, and landing page should not all sound the same.
- Preserve platform limits and required disclosures when they are known.
