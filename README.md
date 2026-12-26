# Is AI Quietly Taking Over My Relationships?

**An N-of-1 study of how my AI usage relates to my social and real-life behaviour**

DSA210 Introduction to Data Science · Sabancı University · Fall 2026-27
Neslihan Ünal

> Status: data collection is complete. Data processing and analysis are in progress. Sections marked *(in progress)* will be filled in as results come in.

---

## Contents

1. [Abstract](#1-abstract)
2. [Introduction and Motivation](#2-introduction-and-motivation)
3. [Research Questions and Hypotheses](#3-research-questions-and-hypotheses)
4. [Data](#4-data)
5. [Ethics and Privacy](#5-ethics-and-privacy)
6. [Methods](#6-methods)
7. [Results](#7-results)
8. [Discussion](#8-discussion)
9. [Limitations](#9-limitations)
10. [Reproducibility](#10-reproducibility)
11. [AI Use Statement](#11-ai-use-statement)
12. [References](#12-references)

---

## 1. Abstract

I have used AI chatbots almost every day for about two years. In this project I use my own digital traces to study whether my AI usage goes together with less human interaction. I combine seven personal data sources (ChatGPT, Claude, WhatsApp, iPhone Photos metadata, YouTube history, my bank statement and a café app) into one daily dataset covering December 2024 to November 2026. I separate my WhatsApp chats into social and task related conversations, because project work increases both my AI usage and my messaging with groupmates. I use exploratory data analysis, hypothesis testing, regression and clustering to answer the question. *(Main findings: in progress.)*

## 2. Introduction and Motivation

Over the past two years, my most consistent relationship has been with a chatbot. It answers at three in the morning, never leaves me on read and has never once said "we need to talk." And I am not the only one. Since ChatGPT came out, I have watched AI slowly become the tutor, the personal trainer, the dietitian and even the therapist of the people around me, and a few of my friends have started calling it a friend.

At first, this did not surprise me. AI was already finding its way into education, health and work, so it seemed natural that it would find its way into our daily lives as well. But the more I heard people around me talk about AI as their tutor, their trainer or their therapist, the more one question stayed with me: is it possible that AI is quietly taking over our relationships too? And if it is, would I even notice it in my own life?

The headlines would suggest that the answer is yes. A widely shared Harvard Business Review analysis named "therapy and companionship" the top use of generative AI in 2025 (Zao-Sanders, 2025a), and a national survey found that 72% of U.S. teenagers had already tried an AI companion (Common Sense Media, 2025). However, the HBR ranking was built from Reddit posts (Zao-Sanders, 2025b), and when researchers looked at 1.5 million real ChatGPT conversations instead, they found a much calmer picture: practical help, information and writing made up nearly 80% of use, while personal self-expression was only a small share (Chatterji et al., 2025). In other words, on Reddit AI is everyone's therapist, but in the data it is mostly everyone's assistant.

This gap between what we fear and what we measure is not new. In the late 1990s, a Carnegie Mellon study found that families who used the internet more ended up talking less to each other, even though they mostly used it to communicate. The researchers called this the "Internet Paradox" (Kraut et al., 1998). The study was heavily debated, and when the same researchers returned a few years later, the effect had largely disappeared (Kraut et al., 2002). The internet, it turned out, was less of a home-wrecker and more of a new roommate that everyone needed time to get used to.

Today, AI has taken the internet's place as the main suspect. In a four-week study by the MIT Media Lab and OpenAI, the participants who chose to use a chatbot more each day also reported more loneliness and less socialising (Fang et al., 2025; Phang et al., 2025). Yet these findings are still early preprints, and they come with a classic chicken-and-egg problem: AI might make people lonelier, or lonely people might simply be more likely to turn to a chatbot.

Most of this research relies on surveys and a few weeks of observation, so it mainly captures what people *say* they do. As someone who talks to AI every day, I realised I had the chance to look at what I actually *do* instead. Every message I sent to ChatGPT and Claude, every text to a friend, a groupmate or a family member, every photo I took and every coffee I bought has left a timestamp behind, adding up to two years of digital receipts. This project goes through those receipts to find out whether, in my own life, AI has really been replacing the people around me.

Talk is cheap. Data, as it turns out, is not.

## 3. Research Questions and Hypotheses

While labelling my chats, I noticed that when I work on a group project, I talk to AI more and I also text my groupmates more, because the same deadline drives both. For this reason I look at social chats and task chats separately: the question is not only whether AI replaces people, but which people, and when.

**RQ1.** Is my daily AI usage related to how much I message people in social chats?
**RQ2.** Does my AI usage move together with my task related (project, work, club) messaging?
**RQ3.** Is my AI usage related to my real-life activity, measured by the days I go out and spend money, the days I go to a café and the photos I take?
**RQ4.** What kinds of "days" do I have, and how has their mix changed over time?

| | Null hypothesis (H0) | Alternative hypothesis (H1) |
|---|---|---|
| **H1** | Social messages do not differ between heavy-AI and light-AI days | I send fewer social messages on heavy-AI days |
| **H2** | Task messages do not differ between heavy-AI and light-AI days | I send more task messages on heavy-AI days |
| **H3** | Café days are independent of AI usage level | Café days are less common on heavy-AI days |
| **H4** | Camera photos do not differ between heavy-AI and light-AI days | I take fewer camera photos on heavy-AI days |

Heavy-AI and light-AI days are defined by splitting days at the median of daily AI messages. Significance level: α = 0.05.

## 4. Data

### 4.1 Sources

All data belongs to me and was exported from my own accounts.

| Source | How it was collected | Period | Size |
|---|---|---|---|
| ChatGPT | Official data export | Mar 2024 → Dec 2026 (daily use from Oct 2024) | 2,299 conversations, 19,100 of my messages |
| Claude | Official data export | Mar 2026 → Nov 2026 | 126 conversations, 1,457 of my messages |
| WhatsApp | Chat export from iPhone, one file per chat | Oct 2023 → Nov 2026 | 104 chats, about 75,000 of my messages |
| iPhone Photos | Metadata only, exported with `osxphotos` | Jan 2025 → Nov 2026 | about 8,000 items, of which 3,755 photos and 520 videos taken by me |
| YouTube | Google Takeout watch history | Nov 2022 → Dec 2026 | about 115,000 items |
| Bank statement | Card transactions exported from internet banking | Nov 2024 → Nov 2026 | about 1,700 payments (after removing transfers and fees) |
| Café app | 50 screenshots of account history, transcribed to CSV | Mar 2026 → Nov 2026 | 130 purchases |
| Life events | Sabancı's official academic calendar, my course syllabi and my own records | Whole period | 24 events in `data/life_events.csv` |

I count every message I sent to an AI tool, including messages that only contain a file or an image. Claude's export also stores automatic tool results as my messages; I removed those because I did not type them.

**Instinct** is an AI chatbot that I talk to inside WhatsApp (30 Oct → 30 Nov 2026, 158 of my messages). Its chat comes from the WhatsApp export, but I count it as AI usage, not as talking to a person.

### 4.2 Daily dataset (features)

Every source is turned into columns of one table with **one row per day** (Turkey time). The analysis window is **1 December 2024 → 30 November 2026 (730 days)**. It starts when my bank statement starts, so AI, WhatsApp, bank and YouTube data exist for every day in it.

| Role | Feature | Source |
|---|---|---|
| **AI usage** (main explanatory variable) | `ai_msgs`, `chatgpt_msgs`, `claude_msgs`, `ai_instinct_msgs`, `ai_night_msgs` | ChatGPT, Claude, Instinct |
| **Social interaction** (outcome) | `wa_social_msgs`, `wa_family_msgs`, `wa_people_texted` | WhatsApp |
| **Task interaction** (outcome) | `wa_task_msgs`, `wa_club_msgs` | WhatsApp |
| **Real-life activity** (outcome) | `bank_out_purchases`, `cafe_day`, `campus_day`, `camera_photos`, `selfies` | Bank statement, café app, Photos |
| **Staying in** (outcome) | `bank_delivery_online` | Bank statement |
| **Screen time** (control) | `youtube_videos`, `youtube_music`, `screenshots` | YouTube, Photos |
| **Context** (control) | `weekday`, `is_weekend`, `semester`, `finals`, `midterm`, `break`, `internship`, `club_role`, `life_change`, `incomplete_data` | Calendar, life events |

AI usage is the **sum of ChatGPT, Claude and Instinct**. My ChatGPT usage drops in 2026 at the same time as I start using Claude, so using only one tool would make it look like I stopped using AI when I actually switched tools.

### 4.3 Purchase groups

Every card payment is assigned to a group with a list of keyword rules (for example, coffee chains go to *cafe*). The rules contain shop names, so they stay private. Transfers, fees and bills are excluded because they say nothing about where I was.

| Group | Meaning | Payments |
|---|---|---|
| cafe | coffee shops | 343 |
| campus_food | university restaurants, canteens and vending machines | 418 |
| food_out | restaurants outside campus | 125 |
| groceries | supermarkets and markets | 306 |
| shopping | in-person shops such as pharmacies and clothing stores | 91 |
| transport | taxis, shuttles, fuel, public transport | 133 |
| delivery_online | food delivery and online shopping | 135 |
| ai_subscription | AI subscriptions | 12 |
| other | payments that matched no rule (mostly to individuals) | 144 |

The first six groups together form `bank_out_purchases`: a purchase in one of them means that I was physically out somewhere that day. Food delivery and online shopping are the opposite signal, a sign that I stayed in.

### 4.4 Chat categories

I labelled every WhatsApp chat by who it is with:

| Category | Chats | Examples |
|---|---|---|
| social | 47 | friends, friend groups, partner |
| task | 25 | project groupmates, course project groups, work |
| club | 18 | student club members and board groups |
| family | 9 | family members and family groups |
| service | 4 | reservations |
| ai | 1 | Instinct |

Only messages **I sent** are counted, because I do not control how much other people write.

### 4.5 Data quality and validation

- **Café data:** the app has no export option, so I took 50 screenshots and transcribed them into a CSV with ChatGPT. I validated the result in two ways. All 60 top-ups paid from my own bank account match my bank statement by time and amount (other top-ups were paid with other people's cards and cannot be checked this way). A random sample of 10 purchases and 3 complete screenshots were also compared with the original images, and all of them matched.
- **Photos:** not everything in my Photos library was taken by me. I removed 1,175 items from shared albums (they belong to friends) and about 750 saved images without camera information (for example pictures saved from WhatsApp). Screenshots are kept as a separate type.
- **AI timeline:** my bank statement shows the first Claude subscription payment on 29 March 2026, the same day my Claude chat history begins. This independently confirms when I started using Claude.
- **Missing data:** days without data because a service was not recording (for example, YouTube history was off from 24 Aug to 8 Sep 2026) are treated as missing, not as zero.
- **Time zones:** all timestamps are converted to Turkey time (UTC+3) before counting per day.

## 5. Ethics and Privacy

This repository is public, so it contains no raw personal data.

- All raw exports are stored only on my computer in `data/raw/`, which is excluded by `.gitignore`.
- Chats are replaced with IDs (`chat_001`, ...) and a category. No names and no message text are published.
- From the photo metadata I only use the date and the type, never locations or people.
- From my bank statement I only publish daily counts per purchase group. No amounts, balances or shop names are published, and the keyword rules that contain shop names stay private.
- Only aggregated daily counts are committed to this repository.

## 6. Methods

1. **Data processing:** one parser per source, then all sources are merged into the daily dataset.
2. **Exploratory data analysis (EDA):** time series of all variables with life events marked, distributions, weekday and hour-of-day patterns, and a correlation matrix.
3. **Hypothesis testing:** H1, H2 and H4 compare heavy-AI and light-AI days with the Mann-Whitney U test, because daily counts are skewed and not normally distributed. H3 uses a chi-square test of independence. Daily observations are not fully independent (one day is similar to the next), so p-values are interpreted with this in mind.
4. **Regression:** linear regression of `log(1 + wa_social_msgs)` on `log(1 + ai_msgs)`, yesterday's AI usage, screen-time controls, context controls and weekday dummies. The same model is fitted with task and club messages as the outcome. A negative AI coefficient points to substitution, a positive one to complementarity. The model is evaluated on a chronological train/test split.
5. **Clustering:** k-means on standardised daily features to find typical "day types" (for example, project-heavy days or social days), then a look at how their frequency changes over time.

## 7. Results

*(in progress)*

## 8. Discussion

*(in progress)*

## 9. Limitations

- **N = 1 and observational data:** the results describe my own behaviour and show associations, not causal effects.
- **Deleted chats:** I sometimes delete WhatsApp chats, so older history is incomplete. For this reason the analysis focuses on day-to-day variation rather than long-term trends.
- **Deleted personal data:** after major personal life changes, I deleted part of my messages and photos from 2022 to 2026. The data from these years is therefore incomplete, especially before 2025. This is one more reason why I focus on day-to-day variation instead of comparing years. I include the most recent life change (spring 2026) as a control variable and repeat the main results without the affected chat.
- **Photos:** my library contains very few photos from before 2025, so photo analysis starts in January 2025.
- **Purchases:** only payments made with my own card appear in my bank statement. Buying something, including a coffee, shows that I was out, not that I talked to anyone.
- **Message counts are a proxy:** a message count is not the same as time spent. One long prompt and many short ones count differently.
- **Screen time:** device screen-time data would have been the ideal control, but macOS only keeps about one month of it (checked: 30 Oct → 30 Nov 2026). YouTube watching is used as a partial replacement.

## 10. Reproducibility

The raw exports are private, so the parsers can only be run on my computer. Everything after that can be reproduced from this repository, because the processed daily files and `data/life_events.csv` are public.

```bash
pip install -r requirements.txt

# 1. Parse each raw export into a daily file (needs the private data/raw/ folder)
python src/parse_ai.py
python src/parse_whatsapp.py
python src/parse_bank.py
python src/parse_photos.py
python src/parse_youtube.py
python src/parse_cafe_app.py

# 2. Merge everything into one table (works from the public files)
python src/build_dataset.py
```

```
├── README.md
├── data/
│   ├── raw/          # private exports, never committed
│   └── processed/    # anonymised daily dataset
├── src/              # parsers and dataset building scripts
├── notebooks/        # EDA, hypothesis tests, regression, clustering
└── reports/          # figures and final report
```

## 11. AI Use Statement

In line with Sabancı University's guidelines on generative AI:

- **ChatGPT** was used to transcribe 50 screenshots of my café app history into a CSV file. The result was validated against my bank statement and the original screenshots (see section 4.5).
- **Claude** was used as an assistant for planning the project structure and for help with code and wording. I reviewed and ran all code myself, and all ideas/decisions about the research question, data and interpretation are mine.

*(This statement will be updated if AI is used in other parts of the project.)*

## 12. References

- Chatterji, A., Cunningham, T., Deming, D. J., Hitzig, Z., Ong, C., Shan, C. Y., & Wadman, K. (2025). *How people use ChatGPT* (NBER Working Paper No. 34255). National Bureau of Economic Research. https://doi.org/10.3386/w34255
- Common Sense Media. (2025). *Talk, trust, and trade-offs: How and why teens use AI companions*. https://www.commonsensemedia.org/research/talk-trust-and-trade-offs-how-and-why-teens-use-ai-companions
- Fang, C. M., Liu, A. R., Danry, V., Lee, E., Chan, S. W. T., Pataranutaporn, P., Maes, P., Phang, J., Lampe, M., Ahmad, L., & Agarwal, S. (2025). *How AI and human behaviors shape psychosocial effects of extended chatbot use: A longitudinal randomized controlled study* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2503.17473
- Kraut, R., Patterson, M., Lundmark, V., Kiesler, S., Mukopadhyay, T., & Scherlis, W. (1998). Internet paradox: A social technology that reduces social involvement and psychological well-being? *American Psychologist, 53*(9), 1017–1031. https://doi.org/10.1037/0003-066X.53.9.1017
- Kraut, R., Kiesler, S., Boneva, B., Cummings, J., Helgeson, V., & Crawford, A. (2002). Internet paradox revisited. *Journal of Social Issues, 58*(1), 49–74. https://doi.org/10.1111/1540-4560.00248
- Phang, J., Lampe, M., Ahmad, L., Agarwal, S., Fang, C. M., Liu, A. R., Danry, V., Lee, E., Pataranutaporn, P., & Maes, P. (2025). *Investigating affective use and emotional well-being on ChatGPT* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2504.03888
- Zao-Sanders, M. (2025a, April 9). How people are really using gen AI in 2025. *Harvard Business Review*. https://hbr.org/2025/04/how-people-are-really-using-gen-ai-in-2025
- Zao-Sanders, M. (2025b). *How people are really using generative AI now: The 2025 top-100 gen AI use case report* [Open-access report]. Filtered. https://learn.filtered.com/hubfs/The%202025%20Top-100%20Gen%20AI%20Use%20Case%20Report.pdf
- DSA210 lecture and recitation materials, Sabancı University, Fall 2026-27.
