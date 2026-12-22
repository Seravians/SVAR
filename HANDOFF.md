# Laut-Bercerita: handoff

Written 25 November 2026 from:
- the project files;
- every local Claude Code transcript for this project (19 Oct–9 Nov 2026);
- the session summaries in `~/.claude/session-data/`;
- the project memory.

**[CLAUDE.md](CLAUDE.md) (workflow and rules), [PROGRESS.md](PROGRESS.md) (latest entry at the top) and [ROADMAP.md](ROADMAP.md) are the source of truth. Where this file and they disagree, they win.**

The other projects in this repo have their own handoffs: [Prompt-Engineering](../Prompt-Engineering/HANDOFF.md) and [Triboelectric](../Triboelectric/HANDOFF.md).

---

## 1. Urgent items

1. **16 days without a session** (the last ran 9 Nov).
   - The timer kept the one archive that cannot be backfilled (PHEI) complete.
   - Everything else has stalled:
     - news reviews and the ledger;
     - GDELT, FIRMS and DJPPR;
     - the MSCI November Index Review event update;
     - the competition check.
2. **The WYE Essay Prize deadline (17 Dec, 22 days away) is waiting for your decision.** It entered the ≤30-day window on 17 Nov.
3. **Git: the 6–9 Nov work is staged but not committed.**
   - The staging area also holds a file you said to leave out (section 2).
   - The repo has **no remote**, so this laptop holds the only copy of everything, the commit history included.

---

## 2. Repo state

**Path and history:**
- This folder sits in the git repo `/home/fata/Documents/Publications`.
- Branch: `master`, the only branch. No remote, no stash.
- The last commit of this project is `9f4254a` (6 Nov). The repo's last commit is `c2dc0b4` (20 Nov, Prompt-Engineering).

**Verified today (25 Nov):**

| Check | Result |
|---|---|
| Tests (`PYTHONPATH=src .venv/bin/python -m pytest -q tests`) | **146 passed** |
| `laut-markets.timer` | enabled; next run 25 Nov 20:00; PHEI valuations archived for every weekday 5–24 Nov; no `[GAGAL]`/`[BASI]` since 8 Nov |
| API keys (FIRMS, Exa) | not in any repo file, staged file or commit. They appear only in old transcripts. FIRMS is in the gitignored `.env`, Exa in `~/.claude.json` |

**Working tree:**

| State | What |
|---|---|
| **Staged, not committed** | **The 6–9 Nov work:**<br>• code: `src/laut/equity.py` (new), `build.py`, `markets.py`<br>• tests: `tests/test_equity.py` (new), `test_markets.py`<br>• docs: `CLAUDE.md`, `PROGRESS.md`, `ROADMAP.md`, `docs/data.md`, `docs/metode-fase3.md`<br>• research: `research/2026-11-08-tinjauan-berita.md` (new), `fakta-ledger.md` (F353–F376), `kompetisi-venue.md`<br>• 35 data files, through the PHEI page of 13 Nov<br>**Also staged:** `term_of_use_register.pdf`, and all 20 files of the Triboelectric project |
| Modified after staging | 5 market files (`bi_jisdor.csv`, `phei_igsyc.csv`, `phei_series.csv`, `yahoo_ihsg.csv`, `phei_html/2026-11-13.html.gz`). The timer keeps writing them. |
| Untracked | PHEI pages for 16–24 Nov (7 files) |

**Before the next commit:**
- **Why the staging area looks like this.**
  - The 9 Nov session prepared a commit, but a cost hook paused it at about US$128, and the commit was never made.
  - Everything was staged later, between 13 Nov evening and 16 Nov: the 13 Nov PHEI page is staged and the 16 Nov page is not.
  - No Claude session ran in that window, so it was probably done by hand (e.g. VS Code's "Stage All").
- **`term_of_use_register.pdf`:** you said on 25 Oct to leave it out, and the 9 Nov plan excluded it. Unstage it with `git restore --staged Laut-Bercerita/term_of_use_register.pdf`.
- **Triboelectric:** its files share the staging area. The 9 Nov plan kept them out of this project's commit.
- **Commit style used so far:**
  - prefix `Laut-Bercerita:`;
  - a long Indonesian summary;
  - ends with the Co-Authored-By line.
  - Commit only when you ask.

---

## 3. The project: Indonesia's 2026 crisis on an SVAR base

**What it is.**
- Code, a dashboard and an English paper modelling Indonesia's 2026 crisis:
  - the threat of an MSCI downgrade to "standalone market";
  - foreign outflows and pressure on the rupiah;
  - debt interest;
  - forest and land fires (karhutla).
- It extends the SVAR dissertation of Rahadian Zulfadin (La Trobe, 2015), your father.

**Decided on 30 Oct.**
- You are the **sole author**. Your father goes in the acknowledgements, at his request; he is not doing research.
- The paper is submitted only **after MSCI's final decision** (due by 30 Jun 2027) and its [0,+20] event window, so **≥ Aug 2027**. By then you will be a first-year undergraduate.
- Venues are tracked in `research/kompetisi-venue.md`: ISEI 2027 CfP (≈15 Aug), LPS 2027, BMEB/JKE journals.

### Done

| Phase | Status | Key results |
|---|---|---|
| 0 Foundation | ✅ 19–21 Oct | Dissertation read in full (`docs/spesifikasi-disertasi.md`, `docs/kerangka-teori.md`) |
| 1 Data pipeline | ✅ | 10 Chapter 4 series to 2026Q2 (`laut.sources`, `laut.build` → `ch4_levels.csv`).<br>Daily archives:<br>• `laut.markets`: IHSG from Yahoo, JISDOR from BI, IGSYC yields from PHEI<br>• `laut.djppr`: daily SBN ownership, 2014 onward<br>• `laut.gdelt`: news events<br>• `laut.firms`: fire hotspots, 2000 onward<br>• `laut.sbn_benchmark`: DJPPR benchmark yields, 2007 onward |
| 2 Replication | ✅ 23 Oct | Rupiah variant: 91% of the Appendix 4.1 coefficients within 2 SE.<br>IRFs with bootstrap bands; 5 identification schemes; DUMCOMM puzzle resolved.<br>Baseline `svar.baseline_2026()`: world GDP volume + Hamilton filter with COVID gap 2020Q1–Q4 + `IRATE_ADJ` + 2015Q4 inflation level shift, sample 2003Q2–2026Q2.<br>**Left:** the absorption-vintage test. It needs BPS base-2000 data from you. |
| 3 Crisis extension | ▶ in progress | Stability and break tests (24 Oct); COVID gap (25 Oct); inflation equation (26 Oct).<br>Global risk premium VIX/BAA (27 Oct) and energy channel (28 Oct): baseline unchanged.<br>MSCI event study, stage 1 (28 Oct) and stage 2 for the rupiah (29 Oct).<br>Indonesia premium, SUN−UST spread: data 30 Oct–1 Nov, estimated 2 Nov; **the a priori rule failed**, so the baseline is unchanged.<br>**Equity-premium channel:** a priori design 4 Nov; data done 9 Nov (`laut.equity`, `EQ_REL`, `EQ_REL_XT`). |
| 4–6 | not started | Scenarios Jan–Feb 2027; dashboard Mar 2027; paper draft by ≈30 Jun 2027 |

**Operations built:**
- `laut.markets` exits 1 on `[GAGAL]`/`[BASI]`.
- A systemd user timer (`deploy/systemd/`) runs it Mon–Fri 20:00 and Tue–Sat 07:00 WIB, with 4 retries and one desktop alert.
- FIRMS switched from S-NPP to NOAA-20 after NOAA retired S-NPP on 2 Nov (calibration ratio 1.003).
- Yahoo `IDR=X` was dropped (broken; JISDOR is the exchange rate).
- Two silent DJPPR failures were fixed (3–4 Nov).
- News reviews run 19 Oct–8 Nov (`research/`). The fact ledger runs to **F376**. A competition tracker has run since 30 Oct.

### Open: catch-up since 9 Nov

The last review is `research/2026-11-08-tinjauan-berita.md`.

| Item | State | Action |
|---|---|---|
| News review 9–25 Nov | missing | Notable events: MSCI November Index Review (announced 12 Nov WIB, effective 1 Dec); SUN auction 10 Nov (new FR0113); RDG BI 17–18 Nov; APBN KiTa October; the promised free ISPA treatment. Ledger from F377. |
| `laut.markets` / PHEI | ✅ complete to 24 Nov | Sanity-check a few values against outside numbers; exit status alone has missed failures before |
| `laut.gdelt` | data to 7 Nov | Run it; gaps can be backfilled |
| `laut.firms` | NRT to 7 Nov | Run it; check `-m laut.firms status` first |
| `laut.djppr` | to 4 Nov | Run it. Early-month check: is last month's file still listed? |
| `laut.sbn_benchmark` | to 30 Oct (as of 9 Nov) | Run it |
| `laut.event` | Event `2026-11-11` is in `EVENTS`, but the announcement isn't in its notes | Update the description, then run `laut.event`. The October [0,+20] window (≈13 Nov) is now complete. |
| Competitions | WYE Essay Prize **17 Dec** is ≤30 days away; Harvard Economics Essay (5 Jan 2027) enters the window on 6 Dec | Your decision. Any entry must be a separate, new essay, not part of the paper (exclusivity rules). Never register or pay without your approval. |

### Open: development (next task first)

1. **Estimate the equity-premium channel: `svar.equity_runs`.**
   - Follow the a priori design in `docs/metode-fase3.md` (the 2026-11-04 block) **without changing it**:
     - orderings (a) IRATE → q → REER and (c) q last;
     - sensitivity (b), with no KOSPI/TAIEX;
     - three detrending methods (`STAB_TRENDS`).
   - Decision rule: q explains ≥ ¼ of the REER historical-decomposition error over 2024Q1–2026Q2. An explosive variant fails.
   - Also check the modulus and the validity of the 2026Q1 q innovation. Test (a) against (c).
   - Seen before estimation: q fell −28.7 → −46.5 → −84.1 (2025Q4 → 2026Q2). Part of the fall is KOSPI/TAIEX rising.
2. **(Small)** Find out why `nm-online` let the first post-boot run start without a network on 8 Nov. For example, drop `-q` from the unit's `ExecStartPre` and read its log.
3. **ROADMAP backlog with no prerequisites:**
   - Table 4.6 under full FIML;
   - a cleaner premium measure (10 y − 1 y spread, or residuals against expected BI rate; needs a new a priori design);
   - parsimonious PDB equation or BVAR;
   - Chapter 5 structured VAR (IV);
   - fiscal block (interest/revenue, r − g, stochastic DSA);
   - the fire shock's specification in the model, including the Terra correction or the S-NPP→NOAA-20 splice, and ENSO/IOD;
   - SBN maturity calendar;
   - daily foreign net buying from BEI;
   - Kilian bias-corrected bands; Wu–Xia shadow rate; Andrews sup-F.
4. **Ledger checks still open:**
   - F072 (burned area);
   - F107 (Kemenhut hotspot definition);
   - F105/F106 (primary sources);
   - SRBI outstanding, F129 vs F146.

### Open: needs you (ROADMAP §G)

- **BPS base-2000 expenditure GDP**, to close Phase 2. Either:
  - register a free BPS WebAPI key and save it as `BPS_API_KEY` in `.env`; or
  - download dynamic table 1634 (2000–2011) by hand into `data/raw/bps_seri2000/`.
- Access to Catão & Pagan (2011) and Dungey & Pagan (2000, 2009).
- The Bloomberg article of 2 Oct (paywalled), for the verbatim quotes in F048/F049.
- Optional: a Copernicus CAMS account.
- Venue choice ≈ Jun 2027.

### Things that bite (from memory and PROGRESS)

- **A missed weekday loses that day's PHEI valuation for good.** The 4 Nov valuation is lost.
- **The timer has blind spots:**
  - it runs only while your user session is active (`Linger=no`);
  - a sleeping laptop that wakes after the PHEI page rolls over loses the day with no alert.
- **Exit status has lied before.** Three silent failures in two days (two DJPPR, one FIRMS) returned success. Check the archives against an outside number each session.
- **Naming a missed day.** When you name one ("Run 8/11 workflow"), the review file and the PROGRESS entry take that day's date.
- **Yahoo monthly bars** need `gmtoffset`, and Yahoo adds a second "live" bar for the current month.
- **Hooks:**
  - GateGuard asks for stated facts before the first Bash call and the first edit of each file;
  - a cost hook pauses at about US$128–130 per session. That hook is what stopped the 9 Nov commit.
- **Integrity rules (CLAUDE.md):**
  - every number needs a ledger ID or an official source;
  - always state the data period;
  - keep facts, estimates and opinion apart;
  - claims marked `X` never go in the paper;
  - verify your claims before they enter the ledger. Two were wrong on 19 Oct: "foreign volunteers expelled", and `Satelit.jpeg`, which is NASA AIRS imagery from 2015.
  - The paper stays neutral and data-driven.
- **Language:** working documents in Indonesian; the paper in English.

---

## 4. Past sessions

**Where the transcripts are:** `~/.claude/projects/-home-fata-Documents-Publications/`. The sessions were started from the repo root or from this folder. The `~/.claude/session-data/*.tmp` summaries hold little beyond the first prompt.

Dates are WIB; the ID is the start of the transcript's file name.

| Date | ID | What happened |
|---|---|---|
| 19–20 Oct | 0026fe1f | Project start; Phases 0/1; GDELT archive; DJPPR list |
| 20 Oct | d7bb9ec3, 247d91ff | DJPPR 2014–2025 Excel; `laut.markets`; claims checked (Suahasil/Bloomberg, Shanmugam) |
| 21 Oct | 24a1be7d, 51a2500d | Dissertation read in full; JISDOR; roadmap and checklist |
| 22 Oct | 5a2d6c63, df00aa43 | FIRMS key and `laut.firms`; karhutla analysis; daily run |
| 23 Oct | 058413f1, b91a8bed | Phase 2 replication; Exa MCP; Phase 2 leftovers |
| 24–28 Oct | 8ee7b79d … 2ab79d73 | Stability, COVID gap, inflation, VIX, energy, event study stage 1, daily reviews |
| 29–30 Oct | c46fb9b4, ac01df29, 379eb861 | Event study stage 2; competition tracker; submission-timing decision; premium data stage 1 |
| 1–4 Nov | 6076ce71, caf58988, 1b683769, e49ae561 | Premium data stage 2 and estimation (failed); **equity channel chosen**; DJPPR fixes; equity design |
| 5–6 Nov | 61cb62df, fe462455 | FIRMS → NOAA-20; exit status and systemd timer; Yahoo `IDR=X` dropped |
| 9 Nov | d1a18ad4 | 8 Nov workflow; equity data; **commit not made** (cost hook) |
| 11 Nov | 985aa3b8 | No project work; only a `/model` switch |

**Not searchable from here:** claude.ai web chats.

---

## 5. What this handoff did not do

- **No data was changed.** No archiver, news review or estimate was run. The timer will run on its own at 20:00 tonight.
- **No reading against outside sources.** Nothing was checked against outside sources beyond what the logs already record.
- **What was read in full, and what wasn't.**
  - Read in full: `CLAUDE.md` and `ROADMAP.md`.
  - Read in part: `PROGRESS.md`, which is 100 KB. The latest entries were read, and the older history was taken from ROADMAP.
