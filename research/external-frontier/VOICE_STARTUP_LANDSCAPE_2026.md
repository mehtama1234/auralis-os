# Why Voice AI Split Into Three Startup Layers — And Where Hidden Phone Lock-In Traps Live

> **Evidence Pinning**
> - **review_status:** `draft_awaiting_meaning_review`
> - **claims_allowed:** `false`
> - **Compiled:** `2026-12-25`
> - **Pinned Sources:**
>   1. Dograh AI — *Best Voice AI for Startups: Prototype to Scale in 2026* (`https://www.dograh.com/hub/blogs/best-voice-ai-startups`, updated `2026-11-20`, `inspection_scope: complete_source_read`)
>   2. Dograh AI — *Best Voice AI Companies, Sorted by What Each One Sells* (`https://www.dograh.com/hub/blogs/best-voice-ai-companies`, published `2026-12-09`, `inspection_scope: complete_source_read`)
>   3. New Market Pitch — *What are the most valuable AI voice agent startups?* (`https://newmarketpitch.com/blogs/news/ai-voice-agents-top-startups-valuation`, updated `2026-12-08`, `inspection_scope: selected_sections_read`)
>   4. AssemblyAI — *The voice AI stack for building agents in 2026* (`https://www.assemblyai.com/blog/the-voice-ai-stack-for-building-agents`, published `2026-12-17`, pinned in `06-assemblyai-voice-stack-2026.md`, `inspection_scope: complete_source_read`)
>   5. Telnyx & Plivo 2026 carrier pricing comparisons (`https://superdupr.com/blog/telnyx-pricing`, `https://www.plivo.com/blog/voice-ai-agent-platforms-compared/`, `https://hokai.io/hub/tools/plivo`, `inspection_scope: selected_sections_read`)

## 1. The Everyday Problem

A small team wants a phone assistant that answers customer calls, books appointments, and takes orders. On day one, the team picks a hosted builder with free starter credits and a free test phone number. Within a single weekend, the phone rings and the assistant answers.

Six months later, the business grows. Calls arrive at the same time during lunch hour. A clinic asks for medical privacy paperwork. A customer in another country needs a local phone number. Suddenly, the team discovers that its free phone number cannot move to another carrier. Its custom brand voice is trapped on one closed website. Its monthly platform bill jumped from twenty dollars to thousands of dollars.

This is the core trade-off in voice software in 2026. Tools that make day one fast often lock down your phone numbers, your voice, and your monthly bill at scale. Because no single vendor wins every stage, the voice startup market split into three separate layers.

## 2. Five Whys to the Real Physical and Business Limits

Why did voice startups split into three layers instead of one simple product? Five plain questions reach the real physical and business limits underneath.

1. **Why do teams rarely buy one product that does everything from phone lines to voices?**
   Each part of a live phone call fails for a different reason. Hearing noisy speech, carrying live audio over phone wires, and managing business rules require different engineering teams.
2. **Why do those three parts fight each other on a live call?**
   A human caller expects an answer in under one second. If a call waits longer than 1.5 seconds in silence, callers talk over the system or hang up (Reported by source).
3. **Why does moving fast on day one create lock-in on month six?**
   Hosted platforms hide phone carriers, voice models, and call-flow code inside one private account. That saves setup time early, but the platform then owns your phone number and call logic.
4. **Why do monthly bills jump faster than call minutes?**
   Busy hours pack calls on top of each other. Once simultaneous calls pass a starter cap, platforms require higher monthly tiers, per-line fees, and paid privacy add-ons.
5. **Why can a single closed vendor not remove these limits for every buyer?**
   Phone networks follow national carrier rules, and regulated clinics or banks follow strict data-location laws. A closed cloud service cannot let every customer own both the phone line and the server.

**Fundamental Limits:**
- `feedback_or_delay` — Every live phone call shares a tight sub-second timing budget across listening, thinking, speaking, and carrier wires.
- `boundary_constraint` — Phone-number ownership, simultaneous-call caps, and medical or banking data rules set hard legal and technical walls between vendors.

## 3. Academia vs. Startups in Speech AI

Universities, open research labs, and commercial startups all work on speech. Yet they solve very different halves of the problem. Comparing them directly causes confusion because they are judged on different tests.

| Problem Area | What Universities and Open Labs Solve | What Commercial Startups Solve |
| --- | --- | --- |
| **Noisy and crowded audio** | Separating two people talking at once and cleaning room echo (from our repo's speech conference surveys). | Connecting live phone carriers that carry narrow 8,000-samples-per-second phone audio cleanly (Reported by source). |
| **Languages and accents** | Recognizing regional accents, low-resource languages, and mid-sentence language switching. | Packaging ready-to-use voices in 25 to 80+ languages with simple per-minute billing (Reported by source). |
| **Medical and older voices** | Measuring why a 6.5% average error rate can hide nearly 1-in-4 wrong words on older or impaired speakers. | Selling signed medical privacy agreements, call logs, and hospital scheduling workflows (Reported by source). |
| **Fake-voice safety** | Testing why lab fake-voice detectors fail four to eight times more often on real phone lines. | Selling branded caller display, security audits, and role-based team controls (Reported by source). |
| **Two-way live conversation** | Publishing open two-way audio models like Kyutai Moshi and NVIDIA PersonaPlex that listen and speak at once in 0.20 seconds (Reported by source). | Running thousands of simultaneous calls, transfer buttons, outbound dialers, and customer support dashboards (Reported by source). |

Academic labs push back physical and data limits. They ask why speech breaks in tiled rooms, why voices drift when emotion changes, and how one model can listen and speak at the same time. They publish open weights and shared tests so others can verify the math.

Commercial startups turn those breakthroughs into reliable phone products. Investors back companies that finish real business tasks, not just clean lab demos. According to New Market Pitch's tracking of 144 private voice startups, the largest valuations go to finished business agents and core voice suppliers (Reported by source). Sierra reached a $30.0 billion valuation in November 2026 with $3.3 billion raised by selling customer-service agents across voice, chat, text, and email on outcome-based pricing (Reported by source). Parloa reached $3.0 billion in January 2026, while healthcare specialists Hippocratic AI and Assort Health reached $3.5 billion and $1.2 billion (Reported by source).

## 4. The Three Voice Startup Layers in 2026

A fair vendor shortlist compares companies inside the same layer. A speech-model maker and a phone-carrier network do not compete for the same job. In 2026, startup voice stacks divide cleanly into three layers.

### Layer 1: Hearing and Speaking Models

Layer 1 companies build the engines that turn spoken sound into written words and turn written replies back into speech. Some now also sell hosted agents on top of their models.

- **ElevenLabs**
  - **What it sells:** Speech developer connections, ElevenAgents for voice and chat support, and ElevenCreative for speech, music, and video audio (Reported by source).
  - **Scale and funding:** It was valued at $11.0 billion to $22.0 billion as of February 2026 (Reported by source). That range spans its last funding round to an employee share sale, with over $781 million raised (Reported by source).
  - **Pricing and startup grant:** ElevenAgents starts at $0.08 per minute (Reported by source). Startups under 25 employees can apply for a 12-month Scale grant with 33 million characters (Reported by source). ElevenLabs puts that grant at over 680 hours of agent usage, though agencies and consulting firms do not qualify (Reported by source).
  - **Where it runs and lock-in:** It runs on ElevenLabs' cloud, with private Amazon or Google cloud setups sold through enterprise sales (Reported by source). Its agent platform is closed. Professional voice clones accept only your own voice, keeping a brand voice tied to ElevenLabs (Reported by source).

- **Deepgram**
  - **What it sells:** Speech-to-text, text-to-speech, and live voice-agent connections (Reported by source). Its Flux model family is built for live conversation (Reported by source).
  - **Scale and funding:** It reached a $1.3 billion valuation as of January 2026, with over $214 million raised (Reported by source).
  - **Pricing and free start:** Deepgram offers $200 in free speech-to-text credit with no card and no expiry date (Reported by source). That makes it a common first pick for prototypes.
  - **Where it runs:** It runs on Deepgram's cloud. Enterprise buyers can also self-host it on their own servers through Docker, Kubernetes, or Amazon SageMaker (Reported by source).

- **Cartesia**
  - **What it sells:** Sonic voices for speaking, Ink for speech-to-text, and Managed Agents (Reported by source). It targets support, scheduling, sales calls, and helpdesks in finance, healthcare, retail, telecom, and travel (Reported by source).
  - **Scale and funding:** Its estimated valuation is $500 million to $1.0 billion as of November 2026, with $186 million raised (Reported by source).
  - **Pricing and free start:** Its Free plan includes 20,000 credits and $1 of agent usage (Reported by source).
  - **Where it runs:** Everything runs on Cartesia's cloud. Small teams can buy voices, listening, and managed agents from one vendor (Reported by source).

- **AssemblyAI**
  - **What it sells:** Real-time speech-to-text, streaming text-to-speech, and a unified gateway to over 55 language models (Reported by source).
  - **Measured speed and accuracy:** Its live phone listener returns final written words in 0.086 seconds after speech stops (Reported by source). On its 12,460-call English phone test, it posted 4.53% overall word errors and 13.2% wrong names or numbers (Reported by source). Its streaming voice engine starts speaking in about 0.09 seconds across 25 languages (Reported by source).
  - **Pricing and trade-off:** Base real-time listening starts at $0.45 per hour with no open-session cap (Reported by source). Buying listening, speaking, and model routing together turns four security and medical privacy reviews into one (Reported by source).

- **OpenAI (Direct Audio Model Option)**
  - **What it sells:** A live speech-to-speech connection where one model hears the caller and speaks back in one step (Reported by source). It also supports software tool connections (Reported by source).
  - **Trade-off:** It handles natural back-and-forth well on OpenAI's cloud. Your team still builds the call flow, recordings, and campaign tools around it (Reported by source).

### Layer 2: Live Call Plumbing and Open Frameworks

Layer 2 companies move live audio between phones, browsers, and your code. This layer includes open-source call frameworks and phone carriers that own phone numbers.

- **LiveKit**
  - **What it sells:** Real-time media infrastructure, the open-source LiveKit Agents framework under Apache 2.0, LiveKit Cloud, and phone numbers (Reported by source).
  - **Scale and funding:** It was valued at $1.0 billion as of January 2026, with $181 million raised (Reported by source). Named customers include Salesforce, Oracle, Spotify, and OpenAI's ChatGPT Advanced Voice (Reported by source).
  - **Pricing and limits:** The free Build plan includes 1,000 agent minutes, 5 simultaneous sessions, and one free US number (Reported by source). The Ship plan costs $50 per month with 5,000 minutes and 20 simultaneous sessions, then $0.01 per extra minute (Reported by source).
  - **Trade-off:** Open code avoids vendor lock-in. However, your engineers must build the dashboards, call logs, and business workflows around it (Reported by source).

- **Daily and Pipecat**
  - **What it sells:** Live browser audio infrastructure, the open-source Pipecat framework under BSD-2, and Pipecat Cloud with Daily phone numbers (Reported by source).
  - **Where it is strong:** Pipecat is vendor-neutral and plugs into a wide list of speech and language models (Reported by source).
  - **Where it runs:** It runs on your own servers or Pipecat Cloud. Like LiveKit, your team owns call records, campaigns, and phone setup (Reported by source).

- **Twilio**
  - **What it sells:** Phone numbers, programmable voice lines, and ConversationRelay (Reported by source). ConversationRelay handles speech listening and speaking while your own software supplies the answers (Reported by source).
  - **Published carrier rates:** In October 2026 US list comparisons, a Twilio local number costs $1.15 per month (Reported by source). Inbound local calls cost $0.0085 per minute, and outbound calls cost $0.014 per minute (Reported by source).
  - **Role in the stack:** Twilio is the standard phone carrier that most agent platforms connect to when teams bring their own numbers (Reported by source).

- **Telnyx**
  - **What it sells:** Its own global carrier network, local numbers, carrier lines for open platforms like Dograh, and its own voice-agent engine (Reported by source).
  - **Published carrier rates:** Telnyx is pay-as-you-go with US local numbers from $1.00 per month (Reported by source). Inbound local lines start at $0.0032 per minute plus a $0.002 voice fee, and outbound lines start at $0.005 plus that fee (Reported by source).
  - **Built-in agent option:** Telnyx also lists a $0.05 per minute voice engine covering call flow, listening, and speaking (Reported by source). Language-model usage and phone minutes bill separately, landing near $0.056 per minute in its realistic example (Reported by source). It supports 500 simultaneous calls and free number transfers from Vapi or Retell (Reported by source).

- **Plivo**
  - **What it sells:** Its own global carrier network, phone numbers, its Koyal voice model ($0.0065 per minute), and its Mayna listening model (Reported by source). It also sells a no-code and programmable voice-agent platform (Reported by source).
  - **Published rates:** Pay-as-you-go starts with $10 in free credit and no monthly fee (Reported by source). Plivo lists a $0.03 per minute voice-agent rate plus $0.0055 per minute for US local inbound lines, totaling $0.0355 per minute (Reported by source). Enterprise starts at $1,000 per month across more than 190 countries (Reported by source).
  - **Lock-in stance:** Plivo argues that building on your own carrier avoids third-party platform lock-in (Reported by source). Open platforms like Dograh also connect straight to Plivo lines (Reported by source).

### Layer 3: Ready-Made Phone Agent Platforms

Layer 3 companies package the visual builder, testing tools, call logs, and phone routing into one product. Teams can launch live calls in days. Large enterprise vendors like PolyAI, Sierra, and Parloa sit at the top of this layer with sales-led rollouts.

- **Vapi**
  - **What it sells:** A hosted builder platform ("voice agents for builders") to build, test, and run phone agents (Reported by source). Enterprise plans add login controls and security certifications (Reported by source).
  - **Scale and funding:** It reached a $500 million valuation in May 2026, with $70 million raised (Reported by source). Vapi reports over 1 million developers and says Amazon Ring runs its inbound call volume on Vapi (Reported by source).
  - **Pricing and limits:** New accounts get $5 in free credits, and hosting costs $0.05 per minute on top of models and phone lines (Reported by source). Free accounts allow 4 simultaneous calls, and Core costs $29 per month for 10 (Reported by source). Pro costs 10% of hosting with a $999 monthly minimum for 30, and medical privacy (HIPAA) adds $2,000 per month (Reported by source).
  - **Lock-in traps:** Vapi's free test number lives on Vapi's carrier account with no transfer out (Reported by source). Vapi also retired its visual Workflows on August 18, 2026, forcing teams built on it to rebuild (Reported by source).

- **Retell AI**
  - **What it sells:** Inbound and outbound contact-center agents with built-in dialers, call transfer, knowledge search, branded caller ID, quality review, and simulation tests (Reported by source). It serves healthcare, finance, insurance, logistics, retail, travel, and collections (Reported by source).
  - **Pricing and limits:** New accounts get $10 in free credits (Reported by source). Voice platform hosting costs $0.055 per minute, while all-in calls using Retell's own models run $0.07 to $0.31 per minute (Reported by source). Plans include 20 simultaneous calls and charge $8 per month for each extra line (Reported by source).
  - **Lock-in trap:** Retell-managed numbers cover only the US and Canada at $2 per month each (Reported by source). Other countries require connecting your own carrier, which Retell allows at no extra charge (Reported by source).

- **Bland AI**
  - **What it sells:** Enterprise phone agents for high-stakes regulated calls, reporting over 230 regulated company customers (Reported by source). Bland runs its own models, including Bland Speech v3 and its Tofu-1 two-way preview, with no third-party models (Reported by source).
  - **Scale and funding:** Its estimated valuation is $333 million to $625 million as of June 2026, with $106 million raised (Reported by source).
  - **Pricing and limits:** The Start plan needs no card and charges $0.14 per minute with 10 simultaneous calls and 100 calls per day (Reported by source). The Build plan costs $299 per month plus $0.12 per minute for 50 simultaneous calls (Reported by source). Enterprise adds vendor engineers embedded with your team (Reported by source).
  - **Lock-in trap:** Bland sells one bundled closed stack with no models of your own. Switching models later means leaving Bland (Reported by source).

- **PolyAI**
  - **What it sells:** Finished customer-service phone agents built on its own voice and text models through Dialog Studio (Reported by source). It sells via enterprise contracts to hotels, utilities, banks, and retailers including PG&E, NatWest, UniCredit, and Foot Locker (Reported by source).
  - **Scale and funding:** Its estimated valuation is $573 million to $1.1 billion as of December 2025, with $202 million raised (Reported by source).
  - **Where it runs:** It runs on PolyAI's cloud for large consumer brands that want a vendor-led rollout (Reported by source).

- **Dograh (Open-Source Self-Hostable Option)**
  - **What it sells:** An open-source phone-agent platform under the BSD 2-Clause license, built on a fork of Pipecat (Reported by source). Unlike raw frameworks, it ships the call-flow editor, tools, campaigns, quality review, and call records (Reported by source).
  - **Pricing and limits:** Self-hosted Dograh has $0 per minute in platform fees, though servers, model keys, and phone minutes still cost money (Reported by source). It runs with Docker on a server with at least 8 gigabytes of memory and 4 virtual processor cores (Reported by source). Dograh Cloud starts from $5 in credits at $0.01 per minute with 10 simultaneous calls, and more on request (Reported by source). Self-hosted installs also default to 10 simultaneous calls and rise with one setting (Reported by source).
  - **Low-lock-in design:** It connects to your own carrier (Twilio, Telnyx, Plivo, Vonage, Exotel, Vobiz, Cloudonix, or Asterisk) and accepts your own model keys or open-weight models (Reported by source). You can start on Dograh Cloud and export the saved agent definition to your own servers later (Reported by source). Recordings, model keys, and phone numbers are set up again on the new install (Reported by source).

## 5. Real Volume Economics and Hidden Lock-In Traps

Starter credits hide what a voice stack costs once paying customers arrive. Below is the monthly **platform fee only** at three startup volumes using published 2026 rates. Model usage and phone-carrier minutes always bill on top of every row.

| Platform Option | 2,000 Minutes / Month | 20,000 Minutes / Month | 200,000 Minutes / Month | Extra Fees and Trade-Offs |
| --- | --- | --- | --- | --- |
| **Vapi hosting ($0.05/min)** | $100 (Reported by source) | $1,000 (Reported by source) | $10,000 (Reported by source) | Adds Core ($29/mo) to Pro ($999/mo minimum) concurrency plans; $2,000/mo HIPAA add-on (Reported by source). |
| **Retell voice platform ($0.055/min)** | $110 (Reported by source) | $1,100 (Reported by source) | $11,000 (Reported by source) | All-in with Retell's own models runs $0.07 to $0.31/min; extra simultaneous calls cost $8/mo after 20 (Reported by source). |
| **LiveKit Cloud agent minutes** | $50 on Ship (Reported by source) | $200 on Ship (Reported by source) | $2,000 on Scale (Reported by source) | Covers agent hosting only; your engineers build and maintain the surrounding call product (Reported by source). |
| **Dograh Cloud ($0.01/min)** | $20 (Reported by source) | $200 (Reported by source) | $2,000 (Reported by source) | Includes 10 simultaneous calls; request higher cap before hitting busy-hour peaks (Reported by source). |
| **Self-hosted Dograh** | $0 platform fee (Reported by source) | $0 platform fee (Reported by source) | $0 platform fee (Reported by source) | You pay for servers, database upkeep, upgrades, model keys, and phone carrier minutes (Reported by source). |

### Why Busy-Hour Concurrency Breaks Before the Budget

Call volume does not spread evenly across 24 hours. At 200,000 minutes per month, a startup handles about 6,700 minutes per day (Reported by source). Inside a 10-hour workday, that averages about 11 simultaneous calls, with peaks well above 11 (Reported by source).

That single number breaks starter limits. It passes Vapi's free cap of 4 and its Core cap of 10, pushing teams toward the $999 monthly Pro minimum (Reported by source). It also passes Dograh Cloud's default 10 simultaneous calls unless raised early (Reported by source). Model providers enforce their own simultaneous-call ceilings too, so teams must check listening and voice plans before launch day (Reported by source).

### Four Hidden Lock-In Traps to Check Before Your First Customer

1. **Phone-Number Ownership Trap:** Vapi's free test number sits on Vapi's carrier account and cannot transfer out (Reported by source). Leaving forces you to abandon your published business number. Retell's managed numbers cover only the US and Canada (Reported by source). **Fix:** Buy phone numbers directly on your own carrier (Twilio, Telnyx, or Plivo) from day one.
2. **Voice-Clone Trap:** ElevenLabs Agents runs on a closed platform, and professional voice clones accept only your own voice (Reported by source). A brand voice trained inside a closed platform stays behind if you leave.
3. **Bundled-Stack and Retired-Feature Trap:** Bland bundles its own models into one closed stack, so changing models means leaving Bland (Reported by source). Closed visual builders also change without warning. Teams learned this when Vapi retired visual Workflows on August 18, 2026 (Reported by source).
4. **Medical Privacy Add-On Trap:** Regulated clinics hit privacy fees early. Vapi charges $2,000 per month for a HIPAA add-on (Reported by source). Self-hosting removes a privacy contract with the platform vendor. However, your cloud host, phone carrier, and outside model providers may still need their own agreements unless you run open-weight models locally (Reported by source).

## 6. Where It Still Breaks and Disproof Test

Three clear evidence limits apply to this 2026 landscape:

- **Vendor authorship bias:** Two primary cost and lock-in articles cited here were written by Dograh, an open-source rival to Vapi and Retell. Published rate cards reflect November and December 2026 prices and change often. Also, self-hosting adds real server and engineer upkeep costs missing from a "$0 platform fee" cell.
- **Private valuation uncertainty:** New Market Pitch's 144-startup ranking mixes announced rounds with estimated ranges (Reported by source). PolyAI and Bland AI carry low-confidence estimates from prior rounds (Reported by source). ElevenLabs' $11.0 billion to $22.0 billion range spans its February 2026 round to an employee share sale (Reported by source).
- **The browser-demo blind spot:** A web-browser prototype runs at 16,000 sound samples per second, while most phone lines carry 8,000 samples per second (Reported by source). A crisp browser demo can still mishear messy addresses and stall on real phone interruptions.

**Disproof Test:**
Pick one real phone workload running at least 20,000 minutes per month for 90 days. Run two parallel setups on the same owned carrier numbers: one on a hosted Layer 3 platform (Vapi or Retell) and one on a self-hosted open stack (Dograh or LiveKit Agents). Track four numbers: total monthly cost including servers and engineer hours, 95th-percentile reply delay on 8,000-samples-per-second phone lines, dropped calls at peak hours, and hours needed to swap a speech model or carrier. If the hosted platform matches or beats total cost (including engineer time) and allows clean swaps without rebuilds, then self-hosting only pays off for strict data-location rules rather than everyday cost savings.

Note: Technical identifiers pinned in `research/external-frontier/SOURCES.json` include `API`, `STT`, `TTS`, `LLM`, `SIP`, `WebRTC`, `kHz`, `ms`, `HIPAA`, `BAA`, `SOC 2`, `PCI DSS`, `BSD 2-Clause`, and `Apache 2.0`.
