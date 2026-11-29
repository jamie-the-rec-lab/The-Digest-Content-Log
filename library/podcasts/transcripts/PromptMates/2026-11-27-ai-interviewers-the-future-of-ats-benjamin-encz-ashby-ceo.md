<!--SUMMARY-->
## Actionable summary
**Guest:** Benjamin (Benji) Encz, co-founder and CEO of Ashby, the ATS vendor, speaking the day after launching Ashby's own AI Interviewer and drawing on its use in Ashby's own hiring  ·  **Show:** PromptMates, 27 Nov 2026
**Tags:** ai interviewing, candidate experience, candidate communication, rec tech, ai agents, inbound recruiting, high-volume hiring, interview design, talent density, ai interview notes

**When to use this:** You are weighing up an AI interviewer and want to know how to introduce it without wrecking candidate experience, and where it finds hires you would otherwise miss.

**Big idea:** An AI interview works when it is offered to a narrowed, informed group as an extra way in, not thrown at every applicant, and its real value is interviewing promising people you never had calendar time for.

**Frameworks & plays:**
- Start opt-in and explain it. Ashby let candidates choose a human video call or the AI interview and told them why it exists, how it will be reviewed and what happens next, and Encz reports 92.9% positive candidate responses across early access, which is the vendor's own figure.
- Run a "second look" path. The strongest CVs go straight to a human as before, and promising runners-up are told plainly they missed the first cut but can take an AI screen to earn a place in the funnel. Encz says Ashby has made about five hires from one such initiative and six from another.
- Go back to people you rejected a year ago purely for lack of interview capacity and invite the most promising to an AI interview. Ashby made "another couple of hires" this way.
- Never send every inbound applicant to an AI interview. With 1,000 applicants and one hire each person has a 0.1% chance and will resent the time, so screen CVs first and give feedback afterwards.
- Do not cap the length for fear of drop-off. Ashby saw interviews from 10 to 40 minutes with no negative effect on candidate experience.
- Tell candidates at the start that you will interrupt them. Encz says shallow, list-driven questioning is the most common fault he sees in interviewers from other companies, and deeper probing is the most effective fix he has made.

**Data & benchmarks:**
- The AI Interviewer was rebuilt over nine or 10 months after Ashby acquired the TalentLlama team, and tested with 20 or 30 design partner companies on real candidates.

**Tools & prompts:**
- Ashby's AI Interviewer has a slider with three levels of probing depth.
- Encz says Ashby is building intake, scheduling agents, MCP and API access to everything, and an assistant you can talk to from Slack, while partnering with Juicebox for sourcing.

**Contrarian take:**
- Encz does not accept that every candidate must get an identical process, since referrals and senior candidates have always taken different routes, and he says the scarcer the talent pool, the higher touch the experience should be.
- He describes himself as "frustratingly patient" in hiring, and says several times a month he argues against making a hire even when the gap hurts.

**Steal this (do tomorrow):**
- Pull last year's "no capacity" rejections for one role and plan a second look for the best of them.
- Open your next interview by saying you will interrupt so you can make the most of the candidate's time.
<!--/SUMMARY-->
# AI Interviewers & the Future of ATS | Benjamin Encz (Ashby CEO)

- **Podcast:** PromptMates
- **Channel:** PromptMates
- **Date:** 2026-11-27
- **Duration:** 23:57
- **URL:** https://www.youtube.com/watch?v=SCXYrEKSXjU
- **Fetched:** 2026-11-29
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Ashby has launched its AI Interviewer, built on the team it acquired from TalentLlama at the end of last year. We sat down with Benji Encz, Co-Founder and CEO at Ashby, at PromptMates Live in San Francisco the day after launch.

He talks through what they learned using it on their own hiring and with early customers, the second look path that has already led to hires they would have missed, how the ATS is changing, and why he stays frustratingly patient when hiring.

00:00 Welcome & intro
00:40 Inside Ashby's AI Interviewer
10:07 How the ATS is changing
18:47 Whether AI is coming for recruiter jobs
20:53 Hiring with patience & better interviews

Connect with Benji: https://www.linkedin.com/in/benjaminencz
Learn more about Ashby: https://www.ashbyhq.com

Full episode: https://www.youtube.com/watch?v=ldRyBCD6Ius&t=3572s
Join the PromptMates community: https://www.promptmates.ai/community
Weekly newsletter: https://www.promptmates.ai/newsletter
Catch the next live show: https://luma.com/promptmateslive

#TalentAcquisition #AIRecruiting #Ashby

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=0s)** Hey, Benji. Thanks for coming on. Good to see you.

**[0:03](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=3s)** Good to see you. Thanks for having me.

**[0:05](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=5s)** Great to have you here. We actually have we have a little gift. We want to love bomb you to start start the show, and so we have a little gift. And we gave one to Ishan, too.

**[0:11](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=11s)** Amazing.

**[0:12](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=12s)** And so we heard hopefully I'm right we heard on a podcast that your first side hustle was selling cassettes in school. Is that

**[0:19](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=19s)** actually true. Wow. You're like doing some deep listening already. I assume

**[0:23](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=23s)** have some agent-driven research.

**[0:25](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=25s)** there's actually a black market activity of those copyrighted music so uh but I think there's there's some period where it expires, but that was yeah amazing.

**[0:33](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=33s)** That's yeah something you and the Juicebox team have in common. They also started in uh in the music space and pivoted into recruiting recruiting tech.

**[0:39](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=39s)** Nice.

**[0:40](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=40s)** So exciting week for Ashby. Big uh big announcement yesterday. Do you want to kick off by telling us a little more about that?

**[0:45](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=45s)** Yeah, so we launched our AI interviewer, and that came out of our very first acquisition that we made, which is also exciting. That happened end of last year. We acquired the Talent Lama team, and they had an AI interviewing product, and then rebuilt their product over over the last like nine or 10 months um and then launched it yesterday. Um really exciting. I think it's interesting because I met Adam, who's one of the two founders um like a couple of years back, and he was trying to pitch us on AI interviewing for our own internal team, and I was like quite skeptical. I think in my mind I had like the you know weird uncanny valley AI avatar talking to you and stuff like that, and I thought it was just not a good fit for the kind of people we tend to hire.

**[1:22](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=82s)** Um but then our recruiting team ended up rolling out Talent Lama internally, that original product for some of our support roles, and it worked really well. And then we were like okay I think if if we're getting value from this and we think we can benefit by integrating deeper into the product it would be a good move. And so

**[1:37](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=97s)** Nice.

**[1:37](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=97s)** that's roughly what transpired. Um and yeah happy to take it from there.

**[1:42](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=102s)** Yeah, tell us so what does the last year look like? So it feels like you've been like you said like intentional like it was 25, right? You acquired the team and then a year to get to this point. So what's been the like internal steps to to get like and feel like now you're at a place where it's ready to roll out?

**[1:54](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=114s)** Yeah, there is few components to that. Um one at Ashby we generally built all the product on kind of a shared So, early on we invested a lot in building blocks around like the design system, permissions, workflows, all all the things. And so when we do acquire something or look to acquire something, we don't want to just like take that tool and, you know, rebranded and plug it in, but instead we need to rebuild it on all these like primitives. So a big part of it was doing that such that it's like fully and deeply integrated. So you can do all the automations you can do in the same way you can do it with regular scheduling, you can do it with interviewing, if you want to review interviews it's all the same, application reviews the same. And then there's a second part of redoing a lot of the interactions. So the team had built on just like a prior generation of like voice models and and other things.

**[2:37](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=157s)** So we rebuilt all of that and there's been a lot of improvements on voice models over the last years. So yeah, we really focus on like real time, low latency, um and then we did a lot of emails on the quality of the conversations as well. So these are like the two big buckets. And then obviously we rolled out internally first and then spent the last few months with design partners, probably 20 or 30 companies in total that started using it with real candidates. And then we got to this point.

**[3:00](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=180s)** Nice. And so what have you seen? I think a lot of teams will be thinking like is this a path we want to go down? There's a bit of a like uh decision on the amount of inbound they're dealing with it would be very helpful, but then there's like a philosophical element to it as well. So I'm interested from testing on your own teams and the design partners like what data are you seeing and maybe what do you think current best practice kind of looks like for for rolling these out?

**[3:19](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=199s)** Yeah, I think some of the surprising things for us was like the, you know, candidate experience because I think that's the number one concern. So we had I think yesterday we said 92.9% positive responses and I think that's, you know, across all these early access things and we've kind of refined some of the products and sensor, but I think the interesting thing is candidates generally have been really positive um on the experience. I think it comes from how we did internally and how our design partner customers structured whether they're using the interview. So we started with opt in, which obviously changes the perception, right? If you're as a candidate choose to go down a path you can have a much better experience.

**[3:53](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=233s)** And then really structured communication around it of like hey there is an AI interview, here's why we do it, here's how we're going to look at it, here's what happens afterwards. But we find like when you do all of these things, then candidate experience is largely a solved thing. Um and then the kind of upside that we see, which is quite exciting, is hiring people that we just wouldn't have not talked to in the past. And we see that across our customers too. And so it's actually two different initiatives where we've now made like I think five hires in one case and six in another. So a substantial number. One was the kind of second look approach we took. So we started only opt-in where people can just choose their path, video man or AI interview.

**[4:28](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=268s)** Then the second iteration that we've added for some of our roles is we will advance some set of candidates that based on resume review look like the best candidates. They go right to a human uh interview as did in the past. But then we take a subset of runner-ups that look promising, but we just don't have time on the calendar for them like, hey, you didn't make the first cut, but if you're really excited about us, but you can take this AI screen and you can make your way into the funnel that way. So we made a number of hires from that path, which has been awesome. Um and the second one has been people that we rejected in the past. So we actually started that like a couple of months back, but we went back for people every year had no capacity to interview like a year ago and we invited the most promising from that pool to an AI interview and we made another couple of hires out of that as well.

**[5:06](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=306s)** Wow.

**[5:07](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=307s)** So I think that's the most exciting opportunity and that's similar to what we see. There's different use cases for different customers. Uh some have like really repeatable screens where the recruiter is doing some very very basic line of questioning um and they have really high no-show rates and it's a really volume role where like this first screen is a lot of logistics. I think that's a different shape where it works really well too. But yeah.

**[5:26](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=326s)** I mean we were talking about the start of the show with Dan, right? Like the these transferable skills and like you know, Dan for context ran a CrossFit gym before getting a job in recruiting, right? And like so on paper probably not exactly the the uh the right fit, but it's worked out great for him and we just had an awesome demo from Dan. But like the ability to like screen these candidates who like, okay, on paper they might not be able to do this, but they could be an incredible candidate once we get to know them, I think is one of the positive sides. I think this seems to be the general consensus at the minute is to make it optional. I find this interesting because the the narrative for for like many years in recruiting is to try and give every candidate the same process, right? From a objectivity standpoint. So, how do we I mean, how do we all feel about this? Like, candidates can have a different uh experience on some being interviewed by AI and and some not.

**[6:13](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=373s)** Yeah.

**[6:14](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=374s)** Can I say one thing? The way that you talked about the transparency aspect of like you weren't chosen from the first pass, but we want to give you an opportunity. Like, I've never thought of doing that, but that that if I were a candidate, it's like, okay, I get it. Like, I get why I'm talking to a screener and they're giving me a chance that quite frankly otherwise I wouldn't have.

**[6:35](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=395s)** Yeah.

**[6:35](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=395s)** Doesn't surprise me that they have like a high affinity rate for it afterwards. Yeah.

**[6:38](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=398s)** Yeah. No, I agree. And I think to your broader question like the process being the same. I don't know if the process has been consistently the same in the past. I think there is obviously the idea of structured hiring which came from like a baseline it was like super low, right? I think we could the industry tried to move from like, hey, a hiring manager shows up for 30 minutes and has a coffee chat and was like after that makes a hiring recommendation. So, I think we moved from that to like there's three competencies and stages and and all of that. But I think there was always in a lot of companies a different path for referral versus inbound candidate versus maybe in some cases a very senior candidate who's in a competitive process and gets accelerated. So, I think we generally I think if you do it hiring really well, you don't want to have like ultra rigid processes. I think you want to use a lot of judgment and like what makes sense for which circumstance. And so, I have less concerns around using different paths for different candidates, but you want to be thoughtful about it. And I remember what I wanted to say earlier. Actually, I think yeah, I think the big risk with AI interviewing and why you can get a bad

**[7:37](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=457s)** reputation is if you just throw that every single inbound candidate, right? So, if you have the same numbers that you have today where like you have 1,000 applicants and you're going to make one hire, um if you're going to have like 1,000 people doing an AI interview and they know their chance of getting hired is like um what is the math that is 0.1% I think, um then I think they'll have a bad experience. But if you like down select and it's like, hey, we're not actually inviting everyone. We already looked at your resume. We already think you could be a fit. And I think that is what leads to like a good experience. And then you also follow up with these folks, you give them feedback, etc. So, yeah.

**[8:05](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=485s)** Is it too early to like be able to see in the data like specific tactics that work well with AI interviews? For example, like keep it under 10 minutes or assess these type of things, but not these kind of things. Can you see any of that yet?

**[8:16](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=496s)** Actually glad you asked because that's one stat we considered for yesterday and it was like the presentation became too long, but we actually have a good amount of data on the length of the interview and it doesn't negatively impact candidate experience, which is interesting. So we've seen ranges from 10 to even 40 minutes, but I think the general feedback on the shape of the conversation has been really positive. I think LMs are, you know, they have a lot of things are not amazing at yet despite the narrative out there, but actually very good at like subject matter expertise in like specific areas. So the actual quality of the interview, the ability to probe and ask follow-up questions, I think candidates generally feel like I'm I'm able to be challenged and I'm able to go deep on on topics. So that generally has been good. In terms of where AI interviewing fits, I think most of it is really primarily around the candidate experience and expectations of your kind of the population that you're working with. I think you could use it for a range of roles including very senior ones, but I think generally speaking the scarcer the talent pool is the higher touch of an experience you want to

**[9:11](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=551s)** create and AI interviewing is obviously lower touch. So I think a lot of that is around kind of what is the balance of like supply and demand and and all of that. And then shapes of questions, I think again AI interviews can work really well for most topics, most depth of questioning. Like we we give you a little um slider we can do like three levels of probing and if you go really deep you get really good like I did I did myself like a product manager interview and I was able to be challenged substantially in a way that uh most human interviews probably wouldn't be able to do. So

**[9:42](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=582s)** Yeah.

**[9:42](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=582s)** I think it's more about the like who is it palatable um to to the audience.

**[9:46](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=586s)** Yeah, interesting. There's probably some like social nuance which like feels more painful coming from a person to like really if I keep pushing you three times on something, but if it's AI you're probably actually more okay with that, right? So um really interesting. Can't wait for more data to come come out on this. I think it's a very very interesting space. We want to talk about the future of ATS was one of the core themes, right? Maybe useful context would be how have you seen Ashby kind of change over the last kind of 12 months in in 2026?

**[10:12](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=612s)** Yeah. Uh it probably go even further back um like when we started building this product we're like I don't even know if we should call it ATS because the tooling has changed so much but we ultimately said that's like just easier. Like you know it's really hard to create new categories and take things to market and confuse people of like the recruiting operating system or something like that but I think if you look at what an ATS looked like 10 years ago it was like a very simple process management system was like a job board and a way to move people through and keep track of a few things but then over the years we obviously went really deep on reporting on automation of scheduling on sourcing and all these things so it's like already evolved a lot and I think for me AI is just like another tool in that tool belt of like how much more can we shape the process.

**[10:52](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=652s)** I think pre LLMs a lot of it was automation of like everything that happens around recruiting. Um so again get rid of all the coordination work get rid of like all the errors that happen with manual reporting give you all really good data. With LLMs we've been able to tap more into the process itself so things like AI note taking to actually get all the texture of the conversation not just like the scorecard in the end and then AI interviewing is the most extreme example where we're actually not participating in the interview loop and so I think the things that allows us to do is actually make companies better at hiring make hires where they wouldn't have made them before and I always used to say like that is something we explicitly could not do like four or five years ago I was always like we can give you all the tools but you still own the entire hiring process and there's nothing we can really change about that but now with LLMs we actually are able to do that and help you kind of learn more from your recruiting process and be more practical about that so that's probably the biggest shift. Um yeah.

**[11:44](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=704s)** Nice. Maybe let's start with agents. We we spoke with Ishan on like executional agents for for sourcing. How do you think about that at Ashby because of course we've we've spoke about agents but like AI being as as good as the data it sits on top of right and like the ATS typically was like the recruiter's main house of of that um hopefully clean data so yeah how do you think about agents at at Ashby?

**[12:03](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=723s)** Yeah. So on the like system of record side our main job is to collect as much structured and unstructured data as possible at the process so again things like AI note taker are really important because they add so much color to all the things that are happening and make all the systems that run on top of Ashby a lot more effective. So we also are that's something we continue to build on. We're bringing on more structured data around like companies and you know firmographics and all these other things. So that's like one area of investment is like bring as much data as possible into the process. We're going to build intakes, which is the whole thing that exists outside of Ashby today in most companies.

**[12:39](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=759s)** So this context gathering is one piece and then we do intend to build agents as well. So we're not just only in building a system record, but we are building agents. We are just picking the lanes where we think makes the most sense to do. Um and again, yeah to our friends at Juicebox, sourcing is the one area where like we actually think it's a very differently shaped problem for all the other things we're doing and so we think it's a better opportunity for us to partner. But things that we covered in the past like scheduling, like we are building scheduling agents because we already built all the scheduling automation building blocks underneath that. So I think our general direction is number one priority is the platform and then we are building agents on top of it. We're also very excited for people to bring third party and custom agents.

**[13:19](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=799s)** Yeah.

**[13:19](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=799s)** Um but we also do have first party agents in in the mix.

**[13:23](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=803s)** Nice. I think that last point is super interesting, right? So typically in software you think about you have your UI of your software and that's the place where your users use your product, right? So you think about making that UI as helpful as possible. Now with like MCP and AI tools it's like you may you may do the work in the ATS, you may do it in your AI tool, you may do it in another tool completely which then goes via the AI tool to your ATS. And so there's this added complexity and on top of that you have some customers who still will not be super technical and just want to log in and have a really helpful UI that helps them along. And you'll have other people like the the talent engineers of the world who want the opposite and they kind of want a headless software where they can then build their own interfaces. And so yeah, how do you think about that real range you've got in the customer base which maybe maybe didn't exist before?

**[14:08](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=848s)** Yeah, a fine and good challenge overall. And the other the other thing I think we talked about yesterday briefly in like the pre-discussion, but when we were building product, like a lot of people thought of even the version of HP three or four years ago was like too technical. So it's like I don't like booking links. Rather schedule manually and so I'm really excited about the shift in the market because it's really benefited us and made our life a lot easier. Uh so that's kind of the meta point. Um on UI is actually where the thing last week or two weeks ago because this comes up quite a bit. I I think on the headless versus user interface thing the reality is like somewhere in the middle where like I do think dedicated interfaces will continue to make sense for some key high volume workflows, things like I need to schedule a complicated panel interview.

**[14:48](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=888s)** I want to see eight calendars side by side and yes, I'll use AI and automation to draft a panel, but I want to review it or I'm reviewing applications and I we've built like an amazing interface that shows you 20 different data points and is really fast and has keyboard shortcuts and these kind of things I think will remain uh important to be driven for the UI. Um but then we're also we are working on making kind of everything in HP accessible through headless paths as well and that's both MCP and API because basically that's where a lot of our customers are going and we want to give them the opportunity and flexibility to choose which things they want to do in the UI or not, but we're basically just saying we're going to invest in both.

**[15:24](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=924s)** And then the third layer to that is our custom agents and HP Assistant, which is like another pillar to that where like yes, you should be able to do everything in a cloud or ChatGPT or whatever your AI client is, but we also want to build a first party agent framework where you can do this from HP and you can do it from Slack by talking to HP. Um and the reason for that is there's some things that we eventually will be able to do first party that are harder to do through like the third party agents. Um and there's also things we're building on top like scheduled agents, triggered agents, eventually workflows where you can embed these agents. And so it's kind of the answer is all of the things

**[15:54](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=954s)** Yeah.

**[15:55](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=955s)** which just means we're going to build build a lot of things, but it's always how we thought about our product. We're not like ultra opinionated and instead we have like a wider range of customers we want to serve and and be able to offer all of them good options.

**[16:07](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=967s)** Interesting. So so it's a I'm going to massively oversimplify as a non-technical person here, but effectively you have one back end which is the same, but in theory you're building for like three different front ends almost.

**[16:16](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=976s)** Yep. And that's actually how we designed a lot of the product. So um don't know if we can go super-deep, into the

**[17:50](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1070s)** hyper-customization at the customer level. Like, there's different technical skill levels in every customer. Like, we have some folks that are the Dan McCarthys of the world that you know run and want to do it. We have some folks that I think are going to still want to get stuff in UI. We have some people that are going to embrace agentic scheduling.

**[18:07](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1087s)** Yeah.

**[18:07](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1087s)** And then you Then there's the change management of having to pull that Notion page out of a recruiter's hands where that's all they've known. That's one thing I've always loved about the space that you're in, man. Is it like there is a huge lift from a change management perspective, but then like once somebody sees the light, they very rarely go back.

**[18:25](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1105s)** Yep.

**[18:25](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1105s)** You know?

**[18:25](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1105s)** I agree.

**[18:26](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1106s)** That's got to feel good.

**[18:27](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1107s)** Yep. And I again back to what we touched on earlier, but I think the willingness to learn and adopt to new tools definitely increased dramatically fortunately across the industry where that I think five years ago it was always like a little bit like uh I'm kind of focused on recruiting. I'm not sure I need to learn kind of new tools and new skills, but I think that's become like table stakes, so.

**[18:45](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1125s)** Yep. I mean we talk about this for some reason AI came for talents jobs first. I'll never understand why. Like but but now I actually look at it as a bit of a first mover advantage. I think I think you have talent folks at least especially with prom mates and what not that are willing to be a little bit more experimental and these kind of things.

**[19:01](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1141s)** I don't even came for the jobs as far as I know, but parts of it I think we're we're discussions that I've had with industry folks is like I think if you had not great recruiters in the past, a lot of what they were doing was processing things right so basically like moving people through, coordinating, making sure stuff is tracked, um doing the interview but not necessarily going like super deep but it's kind of just like processing all the steps of the recruiting process. I think a lot of that processing stuff we've been able to automate over the last years even pre-LLMs and so now the art of recruiting is like all the other actual hard work of like calibrating talent profile, bringing people together in the company of like what grade looks like, assessing that properly.

**[19:40](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1180s)** And so it feels like it's just kind of upleveled a bit of like what expectations are, but

**[19:44](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1184s)** I would argue though too that you took the time to talk to recruiters about what recruiters needed. I think there was a lot of folks out there that were engineers that saw what they believed was the hard part of recruiting and they're like oh I can solve that now with Gen AI, but like so I appreciate you saying they didn't come for it. I think some people thought like whenever I've talked to recruiters anymore cuz I can facilitate automated XYZ.

**[20:05](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1205s)** Yeah, I think actually that's probably an interesting broader point and we see it a lot with people we interview and eventually hire, but I had the advantage of I was technically not a recruiter, but I was a director of engineering and I spent literally 80 to 90% of my time recruiting. Like I was in the ATS with the TA team. I was conducting interviews, I was sourcing, I was doing all the things and I think the thing is very surprising to people that are not very involved in recruiting, just like how complicated it is. Because the outside world view is like, hey, there's a job board, you click there, and then you talk to a couple of people and you get hired. But at any reasonable scale, it's like just a very complicated thing.

**[20:35](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1235s)** So I think some founders that can just face underestimate that that complexity.

**[20:39](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1239s)** Absolutely. I feel like everybody was trying to solve for less phone screens at one point. And I was  like

**[20:43](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1243s)** Or just like just automate everything. It's like you know it's like matchmaking. It's like why not like just like magically make the right people meet each other. Um yeah.

**[20:51](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1251s)** So thank you for listening to recruiters.

**[20:53](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1253s)** Maybe on that point, it would be interesting, you know, you're you're thinking about hiring over time, you're working with all these amazing orgs who are hiring. Like how do you think about hiring now for your own company after being, you know, sat on all this experience? I think you have one phrase which is like you're frustratingly patient when you're when you're hiring people, right? So we'd love to get inside of your your mind as a founder for hiring into your org.

**[21:12](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1272s)** Yeah. That's been super important. Um you know there was like when we started the company, one part was like the immediate thing we're building, but the other was like, hey, we trying to build a generational business. And so we're as as much as we focus on like the first product, we're focused on like the kind of company we want to build. And their hiring was like the number one thing. I've just worked in a lot of places where I had to work with people I wouldn't have hired. And so I was like, how do I now that I get to uh make the decisions, how do I avoid that? And so there are a lot of things there, but the frustratingly patient at hiring thing is probably the most important. And a lot of leaders at HP would attest to the frustratingness of it. And there is multiple conversations a month probably where I'm like, uh I think we should not make a hire here even though it's like painful near term, but that is one of the most important things. There's obviously a lot of other pillars to it. So there's like being frustratingly patient is the safeguard against like lowering the talent bar or kind of making compromise hires.

**[22:07](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1327s)** And then we work kind of backwards from there because obviously we just say no to everyone and you don't have a business, right? We have to hire like support people and CSMs and sales people and engineers. So then we use that as the kind of pressure builder thing. And then we work backwards like how do we avoid that becoming like really really painful to the business. And but it does force us to spend a lot of time on if we don't make hires like go back like are we miscalibrated? Are we interviewing screening for the right things? And I could go deeper on all of these topics and what we've learned over the years, but I spend a lot of time with new leaders and just like calibrating on this like bar. The thing I've been able to tweak the most I think over the years has been like the quality of the interviews themselves.

**[22:45](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1365s)** So to which level are people probing and asking challenging follow-up questions and I think the number one pattern I've seen people come in from other companies and different interview practices like going through a list of questions and staying really surface level and that is probably the number one intervention that that we've done over the years that's been most impactful.

**[23:02](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1382s)** Interesting. Yeah, I was listening to um our increasing leader kind of exactly remember uh who now who is like the value of like politely interrupting on an interview and like actually you're doing the candidate a disservice by not interrupting them and actually like jumping in and like probing to let them fully explain is actually the kind thing to do.

**[23:17](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1397s)** Yes. I I I mean I'm generally an interrupter. There's a good blog post on this called the Church of Interruption and explains why it's not why it's not actually rude um but I think I can set it up. But for people that on our team have a harder time of that they do actually now start the interview and be like hey just say no I will interrupt you at times make sure we have the most of your time for this process and like we can go in the right areas.

**[23:35](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1415s)** Yeah.

**[23:36](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1416s)** Um but yeah I think it's it's super important.

**[23:38](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1418s)** Awesome. We have thrown Ashby in the chat for anyone who wants to learn more and hasn't heard of Ashby. We got some love for the intake launching Benji so uh folks

**[23:46](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1426s)** Nice. The pressure's on.

**[23:49](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1429s)** Um awesome. Thank you so much for joining us.

**[23:51](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1431s)** Awesome. Thanks for having me. I love love this community and what you're doing so excited to be here.

**[23:55](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1435s)** We appreciate it.

**[23:56](https://www.youtube.com/watch?v=SCXYrEKSXjU&t=1436s)** it.

