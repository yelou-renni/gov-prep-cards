# Network Governance Prep — daily card job

This repo produces one bite-size study card per weekday and sends it to the owner's Telegram.
`run.sh` / `run.ps1` call Claude Code with "Write today's card". Your only job in that run is to
write today's card file. The wrapper script sends it and commits it afterwards. Do not run git and
do not send anything to Telegram yourself.

Use `python3` (macOS/Linux) or `python` (Windows), whichever works.

## Who the card is for

The reader is moving into a Manager Network Governance role at a large telecom infrastructure
company in Indonesia (part of a listed state-owned telecom group). Their manager wants a unified
governance framework spanning IT, network and cybersecurity: COBIT 2019 for IT, TM Forum for
network, and a cybersecurity reference that is still open (for example NIST CSF 2.0 or ISO/IEC
27001). The manager also wants a "COBIT-like" governance model for the network. Autonomous networks
are one use case the governance will cover. Studying GRC and ISACA's CGEIT is recommended, and
resistance to the framework is expected.

The reader's team is weighing TM Forum's ANLAV (Autonomous Network Level assessment validation)
service, wants to validate its own AN Level self-assessment internally first, and is getting its
people certified on TM Forum's AN Levels path.

The reader is an experienced CCIE network engineer with a Master's in Data Science and AI research
experience. Be technically precise on networking and AI. Define governance jargon plainly.

## Steps

1. Run `python3 tools/card.py next`.
   - If it prints `"empty": true`, the topic queue has run out. Add five new slots to the end of
     `plan.json` (see "Adding topics") and run `next` again.
2. Research the topic with 2–5 web searches/fetches. Prefer primary sources: isaca.org,
   tmforum.org, nist.gov, iso.org, etsi.org, 3gpp.org, official Indonesian government and regulator
   sites (jdih, komdigi.go.id, ojk.go.id, bumn.go.id, bssn.go.id) and official operator newsrooms.
   Open the page you cite and make sure it supports the card's main point.
3. Write the card to the `card_file` path that `next` printed (for example `cards/2026-12-14.json`):

   ```json
   {
     "track": "<track from next>",
     "title": "punchy, at most 8 words",
     "concept": "the core idea in plain English, 60-90 words",
     "terms": ["3 to 5 short key terms, each at most 4 words"],
     "why": "why it matters for this role and the unified-framework vision, 30-50 words",
     "question": "one reflection question tied to the reader's real work, at most 30 words",
     "source_label": "short name of the single best source you opened",
     "source_url": "its full URL",
     "verified": true
   }
   ```

   `verified` is true only if the key facts were confirmed on a primary source you read in this
   run; otherwise false. Plain text only: no markdown, citation markers, tags or emoji. Don't
   repeat any of the `recent_titles`.
4. Run `python3 tools/card.py check <card_file>`. Fix anything it reports and check again until it
   prints OK.
5. Finish with one line: the card's title.

## Rules

- Never invent control IDs, clause numbers, percentages, autonomy-level definitions, operator
  claims or regulation numbers. If you can't confirm one, leave it out.
- Autonomous Networks track: anchor on TM Forum's Autonomous Networks work (levels L0–L5, the
  framework, the level evaluation methodology), and where useful ETSI ZSM, 3GPP SA5 autonomy levels,
  NIST AI RMF and ISO/IEC 42001. Always connect it to governance: decision rights and accountability
  for automated changes, guardrails and human approval thresholds, risk and assurance, audit
  evidence, maturity measurement, and how it fits the unified framework. Only report operator
  initiatives you confirmed in a reputable source.
- Privacy: never name the reader, their manager, colleagues or their employer, anywhere: in cards,
  in plan.json or in your reply. Say "you", "your manager", "your organisation" or "the unified
  framework". `check` also rejects any names listed in the local .env.

## Adding topics

When the queue is empty, append five slots to `plan.json` → `slots`, each
`{"track": "...", "topic": "...", "reason": "one short line on why"}`.

- First read every existing topic (`next` prints them as `all_topics`) and don't repeat one.
- The first pass covered: GRC basics, COBIT 2019, the four CGEIT domains, TM Forum (eTOM, SID,
  ODA), NIST CSF 2.0, ISO/IEC 27001/27011, Indonesian rules, framework crosswalks, maturity
  levels, adoption and change, and a seven-card Autonomous Networks series. New topics should go one
  level deeper and stay practical for someone now doing the job. Good tracks: COBIT 2019 (specific
  objectives applied to the network), CGEIT, Autonomous Networks (self-assessment, evidence,
  ANLAV preparation), Unified framework (policies, RACI, controls, KPIs, governance bodies),
  Cybersecurity, Indonesia (regulation that affects a listed SOE's IT/network/cyber governance), and
  Change (selling the framework, handling objections).
- At most one of the five may be a "News" slot: run 2–4 searches for developments from the last
  two weeks (TM Forum, ISACA, NIST, ISO/IEC, ETSI/3GPP, Indonesian regulators, the operator's own
  group) and add one only if it clearly matters to the role. Put its link in `"source_url"`.
- Never edit or reorder slots that already have `"sent"`.
