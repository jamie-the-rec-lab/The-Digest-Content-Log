<!--SUMMARY-->
## Actionable summary
**Guest:** Jacob Andreou, executive vice president of Copilot at Microsoft, interviewed by host Claire Vo. Despite the title, he never demonstrates his own use of Copilot. Captions carry no speaker names, so lines are attributed from context.  ·  **Show:** How I AI, 23 Dec 2026
**Tags:** ai, ai product, ai agents, ai coding, product strategy, future of work

**When to use this:** You are rolling AI tools out to a team, people have the licences, and the way they work has not changed.

**Big idea:** Andreou argues that cleverer models alone do not change work. A model needs the right product shape around it, and he says results are currently more sensitive to context than to raw intelligence.

**Frameworks & plays:**
- Improve an AI product in three rungs. The team first built foundational evaluations of quality and performance, then improved things for individual customers' use cases, and now works function by function, so the tool becomes "specifically awesome for like a finance or a sales or an HR person inside your company".
- Favour context over intelligence. His comparison is a person going from 160 IQ to 200 IQ against a person going from a couple of files to a semantic understanding of everything going on in the company.
- Do not require everyone to change tools at once. Microsoft put the whole Office suite inside Copilot, so one person edits with AI while a colleague edits the same document in the standalone Word app.
- Watch developers, whom he calls the "frontier persona", and ask what the equivalent of their tools is for other knowledge workers. He adds that "we all have to be doing a little more coding".

**Data & benchmarks:**
- No measured results are given. The only figures are "seven months ago, eight months ago" for when Copilot's quality fell short, and "100% of our organization" staying on top of user research through a product its head of user research built with Copilot Code.

**Tools & prompts:**
- Copilot Code, which the captions call "Code" and "the code tab": he says it runs by default in the cloud inside the customer's secure tenant, so people who are not developers can build things such as dashboards.

**Contrarian take:**
- Vo says large companies adopt the tools completely and "will not change their meeting cadence". Andreou replies that parts of the industry rely too much on everyone overhauling how they work.

**Steal this (do tomorrow):**
- When colleagues get poor results from an AI tool, check what context it can see before blaming the model.
- Find the non-technical colleague who builds the most with AI and turn what they made into something the team checks daily.
<!--/SUMMARY-->

# He runs Copilot at Microsoft. Here's how he actually uses it | Jacob Andreou (Microsoft)

- **Podcast:** How I AI
- **Channel:** How I AI
- **Date:** 2026-12-23
- **Duration:** 20:25
- **URL:** https://www.youtube.com/watch?v=uXWFncEexBQ
- **Fetched:** 2026-12-27
- **Source:** YouTube captions via TranscriptAPI (en)

## Episode description

Jacob Andreou is the executive vice president of Copilot, Microsoft’s AI assistant built into Windows and Microsoft 365. He gives a rare inside look at how his team turned Copilot around, why context matters more than raw model intelligence at work, and how Copilot Code brings AI coding to non-developers.

*What you’ll learn:*
1. Why smarter models alone don’t change work
2. The ladder Microsoft climbed to fix Copilot
3. Why context beats a higher IQ
4. Why Office now lives inside Copilot
5. How non-developers ship with Copilot Code
6. What makes a good AI coworker

*Brought to you by:*
Exa—Search engine built for AI agents: https://exa.ai/howiai
GiveDirectly—Send cash to the world’s poorest: https://givedirectly.org/howiai

*In this episode, we cover:*
(00:00) Teaser
(01:27) What social apps taught Jacob about AI products
(03:51) How Microsoft improved Copilot’s quality
(05:40) Why powerful models aren’t used more at work
(06:36) Why models and form factors need each other
(09:00) Why context may matter more than IQ
(11:46) Why tools alone don’t change how people work
(12:33) Why Microsoft put Office inside Copilot
(14:00) Developers as the “frontier persona”
(15:11) Copilot Code for non-developers
(16:50) How to design an AI coworker
(18:27) Why AI characters have to do real work

*Tools referenced:*
• Microsoft Copilot: https://www.microsoft.com/en-us/copilot
• Autopilot: https://learn.microsoft.com/en-us/copilot/autopilot/overview
• Copilot Code: https://techcommunity.microsoft.com/blog/microsoft-copilot-blog/copilot-code-make-the-power-of-coding-accessible-to-everyone/4562358
• Work IQ: https://www.microsoft.com/en-us/copilot/features/work-iq
• Claude Code: https://claude.com/product/claude-code
• OpenClaw: https://openclaw.ai
• Claude Fable: https://www.anthropic.com/claude/fable
• GPT-6.3 Astra: https://openai.com/index/introducing-gpt-6-3-astra/

*Other reference:*
• Meet Mico, Microsoft’s AI version of Clippy | The Verge: https://www.theverge.com/news/804106/microsoft-mico-copilot-ai-assistant-clippy

*Where to find Jacob Andreou:*
LinkedIn: https://www.linkedin.com/in/jacob-andreou

*Where to find Claire Vo:*
ChatPRD: https://www.chatprd.ai/
Website: https://clairevo.com/
LinkedIn: https://www.linkedin.com/in/clairevo/
X: https://x.com/clairevo

*Have a really cool use case of how you use AI in your work? Let us know:*
https://docs.google.com/forms/d/e/1FAIpQLSfP8wYCeDo5K0DxscDmoqgkxYY8ngA3B2anUDDvC4xadGTerg/viewform

_Production and marketing by https://penname.co/._
_For inquiries about sponsoring the podcast, email jordan@penname.co._

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=uXWFncEexBQ&t=0s)** You know, long running agents are equally amazing and scary, I think. Uh I remember when I like first set up AutoGPT uh at home back in January. Uh I was mentioning this to someone earlier. Like it it fixed all my security cameras in my house and like synced my timestamps. That's only went wrong. I could like find the right point. But it did that like without my username and password. And so I don't actually know how it did that. Uh and and this moment was incredible cuz like on one hand I was like, oh my gosh, this thing is like so powerful. This is incredible. But on the other hand, you know, putting on my Microsoft hat, I was like, it's going to be impossible to take this thing to work.

**[0:32](https://www.youtube.com/watch?v=uXWFncEexBQ&t=32s)** This episode is brought to you by Exa, the web search engine built for AI agents. Agents now search the web more than humans do, but the way they search across the web relies on antiquated search methods designed for humans. Exa is building a search engine from the ground up that enables agents to search across the  world's data much more efficiently. Agents at companies like Cursor, Cognition, HubSpot, and Revolve trust Exa to power their agents web search, saving up to 95% in token costs when offloading their search tasks to Exa. You can also plug Exa's MCP directly into Claude or ChatGPT for sharper and more token efficient results. Get $50 in free API credits when you sign up  at exa.ai/howiai.

**[1:24](https://www.youtube.com/watch?v=uXWFncEexBQ&t=84s)** That's exa.ai/howiai. Jacob, thanks for the time today.

**[1:31](https://www.youtube.com/watch?v=uXWFncEexBQ&t=91s)** Thanks for coming.

**[1:32](https://www.youtube.com/watch?v=uXWFncEexBQ&t=92s)** You are really busy and we were just talking about before the cameras got rolling, we were just talking about how you and I are really builders and maybe not so much, I mean, it's hard to say this as an influencer, but maybe not not so much in front of the camera folks. So I appreciate you taking some time. Well, let's talk about being a product person when you're building these new form factors for enterprise work, these new like primitives and concepts. It you know, it's not I what what I reflect on is building powered products and collaborative AI products is just nothing like what I've built before as a product person, a product leader.

**[2:06](https://www.youtube.com/watch?v=uXWFncEexBQ&t=126s)** Yeah.

**[2:07](https://www.youtube.com/watch?v=uXWFncEexBQ&t=127s)** And so what skills do you think are transferable into designing really great enterprise AI experiences? And what are some like novel new things that you and the team have had to learn and develop as product team?

**[2:19](https://www.youtube.com/watch?v=uXWFncEexBQ&t=139s)** Yeah. I'd say probably like two things come to mind. I spent a little bit of my background uh working kind of like mobile and social back when that was the thing I was at Snap for a while in like 2014 kind of era. Um and what's really interesting is a lot of the core primitives of social have to be adapted to the workplace, but the fundamentals of collaboration are like remarkably similar. The same ways that, you know, we care deeply about like not making likes public or like these things that like change the dynamics, subtle dynamics and social pressure and social proof and like the way these things work. A lot of that actually even came through even in the the projects and workspace example. Like I think many people probably would have just like shared all your chats to everyone. Um we know that that's not really what people intend and that that actually might run the risk of turning chat into less of a safe space for you to just be kind of messy with AI and like iterate on something freely.

**[3:12](https://www.youtube.com/watch?v=uXWFncEexBQ&t=192s)** And so in a very interesting way, a lot of like the same principles that we kind of obsessed over in social are actually like super applicable to like collaboration in the workplace. But then the second kind of challenge is really rooted in the non-determinism of the systems. And in a similar way, social systems are kind of non-deterministic because it's all a bunch of people interacting. And so everything you do is like ecosystem design essentially and then you have to kind of like monitor and understand like health of the ecosystem and like how to make it better. Um it's similar, but these models are a very active player in that ecosystem. And so a thing that we've like really, really pushed hard to do, you know, if I rewind seven months ago, eight months ago, we had a lot of work to do on core copilot.

**[3:51](https://www.youtube.com/watch?v=uXWFncEexBQ&t=231s)** Um it was not really in a place back then where the quality and the performance were at a place where I would say it was like a great product. The way we've been able to make so much progress is climbing this ladder of: first, like, what the really fundamental ways that we're going to measure our quality and actually build this kind of like generic is kind of too simplistic, but like this foundational set of evals and understanding for the quality of the service but from a performance standpoint and from like a response quality. And then climbing that ladder has been like first into like the per tenant basis. So we then did a lot of work in like left to understand Walmart and like to understand like their specific use cases. They over index in like these kinds of features that are reliant on this kind of model.

**[4:31](https://www.youtube.com/watch?v=uXWFncEexBQ&t=271s)** That wasn't something that we super prioritized. Okay, we have to upgrade that immediately. And so we went from kind of broad based improvements to tenant specific improvements. And what you see today, uh we talked about some of the new plugin stuff that we're doing. Um that's us going from like the tenant level and the customer level to now like the function level inside of those customers. That's, you know,

**[4:49](https://www.youtube.com/watch?v=uXWFncEexBQ&t=289s)** Yeah.

**[4:50](https://www.youtube.com/watch?v=uXWFncEexBQ&t=290s)** Microsoft is like the work company for better or for worse. And so it's our job to deliver like what it means to have like an amazing set of like finance capabilities across everything. And that's a shift because it's less about just improving copilot or just improving chat. It's more what are the ways that we're going to provide the right context, the right connectors and then measure all those things with the right evals to become excellent in this function in your company. And that's when it goes from being kind of this just generally good tool to something that is like specifically awesome for like a finance or a sales or an HR person inside your company. And so we kind of had to like climb our way up out of that. I would say that we like definitely to start from like foundations and fundamentals and we've only now actually really earned the right to start to innovate, push forward, like lean back into like the work that we should represent and then also do some cool new new form factors.

**[5:39](https://www.youtube.com/watch?v=uXWFncEexBQ&t=339s)** I think you have to get the house in order first.

**[5:41](https://www.youtube.com/watch?v=uXWFncEexBQ&t=341s)** So one of the things that I love about what you said about the applicability of some of these social context in the product is I also think there's applicability of growth concepts in enterprise adoption of AI. And I talk to so many large enterprises, I talk to the labs and the number one question they ask me is like, these models are super intelligent. Why are so many people not using them for things that they will obviously be good at. I think, you know, coming from the software engineering products, I'm like, oh, wait, we're now kind of a little past this hub. But a lot of the rest of knowledge work isn't there yet. And I'm curious, from the product perspective and the growth perspective, how you push that discoverability of workflows, use cases, just that, like, aha moment of "I go from this blank chat window or this little agent in the top corner of a workspace to I know what to change about how I I do my work." It's much different than I've done in the last 10 years.

**[6:36](https://www.youtube.com/watch?v=uXWFncEexBQ&t=396s)** Totally. I mean, I think that also part of this puzzle, which we will kind of we broadly internally call it kind of like the diffusion puzzle almost. Um a part of it uh is that models and form factors need each other.

**[6:50](https://www.youtube.com/watch?v=uXWFncEexBQ&t=410s)** Mhm.

**[6:50](https://www.youtube.com/watch?v=uXWFncEexBQ&t=410s)** Um we had GPT-3 as a model for a little while, and until we credited chat as the form factor, we couldn't actually have a regular human being get value out of GPT-3. And so then we had ChatGPT as kind of the marriage of form factor of chat plus model of GPT-3 or GPT-3.5. And what's really interesting is then like kind of, you know, a little while later, we had the Claude code form factor. And we had it in like April of last year.

**[7:15](https://www.youtube.com/watch?v=uXWFncEexBQ&t=435s)** Mhm.

**[7:16](https://www.youtube.com/watch?v=uXWFncEexBQ&t=436s)** Uh but we didn't have Opus 4.5 yet.

**[7:18](https://www.youtube.com/watch?v=uXWFncEexBQ&t=438s)** Yeah.

**[7:18](https://www.youtube.com/watch?v=uXWFncEexBQ&t=438s)** And it took until December at the end of the year basically to get Opus 4.5. And now suddenly we had that same thing happen again. And suddenly form factor plus model together meant that we were delivering real value to people. It was like the intelligence was accessible in all the ways that you wanted it to be. And we're in a really interesting moment right now because we have Fable, we have Astra, we have these like this new weight class of really impressive models.

**[7:39](https://www.youtube.com/watch?v=uXWFncEexBQ&t=459s)** We have the form factor of open claw in January, which opened up everybody's mind to what an agentic experience could look like. So I think that's another example.

**[7:41](https://www.youtube.com/watch?v=uXWFncEexBQ&t=461s)** 10 10 it doesn't feel like we've unlocked When I read one of these terrifying reports of all the horrific cyber security things one of these models did in one of these eval environments. And then I use it in like the co-work form factor. Uh, I don't necessarily feel the horsepower. I don't feel the horsepower that showed up in that like kind of scary report. And so what you see us doing with like today and even with autopilot is us delivering, like autopilot I think to your point is a little bit maybe more of like a consensus form factor that we had to work super hard to allow you to bring it to work. But today is weirdly not a consensus form factor for this generation of models. And our job in many ways is now to go figure out what are the product form factors that are going to kind of marry to this generation of model to allow for that power to like come to life.

**[8:46](https://www.youtube.com/watch?v=uXWFncEexBQ&t=526s)** So the first challenge is like we it's our job to invent amazing form factors and then adopt them for our customers to be great. But the second challenge is is when you look at like knowledge work, I think super intelligence is great and is important. Um, but to be really excellent at knowledge work, I think that it's not enough and I think that you need superhuman intelligence and you need superhuman contact.

**[9:09](https://www.youtube.com/watch?v=uXWFncEexBQ&t=549s)** Mhm.

**[9:10](https://www.youtube.com/watch?v=uXWFncEexBQ&t=550s)** And one of the things that we think about a lot is, you know, you take someone you imagine they're like 160 IQ, now suddenly they're 200 IQ. Uh, how much better do they get at like the kinds of knowledge work that maybe happens inside your business? The the sensitivity on that versus the sensitivity of them having like very limited context of like a couple files versus this like semantic understanding of like everything kind of going on in your universe, in your company, this sort of thing. Context seems to be the place right now where there's greater sensitivity to get amazing results from these models. And so the work that we're doing with work IQ, which again is kind of this underpinning of today, this underpinning even of the way that your autopilot works.

**[9:48](https://www.youtube.com/watch?v=uXWFncEexBQ&t=588s)** The whole reason we're approaching things like this is Work IQ allows us to do that semantic understanding, and actually that, like, clustering and grouping, and actually having a representation not of just, like, the org chart, or, like, who reports to who, or even just who's talking to who but an actual reflection of, like, the work chart and the actual, like, work that is happening inside of the company. And so if I had to like really kind of concise or articulate like how are we going to solve this like diffusion challenge of like getting these models to work and having everybody feel the impact of all this amazing intelligence we now have. We have to nail the model form factor marriage and that requires new form factors. I hope we found a few of them, but we'll see. And then second, we have to bring superhuman context into the picture. And this is something that like many of these services do on a very limited basis today. They're doing those API requests for single keywords. I think the only way you're going to do it is with true semantic understanding of the

**[10:38](https://www.youtube.com/watch?v=uXWFncEexBQ&t=638s)** This episode is brought to you by GiveDirectly, a nonprofit that puts money directly in the hands of the world's poorest people, no strings attached. GiveDirectly's model means you don't have to wonder where your donation goes and if it does any good.  They use mobile money, a technology across Africa that lets people receive cash on a basic phone. GiveDirectly signs people up and pays them through a text message. And GiveDirectly  is innovating with their use of AI. During a crisis, they use satellite imagery and cell phone metadata to find the people most impacted and send emergency cash straight to  their phones. AI lets them sift through tons of data in a matter of minutes, getting aid out in hours, not weeks. That's what I love about GiveDirectly's model. It's not only simple, efficient, and dignified, it's building on mobile phone technology to get cash to people in need quickly.  If you're just hearing about GiveDirectly, don't donate yet.

**[11:33](https://www.youtube.com/watch?v=uXWFncEexBQ&t=693s)** Just go read up on how it works at givedirectly.org/howai. I did, and I found it really eye-opening. That's givedirectly.org/howai.

**[11:49](https://www.youtube.com/watch?v=uXWFncEexBQ&t=709s)** I think the other thing you need though with these form factors is you need new user experiences that drive behavior change in the workplace where behaviors are very calcified. I find one of the things that's really interesting working with larger companies is they will adopt the tools 100%. They'll put money behind tokens and compute. They will buy the applications and they will not change their meeting cadence. Everybody does the work the exact same way, and they're going like a little faster with more morning briefings and more prototypes, but they haven't taken a step back and said, okay, now we have these persistent agents or we have these new new contributors to our work product. How do we redesign how work happens? And I think product has to push that behavior change. It doesn't really happen naturally.

**[12:33](https://www.youtube.com/watch?v=uXWFncEexBQ&t=753s)** Yeah, I think we have to do both. I think that I do see some things happening in the industry right now that are relying a little too much on everyone totally overhaul their work.

**[12:43](https://www.youtube.com/watch?v=uXWFncEexBQ&t=763s)** Yeah.

**[12:43](https://www.youtube.com/watch?v=uXWFncEexBQ&t=763s)** Um, one of the things that we talked about is kind of how we've seen this huge surge from like Anthropic and Open AI to put these like viewers simplified editors for office documents or products. Um, I think Anthropic even this week kind of announced, you know, another set of things in this space. The challenge with that is it's exactly what you just said. Um, everyone else is still working in all.

**[13:02](https://www.youtube.com/watch?v=uXWFncEexBQ&t=782s)** Mhm.

**[13:03](https://www.youtube.com/watch?v=uXWFncEexBQ&t=783s)** They're in Word, they're in Excel, and they're in PowerPoint. And so it's fine to build the ability to add someone to a document in one of these apps, and then they can technically open it and technically collaborate. But that requires this like upheaval of this huge organizational change of like the main editors people use to do their jobs.

**[13:20](https://www.youtube.com/watch?v=uXWFncEexBQ&t=800s)** Yep.

**[13:21](https://www.youtube.com/watch?v=uXWFncEexBQ&t=801s)** When it came time for us to figure out this this same problem, we actually started in a similar place, and we very quickly realized the only way to do this right is to put the whole office suite inside a co-pilot. And so when you have a document you're collaborating with someone and they're in the standalone Word app and you're inside of co-pilot still editing with AI and going back and forth, you're in the same document. And so you're editing, you you've gotten to evolve your workflow, but you made the decision for you.

**[13:44](https://www.youtube.com/watch?v=uXWFncEexBQ&t=824s)** Yep.

**[13:44](https://www.youtube.com/watch?v=uXWFncEexBQ&t=824s)** Uh, and everybody else was able to still keep doing their thing. What we see is like when people are able to then see in practice with, you know, embracing the way that work is happening, um, but allowing that to then be this ladder they can climb up as individuals, not requiring this collective action problem. That's one of the ways we can start to get there. The second thing that we see is it's really about finding the groups of people that can kind of help pull our teams and our organizations forward. So even just speaking personally from experience, um, we definitely see that like the developer in many ways is like the frontier persona. Um in that way, we have to do two things. We all have to pay really close attention to what developers are doing and the ways that like agent development environments are evolving from the command line, evolving from the IDEs that came before. And we have to ask ourselves, what is the knowledge work kind of uh uh information worker more equivalent of a lot of these things. But the second thing that we all have to do is we all have to be doing a little more coding.

**[14:37](https://www.youtube.com/watch?v=uXWFncEexBQ&t=877s)** Yep.

**[14:37](https://www.youtube.com/watch?v=uXWFncEexBQ&t=877s)** Um and I think what's so exciting about these models right now is like when it comes to coding, they've like raised the ceiling. A pro dev can do more than they've ever done before. But at the same time, they've also lowered the floor. And now suddenly people that would have been too intimidated by an IDE or too intimidated by braving the command line or setting up a local development environment, which for like hobbyist engineers, like I would just maybe what I would consider myself. I technically studied computer science. It's been a while. Um managing your local environment is like

**[15:05](https://www.youtube.com/watch?v=uXWFncEexBQ&t=905s)** No, it's like I've been personally victimized by my Python environments enough for a lifetime.

**[15:10](https://www.youtube.com/watch?v=uXWFncEexBQ&t=910s)** Yeah, exactly. And environment variables, everything else, it's a lot. Um and so that's one of the reasons I'm super excited actually about what we just did with Code. Um which is again, Code has existed in Claude for like years at this point. Um but the version of Code was like local, just ran directly on your machine. It was great for developers.

**[15:30](https://www.youtube.com/watch?v=uXWFncEexBQ&t=930s)** Yep.

**[15:31](https://www.youtube.com/watch?v=uXWFncEexBQ&t=931s)** For most organizations, the thought of their knowledge workers suddenly being cut loose on the machine directly that they've given people with to work on sensitive files to create like the dashboards like you saw earlier today, terrifying. And so the version of Code that we're bringing to market is one where if you're working locally, it's totally inside the sandbox, but by default, it's actually running in the cloud. It's running in your secure tenant. So when you're doing these like big operations and creating this like super rich dashboard from different data sources and Dynamics or from Power BI, all that is happening leaving the data at rest. And so nothing is like flying across the wire. And this is the way that we can actually go to more organizations and say, "Hey, developers are the frontier persona, and now there is a way for you to actually start to feel what they are feeling and like experience this that is totally safe for you to do, but actually helps you stretch your imagination." This has been like a transformation internally. Our one of the people that's made the most things in the code tab, uh internally is our head of our user research team. And she just now creates

**[16:25](https://www.youtube.com/watch?v=uXWFncEexBQ&t=985s)** this like she has this like running like product that anytime you do new user research, it just like hydrates into like this thing that she's built. And so 100% of our organization now stays on top of something that otherwise would have been like PDF attachments and emails that you'd like hope people read. Instead now, it's like when people are doing their dashboard review in the morning, it's just another dashboard that you can start. And so this is like really started to transform kind of that diffusion question for us.

**[16:50](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1010s)** Okay, so I'm going to end with a very fun product person question, but let's talk about identity, agent identity and branding because you and I both agreed we don't want a fuzzy agent. We and and I think it's hard because you are presenting these agents as collaborators on your team and they speak to us in natural language, so they have some sort of personified identity. So what were the principles by which you designed the personality and the presentation of these agents?

**[17:20](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1040s)** I I mean, we've been doing this for a long time. Uh we a lot of the team now working on this kind of unified copilot with me uh was one that worked on our consumer copilot, you know, a year and a half ago. And we created this uh cute guy called Miko. Uh and uh it was one of the first like embodiments and kind of visualizations of one of these AI characters. And we learned a lot about like expression, about the right way to convey emotion. It it actually a lot of the same social principles we talk really, really matter in getting this right. Um I think what we talked we talked about a minute ago. Um I just don't want my co-workers to be furry. Like as long as they don't have

**[17:54](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1074s)** a beard.

**[17:56](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1076s)** Yeah, but like

**[17:56](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1076s)** It's very interesting to say.

**[17:58](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1078s)** the whole thing. Thing like and it's like blue and it's like that feels like a lot to me. Uh and so what we really wanted to nail uh when it came to like kind of bringing autopilots to life is it needed to be super expressive. It needed to be like quite unopinionated in terms of it feeling like it fit into your life. We still let you name it. We still let you pick your shape and your kind of like squiggly which we talked about. Uh we do this really cool uh kind of like homage to Clippy with the nose, the eyebrow hair, that little like combination. Um and and and what it means is like you actually, especially the thinking states, um it really like comes to life in like a really special way. We have a new update coming to the mobile app, I think in like the next week. And uh it's now like much more rich and much more animated and kind of responds to you as as you interact with it. And so I think that what people have to thread the needle on here is like you need the right kinds of anthropomorphizing of these kinds of characters to accomplish the jobs this thing actually has to do.

**[18:57](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1137s)** If you do this in like a gratuitous way, or you just start as like all the way in like Disney and Pixar land and then like slowly walk your way back, you will inherit a whole bunch of things that don't serve the workplace, that don't serve real productivity. And when it comes to our product, whether it's the thing you're using at work or the thing you're using personally, I don't need to be the place where you're like ordering a bunch more Postmates or like your rates. I don't need to be the place where you're like scraping your followers list to try to see who unfollowed you. What I really care about is in your personal life, I want to be the place where you financially plan, where you work on like maybe like a health thing that you're trying to figure out with our health product. I want to help you with your taxes. Um and when you go to work, I want to help you with real work.

**[19:37](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1177s)** Yep.

**[19:37](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1177s)** And so to earn that role in your life, whether it's in the workplace or whether it's personally, we have to take this a lot more seriously uh than other people.

**[19:44](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1184s)** Well, I think you did a good job. I I I I see a lot of agent avatars and you're not the bottom of the list, to the very least. So good good job. Well, thank you so much. I appreciate it.

**[19:54](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1194s)** That's good. Thanks for coming. Yeah, good to see you.

**[19:57](https://www.youtube.com/watch?v=uXWFncEexBQ&t=1197s)** Thanks so much for watching. If you enjoyed the show, please like and subscribe here on YouTube or even better, leave us a comment with your thoughts. You can also find this podcast on Apple Podcasts, Spotify, or your favorite podcast app. Please consider leaving us a rating and review, which will help others find the show. You can see all our episodes and learn more about the show at howaipod.com. See you next time.

