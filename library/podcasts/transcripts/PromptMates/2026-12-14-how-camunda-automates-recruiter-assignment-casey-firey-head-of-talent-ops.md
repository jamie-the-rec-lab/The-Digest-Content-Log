<!--SUMMARY-->
## Actionable summary
**Guest:** Casey Firey, head of talent operations at Camunda, who built and demonstrates the agent workflow described here  ·  **Show:** PromptMates, 14 Dec 2026
**Tags:** ai agents, building ai tools, recruiting operations, capacity planning, human-ai collaboration, recruiter workflow, rec tech

**When to use this:** Assigning new requisitions to recruiters depends on one leader pulling reports and weighing capacity from memory, and that breaks when many roles open at once.

**Big idea:** An agent can gather capacity, pipeline, past performance and time off the moment a role opens and send a reasoned recommendation, while the recruiting leader keeps the decision.

**Frameworks & plays:**
- Trigger the workflow from a webhook in the ATS. Casey says it "fires off of a webhook the second an opening is created". At Camunda the ATS is Ashby, and the workflow itself is built in Camunda's own product.
- Give the first agent the ATS API documentation, an API key and the exact reports the leader already relies on. Casey hard coded time to fill, time to hire, hiring manager survey results, pass through rates and the candidate pipeline report, then allowed the agent to make any extra API calls it needed.
- Add a second agent that the first one calls to check submitted time off in the HRIS, which at Camunda is Bob. A recruiter who looks perfect on paper is no use, in Casey's words, "if they're about to be out for three weeks".
- Send the result to the leader in Slack with the role, the recommended recruiter and a rationale under four headings, which are continuity with the hiring manager, track record, role fit and hiring manager feedback.
- Have the agent state trade-offs as well. In the example shown, the obvious pick was out of office for a long time, the recommended recruiter was already loaded across functions, and the agent advised the leader to "watch their capacity closely" and consider handing the role back when the other recruiter returned.
- Keep the human decision. The leader takes the recommendation to the channel where openings are assigned and "has full autonomy to still assign and make the decision herself".

**Data & benchmarks:**
- Casey says manual assignment works with one or two new roles a week and becomes "a real problem when you've got 50 in a high volume season".

**Tools & prompts:**
- Ashby is the ATS and its API supplies capacity, pipeline and historical data. Bob is the HRIS and supplies time off. Slack delivers the recommendation.
- Camunda agents can be told how confident to be before acting, for example "we want you to be 90% sure", with a human pulled in below that level. Casey says this is not used in the workflow shown.

**Contrarian take:**
- Casey says the agent sometimes recommends a recruiter outside their usual specialism when capacity and track record suggest they can handle it, which spreads load across portfolios.

**Steal this (do tomorrow):**
- List the reports your recruiting leader checks before assigning a role, since that list is the specification for the agent.
- Add planned time off to whatever you use to judge recruiter capacity.
<!--/SUMMARY-->
# How Camunda Automates Recruiter Assignment | Casey Firey (Head of Talent Ops)

- **Podcast:** PromptMates
- **Channel:** PromptMates
- **Date:** 2026-12-14
- **Duration:** 7:10
- **URL:** https://www.youtube.com/watch?v=e3nnk9v3PN8
- **Fetched:** 2026-12-20
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Every time a role opens at Camunda, an AI agent recommends which recruiter should take it. Casey Firey, Head of Global Talent Operations, walks through the build: one agent pulls capacity, pipeline and past performance from Ashby, a second checks time off in Bob, and the recommendation lands in Slack with the reasoning and the trade offs.

Before this, Camunda's head of recruiting was pulling dozens of reports by hand, from time to fill and pass through rates to hiring manager surveys, and weighing it all up from memory. That works with one or two roles a week, but not with 50 in a busy season. She still makes the final call. The agent just does the digging.

The workflow fires the moment an opening is created in Ashby. The first agent works from Ashby's API and the reports the team already used, then hands off to a second that checks Bob, because the best recruiter on paper is no use if they're about to be off for three weeks. Casey shows a real recommendation, including the trade offs it flagged: the obvious pick was out of office, and the suggested recruiter was already stretched across functions.


CHAPTERS
00:00 Intro
00:17 Recruiter assignment build
01:29 Agents inside agents
03:11 Recommendation & trade offs
05:24 Confidence & human in the loop
05:56 Specialist vs cross functional


CONNECT WITH CASEY
LinkedIn: https://www.linkedin.com/in/casey-firey-23128534
Camunda: https://camunda.com


MORE FROM PROMPTMATES LIVE
Sourcing Agents & the Future of Outreach | Ishan Gupt

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=0s)** I am Casey Firey and I lead our talent operations team at Communda. We are doing a lot of things in the realm of agentic orchestration and figuring out how we can make our hiring processes as efficient and personalized and intelligent as we possibly can. So, before this build, whenever an a a role opens up, Denise, who leads our fantastic recruiting team, had to figure out who was the right recruiter to take this role. And that meant that she was pulling dozens of reports to look at capacity, where our current roles at, historical data, or holding a lot of stuff in her head. This is not Denise, as you could tell, but it is really what it looks like when she is trying to figure out which recruiter would be best to take a role. And so she was looking at time to fill, time to hire, hiring manager survey submissions, pass through rates on past jobs, current jobs, candidate pipeline report to see who already owns what, how far along their candidates are. And then again, she was synthesizing it from memory in real time. And it's not a problem because she's brilliant. It's not a problem when you've got one or two a week, but it is a real problem when you've got 50 in a high volume season and roles are coming

**[1:15](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=75s)** at you left and right. And so she had to get the right person assigned fast because obviously if there's no recruiter assigned, the process isn't kicking off and we're not any closer to getting someone in seat and making impact for Camunda. And so looking again at the workflow that we built in Camunda, so it fires off of a webhook the second an opening is created. And then the first thing it does is it looks at Ashby's API documentation. The way I set this this agent up is I gave it Ashby's API documentation and I gave it the API key, obviously. And then I gave it hard coded a lot of the reports that Denise was already using, but I also gave it the freedom to make whatever additional API calls it needed to get any to make a really well-rounded call. And then my favorite part of this, because again, it's like an agent inside an agent, which is just super fun, is it hands it off to a second agent that checks Bob, which is our HRIS for submitted time off. And so just because the recruiter is like the perfect recruiter on paper, it doesn't matter if they're about to be out for three weeks.

**[2:24](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=144s)** So again, we click into this one. I set this one up the same way. I gave it an overview of Bob's APIs. I told it, this is the call I want you to make, but if something you need to check it somewhere else, these are all of your options. And then I gave it the ability to actually go pull the data. And so this one, as you can see here, it only fires whenever the first agent calls it. And then once it gets the information it needs about one recruiter or maybe if it needed to check the availability of multiple recruiters, finds everything that it needs and then sends it back to that bigger agent. And so once both pieces come back, we have the Ashby data, the historical data, and the current capacity data and the availability check. It all gets packaged up and sent to Denise in Slack. And so I can actually walk you through one of these that came through yesterday. So this is a real one, but I just blacked out all of the names. It opens with the role and the recommended recruiter and then it gives the rationale. Continuity. It's actually saying this hiring manager's previous requisitions were owned by somebody who has since left. And so the established pattern is that someone else is going to have to inherit it. There's

**[3:33](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=213s)** not going to be continuity here. Um it looks at track record of hiring manager surveys, explicitly documents that this person has successfully picked up a departed recruiter's wrecks, mid-process, ramped really quickly and was able to build a relationship with that hiring manager really quickly. So it's saying this is a clue that this person could be the right one for this role. Role fit says their historical wrecks are adjacent to this one. So the system again is gaining more confidence that they can pick up this context quickly to be able to really the ground running. And then again, hiring manager feedback, multiple strong to exceptional ratings on similar roles. And then what I think is really interesting is this run didn't stop at the recommendation, which sometimes it does. Um but this one added in some trade-offs. And so it's telling Denise where to be careful on this one, too. This is not a clear cut case. So here's some things that you should watch. And so it tells her the obvious pick who owns the rest of the similar roles is going to be out of the office for a long time, so they are simply not available. The person it's recommending is already really cross-functionally loaded. And so it

**[4:38](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=278s)** flags this directly and says like, give the we're recommending that you give this person this role, but really watch their capacity closely. And then it adds the piece that is like, when the other recruiter returns, you might consider giving it to them and passing it back off. And so once Denise gets that information, she is then able to take it back to the channel where every opening is posted and recruiters are assigned to them. And so if she agrees, it's a very much easy like, yep, so and so go. Or if she's like, actually, I think so and so would be better because blah, blah, blah reason, she has full autonomy to still assign and make the decision herself, but she's just not having to go in, pull all that information, synthesize it, and put all of that in her head. I think the coolest part of it is within those agents, which I didn't show it in this because we don't have it in these workflows, but we're able to tell the agent how much confidence we want it to have in the decision that it makes before moving forward. And so it's like, we want you to be 90% sure this is the exact right thing before you move forward, and you can move forward then. But if it's under 90%, we want a human in the loop and so

**[5:47](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=347s)** call us. And so it can be very dynamic of when we put humans in the loop based on the confidence that the agent has in the decision that it's making.

**[5:56](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=356s)** I think the thing that really impressed me, Casey, was the second use case, the kind of the the load balancer. And it was a couple things I found interesting. So I think a lot of us probably grew up in in recruiting worlds where like you were specialized, right? You were the go-to-market recruiter, you were the engineering recruiter. I noticed in that example that that person was spread very cross-functionally. It was like CSM, there was a GTM function and, you know, the software function. Is that something that had pre-existed before you built the load balancer and you guys just automated that part? Okay, so you guys already had it that way.

**[6:29](https://www.youtube.com/watch?v=e3nnk9v3PN8&t=389s)** Yeah. So, we do have folks that are highly specialized and we do have folks who really can kind of spread out across departments. And so, it's come as a combination, as we all know, from business need to how specialized people are and then kind of like balancing those things. And so, sometimes you'll see it recommend like so-and-so always owns these account development representatives. But sometimes it will say like, typically this would go to so-and-so, but because of XYZ hindrances and XYZ factors that like show this person might be able to handle it, you should try them. And so, it kind of like really does help spread the load and helps really differentiate the portfolios that different recruiters have.

