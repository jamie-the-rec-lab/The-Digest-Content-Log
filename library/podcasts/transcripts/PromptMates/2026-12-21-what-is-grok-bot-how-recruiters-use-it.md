<!--SUMMARY-->
## Actionable summary
**Host:** Joe Atkinson and Jason Miller, co-founders of PromptMates  ·  **Show:** PromptMates, 21 Dec 2026
**Tags:** ai agents, human-ai collaboration, ai governance, in-person sourcing, recruiter workflow, recruiter productivity, ai upskilling, rec tech

**When to use this:** You keep hearing about autonomous agents and want to see one do a recruiting task, and how to try one safely.

**Big idea:** An autonomous agent such as Grok Bot is given an outcome and the tools it needs and does the work itself, so what matters is the guardrails you set and what you let it touch.

**Frameworks & plays:**
- Three steps to a standing agent: "Figure out a task and work that task with the agent. Check you're happy with its output and then turn it onto a routine where it can continually do that work."
- Run one lead agent, which Atkinson calls his chief of staff, with a sub agent for each task. He credits this and the next three rules to the tool's makers.
- Connect only what a task needs: "if it only needs two tools to do a task, only give it those tools for that task".
- Start by approving everything. Atkinson's first rule to his agent was "unless I say otherwise don't take actions. So check with me first."
- Keep records where they already live: "facts live in your tools, not the bot's memory".
- Worked example: asked for next month's London events for a company's open roles, grouped by job, the agent read the careers page and searched the web. Further prompts had it build a shared Notion calendar, draft a Slack message to each recruiter and repeat weekly.

**Data & benchmarks:**
- The demo's result covered 14 roles, which the agent put into eight groups. The result shown came from a run made before the session.
- Miller gave his agent a $300 Visa gift card to spend when it wanted. It bought a hard-to-find make-up product once it found it.

**Tools & prompts:**
- Grok Bot (the captions never spell it correctly), connected to Notion and Slack in the demo.
- The prompt as spoken: "go find all of the events for Medivv's open roles" (the captions' spelling of Metaview).

**Contrarian take:**
- Atkinson says the agent "hasn't replaced any of my tools". He gets more from the same tools because the agents use them too.

**Steal this (do tomorrow):**
- Try an agent in your own time on a personal account, with public data and no candidate data. The hosts say not to set one up at work without permission from whoever owns your AI policy.
<!--/SUMMARY-->

# What Is Grok Bot & How Recruiters Use It

- **Podcast:** PromptMates
- **Channel:** PromptMates
- **Date:** 2026-12-21
- **Duration:** 15:15
- **URL:** https://www.youtube.com/watch?v=aSlBi0Grq-o
- **Fetched:** 2026-12-27
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Grok Bot works differently from a chatbot. You give it an outcome and access to the tools it needs, and it plans the steps and does the work itself, on its own computer if it has to. In this clip from PromptMates Live, Joe Atkinson and Jason Miller show how they use it at PromptMates and what it means for recruiting teams.

Joe explains why an autonomous agent is not a chatbot or a fixed automation, and why he gets more out of his current tool set rather than replacing it. He then covers the guardrails he set up first: starting with safe public data, keeping facts in your own tools rather than the bot's memory, and running one chief of staff agent with a sub agent for each task.

The second half is a live build. Acting as head of talent at Metaview, Joe has his chief of staff set up an events agent, which checks Metaview's careers page and searches the web for London events that match each open role. It builds a shared calendar in Notion and drafts Slack messages to each recruiter, held for approval by Joe's guardrails, then becomes a weekly routine.


CHAPTERS
00:00 Intro
00:52 Disclaimers
02:27 From chat to agents
04:28 Own computer & connections
06:27 Guardrails & setup advice
09:35 Chief of staff agent
10:05 Building an events agent
12:11 Notion calendar & Slack


MORE FROM PROMPTMATES LIVE
Grok Bot for Recruiters (full live session)
https://www.youtube.com/watch?v=UyOLQ6KKXs4&t=0s

Sourcing Agents & the Future of Outreach | Ishan Gupta (Juicebox CTO)
https://www.youtube.com/watch?v=i3duTK1WOxQ&t=0s

AI Interviewers & the Future of ATS | Benjamin Encz (Ashby CEO)
https://www.youtube.com/watch?v=SCXYrEKSXjU&t=0s


ABOUT PROMPTMATES
Hosted by Joe Atkinson & Jason Miller, Co-Founders of PromptMates.
Joe: https://www.linkedin.com/in/joe-atkinson1
Jason: https://www.linkedin.com/in/jason4linked

Join the community: https://www.promptmates.ai/community
Weekly newsletter: https://www.promptmates.ai/newsletter
Next live show: https://luma.com/promptmateslive


#AIRecruiting #TalentAcquisition #GrokBot

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=0s)** So, I think that we were in this moment for a while, right, where like AI was moving so fast and it was like new new and we had whiplash and exhaustion and it was hard to keep up with everything. And then I feel like we hit a couple months where it was just like we're getting faster models, these sorts of things, but it wasn't really like anything dynamically different. I would argue that this new world we're into, this autonomous agent, feels new and exciting to me again. And you know, when you and I talk about how much we've leaned into using Rockbot for PromptMates, we just wanted to rush and and kind of tell everybody our early early early ways that we're using it cuz I think we're probably barely scratching the surface at this point, dude.

**[0:40](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=40s)** Yeah, I totally agree. So, format for today, I'm going to like very very quickly go through some slides and then the majority of the session we're going to be into like actually showing you uh the agents and how we set them up and how they work. So before we jump in, I just want to do a few disclaimers on kind of what we're saying and what we're not saying here. This is a brand new wave of tooling and we'll get into kind of how it's different and why it is a brand new wave of tooling in a moment. But like one thing to say is these tools are one quite powerful and so we're definitely not saying that you should spin these up in a company environment tomorrow. Certainly without permission from whoever looks after your AI policy and your your wider kind of HR and and general tech. But we do think it's a very important category of tooling that you should get to grips with. Really these are like a personal agent at the moment and so I think testing them in your own time on personal accounts is probably a good way to start. Um we've managed to take it a little bit further and then use a lot of them in prompt mates and then also test some recruiting examples. And the the first kind of thing maybe misnomer that

**[1:40](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=100s)** I've seen is that some people are trying this to use Grogbot to replace domain specific tools. So, for example, using Grockbot instead of like recruiting tools, for example, or marketing tools if you're in marketing. I don't know about you, Jason, but actually hasn't replaced any of my tools. My claude usage has definitely gone down. Apart from that, it's connected to all the same tools I was using before. I just feel like I'm getting way more out of my current tool set because I'm using them, but also the agents are using them as well. Is is that similar for you?

**[2:06](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=126s)** Absolutely. You know, I was a massive Claude Code digital twin guy since like October of last year. It feels similar but like more capable to your point. Instead of me having to like tell it what to do, I can now tell it what I want and then it goes off and does it. And I know that sounds like a really minor distinction, but when I think you start to feel it, you realize it's not a minor distinction. Cool. So, just to highlight why we talking about Grogbot today. Grogot is to be honest just the one we've stumbled upon and it's the one we've been using heavily. So, we feel like we can talk about it in a bit more detail. But really these like autonomous agents are the next evolution of what we're seeing across all of the LLMs. So how is it different from just using chat or from using automation tools? If you're interacting with Claude or Chat GBT, you prompt it, it answers, you go back, you redo it. Of course, you can set up some routines or automations there, but like you need to be the one running them. Automation tools of course do run automatically, but they're kind of fixed on a trigger. And any changes you make outside on those tools, you then need to go and fix your automation.

**[3:07](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=187s)** Grogbot, you kind of just give it an outcome that you're looking for and you give it access to the things that it needs in order to get to that outcome and it adapts. It biases towards action like you don't need to get into the technical weeds. Crockpot will figure out how to do it itself. Jace, from your side, I know you were more down the claude code rabbit hole certainly than I was. Is that about right or is there anything you would say it's different for for you? Yeah, I mean, I would say the plans and acts aspect of it you know, it used to be I could set up my digital twin to be like, "Check my emails every morning at 5:00 a.m. and like give me a debrief," so that when I log in at 6, like, I know what my day looks like. I think most people know I live in a house of all daughters and very makeup centric here in my home and they'll come to me and they'll ask me for like, "Hey, can you use one of your little robots? Go find this." and somebody wanted a particularly hard to find makeup palette and I was like, "Yeah, my robots can find it." Well, spoiler alert, it couldn't find it like three, four weeks ago. And then I went so far as to get a $300 Visa gift card and give it to my Crockpot that it can spend when it wants

**[4:09](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=249s)** to. And I got a message last night that was like, "Yo, we found it." And it shipped. So, that is one of silly little things where it's like, hey, like I didn't have to go back and think like, let's search for the Victoria Beckham bronzer every Monday at 5. Like, it knew to just keep checking until it was on sale.

**[4:29](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=269s)** One of the core reasons to understand why these are different is how they connect to things. And in essence, like these agents can access any of your tooling one way or another. similar to how you have in your LLMs. There's connectors where you can just like sort of one click and sign in. And there's MCPs you can set up. You could also use APIs. But on top of that, it has its own computer. And this is a real difference in that it can just go and search the web or log into tools itself. Can even make its own email account for example. And so already you can probably start to think there is like a lot of power in this and also a lot of risks and things you need to be careful of. But in essence, the only blocker here is one, what you want to give it access to and two, your imagination for for how it can work. So why I love it is it can connect to all my tools as I mentioned and mine's earned my trust over time and I have given it quite a lot of access to to stuff at prompt mates. Again, the caveat is we're a free person business and I'm one of the co-founders. So like my appetite to risk is maybe a little bit higher than if I was in a if I was in a bigger org. It works when I don't.

**[5:31](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=331s)** So, I have things set up on routines and it's just working, you know, overnight on big projects or by 8:00 a.m. when I get to my desk, it's already like done a load of tasks for me and it's ready for my review. Thirdly, it figures things out on its own. So, increasingly less so, but certainly over the last 12 months, you need to be quite good at prompting to get the most out of an LLM. You don't actually need to be that good at prompting. So, I might make me and Jason look uh worse here by saying this, but like you you don't need to like really really deeply understand how to structure your prompt. You need to like be really clear on what you're trying to achieve and it's very very good at figuring out how to get there. You might need to refine that a little bit. Um but you certainly don't need to be a prompt engineer to use these tools well. And then yeah, finally, it does the actual work. It owns the tasks. And so this is like a big step change for me. And this is maybe what you know engineers felt like when uh coding agents came out in that as a non-technical person this is now doing my tasks for me versus for me using claude everything still felt like my tasks despite me being more

**[6:28](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=388s)** productive. Second thing on guardrails and maybe where you could start if you wanted to test these tools. I set up guardrails pretty quickly to to mine for like the majority of things unless I say otherwise don't take actions. So check with me first. When I first went on and started doing things it would just take the actions. And so that was the first thing I put in place. And then the second, like I said, is like it earned my trust and also the trust of the people that I'm that I'm working with. And I started with safe public or personal data I was comfortable sharing. I didn't go for like proprietary data. I didn't go for PII or candidate data or anything like this as the starting point. This is advice directly from the Kurser or SpaceX team in terms of how you set it up. And we'll get into this in just a moment's time and see it in practice. Um, but you start with one agent. Their advice is to make that agent like the boss of the agents or the chief of staff as I call mine and then to have sub agents for every single kind of task or specialism that focus in a in a specific area. So some for uh that you may use for kind of recruiting related tasks here. And then again advice directly from the from a team who made

**[7:31](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=451s)** it is um six things here. So one one bot per task as we just said. So each bot has a specialism and it sticks to it. Start small and check the work before you start rolling out bigger tasks. For each task, only connect what is need. So like minimum viable connections is kind of the advice here. So um if it only needs two tools to do a task, only give it those tools for that task. Don't give it a bunch more. Start by approving things and then like there's obviously a lot of things that you're going to want to continue to to approve without it sending things out. I don't do this maybe as much as I should, but one thing their team advises is to get a second bot to check the work. So you may have your prep bot does the work and then it sends it to the chief of staff to to check and so it has like this failsafe mechanism in there already. And then the last one, which I think is super important, is facts live in your tools, not the bot's memory. And so, you know, for us in in prompt mates, we use air table as our database, and that's the area where fax and data lives, and then memory in Grobot is how to do tasks on top of it. Um you know similarly it might be like your ATS or meta view for

**[8:32](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=512s)** transcripts like absolutely the data should should stay there and be housed there and then crockpot is the one doing tasks not the one keeping that that record of data. Final slide and then let's get into it. Um this is like a very basic framework to to get started. Figure out a task and work that task with the agent. Check you're happy with its output and then turn it onto a routine where it can continually do that work. It completes the work. It only intends to flag if there's any issues or if there's any specific output you need from that work. Cool. Jason, let me know if that's making sense and I'm gonna pull up Grobot now.

**[9:04](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=544s)** No, I think I think I think it makes absolute sense. I think that we say this a lot, but like guardrails, guardrails, guardrails, guardrails, right? I would argue that sometimes Joe's risk tolerance is more strict than mine. And what I've seen you do with this tool, man, is like you started incredibly strict and then it earned your trust and it earned your trust. and you actually leapfrogged me with like what you were giving it to the point where I was like, "Oh, I'll start giving it that, too." So, start slow and know that everybody's risk tolerance individually or at their work is different.

**[9:35](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=575s)** For clarity on, if you're wondering why it was all about coffee, the chief of staff had sent me like a debrief of all my emails. I didn't necessarily want to show those on the live. So, I said, "Just send me a list of Jason's favorite coffees." And this is uh if you're ever interested in what Jason orders at the coffee bar, this is it. So, this is my chief of staff agent. And when you first sign up to Grockbot, you'll just have one. They won't necessarily be called this. You can name them all. You can add pictures as you'll see. And then uh you have a load of sub aents. So I've hidden my bots here. I have like a ton of them, but help me from various work across prompt mates. I've just hidden them now to make it a little bit easier. Going to show how to set up a new agent. And so I had this idea. Let's say I've promoted myself to head of talent at Metaview for a moment. And I'm seeing this trend towards more in-person hiring. And I really want our team to go out, get to events, shake hands with candidates, meet them in person, and try to build connections that way. And so I want to build a bot which is going to look at all of our jobs and it's going to find specific events where people who are relevant for those

**[10:32](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=632s)** jobs are going to be at. And so first thing to do is go to our chief of staff and just say like we want to have a new bot to to do this thing. While it does that, I've just got all my prompts here that I'm going to go and copy across. That's smart. I didn't make a Grockbot for the live. I'm going like old school Google doc, man. You're already a little bit more advanced than me. There you go. There you go. This is our This is our new agent. We gave it pretty limited context so it doesn't have loads of detail. And then we're going to give it a prompt. And as I said before, like versus some of the massive structured prompts that we might have shown before for your LLMs, I'm literally just going to say go find all of the events for Medivv's open roles. I've given it a bit of a hint to go check the careers page. I'm doing this specifically for my London team.

**[11:16](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=676s)** They need to be happening in the next month and then group them by job description. And so what this will do now is it will of course one go look at the careers page will tend to give us a bit of a bit of an update and then it will go source the entire web for events that are that are relevant. And so as you can see got the careers page start of a research covers the roles um and we'll send over group by description. Uh, this can take a little while because it's literally, as we might be able to see, on its own computer. What's quite nice about Grogbot is if it's using its own computer, you can actually watch it do its work. Not the most efficient, but it's quite fun, but it hasn't quite got there yet. So, this can take a little while. So, what I did is I ran this on a separate agent already just for the sake of this demo. And then, as you can see, there's 14 rolls.

**[12:01](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=721s)** It's put them into eight groups. and then it's found all the different events in the next month where we could go in London to um to meet those candidates. And so this is one part of the task. The other part I want to show is then like how it easily connects into our into our other tools. And so let's just run a couple of extra prompts on top. So the first one is then I want to have like a calendar which I can share with all the talent team across all the different events that we might want to go go to. So, I'm just going to um get it to create this in notion. And then what we can also do is we can stack requests with Grogbot. It can do multiple things at once. So, straight away I'm just going to put another prompt in here which is to connect to my Slack. And I want it to now DM each specific recruiter with the events for their roles. And so, uh for those who don't know Shiv, Shiv actually is the person who looks after go to market recruiting at Metaview. And then for the sake of this demo, uh Jason, you now report into me and you're looking after the technical recruiting for MetaView in London.

**[13:04](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=784s)** And so it will and so it'll run both of these at the same time. It can do simultaneous tasks. And if you wanted, you could just keep stacking these up.

**[13:11](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=791s)** And really quick call out about that. That felt weird to me at first. Like I don't know if it felt weird to you a little bit, dude. Like I was so used to you give it one thing and then I would like wait and then I'd give it a different task and then finally I think you were the one that told me you're like dude just throw a bunch of stuff at it. It can handle a lot. So that was a little bit of a Joe Atinson unlock for me.

**[13:30](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=810s)** Yeah, for sure. That was learned from actually using VO agents to like build our sites because uh those coding agents you can you can just continually like uh throw things in. Makes me feel efficient if I do like five prompts and then go make like a coffee or something. I just know that it has enough work to do while I'm making the coffee. I don't want it to run out. Anyway, so let's say here, so it's built this the Slack message in here. This is it's done it this way because of my guardrails. If I had none, it could just go straight to messaging. And there's a few different ways you can do this. It can pull up messages in here and we can edit them and we can send them here or we can get it to push to like our drafts in Slack. So we can go and edit and send there or if we want we could just get it to push straight to send, but I would need to change my guardrails. And so we might want to go through and prompt it on formatting to make this a bit cleaner and maybe a few less. But for the sake of this demo, let's just say these are good to send.

**[14:21](https://www.youtube.com/watch?v=aSlBi0Grq-o&t=861s)** There you go. So then it's built a calendar. Again, we might want to add a calendar view instead of just a a table view here. And so, you know, in reality, we would go back and we perfect these a little bit. So this is like step two, perfect the task. And then once we're happy with it, we can literally say great uh run this once per week and have it sent in Slack by and then it should uh should set up a routine hopefully pretty quickly. Cool. And you can go in into your settings and you can review all of your uh all of your routines. But now every Monday morning Jason Shiv will get a bunch of events they can go to to source great candidates for MetaView. So, we've gone from setting up a sub agent with our chief of staff, figuring out how we can do one task but on its own computer by searching the web, connecting that to a couple of tools, and then setting that up as a regular routine.

