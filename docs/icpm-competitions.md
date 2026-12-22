# ICPM hackathon research (as of 2026-12-09)

Method note: web search + page fetches summarized by a small model. Items marked UNVERIFIED were not confirmed on a primary page.

## 1. ICPM hackathons by year

| Year | Hackathon? | Format | Source |
|---|---|---|---|
| 2023 (Rome, 23-27 Oct) | None found. The ICPM 2023 home page lists only the Process Discovery Contest and a PhD thesis award as competitions. | n/a | https://icpmconference.org/2023/ |
| 2024 (Lyngby/DTU, 14-18 Oct) | Yes, first one | 2 days, 16-17 Oct, at the conference | https://icpmconference.org/2024/industry-days/icpm-24-hackathon |
| 2025 (Montevideo, 20-24 Oct) | Yes | 4 weeks remote in Oct + pitch on site | https://icpmconference.org/2025/icpm-2025-hackathon/ |
| 2026 (Industry Days, Karlsruhe, 10-11 Mar 2026) | Yes, run by PI360 (non-profit), ABB data sponsor | Online 2 Feb - 11 Mar 2026, free | https://pretix.eu/PI360/icpm-2026-hack ; https://icpmconference.org/industry2026/ |
| 2027 (Rende, Italy, 8-12 Feb 2027) | Yes, planned | Remote sprint 1-31 Jan 2027, final pitches at Industry Day, Thu 11 Feb 2027 (key-dates page, checked 2026-12-09) | https://icpmconference.org/2027/icpm-2027-hackathon/ ; https://icpmconference.org/2027/icpm-2027-hackathon-call-for-challengeproposals/ |

### ICPM 2024 hackathon
- Duration: Wed 16 Oct to Thu 17 Oct 2024. Business questions and dataset released morning of 16 Oct. Team creation closed 6 Oct.
- Format: in-person and virtual teams, hybrid allowed, at least one member on site. Q&A with the challenge owner online. Free.
- Team size: no maximum stated; individuals allowed.
- Data: "free and open data provided by an industry partner"; the partner was not named on the page.
- Tasks: answer the challenge owner's business questions using the dataset.
- Deliverables: (1) video up to 5 min, public, by 06:59 on 17 Oct; (2) top-3 teams submit PDF slides via EasyChair "Industry Track: Hackathon" by 13:29; (3) ~20 min final pitch.
- Judging: evaluation committee picks 3 finalists. Winner by vote: challenge-owner rep (2 votes), academia (1), industry chairs (1), Industry Day participants (1). Criteria: comprehensiveness, effectiveness of solution, novelty, clarity of final presentation.
- Tech partners (free tool access): Apromore, ARIS (Software AG), Microsoft Power Automate (100MB log limit).
- Organizers: page does not name them (links to organizing committee).
- Winner: team "Process Pirates", prize 3,000 DKK. Members/approach not listed. https://icpmconference.org/2024/awards/

### ICPM 2025 hackathon
- Organizers: Industry Chairs Marlon Dumas (Tartu), Sander Leemans (RWTH Aachen), Laura Gonzalez (UdelaR). Data from Uruguay's Digital Government Agency AGESIC.
- Duration: four weeks in Oct 2025, remote-friendly. Team registration 23 Sep - 10 Oct. Deck deadline 19 Oct AoE. Pitches on Industry Day morning 22 Oct.
- Team size: individuals allowed, teams encouraged, no max. At least one member must attend ICPM in Montevideo to pitch. Free except that member's conference registration.
- Data: real anonymised, translated (English) event log of AGESIC online-procedure traceability, immigration processes to Uruguay over several years. Data link sent within 2 business days of registering. Use restricted to the team and the hackathon.
- Tasks: any tools/techniques; answer business questions on throughput, differences between process variants, bottlenecks, differences between offices; find extra insights.
- Deliverables: PDF deck max 10 slides (English); 3-5 min pitch.
- Judging criteria: (1) comprehensiveness in answering the business questions, (2) creativity in framing additional questions, (3) actionability / impact of insights and improvements, (4) novelty of techniques, (5) clarity/effectiveness of presentation. Jury: AGESIC reps, industry chairs, others.
- Prizes: none specified on the page.
- Winner: awards page (https://icpmconference.org/2025/awards/) lists "Hackathon Winner: RWTH Aachen University" with authors Christian Rennert, Jan Niklas van Detten, Cameron Pitsch, Humam Kourani, Istvan Koren, Gyeunggeun Doh, Aaron Kuesters, Ali Norouzifar, Christopher T. Schwanen. Note: the same page lists Axel Christfort, Yibin Xu, Tijs Slaats as the Process Discovery Contest winner ("Pyrrhus"), NOT the hackathon. The RWTH approach could not be found (no write-up located). Whether they used LLMs: UNKNOWN. Note Humam Kourani is the ProMoAI author, so LLM use is plausible but unconfirmed.

### ICPM 2026 hackathon
- PI360 (German non-profit) with ABB as data sponsor; online 2 Feb - 11 Mar 2026 (09:00-17:00 listed), leading to Industry Days in Karlsruhe 10-11 Mar. Business challenge + data from ABB, interaction with business reps. Free. Registration closed.
- Winner, judging, prizes: NOT FOUND.

### ICPM 2027 hackathon (the target)
- Official call for challenge PROVIDERS: opened 1 May 2026, proposals due 30 May, notification 15 Jun, dataset/brief finalised 30 Sep 2026, remote hackathon 1-31 Jan 2027, final pitches Feb 2027 at ICPM 2027 Industry Day. "Modeled on the ICPM 2025 Hackathon."
- Data format: XES, CSV or Parquet, minimum case id/activity/timestamp; English data dictionary + 1-3 page process context + 3-8 business questions. Data may not be redistributed beyond team/hackathon period.
- Industry chairs / contact: Asif Khaleel (Shell), Francesco Calimeri (Univ. Calabria), Paolo Ceravolo (Univ. Milan); ICPM-2027-industry@unical.it
- Participant call, published by mid-December 2026 at the same URL that used to hold the provider call (https://icpmconference.org/2027/icpm-2027-hackathon-call-for-challengeproposals/, checked 2026-12-23). It replaces the 1-31 Jan dates and the "expect the 2025 format" guesses in this file:
  - Challenge: sponsored by Celonis and its customer Munich Airport. Teams act as process intelligence consultants for the Munich Airport Operations Center and study the aircraft turnaround. The two aims are punctual departures and protected connections for passengers and their bags.
  - Data: synthetic, object-centric (aircraft, passenger and baggage events), modelled on Munich Airport operations, with documentation and business questions. It may be used only for the hackathon and only during the hackathon period, and must not be shared outside the team.
  - Dates (23:59 AoE): registration on EasyChair 15 Dec 2026 to 22 Jan 2027; kick-off and data release 4 Jan 2027; online Q&A with Celonis and Munich Airport 14 Jan; teaser video 31 Jan; six finalists announced 4 Feb; finalists' deck 9 Feb; grand finale 11 Feb at Industry Day in Rende.
  - Registration: https://easychair.org/conferences/?conf=icpm2027, new submission, select the ICPM 2027 Hackathon, title "Hackathon – [team name]", every member as an author, a few lines about the team as the abstract. Teams registered by 4 Jan get the data link that day; later teams get it within two business days.
  - Deliverables: a teaser video of at most 3 minutes (link added to the same EasyChair submission). Finalists only: a PDF deck of at most 10 slides in English and a live pitch of 15 to 20 minutes followed by jury questions.
  - Judging: how fully the business questions are answered, creativity in raising further questions, actionability and impact, novelty of techniques, clarity of presentation. The committee picks six finalists; the jury (with Celonis and Munich Airport) and an audience vote pick the winner.
  - Who and what: anyone, alone or in a team, free of charge. A finalist team needs at least one member registered for the conference (an Industry Days ticket is enough) and on site. Any tools or methods are allowed, including proprietary ones; AI is not mentioned by name.
- Industry Days programme (https://icpmconference.org/2027/industry-track/): Wed 10 Feb, 11:45 "Hackathon" slot. Thu 11 Feb, 13:30 "Hackathon final pitches and results", then 15:00 awards and closing.
- Conference registration (https://icpmconference.org/2027/registration/, via conferences.sparcly.ai). "Industry days only" (10–11 Feb, includes the social dinner) costs USD 445 early-bird until 10 Dec 2026, then USD 546. Full registration is USD 835 / 946. Student is USD 557 / 668. Refunds: 90% up to 30 days before the event, 50% up to 15 days before, then none.
- Action: register the team on EasyChair before 4 Jan 2027 so the data link arrives on kick-off day.

## 2. ICPM 2027
- 8th ICPM, Universita della Calabria, Rende, Italy, 8-12 Feb 2027 (https://icpmconference.org/2027/). One aggregator (PaperPilot) says 1-31 Jan 2027 TBD; that conflicts and appears wrong (maybe confusing with the hackathon month).
- Research paper deadlines: abstract 4 Sep 2026, paper 11 Sep, notification 4 Nov, camera-ready 25 Nov (https://icpmconference.org/2027/important-dates/).
- Menu: workshops, Industry Days, Hackathon, Demos, Doctoral Consortium, Best PhD, Process Discovery Contest. Workshops include ML4PM (https://ml4pm.di.unimi.it/) and GenAI4PM (https://www.genai4pm2027.info/).
- Also a PDC 2027 (below), which fits the same window.

## 3. Practice material

### Process Discovery Contest (PDC), 2016-2025, 2027
- Pages: https://www.tf-pm.org/competitions-awards/discovery-contest (note tfpm.compute.dtu.dk has a cert error); yearly: https://icpmconference.org/2025/process-discovery-contest/ , .../2024/process-discovery-contest , .../2027/process-discovery-contest/
- Data on 4TU.ResearchData: 2016 10.4121/14625912.v1; 2017 10.4121/14625948.v1; 2019 10.4121/14625996.v1; 2020 10.4121/14626020.v1; 2021 10.4121/16803232.v1; 2022 10.4121/21261402.v2; 2023 10.4121/afd6f608-469e-48f9-977d-875b45840d39.v1; 2024 10.4121/3cfcdbb7-c909-4f60-8bec-62c780598047.v1; 2025 10.4121/7212a73a-1eac-4a08-8c01-973dca020822.v1 (prefix https://doi.org/). No 2018 dataset listed.
- Task format (2025/2027): 288 training logs (1,000 traces each: noise-free, 20% noisy, and a log with 20 pos/20 neg labelled traces) and 96 test/base log pairs. Discovered model classifies test traces vs base traces.
- Metric: per log F = 2PN/(P+N) (P positive accuracy, N negative accuracy); end score = mean F over 288 logs; >10 min average per F computation disqualifies. Best known: Pyrrhus (Christfort, Xu, Slaats, DCR-based) 91.8-91.9%. PDC 2027: submit by 8 Jan 2027, data disclosed 9 Jan, winners notified 15 Jan; submission by email to Eric Verbeek for upload link, Discover.bat (+Classify.bat) interface.
- Relevance: model-building competition, not an LLM-analysis task; useful as a pure algorithm exercise.

### BPI Challenge (BPIC)
- Index: https://www.tf-pm.org/competitions-awards/bpi-challenge (page last updated Feb 2020; says since 2019 co-located with ICPM). Data on 4TU: 2012 10.4121/uuid:3926db30-f712-4394-aebc-75976070e91f; 2017 10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b; 2018 https://data.4tu.nl/articles/_/12688355/1 (German farm subsidies); 2019 doi 10.4121/uuid:d06aff4b-79f0-45e6-8ec8-e19730c248f1 (purchase-to-pay, also OCEL version https://data.4tu.nl/datasets/46a7e15b-10c7-4ab2-988d-ee67d8ea515a); 2020 travel-permit/payment logs (TU/e).
- Evaluation: open-ended analysis judged by jury (no numeric metric).
- Successor: I found NO BPIC for 2021-2025 and no formal successor. The ICPM hackathon is the de facto successor (an inference, not stated anywhere). BPIC 2021-2025 existence: could not confirm either way.

### Conformance checking challenges
- No recurring "Conformance Checking Challenge" found. Related: MobIS-Challenge 2019 (compliance on ~6,500 travel cases, EMISA vol 15 no 5, 2020; https://emisa-journal.org/emisa/article/view/247/169); BPI Challenge 2020 (travel, conformance suggested). BPM 2013 "Conformance checking in the large" synthetic data on 4TU.

### Object-centric
- No OCPM competition found. Resources: OCEL 2.0 spec https://arxiv.org/pdf/2403.01975 ; site https://www.ocel-standard.org/ (event logs section; I could not list files); BPIC 2019 OCEL on 4TU (above); Age of Empires OCEL https://zenodo.org/records/11506366 ; LLM-simulated O2C/P2P/hiring/hospital OCEL https://zenodo.org/records/13879980 (UNVERIFIED mapping of record to description).

### Predictive process monitoring
- No active competition found. Benchmarks: Teinemaa et al., Outcome-Oriented PPM review and benchmark (11 methods, 24 tasks, 9 logs) https://arxiv.org/abs/1707.06766 ; Weytjens & De Weerdt on benchmark data hygiene https://arxiv.org/abs/2107.01905. Logs come from BPIC 2011-2017 etc. on 4TU.

### Kaggle-style
- Searched; no Kaggle process mining competition found.

### Process Mining Camp
- Fluxicon's event, not a competition; not researched.

## 4. LLM / agents for process mining (citations)
- PM-LLM-Benchmark v1, Berti, Kourani, van der Aalst, 2024: LLMs on PM tasks, LLM-as-judge, no ground truth. https://arxiv.org/abs/2407.13244 (LNBIP, ICPM 2024 workshops, DOI 10.1007/978-3-031-82225-4_45). v2.0 with leaderboards announced 16 Jan 2025: https://blog.rwth-aachen.de/pads/?p=312 ; repo reportedly github.com/fit-alessandro-berti/pm-llm-benchmark (UNVERIFIED).
- Berti et al., Evaluating LLMs in Process Mining: capabilities, benchmarks, strategies (2024). https://arxiv.org/abs/2403.06749
- ProMoAI (Kourani, Berti, Schuster, van der Aalst, IJCAI 2024 demo): text to POWL process models via LLM, BPMN/Petri export. https://arxiv.org/abs/2403.04327
- Evaluating ability of LLMs on semantics-aware PM tasks (2024). https://arxiv.org/pdf/2407.02310
- Re-Thinking Process Mining in the AI-Based Agents Era (2024). https://arxiv.org/pdf/2408.07720
- PMAx: agentic framework for AI-driven process mining (Engineer agent writes scripts running PM algorithms, Analyst agent reports; avoids feeding raw logs to LLM). https://link.springer.com/chapter/10.1007/978-3-032-28274-3_26
- Multi-agent framework for autonomous PM and optimization (CrewAI, 5 agents; JAIT 2025). https://www.jait.us/articles/2025/JAIT-V16N10-1487.pdf
- LLM-based Q&A natural language interface to process mining (NL to SQL on event logs; ICPM 2024 workshops). https://link.springer.com/chapter/10.1007/978-3-031-82225-4_1
- Adaptive multi-agent framework for semantic-aware PM (MDPI 2025). https://www.mdpi.com/2073-431X/14/11/481
- From Event Logs to Governed Action: BlueSky agenda for agentic PM (proposes future E2A-Bench; not an existing benchmark). https://arxiv.org/abs/2609.07984v1
- Exploring LLM features in predictive process monitoring for small event logs (2026). https://arxiv.org/pdf/2601.11468
- Not found: any paper evaluating LLM agents specifically on BPIC logs or on ICPM hackathon data; no write-up of hackathon winners' methods.

## Practical takeaways
1. ICPM 2027 hackathon runs 4-31 Jan 2027 on object-centric airport data; register on EasyChair before kick-off (see the hackathon section above).
2. Judging for 2027 is published and matches 2025: coverage of given business questions, extra questions, actionability, novelty, presentation. An agent pipeline should produce an actionable, well-presented story, not only statistics.
3. Practice: BPIC 2017/2019/2020 on 4TU with business-question prompts; 2025 hackathon had no public data (restricted to team); PDC logs for algorithm practice.
