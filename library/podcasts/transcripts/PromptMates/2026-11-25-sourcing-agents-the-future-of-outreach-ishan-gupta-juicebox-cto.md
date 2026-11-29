<!--SUMMARY-->
## Actionable summary
**Guest:** Ishan Gupta, co-founder and CTO of Juicebox, the AI sourcing agent vendor, speaking about his own product and its internal response data at PromptMates Live in San Francisco  ·  **Show:** PromptMates, 25 Nov 2026
**Tags:** ai sourcing, ai agents, outbound sourcing, sourcing, rec tech, hiring manager alignment, human-ai collaboration

**When to use this:** You are deciding whether sourcing agents will flood candidates with outreach or sharpen it, and you want to know which signals make a cold message land.

**Big idea:** Agents spend their effort on working out who is the right fit before anyone is contacted, so good agent sourcing means reaching out to fewer people and hearing back from more of them.

**Frameworks & plays:**
- Compare agent sourced and human sourced leads on the same sequence before you change your outreach copy. Gupta says Juicebox sees 30% higher response rates from agent sourced leads with the "exact same sequence, exact same company, exact same talent brand", which is the vendor's own internal measure.
- Target on timing and location signals, not just skills. His example is a search engineer who has built search for the last 10 years, is at the tenure when they usually switch roles, has just hit a vesting cliff, and has already lived in the city you are hiring in, which makes relocation easier.
- Judge an agent on the quality of a small daily batch. One host admitted his first reaction to about 20 agent sourced candidates a day was "only 20", until he saw that a well researched 20 can be enough for a first interview list.
- Make recruiting a business wide priority by having every hiring manager look at profiles, calibrate and run intakes. Gupta credits this, alongside the talent team, for Juicebox growing from about 25 people to 110 in a year.
- Put the agent where hiring managers already are. Gupta wants agents in Slack, through MCPs and on mobile, able to ping a hiring manager for feedback when that is what unblocks the search.

**Data & benchmarks:**
- Agent sourced leads got 30% higher response rates than human sourced leads on an identical sequence, according to Juicebox's internal tracking. No sample size or method was given.

**Tools & prompts:**
- Juicebox has launched on mobile, has moved into healthcare recruiting, and was due to launch a feature the captions call "Blends" the next day, which lets agents pull context from across your stack without being told.
- Gupta's direction of travel is proactive agents that watch the ATS, read rejection reasons and adjust their own criteria without being asked.

**Contrarian take:**
- Gupta calls recruiting a zero sum game, because within any period there is a finite number of people who fit a role and another company gets whoever you miss.
- A host argued AI has damaged inbound far more than outbound, and Gupta says companies using agents end up contacting fewer people to fill the same role.

**Steal this (do tomorrow):**
- Add two filters to your next search, people at their usual switching tenure and people who have lived in your hiring city before.
- Split your next sequence by lead source and compare reply rates before rewriting the message.
<!--/SUMMARY-->
# Sourcing Agents & the Future of Outreach | Ishan Gupta (Juicebox CTO)

- **Podcast:** PromptMates
- **Channel:** PromptMates
- **Date:** 2026-11-25
- **Duration:** 15:05
- **URL:** https://www.youtube.com/watch?v=i3duTK1WOxQ
- **Fetched:** 2026-11-29
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Juicebox builds AI sourcing agents that companies use to find and reach the right people for a role. We sat down with Ishan Gupta, Co-Founder and CTO at Juicebox, at PromptMates Live in San Francisco.

He talks through how Juicebox got started, why he sees recruiting as a zero sum game, what is next for sourcing agents, and the finding that agent-sourced leads get 30% higher response rates than human-sourced leads on the same sequence.

00:00 Welcome & intro
00:35 How Juicebox got started
03:43 Why recruiting is a zero sum game
05:58 What's next for sourcing agents
11:35 The future of outreach

Connect with Ishan: https://www.linkedin.com/in/ishangpt
Learn more about Juicebox: https://juicebox.ai

Full episode: https://www.youtube.com/watch?v=ldRyBCD6Ius&t=1177s
Join the PromptMates community: https://www.promptmates.ai/community
Weekly newsletter: https://www.promptmates.ai/newsletter
Catch the next live show: https://luma.com/promptmateslive

#TalentAcquisition #AIRecruiting #Juicebox

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=0s)** Let's welcome in Jashan.

**[0:01](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=1s)** Hello.

**[0:01](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=1s)** Hello. Thank you for joining us.

**[0:04](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=4s)** Oh, this is great. I love the setup.

**[0:06](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=6s)** That's lovely. If anyone hasn't noticed, of course, we are in the Juicebox office who are kindly kindly hosting us. We have punk on of your capybaras behind you with a punk hairstyle.

**[0:16](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=16s)** The capybaras are so popular at conferences. People love it.

**[0:19](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=19s)** Nice. We want to We want to start with a little bit of of of love bombing you if that's if that's cool. So we made a little bit of custom merch for this and yeah, maybe show the camera the back.

**[0:32](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=32s)** I love the logos.

**[0:33](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=33s)** The backstory here for anyone who doesn't know, right? Like yours and David's first business was actually like the music. That's right?

**[0:39](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=39s)** was. Yeah.

**[0:41](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=41s)** Tell us a little bit more for anyone who doesn't know your story.

**[0:43](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=43s)** So we met we met virtually through like this online competition thing. And this is way back in the day. This is like when I I was still in high school. David had just graduated from college and I was about to start college. Everything's virtual. There was not much school work to do and I was like, maybe we should just try building some cool things. We knew at some point that we wanted to build a business. And we're like, hey, let's just start with a few fun projects and we're like we both like music. Let's try building a music app. And it was a social music discovery app. You could like, you know, it's it's sort of like a TikTok style feed where you can scroll through and discover new music and it learns from your taste. And we built that. It worked pretty well. We got up to like 50 60,000 users. But one of our realizations was also that music is a really tough industry to build a business in. It's sort of an oligopoly. Like there's three labels that own everything.

**[1:26](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=86s)** Yeah.

**[1:27](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=87s)** So we ended up deciding it's not quite the right business to build, but it was the first project we built together that worked really well.

**[1:33](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=93s)** Nice. This reminds me of chicken tender, Jashan. You want to tell everyone about chicken tender?

**[1:38](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=98s)** Yeah. So about two weeks ago, my daughter came to me with the idea of like when we go out on like daddy daughter dates like to choose a restaurant to have an app where you we could flip through and see what it was. So we made the basically Tinder version of that and we called it chicken tender. That how clever we are.

**[1:54](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=114s)** I love that. Nice. Okay, so you give up on the music idea. How do you end up building a recruiting software?

**[2:00](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=120s)** Okay, so we gave off on the music idea. Clearly not a good business to build, but we ended up realizing we worked really well together and we should try to build a business. So we decided we'll start a company. What are the ideas we feel excited about? And both of us had been on the candidate side of recruiting many times. So we had been looking for roles, right? And we were very early in our careers. We didn't have a lot of like credentials or anything. We often had to like go out of our way to really figure out these opportunities for ourselves, like reach out to people and just looking for different roles. And we as a candidate, it can often feel like that recruiting is somewhat inefficient because sometimes you don't hear back. Sometimes people you talk to have very different requirements that they're telling you. And we felt like, okay, if it's so inefficient on the on the candidate side, I wonder what it's inside companies. Maybe we should try to figure out what how recruiting, how talent actually works inside of these companies. So we started talking to a bunch of recruiters and trying to figure out where are the challenges, where are the bottlenecks? Why is it that companies have to interview so many

**[2:59](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=179s)** people to figure out who's the right fit? And we started identifying so many of these challenges. And the biggest thing that always stood out to us was being able to pinpoint exactly who the right person for a role is, calibrating in the first place, and then running a search and sourcing those people correctly. And that's how we like started working with recruiters, understanding their challenges, understanding what are things in talent that we can be helping with. That's how we basically got into the space.

**[3:23](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=203s)** Nice. I want to get inside like how you think about recruitment now, like having been in the in the game for a little while. And I was listening to you on another podcast yesterday. You described recruitment as a zero sum game. I think it's a very interesting concept. So maybe you could talk a little bit more about that.

**[3:34](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=214s)** Yeah. It's very interesting because you know, like Google Ads, for example, is a business that's sort of a zero sum game. There's a finite amount of advertising space that exists. There's a set number of people who are going to be searching for sneakers tomorrow. And if you're a company who's selling sneakers, then it's your job to be competing for that ad spot. In some ways, recruiting is sort of similar. Obviously, there's new people who join the work the the the workforce every year. But within a specific period of time, there's a finite number of people who are a fit for a specific given role.

**[4:06](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=246s)** Mm.

**[4:06](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=246s)** And it's your job as a company to figure out what is the best way for me to compete with others and get this person to join my team. So that's that's the reason we say that recruiting is a zero-sum game is because it's so competitive. There's finite number of candidates. There's only so many people who are a good fit and you need to figure out how do you convince a candidate to be at your company.

**[4:25](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=265s)** Yeah, cuz you don't have to convince the sneakers to get on somebody's feet, right? It means it's almost like a double sell for recruiters. Yeah, exactly.

**[4:32](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=272s)** I think it's like hard. You never For most people, you don't exactly feel the pain because okay, you don't get the top candidate. There's probably another one that you you get and as a recruiter you close the role, but that compounds over time, right? Companies hurt by not getting the best talent. But I think you can see an extreme example of this playing out now with AI researchers at the at the labs, right? And there's a reason the comp is just going absolutely crazy because they know if they miss out on the these very small group of people, they'll go to one of the other labs and ultimately they will probably win.

**[4:58](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=298s)** Yeah, exactly. I think that's the best like extreme example of that where there's a finite number of researchers which is really good at something and as a as a foundational lab, you just really want them. You like you kind of have to get them otherwise like another lab gets them. And that's why people are willing to pay you hundreds of millions of dollars in comp popularly, which is the best example of this like extreme recruiting.

**[5:18](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=318s)** Yeah. I mean, it's not dissimilar from professional sports, right? I mean, there's only so many guys in the NBA, so therefore they they command a premium.

**[5:25](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=325s)** Yeah, I think there was a there was a Wall Street Journal article about how labs are starting to look like NBA teams and I thought it was really funny.

**[5:32](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=332s)** Cool. Let's talk about how maybe you like win and compete for that for that talent and I want to talk about agents. Early this year I dubbed like 2027 as the year of the agent. That might have been a little bit late cuz we're already seeing some of that, but I think directionally that that's correct. How do you think about agents and maybe like specifically for sourcing is really kind of your area. So conceptually, how do you think about it? And then I'd love to get into what's next for Juicebox of agents.

**[5:52](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=352s)** Yeah, of course. So first piece around what you're talking about of you know, like how do companies compete for this talent. I think the number one thing that we're seeing that good companies do well that are able to drive a lot of hires is they make recruiting a business wide priority. And we've seen this internal internally as well where like in the last year we've gone from I think 25 people in the beginning of the year to now 110 people, which is a lot of growth. And the reason we're able to do that is one because we have an incredible talent team that we really love. They're amazing. Shout out to them. But at the same time, one thing that really worked well for us is making recruiting a business priority. Every single hiring manager has to feel bought into recruiting and they all have to care about finding talent, sourcing talent. Your hiring manager should be looking at profiles. They should be calibrating with you. They should be doing intakes. And when people look at recruiting as a business priority and hiring managers start to understand the importance of it, I think things really start moving in the business. Talking about agents, that's also something that ties back into it where how do we see

**[6:50](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=410s)** sourcing agents? I think sourcing agents will be more and more omnipresent. They should not just be something a recruiter interacts with once every week and they're like, oh, let me find a few profiles. They should be present in more surfaces. They should be available to hiring managers. They should be able to ping your hiring manager to get their feedback when that is what will unlock them. And I think those kind of things will start to emerge more and more within agents. That's something we care a lot about internally as well is making sure that your agents are not just interacting with recruiters. They're able to interact with different stakeholders in the business. They're able to get feedback where needed and they're truly more omnipresent and more proactive in some ways.

**[7:25](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=445s)** I guess one one part on that, you just launched on mobile as well.

**[7:29](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=449s)** Yes, we did.

**[7:30](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=450s)** And like I never really considered mobile as a channel, but like for us, you know, we're using like Grokbot as a personal agent for our company, right? And like my mobile use for work has gone up quite rapidly because of that. Yeah, yeah, for sure. I'm speed dialing my my agents now, which is crazy. And so yeah, do you see the future of recruiting is like not necessarily just on laptops, is it?

**[7:50](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=470s)** I To be fair, I I still think a good chunk of it will be on laptops because I think the interface is just nicer when you're reviewing profiles etc. Like sometimes they're a little bit too complicated to show on mobile. But I think the interesting thing about it is that sourcing used to be a complicated enough workflow that no one would imagine doing it on on mobile, right? Because you can't really put that much trust into into an agent to be able to do that. So in some ways, it's it's almost representative of how much trust people are now putting into agents, how much trust they're building with agents that they feel like they can let the agent drive the process and they're happy to unlock it over the phone. So like let's say you're on your commute and you're like, okay, there's a couple of questions I need to answer for my agent and then I'll get back to work.

**[8:31](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=511s)** That's something you feel comfortable doing on mobile, right? But I I still do think for a good chunk of workflows like editing emails etc. Desktop is still probably going to be a important workflow, important interface.

**[8:42](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=522s)** Okay, this is my cheeky question. What can we what can we expect from like the Juicebox agents and what's on the roadmap coming soon?

**[8:48](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=528s)** That's a good question. As I mentioned, I think Slack and MCPs are going to be big. Being able to control your agents from different surfaces. Like we want our agents to be present across the organization. We want recruiting to be treated as a business priority. And I think the way to do that is making it really easy for the entire company to interact with Juicebox agents. That's going to be one big part is it being present in different surfaces.

**[9:10](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=550s)** Yeah.

**[9:10](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=550s)** Another big thing we are very excited about is different verticals. Recruiting does not look the same in different places. Like healthcare is a big one we invested in recently. Recruiting for clinical professionals very different from recruiting for tech professionals. And I think the way we get better is by serving each one of these verticals individually, putting a lot of focus in improving data quality, freshness etc. across different verticals. So agents will continuously get better across these different verticals. And the last piece is we want agents to be more proactive than be reactive. Today agents can often feel reactive. When you feel like okay, I need to source more, you go to your agent, you send it a message and then it finds people for you.

**[9:49](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=589s)** That's not how a really good employee works. If you if you're working with a really good sourcer or any team member, they're more proactive. They know when you need to source more pipeline. They know when they should be adjusting their criteria. They look at rejections, reasons in the ATS. They understand feedback and they're able to adjust based on it. So I think agents becoming more and more proactive is a theme we are working towards where you don't need to come in and unblock the agent from time to time. It can constantly monitor your workspaces, your ATS, etc. And then take some of those actions for you.

**[10:20](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=620s)** Could you imagine if an agent were to bring you that hey Joe, this guy would be a good match for like the role that you you know, you hired for two years ago or eight months ago or something like that. And I know you don't have an open wreck right now, but what do you think? I mean, that's how an executive recruiter opportunistic hiring and that's how they operate.

**[10:34](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=634s)** It's like the employees, right? We just hired someone like then being high agency was something we really wanted and our employees, right? So surely high agency agents is also what we're going to want. I think the other thing is interesting is like sometimes it feels like everything is built per tech and you mentioned about like you must feel this pain the terror even like you have a corporate function, but you have healthcare professionals as well.

**[10:55](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=655s)** Yeah, we hire everything from the folks that are dropping blood into the samples to the folks that are driving the forklifts to the doctors to the phlebotomists to the tech and it's really nice to see tools start to step out of just fighting for Python developers. Yeah.

**[11:08](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=668s)** The the economy is much larger than than tech and we're excited about serving all of them. We we do have a launch coming up tomorrow, which I think you guys would would also enjoy. It's it's around our agents. It's called Blends and it's around the theme that I was talking about where agents are able to be more proactive. They're able to proactively understand context from different places across your stack rather than having to give them all the information necessary to work well. So we're very excited about that.

**[11:39](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=699s)** Cool. One of the topic I would I'd be really interested in your thoughts on is like the future of outbound and I think the wider con if we roll back the clock here, like people were really worried about AI impacting outbound because of like number of outreach that you could send. If it's if you could send infinite outreach, then the value of outreach will go to zero. Interestingly, AI has not positive like negatively impacted outbound. It's negatively impacted inbound in a serious way and you know, we spoke about this on a tons of shows like the the sorry state that inbound's in right now and I'm a big believer that sourcing has never been more alive than it than it is right now. A lot of people in our community are actually like the response the with inbound is just to do more sourcing and to do outbound more.

**[12:16](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=736s)** But like yeah, how do you see outbound developing? Do you think we will run into this problem where like outreach volume becomes too high and and the channel kind of stops working or what do you think the future of kind of outreach is?

**[12:31](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=751s)** get better response rates from agent sourced leads than from human sourced leads. That's a metric we measure internally very closely. And for the exact same sequence, exact same company, exact same talent brand, we see 30% higher response rates coming from lead sourced by an agent than lead sourced by humans. And the reason I think that happens is because agents will spend a lot of tokens, a lot of time trying to figure out who the right fit is. So I think it's it's interesting that because you would assume that because you can just reach out to so many more people and you can personalize so many more emails, the volume should go up. We see the inverse. Companies who use agents end up reaching out to less people to fill the exact same role and get the exact same number of interested people in their pipeline because agents are able to spend so much time figuring out who exactly is the right fit for this role.

**[13:21](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=801s)** And when you're reaching out to people who are like, okay, you're looking for a search engineer, this engineer's built search for the last 10 years in their career, they're also exactly at the right tenure when they usually switch their roles. It's also exactly the time when they just hit their vesting cliff. It's also exactly the city that you're reaching out to where they already lived in the past, so they're more open to relocating. These are the kind of signals that agents are able to spend more time identifying, which is why the people they reach out to end up responding more. So I think over time as agents get better and we're able to do a better and better job of search in the first step, you would need need to reach out to less people to generate the same amount of pipeline.

**[13:57](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=837s)** That's so interesting. Actually, my first reminds me when I was using the Juicebox agents myself around the time they they first came out and it worked like the agent would source or I think it was around 20 candidates a day at that point for you. And like my first response was like only 20 but that was like my recruiter brain of like if I'm sourcing, I'm just going mass volume is kind of my approach to a lot of problems in recruiting. But yeah, I hadn't thought about this like reframing of, well, actually, if all those 20 people are incredibly well researched, that should be a good enough pool to get your first interview list from.

**[14:27](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=867s)** Well, it's more the idea too that it's the same amount of work, like tokens spend being work, but it's shifted to more top of the funnel. So you're right. So you're reaching out to a much more appropriate individual.

**[14:38](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=878s)** Mhm.

**[14:39](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=879s)** The whole reload trick, by the way, I never thought about that. That's really cool. That's a good one because like I'd be more apt to move back to a place I'd already been

**[14:46](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=886s)** Yeah.

**[14:46](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=886s)** than like someplace I'd never been, for instance.

**[14:49](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=889s)** Yeah.

**[14:49](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=889s)** Yeah. We got down there two times, Shopify over there, like a prime example.

**[14:54](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=894s)** There you go.

**[14:55](https://www.youtube.com/watch?v=i3duTK1WOxQ&t=895s)** Awesome. Well, we'll look out for the launch tomorrow. You you picked our interest, Ishan. But yeah, thank you so much for joining us. Thank you for hosting us. And we'll throw the Juicebox website in the chat for anyone who would like to learn more.

