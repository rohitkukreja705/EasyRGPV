# Interesting Tech 09 — Mistral 5: How Can a 422B AI Model Use Only 24B per Word? (Mixture of Experts)

Files: Tech09_MoE_Mistral5_long.mp4, Tech09_MoE_Mistral5_short.mp4
Playlist: Interesting Tech: Electronics, IT & CSE — https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

---

## LONG VIDEO

### Title
Mixture of Experts Explained: How Mistral 5 Uses Only 24B of 422B

### Description
Mixture of Experts (MoE) explained with the new Mistral 5 models. On 17 December 2026, Mistral AI released previews of Mistral 5 Flash and Mistral 5 Nano, two open-weight MoE models built with NVIDIA. Flash has 422.1 billion parameters, but only 24.1 billion are active for each token, which is 5.7 %. Nano has 95 billion, with 6.7 billion active. This video shows how that works: a router scores every expert for each token, only the top few run, and their outputs are mixed by weight. We work through one token step by step (softmax 0.46 and 0.23, rescaled to 0.67 and 0.33). We also calculate why compute drops about 17.5× while memory does not (the weights alone are 844 GB at 16-bit and 422 GB at 8-bit, so Flash needs 8 × H100 or 4 × H200), and why load balancing matters. Then three myths, what the per-token prices mean, and a quick quiz. 🤖

📄 Free Theory PDF (diagrams, worked router example, calculations, myths vs facts, viva Q&A, sources):
https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech09-MoE-Mistral5.pdf

⏱️ Chapters
0:00 422B parameters, only 24.1B per word
0:18 The news – Mistral 5 Flash & Nano (17 Dec)
0:35 Total vs active parameters
0:54 Dense transformer layer (FFN)
1:11 Mixture of Experts – the idea
1:26 Router example – top-2 of 8, softmax weights
1:45 Graph – active share + router scores
2:02 Compute follows active parameters (≈ 17.5× less)
2:21 Memory follows total parameters (844 GB → 8 GPUs)
2:43 Every token, every layer + load balancing
3:00 Myths vs Facts (1)
3:21 Myths vs Facts (2) – the licence
3:39 What it means for you – price per token
3:58 Quick quiz
4:13 Next Topic

✅ What you'll learn:
• The difference between a dense layer and a Mixture-of-Experts layer
• How a router uses softmax and top-k to pick experts for each token
• Why compute follows active parameters but memory follows total parameters
• How to estimate operations per token and GPU memory for the weights
• Three common myths about MoE models and open weights

⚠️ Note: The router scores and the 8-expert, top-2 layer in the video are a teaching example; Mistral has not been quoted here on its exact expert count. Model figures are from Mistral's docs and the news sources below. Prices are as published at launch and may change.

📰 Sources
• Mistral docs – Release note: Mistral 5 Nano and Flash public preview (17 Dec 2026): https://docs.mistral.ai/resources/release-notes/2026-12-17-mistral-5-nano-and-flash-public-preview
• Mistral docs – Mistral 5 Flash model card: https://docs.mistral.ai/models/mistral-5-flash
• DataCamp – Mistral 5 Nano and Flash (18 Dec 2026): https://www.datacamp.com/blog/mistral-5-nano-and-flash
• InfoWorld – Mistral 5 open-weight models put a $1B revenue gate on enterprise use (18 Dec 2026): https://www.infoworld.com/article/4263203/mistral-5-open-weight-models-put-a-1b-revenue-gate-on-enterprise-use.html
• Analytics India Magazine – Mistral 5 is Europe's answer to DeepSeek, Qwen and Kimi (18 Dec 2026): https://analyticsindiamag.com/ai-news/mistral-5-is-europes-answer-to-deepseek-qwen-and-kimi
• Background: Mixtral of Experts paper (2024): https://arxiv.org/abs/2401.04088

▶️ Next: Mini Projects 02 – Water Level Indicator
📚 Full playlist (Interesting Tech: Electronics, IT & CSE): https://www.youtube.com/playlist?list=PLEtuzjdbBOVM

🔔 Want AI news explained down to the maths? Subscribe — a new tech explainer every day!

#MixtureOfExperts #AI #Mistral
#LLM #MachineLearning #ComputerScience #RGPV

### Tags (Show more → Tags)
mixture of experts explained, moe model, mistral 5, mistral 5 flash, mistral 5 nano, total vs active parameters, how llm works, router top k experts, sparse model ai, open weight model, ai model gpu memory, transformer feed forward network, cse trending tech, ai explained for students

### Settings
• Audience: No, it's not made for kids
• Category: Education
• Language: English
• Altered or synthetic content: Yes — AI voice clone of the creator's own voice (this render used the Kokoro AI voice fallback, because the voice repo was not attached; still set this to Yes)
• Thumbnail: upload Thumb_Tech09_MoE_Mistral5.jpg (sent with the videos)
• End screen: Subscribe + "Best for viewer" video (outro is ~19 s, Subscribe box lower-right)
• Playlist: Interesting Tech: Electronics, IT & CSE (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)

---

## SHORT

### Title
422B AI Model, Only 24B Works per Word?! 🤖 #shorts #ai

### Description
Mistral 5 Flash (released 17 Dec 2026) has 422 billion parameters, but only about 24 billion are active for each token. A router scores the experts and only the top few run, so it computes like a small model but must store all 422 billion. 🤖
Full video + free theory PDF on the channel 👆
📄 PDF: https://github.com/rohitkukreja705/EasyRGPV/blob/main/07-Interesting-Tech/Tech09-MoE-Mistral5.pdf

#shorts #AI #MixtureOfExperts #Mistral #LLM #ComputerScience

### Settings
• Related video (in Short's upload screen): link the long Mixture of Experts Explained video
• Playlist: Interesting Tech: Electronics, IT & CSE (https://www.youtube.com/playlist?list=PLEtuzjdbBOVM)

---

## Weekly scheduling tip
2 topics per day: long videos at 6:00 PM and 8:00 PM, Shorts at 1:00 PM and 4:00 PM. Upload with Visibility → Schedule, and add both the long video and the Short to the playlist.
