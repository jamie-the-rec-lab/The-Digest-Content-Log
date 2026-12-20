<!--SUMMARY-->
## Actionable summary
**Guest:** Diogo Almeida, cofounder and CEO of TypeSafe AI, the company behind the Jev decision model, and an early researcher on RLHF, the training method behind chat models  ·  **Show:** AI & I (by Every), 16 Dec 2026
**Tags:** ai, ai product, ai agents, machine learning, product strategy, startups, founder stories, future of work

**When to use this:** You are deciding which tasks an AI can be left to run unattended and which still need a person checking the output before it goes out.

**Big idea:** Chat models are trained to please the person reading them, which makes them convincing and polite but unreliable at decisions, so unattended automation needs a different kind of model and a much higher bar for reliability.

**Frameworks & plays:**
- Sort every AI task into "human in the loop" or "run in the background" before you trust it. Almeida says language models are "by construction incredible at the human in the loop stuff", such as a research report that lands at roughly the 85th percentile, and that a demo is "extremely different" from something reliable enough that no human ever does the task again.
- Treat a draft and a full send as two different jobs. Dan Shipper lets AI write many of his emails, and Almeida still counts that as human in the loop because a person looks before anything goes.
- Check the facts in an AI-written message, not the tone. Almeida says chat models are reliably polite but sometimes drop the "couple of bits of information in the email that are like really critical to communicate".
- Do not mass-send AI-written outreach. Almeida argues it only pays the sender because the cost lands on the reader, and the result is that inbound gets ignored: "at least I ignore it all".
- Use a decision model as a "smart if statement" inside software. It returns probabilities, not paragraphs, and he suggests it for strict control of resources and for double and triple checking things.
- Sanity-check an automation claim against easier work. Almeida points out that accounting has had heavy financial incentive to automate and, to his understanding, still has not been, so harder tasks sold as solved deserve doubt.
- Write a precise north star for a team. He says precision decides what gets prioritised, and that optimising a chat product for monthly active users produces unwanted behaviour.

**Data & benchmarks:**
- Dan Shipper's rough, hedged estimate is that Jev was "500 times cheaper and like 300 times faster or whatever" than the large language model Every would otherwise have used for the same tasks.

**Contrarian take:**
- Almeida says intelligence benchmarks reward bad actors, that the last model launch to underpromise was ChatGPT, and that he would not pre-train a language model even if handed a billion dollars.
- He believes the industry was set up for an AI winter because the promised automation of work is "extremely debatable", while coding help and research queries are not.

**Steal this (do tomorrow):**
- List the AI tasks in your team and mark each one as draft for a human or full send, then move anything with real stakes back to draft.
- Before sending an AI-drafted candidate or client email, check the two or three facts that must be right, such as dates, names and terms.
<!--/SUMMARY-->

# Jev’s Cofounder Doesn’t Hold Back on Modern AI

- **Podcast:** AI & I
- **Channel:** Every
- **Date:** 2026-12-16
- **Duration:** 49:11
- **URL:** https://www.youtube.com/watch?v=NcPZTut0xPo
- **Fetched:** 2026-12-20
- **Source:** YouTube captions via TranscriptAPI (en)

## Episode description

Subscribe to Every (free for 14 days): https://every.to/youtube-every-offer?utm_source=youtube&utm_campaign=podcast&utm_content=diogoalmeidaepisode

Why would someone who helped build ChatGPT leave OpenAI to build something completely different?

On this week’s episode of The Every Podcast, Dan Shipper sits down with Diogo Almeida, an early researcher in reinforcement learning from human feedback (RLHF) and the cofounder and CEO of TypeSafe AI, the company behind Jev. Almeida explains why training models to please people can make them worse at making decisions. 

They also discuss what it would take to trust AI to run without human oversight and why Almeida is more optimistic than he once was about AI delivering on its economic promise.

Lovable lets your team build the tools it actually needs, on top of the systems you already use. Start at https://lovable.dev

Links to resources mentioned in the episode:

• Diogo Almeida: https://x.com/CompleteSkeptic
• TypeSafe AI: https://typesafe.ai/
• Jev: https://jevai.net/
• Every's Mini-Vibe Check, "TypeSafe's Jev Judged Everything I've Written in 0.7 Seconds": https://every.to/vibe-check/mini-vibe-check-typesafe-s-jev-judged-everything-i-ve-written-in-0-7-seconds
• InstructGPT paper, "Training language models to follow instructions with human feedback": https://arxiv.org/abs/2203.02155

00:00 Introduction
03:26 Why the AI industry overpromises and underdelivers
08:13 What a good North Star looks like, and how OpenAI's and Anthropic'

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=NcPZTut0xPo&t=0s)** My uh team is constantly trying to rein me in. Got it. And actually they gave me one of the greatest compliments the other day. They were like, "No one would ever call you a narc." And I'm like, "Hell yeah." That is incredible.

**[0:13](https://www.youtube.com/watch?v=NcPZTut0xPo&t=13s)** Is no narcs part of the culture, even if it's not explicitly said.

**[0:17](https://www.youtube.com/watch?v=NcPZTut0xPo&t=17s)** We are very welcoming of wild and crazy ideas. I think our real brand is bravery and irreverence.

**[0:25](https://www.youtube.com/watch?v=NcPZTut0xPo&t=25s)** Welcome to the Every Podcast. I'm Dan Shipper

**[0:28](https://www.youtube.com/watch?v=NcPZTut0xPo&t=28s)** and I'm Natalia Cano.

**[0:29](https://www.youtube.com/watch?v=NcPZTut0xPo&t=29s)** Dioga Almeida, the founder and CEO of Typesafe, who makes Jev the AI model, came onto the show absolutely gunslazing, and basically said all of modern AI is And I've made something that is not  that is actually valuable, that you can actually make powerful, reliable software with that is AI, but is different from a language model. Do has been in AI for a long time. He was at Google Brain. He was one of the uh engineers that helped make Chad DBT possible. So, it's really interesting to hear what he has to say about uh his bet on the future of AI. When JF came along, our engineers were so excited to try it. But um to the non-engineers on our team, myself included, I wasn't always clear what it was or how it worked. Could you explain?

**[1:24](https://www.youtube.com/watch?v=NcPZTut0xPo&t=84s)** So, Jev is a decision model and you can think of it like a smart if statement. Say something like, "Help me pick which dish I would like best on this menu and get back not a paragraph or a set of sentences like you would with a language model, but a set of probabilities that you would like a particular dish."

**[1:41](https://www.youtube.com/watch?v=NcPZTut0xPo&t=101s)** Over the past few years, we've gotten comfortable learning how to talk to AI that speaks to us via words. And it's kind of fascinating to consider that there could be AI that speaks via numbers. One of the key terms that you use in the conversation is RHF. Can you define that for us?

**[2:00](https://www.youtube.com/watch?v=NcPZTut0xPo&t=120s)** So RHF stands for reinforcement learning through human feedback. And it's basically how language models learn to speak in a way that humans like. And what he discovered in being one of the creators of RHF is that the more you make a model easy to talk to, the less good it is at making decisions. Maybe I don't want to make a model that's good at talking. I just want to make a model like Jev that's super super fast and super smart only for decisions.

**[2:32](https://www.youtube.com/watch?v=NcPZTut0xPo&t=152s)** The future that I thought was so certain with LLMs being the end all be all is suddenly in question.

**[2:39](https://www.youtube.com/watch?v=NcPZTut0xPo&t=159s)** Let's get into it. In my, you know, three or four years of really covering every single Frontier model release, Jev's launch is the only new model from a Neolab that we've ever covered that I thought was really good. and and that that wasn't that wasn't an LLM like new model not an LLM

**[3:13](https://www.youtube.com/watch?v=NcPZTut0xPo&t=193s)** not from like Google Anthropic OpenAI and like actually fantastic it's the only example that I can imagine or I can remember and I'm curious about why and how you actually did that

**[3:26](https://www.youtube.com/watch?v=NcPZTut0xPo&t=206s)** I'll get a little spicy then if that is okay but I will also answer the root of the question number one I think the AI field has so much overpromise underdeliver and this makes sense when you're competing on attention, you know, like when you're competing on attention by construction, you need to be like quite extreme and it's very hard to do that via genuine merit because it takes a long time to have what I would describe as technological shock and awe, which is what we did have because we were not playing that attention game. If we were worried about, you know, milking every last bit dollar of fund raise we could get at the seed, we would be doing like hypy stuff and trying to like get attention and, you know, try to time it exactly such that we fund raise at peak attention or something like that. And I think that's the game that basically everyone in AI is playing right now. Um, ex except for us perhaps may you know other people can judge that. I actually think that even the Frontier Labs, they very rarely underpromise. I think it's just their models are impressive when it feels like they've met the promise. And I would actually argue that it they feel impressive even when they slightly um

**[4:38](https://www.youtube.com/watch?v=NcPZTut0xPo&t=278s)** underperform because it's quite rare that they actually perform relative to their story. Again, due to this like somewhat uh I I hope I can curse in this like  up attention environment. So uh I think that like the you know like we've been put into a game where everyone is highly encouraged to defect and exploit and do these things that are kind of bad for everyone. This is also why I'm like anti- you know intelligence benchmarks. I feel like they are just this bad this thing that require rewards bad actors and punishes the people who need the spirit of the benchmarks the most. So very sad thing and we are hoping because we made a new frontier we can set the rules of the game differently than it is for LLMs and I actually would make the claim that the last LLM launch that underpromised compared to its delivery was probably chat GPT. Uh everything else since has been like we are the greatest thing ever. And um I think that that is in my best explanation hindsight why our launch popped off.

**[5:38](https://www.youtube.com/watch?v=NcPZTut0xPo&t=338s)** And uh to go back to the original question man this is a long long answer to that. I think that we just

**[5:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=345s)** accurately identified like a massive need and not just did that because many of the copycats kind of sort of identify a similar needish. Um, but we worked really really hard to actually provide the guts to make it like just really good and useful, which again is very hard to do in hyper competitive rushed mode. And I think that's how we're going to be continuing to work. Like giving unbelievable  about like the most boring of things. Like we are even talking about like for future model launches like like how do we even launch these because it's going to be so unbelievably boring, you know? Like the model is slightly better at everything, right? Like like isn't that isn't that lame? It's kind of like a minor version, but I think that's what the world needs.

**[6:34](https://www.youtube.com/watch?v=NcPZTut0xPo&t=394s)** like more of these minor versions that are not like pure hype uh but more like substance addressing the root thing rather than here's a new shiny thing go play with it and make demos that cannot be turned into like a production application. I'm curious,

**[6:51](https://www.youtube.com/watch?v=NcPZTut0xPo&t=411s)** you know, we just to poke in on that question a little bit more because you're talking about bravery and irreverence and giving no

**[6:58](https://www.youtube.com/watch?v=NcPZTut0xPo&t=418s)** And what I'm what I really want to know is like how do you build and launch a new model and a new neolab that anyone actually pays attention to because it's actually good. And what I heard so far is like we identified a real need and we gave a  to to solve it.

**[7:15](https://www.youtube.com/watch?v=NcPZTut0xPo&t=435s)** But I want you to go deeper into that. Like I'm sure there's a bunch of stuff in there that I would never know that because everyone anyone can say that. I could say that about our product and I want to hear

**[7:26](https://www.youtube.com/watch?v=NcPZTut0xPo&t=446s)** what are the things that I might not know about that process

**[7:29](https://www.youtube.com/watch?v=NcPZTut0xPo&t=449s)** that let you be as excellent on that launch with that new model as you are.

**[7:35](https://www.youtube.com/watch?v=NcPZTut0xPo&t=455s)** I'm not sure if this addresses your root question, but maybe I can try to like cook a little bit deeper in here. Uh, and actually I think a question that maybe um is somewhat adjacent to yours that is a fun one to dig into, but I think actually we would spend like the whole podcast talking history if we did was how was this not launched by the labs, you know, like that is like somewhat adjacent.

**[7:57](https://www.youtube.com/watch?v=NcPZTut0xPo&t=477s)** It's a Yeah, I like that too. It's a it's a related question that's important.

**[8:02](https://www.youtube.com/watch?v=NcPZTut0xPo&t=482s)** Yeah. And it's a lot about Oh, man. This is a hard one. This is such a hard question to like answer succinctly. Um,

**[8:11](https://www.youtube.com/watch?v=NcPZTut0xPo&t=491s)** just cook, man. We We've got time.

**[8:13](https://www.youtube.com/watch?v=NcPZTut0xPo&t=493s)** Okay, so number one is like figuring out what the north star is. Like figuring out a northstar direction is incredibly incredibly hard. Like as far as I can tell, OpenAI does not have like a good north star for their API product and like a medium one for their chat product. Um, it's it's very very hard and it's like extra super hard when you're like rotating people in and out of the org because it takes like a particular vision for that and the people who made that northstar for OpenAI are not around anymore. From the outside, it seems like Anthropic has a lot more of a northstar like they're building towards this consistent vision, but the level of precision you can have on that is makes a massive massive difference in what you prioritize and deprioritize.

**[9:00](https://www.youtube.com/watch?v=NcPZTut0xPo&t=540s)** How would you name that before we get to you guys? How would you name a the northstar of let's say anthropic so I can get an an example of what a good northstar is in my head?

**[9:10](https://www.youtube.com/watch?v=NcPZTut0xPo&t=550s)** Uh I'll give one caveat that northstars adapt over time and they like are very much uh um they should be in sync with reality and I would say that last year their northstar was accelerate AI coding which around last year's time did not seem like the best bet. it was not clearly the best bet, right? It was it wasn't until um claude code was put in distribution for the training models where it was like holy  a major use case and now it's kind of still in that direction of accelerated coding and also in like somewhat of the RSI direction recursive uh super self-improvement super intelligence uh

**[9:49](https://www.youtube.com/watch?v=NcPZTut0xPo&t=589s)** self-improvement

**[9:50](https://www.youtube.com/watch?v=NcPZTut0xPo&t=590s)** self-improvement I think is is that one and um that seems to be like a fairly um reasonable northstar I I wouldn't pick it for myself but it is at least logically consistent. And then with OpenAI, you have like the side bets like the Sora, the voice models, um even OpenAI's decision model copying codecs with like the code stuff. And a lot of their Northstar pre-coding agents was optimized for monthly active users. Um which is, you know, like the exact root problem perhaps of what Facebook did. Um, and that results in local optimization of perhaps unwanted behaviors because what else can you do when you have this chat application without a visionary up front in it? So, uh, I would guess that there's like different levels of precision there.

**[10:38](https://www.youtube.com/watch?v=NcPZTut0xPo&t=638s)** That kind of makes sense as approximate northstars from the outside.

**[10:41](https://www.youtube.com/watch?v=NcPZTut0xPo&t=641s)** Yes.

**[10:41](https://www.youtube.com/watch?v=NcPZTut0xPo&t=641s)** Yeah. And our northstar or my northstar because I this has been my northstar for a lot longer than type safe has existed has been this machine native intelligence is like my phrase for it now. Like if you imagine AI was this black box that you like make calls to and you asked what would the output of this be for? Would it be for like humans and humans to read and humans to be pleased or would it be on the insides deep in the guts of systems kind of like a deep you know neuron in the brain rather than like a sensory organ to like output speech or input vision or something like that. And my conclusion at the time back, this is like a little bit before chat GPT was launched and I was like still dealing with a heartbreak of how uh underwhelming RHF was. I figured that there will be like many nines more usage of like the deep in the guts brain AI than the human centric uh but you know surface level sensory organ AI. And we I was just like holy crap.

**[11:42](https://www.youtube.com/watch?v=NcPZTut0xPo&t=702s)** You know, this is the root cause of why RHF has been so underwhelming despite its incredible seeming promise that really started with chat GBT a and has resulted in like the world of today where you get models like solving millennium prize problems in math yet software is essentially unchanged, right? Like like that is not what you would expect if you like were zooming on the field at the outside. And the excuses that people make of today like oh it's a diffusion problem or oh for some reason this is like way easier than other things. I think that this that just doesn't that's not intellectually consistent. Hi, I'm Douglas Brundage, head of marketing at EveryY, and you're about to see a short excerpt from my conversation with Max Kyle, GTM sales lead at Lovable, where he's grown the sales team across Stockholm, London, Boston, New York, and San Francisco. We're going to be discussing how ambitious professionals can build their own tools in an AI native workspace. Thank you to Lovable for sponsoring today's episode of the Every Podcast. And hi, Max.

**[12:50](https://www.youtube.com/watch?v=NcPZTut0xPo&t=770s)** Hey, what's up? Great to meet you. If someone's listening and they think, I'd like to build my own tools at work, where do you start?

**[12:58](https://www.youtube.com/watch?v=NcPZTut0xPo&t=778s)** Well, I actually think it's way easier than people think. So, how the way I would get started is look at your renewal list. Um, look what renewals are coming up next quarter. How much are you paying for some of these tools? Um, and how happy are you with them? And then pick the one you don't like. And that's pretty expensive. And that can usually be a good starting point. and then try and rebuild it and and you'll be impressed with how far you get. But yes, if you've identified this tool, my recommendation is turn on voice mode and just tell Lavable, hey, I have this tool that's up for renewal. I'm paying a lot of money for it. Um, and I think it's not really serving what I needed to do. Can you do a better job of building this? And from there, you start an amazing conversation with Loveable that will ultimately end up as a plan to replace that tool.

**[13:43](https://www.youtube.com/watch?v=NcPZTut0xPo&t=823s)** Thank you to Lovable for sponsoring today's episode of the Every Podcast. And now back to the pod.

**[13:50](https://www.youtube.com/watch?v=NcPZTut0xPo&t=830s)** Why is RHF underwhelming?

**[13:51](https://www.youtube.com/watch?v=NcPZTut0xPo&t=831s)** I'll give like an example of like its first couple of use cases and then I can talk about like the symptoms of what that would do. So when we first got it working, we were like, "Holy crap, it is surpassing human level at this extremely human task of given instructions, give response back." Like as far as it could me we could measure it. It is super human at this. And we're like, "Isn't that the most general form of human interaction?" Um and also it is surpassing median human level and something like half the humans are dumber than this median level thing and they can do a whole lot of extremely valuable things. Imagine if they had like no, you know, no problems with Boredom, infinite hard work and were like hundreds of times cheaper. And that was the original um excitement when we first launched these instruction following models. And it ended up being basically not used for any automation almost 100% used only for uh copywriting, you know, writing like long spam web pages. Like it would be what we now call slop, but slop didn't really exist back then. And I believe that slop existing right now and becoming a major part of the world is a direct effect of RLHF's performance profile. It is very

**[15:05](https://www.youtube.com/watch?v=NcPZTut0xPo&t=905s)** convincing, right? But it doesn't make decisions well. So you cannot trust it to make decisions with stakes for you because you know that would be expensive or or disastrous. But if you put all the stakes on someone else like your readers, actually this can result in a net positive EV thing. Uh expected like the expected value for you is positive if you just spam the entire world with like crappily written inbound emails. But then this results in like this horrible, you know, dash equilibrium of everyone having to do this and now all inbound spam is like or at least I ignore it all. I would hope everyone ignores it all. And it's just this like really bad outcome for everyone. And like the tragic part of that is that if this was a technology that was just like a slop cannon, you know, that is just tragic. You know, like technology sometimes doesn't change the world for the better. But the the to me the big problem is like AI is clearly so incredibly awesome and it's kind of hard to square that with its underwhelming reality. uh even today for almost the whole world except for software engineers who have like a pretty sick experience with AI you know I think it's it's pretty cool where is all AI making

**[16:23](https://www.youtube.com/watch?v=NcPZTut0xPo&t=983s)** people's lives better and the point I like to make is that AI and technology generally is not hated this is not intrinsic of technology it's not like you know the world is lit and SF is the only cultured place people care and like technology when it makes their lives better people I think normally feel positive about whimos people love alphafold um because these are meant to make their lives better rather than like continuously blast them with these negative EV slop while also like having like a weird narrative that I I don't think normal people believe at all. But it's kind of annoying to keep hearing about it.

**[16:56](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1016s)** And it seems like your response to this is I want to build the machine guts intelligence instead of the sensory organ. And I think we can go back and forth. Like my personal feeling about current LLM technology is like there's incredible amounts of potential for people and it's not just sort of like slap cannon stuff. But I see what you're saying just to like grant that for a second. Why uh why do you care about the machine guts?

**[17:22](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1042s)** Okay, I'm going to I actually need to double click in what you said a little bit. Okay, but I'm down to talk about machine guts, too. Great. I've heard this narrative a bunch of like if all the labs just stopped making models better, we would have enough technology to like keep cooking on crazy stuff for many many years. Um, it sounded like that was the direction that you were kind of hinting at.

**[17:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1065s)** I think that might be one consequence of the thing I'm I believe, but it's not the main point.

**[17:52](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1072s)** That is fair. And maybe I'm not addressing your main point exactly, but I will give like a tiny tiny counterpoint that I feel very strongly about is that making things for demos or things that are unreliable is extremely different from making it so reliable it can be like trusted for like automation like run in the background. I don't want a human to ever do this thing again. Automation can be very small, you know, like twisting bottle caps on bottles or stuff like that. In general, automation is very small and our models are optimized to do very small things. was incredibly reliably. Um, but um, I get the sense that very few of those things are actually happening today. Um, like things that truly just work and run in the background.

**[18:35](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1115s)** Do you believe that? And

**[18:36](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1116s)** like I

**[18:37](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1117s)** do I believe that

**[18:37](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1117s)** I find I I definitely feel the

**[18:40](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1120s)** look I just made a demo that seems like it just one-shotted

**[18:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1125s)** this oneshotted Salesforce like Salesforce is going down you know and you're like actually there's there's like a lot of stuff that uh it's different from the demo

**[18:53](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1133s)** and

**[18:54](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1134s)** I mean I I think most of the examples you're bringing up in terms of automation are about software and I do absolutely feel like um I don't know just a simple example persistent agents my dot is like handling lots and lots of stuff that

**[19:09](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1149s)** uh that ordinarily I would have to deal with and I you know we see plenty of examples internally we definitely use Jev and I think Jev is amazing but we also see examples internally of using LMS for many many creative like important non-stop tasks that would have been impossible without them and that feel like they're

**[19:28](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1168s)** um they're not just like a hypy Twitter demo.

**[19:30](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1170s)** Yep. I I do think that there's a number one a distinction between like human in the loop stuff versus uh like run in the background stuff. I think that they are by construction incredible at the human in the loop stuff and I use LMS all the time for that. Like I love that I can just like make deep research reports on the randomest things and get like this like 85th percentile thing that is you know it might be wrong but it's like it's pretty good and it's it's probably more accurate than if I talked to like a decent expert at a thing. Um, so, uh, I think that that's that is very different than like actually running things in the background. I think dots and claws and grock bots are, uh, and maybe even instinct. I actually have never seen instincts interface, but I hear they're very good. Um, are instances of like attempting to turn this human in the loop thing into something that runs more in the background. And I truly I actually don't want to shield Jeev right here. And I don't care what actually is used to make stuff work. I truly hope it works, but I think it's very hard to tell if it's trustworthy enough while you're like in, you know, in the middle of like the the hype wave and the

**[20:39](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1239s)** hurricane. Like I think a lot of people would have said very similar things about uh OpenClaw um a couple of months ago. And it it takes a it takes a while to feel the friction of reliability. And you know it it'll probably take a while for you know the world to like settle on like hey it is not trustworthy enough for these tasks. It is trustworthy enough for these tasks. Let's stick to these tasks and mostly focus on that. I see what you're saying to it in the sense that um you could probably get an LLM to do anything if you had sufficient time and compute and resources

**[21:19](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1279s)** or bravery to let it run at your

**[21:22](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1282s)** exact irreverence maybe. Um,

**[21:23](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1283s)** no, no, no, no, no, that that's not irreverence. Like I care a lot about reliability and like uh I do think that we need, you know, caring about like the tail consequences is very important for automation. But go ahead.

**[21:37](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1297s)** And I think maybe one of the things I'm hearing you say is once you start to get the stuff in production, you start to realize that there are edges to the performance that you're you you expect from it that you probably couldn't have anticipated, but you're starting to see. And if you're faced between if you're faced with uh uh improving the current architecture, knowing what you know about how to improve it or being like, "Hey, we should probably just use a decision model," it becomes more clear that there's a new category of thing that you you're going to need. And maybe it was clear to you from from the beginning, but but for for most people who are playing out this paradigm, it's not it's not clear until you start to see it.

**[22:13](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1333s)** That makes sense. And again, not here to to necessarily shill Jev. Um it is I I again just want software to work and I think that you know even the most sophisticated of like personal agents should have a mixture of things and I would guess by cost most of that would be string models and not decision models and that is great because it's a very human in the loop ccentric thing like I think that you know decision models should be used for like really strict control of resources for example and like double triple trick double triple checking things. I do think that there's it's not entirely unpredictable because we can have an understanding of like what is the spectrum of like easier and harder tasks and we can figure out like hey if there's lots of financial incentive to automate a task that seems easier than the tasks we're automating perhaps those harder versions are not going to work for reasons that maybe we don't know the exact reason but we could kind of predict that they wouldn't work and you know my example of this is I think there's been a lot of incentive to automate accounting to my understanding that has still not succeeded like you know I don't want to insult accountants

**[23:19](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1399s)** at all and actually I perhaps can't even because I don't fully know what a day-to-day of an accountant is and I won't pretend to do so but my understanding is it's a lot easier than a lot of the math that people think is totally solved by LLMs and if a company cannot trust you know it to do accounting on its you when the company is entirely built around accounting or like trying to automate accounting to some extent um like would I trust it for my personal accounting. I guess that's a riskreward trade-off that I I wouldn't take cuz I'm more conservative with these things, but maybe some people will. And just like Open Claw has like a long tale of users who used it even when it was less popular. Uh the the personal assistants, is there is there a word for what the Grockbots of the world are?

**[24:04](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1444s)** Persistent. Perhaps

**[24:06](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1446s)** persistent agents. Yes. Maybe these are going to be continued to be used by like the bravest, most risk tolerant um people or the ones who have like best programmed their thing to take care of their needs.

**[24:16](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1456s)** You're painting this vision of we've got human in the loop RHF models that are good at talking to people and then there's this other thing instead of the sensory organ the like neuron or the machine gut. Where we started with this question is how did you possibly make a model that's not an LOM actually like work and take off? And you said your northstar has been for a long time the machine guts and and the machine guts intelligence. So I want to understand why like personally why.

**[24:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1485s)** Hell yeah. Cool. Uh I'm going to double click on one more thing you said then I'll answer this question for real. The the thing I would double click on is I don't see system one models as like direct competition to LLM per se. I see them as two different shapes of intelligence that can be used at different abstra abstraction levels and have completely different use cases and I generally do not expect Jev I think it would be kind of like weird to so if Jev ever directly competes with an LLM it means that you're jamming the LLM into like the shape where it doesn't belong. I would expect the general comparison to be, you know, Jev like models plus code plus maybe some LLMs in narrow parts versus like this whole LLM while loop with sometimes tools. And I think that would be the fair comparison. And it will take a while a long while for people to figure out what the code for that look like. And there will probably be many different forms of that code with many different trade-offs. I I just want to like say I don't see it as black and white, but I do see it as different ways to interact with this incredible like distilled cognitive essence, which is what AI is. And I think that is the the

**[25:57](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1557s)** tragic part and how it all started was really fascinating and wild and like I I think I can explain it better at the time, but I had to like deduce all of these things from playing with it. It's like hey like obviously you need to speak the language of code and you know speak the language of types in order to integrate into automation and applications because code is the language of automation. I hopefully that's not controversial and for some reason speaking the language of types for the models made them unbelievably dumber.

**[26:27](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1587s)** You know it's it's it's kind of incredibly wild how much dumber they make it. And this is a very weird thing to me because I've trained a lot a lot of string models and I've I've made them sing in all sorts of ways. Some ways even like you know I probably can't even talk about because I was technically a safety researcher. Um, like I I've done it a lot and I seriously thought this whole project would take a week back in the day, but it turns out it's actually really really hard to make models make like use as much cognitive capacity they can just to reliably make decisions because they are so optimized for making things that look plausibly correct and true. the it's this effect with like chat GPT where like you would not trust me to write an email for you more than chat GPT if the goal was to be polite in my opinion. I wouldn't write the politest emails but if it needed to be factually correct and reflect your wishes like you would probably trust me over chat GPT cuz I'm guessing you don't have chat GP write your emails right now but you maybe would trust an assistant.

**[27:32](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1652s)** You do all of them?

**[27:33](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1653s)** Not all of them but a lot of them. And like but like drafts is different than send

**[27:39](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1659s)** uh full send without

**[27:41](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1661s)** without me like looking at them but it sends a lot without with like uh

**[27:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1665s)** I count that as still human in the loop. Um I mean like it's not fully running in the background and but like you could trust a human to do it. I would guess.

**[27:53](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1673s)** Mhm.

**[27:54](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1674s)** Maybe you could. Um I would trust a human with my emails.

**[27:57](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1677s)** There are some emails that I would let Chhatt send for me for sure. Uh but we're definitely not at a point where like I could hand off as much as I would to a human.

**[28:04](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1684s)** Yep. A and also like that is weird because some things it does incredibly reliably like being polite. Uh but some things incredibly unreliably like the simple like you know like there's a couple of bits of information in the email that are like really critical to communicate sometimes and it for some reason doesn't communicate those parts even though it gets everything else really well.

**[28:23](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1703s)** I'm just so curious about this. Once you try to get a language model to make decisions, it gets stupider because it's so concentrated on making things that sound good. And there's something. What does that say about language and the relationship between like language and logic or whatever you think the this underlying substrate of a decision is versus language?

**[28:48](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1728s)** I actually maybe I'm like too antilinguist here. I don't think it says anything about language per se. It says everything about what your north star is. So RLHF's north star is please humans. All of the math around it is made to please humans. This is not like an accident. It is not like a universal fact that we've like deduced. It is something we designed to optimize for human preference or human feedback depending on how you want to see it. And it just so happens that there's asymmetrically some bits of information that are a lot more important for that than other bits of information. when you look at the the the thing you reward for and the thing you optimize for when you like get down into like the actual math and I would actually guess this says more about optimization than language and everyone in who works with humans who who does a lot of optimization knows you get what you optimize for right uh like it is no surprise that the hugging face attack is happening happened for anyone who knows how these models work because they are optimized for that right it's like a natural natural consequence of how they've been trained and you can extrapolate from that.

**[29:58](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1798s)** Similarly, it's a natural consequence if you optimize for you know text and language. You're not using the full power of your brain and to get the thing that actually matters for run in the background automation which is why we will always let me push on that a little bit because I so I see what you're saying and also I could imagine a scenario. So for example, when you train a language model on code, it tends to get better uh on things that are not coding related. So like often there are like things that translate from one domain to another, from coding into language, for example. Um

**[30:33](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1833s)** yep.

**[30:34](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1834s)** And so for me, I'm sitting here being like, well, decisions, you would expect that good decisions would somehow correlate to the way that we talk to each other. And so I could see a world where optimizing for decisions would like make the way that the model talks better. I think it's so interesting that you found that that's not true.

**[30:56](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1856s)** It's actually calibration is the hard part, not the decisions. So calibration would be like being honest about where you're at. And that has nothing to do with language. Actually, for language, you're highly highly encouraged to not be calibrated because that means that um it becomes very easy to tell when you're totally off.

**[31:20](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1880s)** Um this actually reminds me of this uh not sure how much of an enjoy you are of Yan Laku in presentations. He has this slide that people love to bring up in both directions about like how language models are doomed because if you are doing sequential generation um at and you have like some error rate per step you know yes and you should as the context length gets you know longer your success rate should go down to like basically zero and it's kind of fascinating because it's very intuitively like like mathematically it makes sense but empirically it obviously doesn't which I love talking about things that like actually teach people stuff. And to me, the reason why that doesn't occur is actually a somewhat unpredicted effect of optimizing for text that actually RHF does by accident.

**[32:09](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1929s)** We didn't realize this back in the day. It took a couple of years of research to figure this out, which is um in order to generate text, long text really well, which obviously language models can do, ask it for a Wikipedia article that's like quite long. it'll make something that looks plausible and oftentimes it'll look right rather than degrading into gar garbage which is what you'd expect is that you need to be extremely not calibrated on certain types of forks in the road. You need to actually like drop modes because you don't actually want to say like oh I could go either way in this direction. You actually want a really strong default path. That way you can create like really long text that's all cohesive with each other. And it's that type of thing is completely essential for strings and string generation. And is also something people like kind of don't like about RHF models, but not the pre-trained models.

**[32:59](https://www.youtube.com/watch?v=NcPZTut0xPo&t=1979s)** Like pre-trained models were like wild and creative and weird. They did not have like these common LLM isms that every single new generation people are like, oh, you know, it's a belt and suspenders or whatever. It's the the thing of today. And this comes from that mode dropping necessity that the objective functions of today kind of need in order to optimize for human preference.

**[33:22](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2002s)** What is a mode and what does it mean to drop a mode?

**[33:24](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2004s)** Oh  Uh my bad. So modes can be thought of as like um you can imagine like when you have data you're there's like a bunch of different ways data can go down. Especially with like language, you can imagine like the tree branching into different plausible ways of answering this. And this is often very visceral when you look at how GANs were trained because GANs are also modopping generative adversarial networks. Um what they did is if you had like a majority class and a minority class, the easiest way to fool the discriminator uh locally is to just model the majority class because it becomes a lot easier to do that rather than like mimic the real diversity of the whole thing. So let let's say it's like you know uh white people and people of color which is like quite common bias in image distributions. The GANs would basically put all of its budget in generating like the white people cuz like it would be easier. It it's easier to make a plausible looking thing even though on average it reward will be slightly lower but because of the asymmetry of the reward model if ever you made something that was in between the two modes it would get super duper punished. So it like just pushes it into the mode. I

**[34:34](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2074s)** see. And this is what happens with language too. Like if you are like if there's like another mode far away that is actually equally right and maybe more creative and fun and all of that, but if the model is less certain how to navigate that tree or it needs to like traverse optimization wise in between to that tree, it'll look like somewhat trash in between and the reward model will punish it super hard and it'll just stick to its lane.

**[34:57](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2097s)** Okay. So

**[34:58](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2098s)** and this is how you can generate long long text.

**[35:00](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2100s)** I see. So, if I wanted to like play that back, you're kind of talking about an analogy that might be relatable is like the uncanny valley,

**[35:08](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2108s)** um, where if you're trying to model, you know, humans or something like that, you try to stay away from doing 3D models of humans because you have to get super good to make the 3D models like

**[35:18](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2118s)** make our brains say, "Oh, that actually looks real." Um, and you know, you can, you know, maybe you could do stick figures, but anywhere in between stick figures and that is like bad. And so what you're saying is even if you're trying to model a distribution of data that includes stick figures and very realistic humans because you get punished for anything in between the model is just like I'm just going to do stick fig I give up. I'm going to do stick figures like I'm not going to try and I'm going to make great stick figures but that's it. Yeah. are like purple websites with particular gradients and all of that you know like we've like crossed all of these chasms already and but like all of this is a form of modropping which again is not intrinsically true of AI at all. I think a lot of people have like associated properties of today's AI with intrinsic things of AI which is why people did not think models like Jeff were possible because there's been generally like a single path of AI progress so far.

**[36:12](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2172s)** But you have to mode drop because when you're modeling you're saying because when you're modeling language the way that for example maybe you make an argument is the beginning of the argument and the end of the argument have to be connected and you kind of have to like lop off lots of different options. So you're you're trying to make something that feels like a coherent hole rather than at at each step being like what is actually the proper distribution of where I could go next. Is is that right? And is that is that actually a function of all RHF or just RHF with like average graders?

**[36:42](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2202s)** All R it's a property of all RHF. Um it's a somewhat property of this hybrid RHF RLVR thing too. The models even though maybe they know they're wrong they would extremely rare. They sometimes do because people have trained them specifically for this. But like say like, "Oh, I said that wrong. Here is like my corrected version of it because it is uh it's a very weird thing to optimize for." Even though it would be very normal for humans to if you said something inconsistent, you would be like, "Scratch that. That's totally wrong. Here is my actual real response. My bad." You know, because that will look if you imagine how a grader would look at at it and a grad just like would skim and not use their full brain on every single word like that would just look worse than something that was like cohesive from the first place. So that asymmetry can kind of be addressed by data but it's very hard to address like the fundamental math of optimization and that fundamental math again is like I think held AI back on a subset of applications which I think are particularly interesting back to the whole machine.

**[37:46](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2266s)** Now we're back to the machine guts. Okay.

**[37:48](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2268s)** So finally there's a lot of double clicking. A lot of double clicking there. Yeah. So, so we were so but we're talking about machine guts and why you care and you were talking about RHF and trying to make RHF work and and realizing that the more you uh tried to make RHF work for this the worse the dumber it got and that there are sort of like asymmetric or or just opposed ways of optimizing

**[38:10](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2290s)** but I I still want to go into personally why do you care about this like um how did you get started doing that? I I will say something that is maybe slightly more popular this week than it has been but is generally quite unpopular. I well everyone knows I believe that AI has like a lot of overpromise underd deliver. I believe that we are as an industry setup for an AI winter. I think misallocation of resources is very bad. Like I you know I don't like being associated as a neolab because I think neolabs generally are mis you know appropriation of resources. Um I would like to think we are a product company but whatever. um people can label us anything they want and I believe that a lot of AI resource allocation has been allocated with a very particular story um that I don't think matches reality and I am very worried about AI winter occurring which you know a bubble bursting is totally fine if like that bubble didn't really have legs behind it like but if there truly was an incredible technology behind it and that might get swept under the rug of history. Um, that to me would be like like tragic, you know, and me not like doing whatever I can to make that work would be um, you know, deeply selfish

**[39:30](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2370s)** and very uncool and like it would be kind of a, you know, it would be kind of like a dick move for the world if I thought like AI was really great and we had just made a mistake once upon a time and did not go all out on fixing it. I of course thought it would be a lot easier to fix it um than it ended up being. If I knew it was this much work, I don't think me of the past would have made this decision. Um but uh here we are.

**[39:57](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2397s)** So you think an AI winter is coming? Play that out for me.

**[40:00](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2400s)** I think that a certain type of AI winter was coming. I perhaps arrogantly think the type of AI winter I'm worried about no longer can occur. Um, I I think that, you know, like many companies could still die. There could I don't even understand the financial ramifications of like what's going on in in the industry right now. People ask me all the time and I just have no idea. Why would you ask me this? I don't even leave our office. Um, but yeah, like how would I know about who's doing circular financing? Like my co-workers don't know. They're the people I talk to. But what I was really worried about is that AI would not create the type of economic value that it should be creating. And I think that our launch uh this is perhaps arrogant.

**[40:46](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2446s)** I think our launch did a lot to write that course of history. And much more importantly than launch because I think hype and demos are very cheap. like we are seeing like real real use cases, things that AI should be used for that it finally works for that people have been like waiting years for and we're confused like how did AI not work for this stuff and this to me like real production use cases that are going to run in the background ideally for all time or as close to all time as can be kind of like you know like bash tools or Unix tools that is super awesome and I think that as far as I can tell evidence-wise like that is already happening and it will only continue to snowball from there. So like yes everything may burn um you know and it might even be beneficial for us if everything burned if so people can stop asking me my thoughts on the whole situation but that what I'm really concerned about is value created in the world and I think that the value of LMS is like debatable in my somewhat in my opinion you know like I obviously love it for coding and for like random queries where I need stocastic knowledge I think that is not debatable but A lot of the stories people tell about like

**[42:02](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2522s)** automating work and all that, that's extremely debatable in my opinion. And I think that we are creating our own like little industry of real like undeniable value creation. That is kind of sick, you know? I'm really jazzed about that. So I do feel that in the sense that when Jev came out we looked at it and we were like  like we can do stuff with it that we you we would use Fable for but it's like I don't know what the number it's like 500 times cheaper and like 300 times faster or whatever.

**[42:34](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2554s)** Mhm.

**[42:34](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2554s)** And that was a big eye openener and it did actually change the economics of what we could attempt and so we attempted a lot more stuff which is awesome.

**[42:44](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2564s)** Yep. And I agree with you that I think that you changed the industry in the sense that all the big labs have decision models now. They don't have they're maybe notic they're maybe not the same. Yeah. Except for anthropic, but they don't they only do LLM. Like they don't even do image models. Um

**[43:01](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2581s)** uh uh but like OpenAI has one. There's a there's a Gemini one which we kept saying they should have called it GEV. Um but

**[43:10](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2590s)** that's pretty good. That's pretty good. Okay. Um, but I am kind of curious how that feels like in certain ways obviously that that's good because you're getting more of the machine guts that you want out out there, machine gut intelligence that you want out there. And then there's this other thing happening where strategically if I have to p pick a vendor that has like LLMs and decision models and image models versus a vendor that is just doing Jev, how does how is that actually playing out in the market and and and how you're interfacing with customers and who do you think's going to win?

**[43:44](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2624s)** Well, thing one is uh your pun made me just look at your logo and be like, can you call this the Jeffy podcast? um just for this episode, not obviously long term.

**[43:54](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2634s)** Yes. For sponsorship, absolutely. Uh I have my head of reach out.

**[43:58](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2638s)** Oh no. Okay. So um competitive environment wise like I do think that distribution is absolutely an advantage and we were starting from complete nothing. So that is definitely the dynamic we're seeing. And actually the dynamic that we keep seeing is um like the CTOs and engineers demanding our model because they've played with it and they know it's smarter than everything else. Um and because again I think the people who've made the copycats do not understand what our product is which is very tragic. Um this is why I get so angry at ML people. Longer story I just don't think that they understand what's going on.

**[44:38](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2678s)** They don't understand. They feel like the kind of people who on day one were like, "Oh, it's just a classifier. We could train one of those." Um, like I don't think they understand what it means for the future. And I think that if you really cared about reliability for users, you would not you would do what we did, which is work really long and hard to make something we're proud of shipping that is actually really smart. And I think that uh people instead optimized for like hey let's train these on like the set of benchmarks that already exist because that's the only type of data that would be available to these labs in the short term and like let's make something that's really good on benchmarks that actually underperforms in reality and have people be like burned on it. So that that is like the dynamic that we have somewhat seen like we definitely have people who are like oh man it's too much work to get through the compliance process where we know that the openi decisions model is way worse and also we are just going to use it. Um, uh, uh, we see a lot more of like, you're clearly the best. Let's figure out how to work together. And I also think that all of the dynamics of today are going to be a rounding error

**[45:50](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2750s)** of where they're going to be in months from now. Like to expect us to be in anything but the early game of this, I think, is kind of crazy. Like where we're at right now is the dumbest the models will ever be. And everyone says that about every AI model. We have like a very unchanging stubborn northstar. We'd have to be very stubborn to work on this for years. And we think we have the clearest picture of that northstar to keep making progress because AI does make progress when you have the right northstar. So, you know, like we're going to keep on pushing the boundaries of of everything here and it's going to be very boring but also completely sick because it's it's boring. Like I'm actually surprised like non-developers know what we are. That was extremely surprising. like it's a developer tool.

**[46:37](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2797s)** It should just be like boring software. These should be like databases, right? Like um you know which database do you use? You know, whatever works for me or like this one seems to be the best. it. And like the fact that intelligence is like has a genua makes it that you want to get like the best possible one. It should just be like really boring releases over time of just getting x% better every single release.

**[46:59](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2819s)** And do you think of yourself like would you ever do an LLM? Would you ever do an image model? What is the how does that relate to your north star and what you would make?

**[47:09](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2829s)** So that's a little bit complicated because LMS try to be this be all end all type thing and as far as I can tell competing with that is very expensive and like mostly uninteresting for me. Like it's like people spend a lot on it and I've often said if I was given a billion dollars I would not pre-train a model. I stick to those guns. I I said this by the way when we raised our first like couple mill u uh I think they were testing me to see if I actually wanted a ton of money to pre-train and I'm just like absolutely not. That is a huge waste of money. I still believe it to be a huge waste of money. I would not do that. The thing I'm attached to is not like not doing LLMs. The thing I'm attached to is making super useful things in the world. And I think that there's there probably are types of LLMs that could be really directly optimized for really useful things. and they might be optimized very differently than today's LMS cuz today's LMS try to be so general. So I wouldn't like ax it out entirely. I can't imagine making like a like a like a coding model that's meant to be in a while loop like a claude and and and GPT models are right now because like that's it's it's like very saturated and I am not it's not

**[48:26](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2906s)** consistent with my worldview of where the big value in AI will come from.

**[48:30](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2910s)** Well, which is This probably sounds crazy given the the the market size right now, but I I still stick to my guns that, you know, if AI actually starts running in the background, it'll become way bigger than, you know, just assisting people to write code slightly faster.

**[48:45](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2925s)** I think that's as good of a place to end it as any doggo. It was a pleasure.

**[48:52](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2932s)** Here's to a braver, more irreverent, and boring future.

**[48:56](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2936s)** Hell yeah. I especially excited about the latter. The first two are more of personal preference. So, heck yeah.

**[49:03](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2943s)** Have a good one.

**[49:04](https://www.youtube.com/watch?v=NcPZTut0xPo&t=2944s)** Oh, yeah. You, too. This is such a pleasure.

