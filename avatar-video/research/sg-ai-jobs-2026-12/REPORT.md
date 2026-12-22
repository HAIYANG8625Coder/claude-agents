# Singapore AI job market: AI Infra vs Applied AI (December 2026)

Source: every open posting on **MyCareersFuture** (the government job portal, where most Singapore employers must list jobs with a salary range) that matched 63 AI search terms, pulled on 13 Dec 2026. After filtering and removing duplicates, **747 distinct AI roles** from **1,604 vacancies** remain, posted between 13 Nov and 13 Dec 2026.

Salaries are the **midpoint of the advertised monthly range** (SGD, before bonus and stock), with interns left out. Scripts and raw data are in this folder (`fetch.py`, `analyze.py`, `stats.json`; traditional-role comparison: `fetch_trad.py`, `compare.py`, `compare.json`).

---

## 1. Key findings

1. **Applied AI is most of the market.** Applied AI accounts for 66% of AI postings, AI Infra for 13% and research for 9.4%. Governance and risk roles are 3%, and non-technical AI roles (sales, BD, trainers) are 8%.
2. **Infra pays more but is harder to get into.** The infra median is S$9,500 vs S$8,500 for applied, about 12% more. Infra asks for 5 years' experience at the median, and only 7% of infra roles accept 0–1 years, vs 15.6% for applied.
3. **Infra here means MLOps and platform work, not GPU kernels.** CUDA appears in 1% of infra postings. Kubernetes (31%), CI/CD (32%), Docker (27%) and Azure/AWS (28% / 24%) dominate. There are only about 21 GPU, HPC or data-centre roles in the whole country this month.
4. **Agents are now the default applied skill.** 51% of applied postings mention agents, 37% mention RAG and 10% mention MCP. Claude/Anthropic (14.4%) and the OpenAI API (14.0%) are mentioned about equally.
5. **The highest-paid applied jobs face customers.** The median is S$10,250 for AI solutions, consulting and architect roles and S$13,775 for forward-deployed engineers. Generic "AI / ML engineer" roles sit at S$8,000.
6. **AI security is the best-paid infra niche:** S$11,750 median and a tight band, with Google/Mandiant at up to S$31k.
7. **Competition is uneven.** A median applied posting gets 17 applications, infra 10 and research 4. AI solutions roles get 19.5, while CV/NLP/speech gets only 2.
8. **Recruitment agencies post 29% of all AI jobs and 43% of infra jobs.** Direct employers pay a little more (S$8,550 vs S$8,000).
9. **Big tech and Chinese tech set the top of the market.** Medians: Google S$22,500, HSBC S$17,950, TikTok/ByteDance S$16,875. Universities pay S$6,000.
10. **Contract work is common.** 26% of applied and 19% of infra roles are contract or temporary, and they pay about 14% less (S$7,750 vs S$9,000).

---

## 2. The two roles explained

### 2.1 What each role is

**AI Infra engineers build the systems that run AI.** They make models run fast, cheaply, reliably and securely for everyone else in the company. Their "product" is a platform: GPU clusters, model serving, LLM gateways, pipelines and monitoring.

Typical titles in this data:
- MLOps Engineer, AI Platform Engineer, Site Reliability Engineer (AI Infra).
- Senior Backend Engineer (AI Inference), Member of Technical Staff (Inference).
- GPU Performance Engineer, AI Data Centre Solutions Architect.
- Senior AI Security Engineer.

**Applied AI engineers build AI into products and business processes.** They take a model (usually an LLM through an API) and turn it into something users or clients can use: an agent, a RAG search, a document workflow, a copilot. Their "product" is the feature, and how useful it is.

Typical titles in this data:
- AI Engineer, Machine Learning Engineer.
- GenAI Engineer, LLM & Agent Engineer.
- Forward Deployed AI Engineer, AI Solutions Architect / Consultant.
- AI Product Manager.

A simple way to tell them apart:
- **Infra** makes sure a model can answer 10,000 requests a second at a sensible cost.
- **Applied** makes sure the answer is right and useful for the business.

### 2.2 What they are responsible for

The table shows how often each type of duty appears in job descriptions.

| Duty in the job description | AI Infra | Applied AI |
|---|---:|---:|
| Security / compliance | **60%** | 46% |
| Working with clients / stakeholders / use cases | 55% | **64%** |
| LLM integration / prompts | 48% | **62%** |
| Agents / RAG | 39% | **59%** |
| Evaluation / benchmarks | 33% | **57%** |
| Ship to production | 36% | **51%** |
| APIs / microservices | 34% | **51%** |
| **GPU / compute clusters** | **33%** | 7% |
| Uptime / incidents / on-call | **33%** | 23% |
| **Model serving / inference** | **23%** | 18% |
| Prototype / proof of concept | 8% | **26%** |
| Guardrails / hallucination / responsible AI | 17% | **25%** |
| Training / fine-tuning models | 5% | **12%** |

**AI Infra responsibilities**, from the most common to the least:
1. Run and secure the AI platform: access control, data protection, compliance. This is the top duty, at 60%.
2. Build and run GPU and compute clusters. This includes scheduling, capacity, and networking such as InfiniBand.
3. Serve models in production: inference servers like vLLM and TensorRT, an LLM gateway, autoscaling, latency.
4. Keep it up: monitoring, incidents and on-call.
5. Support the applied teams. 48% of infra postings also mention LLMs, and 39% mention agents or RAG, so infra engineers need to understand what they are hosting.

**Applied AI responsibilities:**
1. Turn a business problem into an AI solution. 64% of postings mention stakeholders or clients, and 26% mention prototypes or proofs of concept.
2. Build LLM apps: prompts, RAG pipelines and agent workflows (tool calling, MCP).
3. Evaluate quality. 57% of postings mention evaluation or benchmarks: test sets, accuracy, hallucination rates.
4. Ship it as a real service: APIs, a front end, CI/CD, deployment.
5. Add guardrails: safety filters and responsible-AI checks.
6. Fine-tune or train models now and then (12%). Most applied roles use models rather than train them.

### 2.3 What skills you need to apply

Shares are the percentage of postings that mention each skill.

**AI Infra:**

| Must-have | Strong plus | Top-end differentiators |
|---|---|---|
| Python (47%) | Terraform (11%) | vLLM (8%), TensorRT (6%) |
| Kubernetes (31%) | Linux (15%) | NCCL / InfiniBand (8%) |
| CI/CD (32%) | Monitoring with Prometheus/Grafana (19%) | CUDA, Triton, Slurm |
| Docker (27%) | MCP / agent platforms (12%) | |
| One cloud: Azure (28%), AWS (24%) or GCP (15%) | Databricks (9%) | |
| Security basics | | |

- **Background:** about 5 years' experience at the median, usually in DevOps, SRE, backend or platform work.
- **Education:** a bachelor's degree is enough for 91% of roles.

**Applied AI:**

| Must-have | Strong plus | Differentiators |
|---|---|---|
| Python (61%) | TypeScript / React (24% / 14%) | Fine-tuning (12%) |
| LLM APIs: OpenAI (15%) and Claude (14%) | Vector DBs (17%) | Evals (11%) |
| Agents (52%) | PyTorch / TensorFlow (22% / 15%) | MCP (10%) |
| RAG (38%) | LangChain / LangGraph (13–14% each) | Customer-facing / consulting skills |
| Prompt engineering (19%) | SQL (22%) | |
| One cloud (16–24%) | | |
| Docker and CI/CD (about 30% each) | | |

- **Background:** about 4 years' experience at the median, usually in software engineering or data science.
- **Education:** a bachelor's degree is enough for 80% of roles. A PhD is mentioned in only 9%.

### 2.4 How they differ from traditional roles

I also pulled the traditional versions of each role from MyCareersFuture on the same day, with AI words excluded from the titles:
- **Traditional infra:** DevOps, SRE, platform, cloud and infrastructure engineers (522 roles).
- **Traditional software and data:** software, backend, full-stack, data scientist and data engineer roles (606 roles).

| | AI Infra | Traditional DevOps / SRE | Applied AI | Traditional software / data |
|---|---:|---:|---:|---:|
| Median pay | **S$9,500** | S$7,500 | **S$8,500** | S$7,500 |
| P75 pay | **S$12,375** | S$9,213 | **S$11,500** | S$9,238 |
| Median years required | 5 | 5 | 4 | 3 |
| Median applications | 10 | 6 | 17 | 10 |

**AI Infra vs traditional DevOps / SRE:**
- **Pay:** about 27% higher at the median and 34% higher at P75, for the same 5 years of experience.
- **Hardware:** GPUs and compute clusters appear in 33% of AI infra postings vs 2% of traditional ones. Model serving and inference appear in 23% vs 3%.
- **LLMs:** 48% of AI infra postings mention LLMs vs 5% of traditional ones.
- **Less pure operations:** traditional DevOps leans much harder on Terraform (45% vs 11%), Linux (39% vs 15%) and uptime and on-call (62% vs 33%). In short, AI infra is more about performance and models, and less about keeping servers up.
- **The bridge from DevOps:** keep Kubernetes, CI/CD and cloud, then add GPU scheduling, vLLM/TensorRT serving, an LLM gateway and AI security.

**Applied AI vs traditional software / data roles:**
- **Pay:** about 13% higher at the median and 24% higher at P75. Applied roles ask for 1 more year of experience.
- **New core skills:** agents and RAG appear in 59% of applied postings vs 9% of traditional ones. Evaluation appears in 57% vs 18%, and guardrails in 25% vs 3%.
- **Testing is different.** The output is probabilistic, so instead of unit tests alone you build test sets and measure answer quality.
- **More prototypes and closer business work:** proofs of concept appear in 26% vs 9% of postings.
- **What traditional roles still ask for more:** SQL (49% vs 22%), Java (32% vs 13%), C++ and data pipelines (29% vs 15%). Their focus is deterministic systems and data plumbing.
- **The bridge from software:** keep Python, APIs and CI/CD, then add LLM APIs, RAG, agent frameworks (LangGraph, MCP) and an evaluation habit.

**For both tracks, competition is higher.** AI postings get 1.7× the applications of their traditional versions (10 vs 6 for infra, 17 vs 10 for applied). The pay premium is real, but so is the crowd.

---

## 3. Market size and mix

| Track | Roles | Share | Vacancies | Median pay | P25–P75 | Median years required |
|---|---:|---:|---:|---:|---|---:|
| **Applied AI** | 495 | 66.3% | 1,193 | **S$8,500** | 6,500–11,500 | 4 |
| **AI Infra** | 99 | 13.3% | 166 | **S$9,500** | 7,500–12,375 | 5 |
| AI Research | 70 | 9.4% | 104 | S$7,125 | 6,000–8,888 | 2 |
| AI governance / risk | 23 | 3.1% | 42 | S$9,396 | 6,100–11,975 | 5.5 |
| AI non-tech (sales, BD, trainers) | 60 | 8.0% | 99 | S$6,750 | 4,500–15,000 | 3 |

- **How roles were classified:** by job title.
  - **Infra:** MLOps, LLMOps, ML platforms, inference, GPU, HPC, data centres, chips, AI cloud, DevOps, SRE, AI data engineering and AI security.
  - **Applied:** building AI into products and for clients, including AI/ML engineers, GenAI and agents, CV/NLP, solutions, product and leadership roles.
- 36% of postings are for more than one vacancy.

---

## 4. Sub-roles

### AI Infra

| Sub-role | Roles | Median pay | P25–P75 | Median years | Median applications |
|---|---:|---:|---|---:|---:|
| **AI security** | 20 | **S$11,750** | 10,000–12,500 | 7 | 11 |
| **MLOps / LLMOps / ML platform / inference** | 41 | **S$10,000** | 7,875–13,083 | 4 | 10 |
| GPU / HPC / data centre / chips | 21 | S$7,500 | 7,000–13,000 | 5 | 12 |
| AI data engineering | 6 | S$7,500 | 7,238–7,875 | 5 | 6 |
| AI cloud / DevOps / SRE | 11 | S$7,250 | 6,300–11,350 | 3 | 10 |

The GPU group has a wide spread:
- **Top end:** Inferact's GPU performance and inference roles advertise S$15k–30k.
- **Lower end:** most of the group is data-centre operations and project roles in the S$5.5k–8k range.

### Applied AI

| Sub-role | Roles | Median pay | P25–P75 | Median years | Median applications |
|---|---:|---:|---|---:|---:|
| **AI head / director / VP** | 17 | **S$15,000** | 9,875–19,125 | 10 | 14 |
| **AI solutions / consulting / architect** | 58 | **S$10,250** | 7,438–14,513 | 5 | 19.5 |
| **GenAI / LLM / agent engineer** | 71 | **S$10,000** | 8,000–13,000 | 4 | 14 |
| CV / NLP / speech | 19 | S$8,125 | 5,188–8,875 | 4 | **2** |
| AI product / project / programme | 33 | S$8,050 | 5,500–10,250 | 5 | 18 |
| AI / ML engineer (general) | 278 | S$8,000 | 6,225–10,500 | 3 | 17 |
| AI data scientist / analyst | 19 | S$8,000 | 5,969–8,875 | 3 | 17 |

Two sub-roles stand out:
- **Forward-deployed engineers** (engineers who build AI on the client's side): 11 postings, S$13,775 median, 41 applications at the median. This is the most-wanted and most-applied-for title this month.
- **CV / NLP / speech:** fewer applicants than any other technical group. It is the easiest niche to stand out in, but it doesn't pay more.

---

## 5. Pay

### By experience required (median, S$ per month)

| Years required | Infra | Applied |
|---|---:|---:|
| 0–1 | 7,500 (n=7) | 5,400 |
| 2–3 | 7,375 | 7,043 |
| 4–6 | 8,500 | 9,000 |
| 7–9 | 12,000 | 11,000 |
| 10+ | 13,334 | 12,375 |

Infra starts higher and pulls ahead again after 7 years. Between 4 and 6 years, applied pays slightly more.

### By position level (median)

| Level | Infra | Applied | Research |
|---|---:|---:|---:|
| Junior Executive | 5,500 | 5,875 | — |
| Executive | 7,000 | 7,000 | 9,750 |
| Senior Executive | 9,625 | 9,000 | 7,500 |
| Professional | 10,500 | 10,000 | 7,000 |
| Middle Management | 13,500 | 12,775 | — |
| Senior Management | — | 17,625 | — |

### By employer industry (median, technical roles)

| Industry | Median | Roles |
|---|---:|---:|
| Internet / information services | 15,250 | 12 |
| Telecoms | 12,000 | 9 |
| Management consulting | 9,958 | 30 |
| Finance | 9,750 | 30 |
| IT / software services | 9,400 | 179 |
| Semiconductors / electronics | 8,988 | 20 |
| Recruitment agencies | 8,250 | 192 |
| Universities / education | **6,000** | 37 |

### Highest-paying employers (4 or more roles)

| Employer | Median | Roles |
|---|---:|---:|
| Google | 22,500 | 5 |
| HSBC | 17,950 | 4 |
| TikTok | 16,875 | 19 |
| ByteDance | 16,875 | 7 |
| Human Union Data | 14,700 | 7 |
| Motional | 13,750 | 8 |
| Micron | 13,000 | 7 |
| NTT | 12,250 | 4 |

### Highest advertised ranges

- **Enterprise AI Solutions Consultant** (EV Search, HK/SG): S$25k–40k.
- **Senior AI Solutions Engineer** (EV Search): S$20k–30k.
- **S$15k–31k** (top of S$30k–31k):
  - Google/Mandiant AI Security Principal.
  - Inferact GPU performance and inference roles.
  - Google Cloud Staff FDE.
  - ST Engineering VP AI.
- **TikTok Backend Engineer (AI Infrastructure):** S$14k–28k.

**About the ranges:** the median range is 1.47× from bottom to top. Only 26% of roles have a tight band (top ≤ 1.3× bottom), so the advertised top is a negotiation ceiling rather than a typical offer.

---

## 6. Entry barriers: experience and education

| | Infra | Applied | Research |
|---|---:|---:|---:|
| Accept 0–1 years | 7.1% | 15.6% | 47.0% |
| Ask for 7+ years | 22% | 19% | 1% |
| Bachelor's listed as the minimum level | 91% | 80% | 42% |
| Master's/PhD listed as the minimum level | 0% | 9% | 58% |
| PhD mentioned in the description | 3% | 9% | 66% |
| Publications mentioned | 1% | 9% | 53% |

- **Fresh grads:** 81 non-intern infra or applied roles accept 0–1 years. Their median is S$5,750, with 10 applications at the median.
- **Interns:** 28 AI internships, median S$1,300 a month.
- **Infra has almost no entry-level door:** 1 "fresh/entry" posting out of 99. The usual route in is software, DevOps or SRE experience first.
- **Research is the opposite:** it is open to new PhDs, but pay is lower (S$7,125) and 38% of research roles are contracts, mostly at NUS, NTU and A*STAR.

---

## 7. Competition (applications per posting)

| Group | Median applications | Per week live | Median views |
|---|---:|---:|---:|
| Applied AI | 17 | 8.1 | 165 |
| AI Infra | 10 | 4.4 | 126 |
| AI Research | 4 | 1.3 | 128 |
| AI governance / risk | 9 | 7.0 | 157 |

By level: senior management roles draw the most applicants (33 at the median), then middle management (19.5) and junior executive (17.5). Professional-level roles draw the fewest (11).

Most-applied postings this month:

| Posting | Employer | Applications | Midpoint |
|---|---|---:|---:|
| Software Engineer (ML/AI) | Shield AI | 214 | S$6,000 |
| Forward Deployed AI Engineer | Access People | 196 | S$18,500 |
| AI Engineer | D-SimLab | 168 | S$6,750 |
| Forward Deployed AI Engineer (Junior) | Second Talent | 148 | S$6,500 |
| Associate AI Engineer | Zurich | 108 | S$5,250 |
| Generative AI Engineer, Fresh Graduate | HCL | 108 | S$5,250 |

**Takeaway:** junior "AI Engineer" and "fresh grad GenAI" titles attract over 100 applicants each. Infra, CV/NLP and governance roles face much less competition.

---

## 8. Who is hiring

- **Recruitment agencies post 28.6% of all AI roles,** rising to 43% of infra roles. Agency roles pay a median S$8,000 vs S$8,550 direct.
- **Top direct hirers by role count:**

  | Employer | Roles |
  |---|---:|
  | TikTok | 24 |
  | NUS | 16 |
  | NTU | 14 |
  | Motional | 9 |
  | ByteDance | 8 |
  | A*STAR | 8 |
  | Red Alpha Cybersecurity | 8 |
  | Google | 8 |
  | Micron | 7 |
  | Human Union Data | 7 |
- **Chinese tech firms:** TikTok, ByteDance, Black Sesame, Kuailu, UMeLife and others have about 46 roles (6%) between them, and they are among the best payers. Mandarin is mentioned in only 4% of postings overall (15% of non-tech AI roles).
- **Industries (applied):**
  - IT / software services: 151 roles.
  - Recruitment agencies: 149.
  - Consulting: 25.
  - Research institutes: 23.
  - Finance: 22.
  - Semiconductors: 18.
- **Location:**
  - CBD (D01 Marina / Raffles Place): 25%.
  - "Islandwide" (no fixed site): 24%.
  - One-north / Clementi (D05): 13%.
  - Jurong (D22): 6%.

---

## 9. Skills and tech stack (share of postings that mention each)

| Skill | Infra | Applied | Research |
|---|---:|---:|---:|
| Python | 47% | 61% | 73% |
| Agents / agentic | 37% | **51%** | 31% |
| RAG | 17% | **37%** | 3% |
| Kubernetes | **31%** | 15% | 1% |
| CI/CD | **32%** | 29% | 3% |
| Docker / containers | 27% | 29% | 9% |
| Azure | **28%** | 24% | 7% |
| AWS | 24% | 24% | 10% |
| GCP | 15% | 16% | 1% |
| Monitoring (Prometheus/Grafana) | 19% | 17% | 1% |
| PyTorch | 4% | 22% | **49%** |
| TypeScript / JS | 10% | 24% | 1% |
| Prompt engineering | 8% | 19% | 3% |
| Vector DB | 4% | 16% | 1% |
| Claude / Anthropic | 7% | 14% | 0% |
| OpenAI API | 4% | 14% | 0% |
| LangChain / LangGraph | 4% / 6% | 13% / 13% | 7% / 1% |
| MCP | 12% | 10% | 0% |
| Fine-tuning | 5% | 11% | 23% |
| Evals | 6% | 11% | 9% |
| Terraform | 11% | 4% | 0% |
| vLLM / TensorRT | 8% / 6% | 2% / 2% | 1% / 1% |
| NCCL / InfiniBand | 8% | 0% | 0% |
| CUDA | 1% | 3% | 4% |

The tracks call for different stacks:
- **Infra:** Python + Kubernetes + CI/CD + one cloud (Azure leads), with vLLM, TensorRT and InfiniBand at the top end.
- **Applied:** Python + agents + RAG + a cloud + TypeScript for full-stack, with LangGraph, Claude/OpenAI and evals as the current tools.
- **Research:** Python + PyTorch + fine-tuning + publications.

---

## 10. Work terms

- **Contract roles:** 26% of applied and 19% of infra roles. They pay S$7,750 at the median vs S$9,000 for permanent ones.
- **Flexible work:** formal flexible-work tags are rare (8% applied, 14% infra). Hybrid or remote is mentioned in the description of 11–13% of roles.
- **Equity:** stock or equity is mentioned in under 2% of postings, so pay comparisons here understate big tech and start-ups.
- **Career Conversion Programme:** 13 AI roles carry it (government-funded mid-career switch).

---

## 11. Hiring momentum

| Week (posting date) | AI roles posted |
|---|---:|
| 16–22 Nov | 145 |
| 23–29 Nov | 148 |
| 30 Nov – 6 Dec | 220 |
| 7–13 Dec | 210 |

- **Recent weeks look busier, but part of that is survivorship.** Older postings close, so the later weeks are inflated. Even so, the jump into December is large.
- **Hard to fill:** 16% of infra and applied roles have been reposted, and 25% of research roles have.
- **Long-running listings:** 123 roles (16%) were first posted more than a month ago and are still open.

---

## 12. What it means for job seekers

- **Best pay for the effort:** applied work that faces customers, such as AI solutions, forward-deployed engineering, GenAI and agent engineering. The median is about S$10k, and the stack is learnable: agents, RAG, a cloud and evals.
- **Infra is the less crowded but more senior route.** It has half the applicants of applied roles, but it wants about 5 years of DevOps, SRE or platform experience. Kubernetes + Terraform + one cloud + LLM serving (vLLM) is the shortest bridge from DevOps into AI infra.
- **AI security is a high-paying niche** (S$11,750 median) with low competition. It suits people with a security background.
- **Fresh grads:** avoid only applying to generic "AI Engineer" and "GenAI fresh grad" titles, which get 100+ applicants each. CV/NLP, governance and research-assistant roles get far fewer applications.
- **Employer matters most for pay.** The same job title is about S$6k at a university and S$17k–22k at TikTok or Google.

---

## 13. Caveats

- MyCareersFuture covers most Singapore jobs but not all. Some foreign big-tech roles are only on LinkedIn or company sites.
- Two search terms ("artificial intelligence" and "machine learning") hit the API's 1,000-result cap. The other 61 terms overlap them heavily, so few roles should be missing.
- These are **advertised** ranges, not offers. Bonus and stock aren't included.
- Roles were classified by **title**, so a few titles are ambiguous. The infra and research samples are small (99 and 70), so their sub-role medians can move a lot with a few postings.
- Application counts depend on how long a posting has been live. The "per week live" column adjusts for that.
- The traditional comparison uses the first 400 results per search term (5 terms per track), not every posting. It is a fair sample of current listings, but not a full count.
- Titles where "HPC" means home and personal care (healthcare, cleaning) and career "accelerator" programmes were excluded from the GPU / HPC group.
