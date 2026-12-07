<!--SUMMARY-->
## Actionable summary
**Guest:** Jen Ayala, Head of Recruiting at Clay, and Ryan Ellis, Recruiting Operations Manager at Clay, who built the workflow shown. This is a 12 minute clip from the longer PromptMates Live show on recruiting at Clay.  ·  **Show:** PromptMates, 30 Nov 2026
**Tags:** recruiting operations, hiring manager alignment, stakeholder management, scorecards, building ai tools, recruiter workflow, startup hiring, talent density

**When to use this:** A founder or senior leader wants a say on every hire but has become a bottleneck by sitting in every interview loop.

**Big idea:** You can keep a founder in every hiring decision without keeping them in every interview, by sending them one structured case per candidate and three buttons.

**Frameworks & plays:**
- Replace the founder interview with an offer stage review in Slack. Clay's co-founder gets a notice with a link to a page on the candidate and chooses approve, deny or discuss.
- Make each button finish the job. Approve and deny notify the recruiter and hiring manager automatically. Discuss opens a private channel with everyone on the hiring team, which is archived once a decision is made, so the conversation is kept rather than lost in direct messages.
- Put the hiring manager's case at the top of the page. Clay uses a hiring thesis scorecard in Ashby, with all other interview feedback below it for anyone who wants detail.
- Have the hiring manager write the thesis, never the recruiter. Ayala says committee packets elsewhere felt "performative" because the recruiter was the one advocating for the hire.
- Ban AI for writing scorecards. Ayala says "they cannot use AI to submit their scorecards" because the point is the manager's own judgement, not how well it is written.
- Build pauses for known failure points. If the LinkedIn link is missing, the workflow stops and messages the recruiter, then carries on once the link is supplied. Missing scorecards are flagged to the founder.
- Design around the reviewer's experience first. Ellis warns against what he calls "the Wizard of Oz", an automation that looks clever but needs someone pressing the same button behind it.

**Data & benchmarks:**
- Clay's co-founder was still meeting every candidate for his organisation when Ayala joined, at around 215 employees by her account.
- Ayala says decisions now come back faster, especially where a discussion is needed, but she is clear that this is anecdotal and not measured.

**Tools & prompts:**
- Ashby sends a report when a new scorecard is submitted. Because Ashby report notifications are not webhooks, the report goes to Slack, Zapier picks it up and passes it to a Clay workflow.
- The Clay workflow reads the submission, pulls candidate data and all scorecards from Ashby, finds the application at offer stage, builds the Notion page and works out who belongs in the discussion channel.

**Contrarian take:**
- Ayala argues that everyone is using AI for sourcing, and that the bigger untapped opportunity is automating recruiting operations away from finding and contacting candidates.

**Steal this (do tomorrow):**
- Add a hiring thesis scorecard that only the hiring manager may complete, and put it first in any offer approval.
- List every point where someone manually nudges your approval process, and automate or add a pause for each one.
<!--/SUMMARY-->

# How Clay's Founder Approves Hires in Slack | Ryan Ellis (Recruiting Operations)

- **Podcast:** PromptMates
- **Channel:** PromptMates
- **Date:** 2026-11-30
- **Duration:** 11:55
- **URL:** https://www.youtube.com/watch?v=JtDI2LNtOzI
- **Fetched:** 2026-12-07
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Clay's Co-Founder Varun still reviews every hire in Slack, with approve, deny or discuss, so he doesn't have to sit in every interview.

We sat down with Jen Ayala, Head of Recruiting at Clay, and Ryan Ellis, Recruiting Operations Manager, at PromptMates Live. Jen explains how Varun was still meeting every candidate at around 250 people, and why hiring managers, not recruiters, write the thesis. Ryan shows the Slack approve, deny or discuss flow and the Clay, Ashby and Zapier workflow behind it.

00:00 Founders & the hiring bottleneck
02:06 Approve, deny & discuss in Slack
04:15 The thesis page in Notion
05:07 Under the hood in Clay, Ashby & Zapier
09:49 What changed after launch
10:56 Why hiring managers write the thesis

Connect with Jen: https://www.linkedin.com/in/jenniferecarberry
Connect with Ryan: https://www.linkedin.com/in/bobafett
Learn more about Clay: https://www.clay.com

Full episode: https://www.youtube.com/watch?v=fPLzPKP75ts&t=1124s
Join the PromptMates community: https://www.promptmates.ai/community
Weekly newsletter: https://www.promptmates.ai/newsletter
Catch the next live show: https://luma.com/promptmateslive

#TalentAcquisition #AIRecruiting #Clay

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=0s)** founders staying involved in the interview process. Two ways this goes, right? Like the founder wants to hold on and and be involved, and when I was a recruiter, I wasn't particularly good at convincing them to do otherwise. So, they would typically stay in the process and become a massive bottleneck for me trying to push candidates through, or the like age-old battle with TA really is to like completely remove them from the process; is kind of the solution they're going for. I know you've kind of solved this in a completely different way and actually one that I've not really seen before.

**[0:27](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=27s)** Yeah, absolutely. When I joined in December, so this is when we were around I think around 215 employees, Varun, our co-founder, was still meeting with all of the candidates who would end up being part of his organization. And I loved it. Like he was the best closer, right? Like he got people so excited about Clay. He asked great questions. He's a wonderful interviewer and the reason I'm here is because I trust his judgment and I think he's a great recruiter. And I was really sad, honestly, when we started talking about him removing himself from the process for a lot of roles across the business. We of course were figuring out at the time how to prepare him for interviews because even that was getting difficult of how we could set him up to understand, you know, how the candidate has done so far in the process and how we want him to use the time with the candidate.

**[1:11](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=71s)** And back then it was very manual. We would export feedback from Ashby. We would have recruiters write up notes. There would be all these Slack channels with different hiring managers and recruiters and it was just really messy. And then we'd get to offer and I would have to go search through my DMs to figure out like where all the feedback was hidden in Slack, things like that. So it was already sort of gaining traction as a problem before he even stepped out of the interviews. I had this vision of like I think that this could be a beautiful workflow that we could build where things go from Ashby and then into Slack and they're easy for Varun to review and then I also don't lose them at the end of the process. So for us to be able to go and actually make this person an offer. And uh Varun's EA Tess was very involved in the vision part. She knew Varun really really well of course and I feel like we this vision of what this virtual thesis would look like.

**[2:02](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=122s)** Love it. We're going to see it, right, Ryan? You're going to run us through, run us through how it works.

**[2:06](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=126s)** Yeah, I can jump into, you know, some bits of it. This window here is what Varun sees in Slack. And really kind of wanted to focus on a consistent experience here. One of my pet peeves, like in a lot of these automations, is is what what I like to call the Wizard of Oz, where it kind of looks really fancy on the outside, but you realize it's actually someone just on the back that keeps having to repress the same button or keep fix the same broken workflow. Those things drive me crazy because usually when he ends up getting stuck doing those, so I like fixing it so that they don't do that. So it's it's slightly self-serving, but I think it's also a great approach. The initial versions of this were more direct. You know, they kind of just popped up a a window in Slack, asked for an approval, asked for denial, and it sort of ended there. And there was a lot of work that had to be done after that. So through talking with Jen, through talking with Varun, the folks that involved like where the manual aspects were, we developed this into a bit more of a holistic experience where now, from the experience standpoint, Varun gets this notice. He comes into the Slack channel.

**[3:03](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=183s)** You can see the Notion page link here, which I'm going to show you in a second. He reviews that, and he then is able to come back here and quickly make a decision to approve, deny, or jump into a discussion channel. Approving it closes this process out. The buttons change. It slacks the recruiter and the hiring manager, letting them know that this has been approved and they can move forward to offer. Denying does the same thing with notifications, and discussion channel actually spins up a private channel with all the folks that are involved in this process that need to have the discussion, allows Varun to chat back and forth, ask any questions that he has. And then when he finally approves or denies, that discussion channel gets archived and everything closes out itself from from that point.

**[3:46](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=226s)** It's so nice. I would say the discussion channel was a great addition to the like to the first version of this or version four or five or whatever version we were on. And Varun would would very frequently just DM people asking questions about the candidate, but it wouldn't always include everybody who might want visibility into the discussion. And so now we have like a record of those because they're channels. So now we can have those in they're archived of course, but they're still here for us to review if we ever want to review them, which is a really nice touch. And it's funny, you can export feedback in Ashby, but we wanted it to be in a particular order. We want the hiring thesis. This is a scorecard that we've created in Ashby. We wanted that on top. If you scroll down to the bottom, we wanted it to be very easy for Varun to see all the other feedback and be able to drop in basically and get more detail if he wanted it. We didn't love the exported feedback, but all the content that we needed was there. What we are very clear about with hiring managers is they cannot use AI to submit their scorecards, right? That's where they have to speak from their experience with the candidate and and give us their

**[4:47](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=287s)** actual like we want their actual opinion. And Varun says all the time or I do too. It's not about how well this is written. It's about the content that you're trying to convey. And so I think we've had some challenges with we've gone through iterations of this of helping the managers understand like what actual stories or content we need in this to make it an easy decision for Varun.

**[5:06](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=306s)** It calls out some interesting parts too. You can't see it in this particular example, but if there are scorecards that haven't been completed, it also flags it for Varun so that he can see, you know, hey like these particular people haven't actually submitted scorecards. I can show a little bit of what this looks like under the hood in Clay. So right now it's a combination of Ashby obviously sending out reports when a new scorecard is submitted. And that gets passed into Zapier actually. If Ashby, if you're listening, I've already spoken to your head of product about this, but we would love report notifications to be webhooks. That's that's a really big missing feature because right now you have to pass it into Slack and then have Zapier pick up that Slack and then pass it into something else, but I digress. Actually, I'll zoom out once to just sort of give you an idea of how many kind of nodes and layers there are that are actually running this underneath the hood here.

**[5:54](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=354s)** We got on the pre-call for this, right? And I just assumed we were going to talk about sourcing. And Jen and Ryan really quickly were like this isn't a sourcing call. And it was when we started to look at stuff like this. It's like there's a lot of power with clays. Even like a guy that spends a lot of money on it and feels like he uses it a lot that I wasn't even aware you guys could pull off.

**[6:12](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=372s)** Yeah, everybody's using AI for sourcing. So I I think and it's really great. We do too, but I think this is not even to showcase Clay, but just to show that there's so much opportunity in automating across Rec Ops outside of just how we reach out to candidates or find candidates.

**[6:29](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=389s)** This gets really into the into the weeds, but you can actually see you're able to give some, you know, titles to each of these sections. So it's kind of doing each part of that workflow that I just walked through previously where it's taking in this trigger which is Zapier passing over the information of that scorecard. It then reads that submission, stores that candidate in a temporary memory, goes through to see whether it's a new thesis. There's a couple edge cases I built in like if the LinkedIn profile was missing on the Ashby profile. That's pretty critical for Varun to review. So it actually pauses the workflow, slacks the recruiter, says hey like this is not going to continue until you give me the the LinkedIn link. They drop it in. That automatically continues the flow and then continues to to create the rest of the pieces of the workflow. It pulls all the candidate data from Ashby, pulls all of their scorecards. We can zoom out a little bit. You know, that's the LinkedIn routing more like memory on whether the candidate's been submitted or not. It matches the job that the candidate is currently in. It finds the various applications and finds the one that they are currently being considered at offer

**[7:42](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=462s)** stage for. Pulls all that information together. Look down here.

**[7:47](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=467s)** And then is this also where like you capture like for instance who would be in that discussion channel and stuff like that?

**[7:52](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=472s)** Yep. Yeah, so it's pulling that from who's involved in the interview process, who's the recruiter on the job, who's the hiring team essentially there. Plus a bunch of, you know, several set folks like Varun's always in the channel, EA is always in the channel. You know, those kind of set folks are are hardcoded into the workflow.

**[8:07](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=487s)** So fun

**[8:08](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=488s)** a look at this in detail because you're at sharing all the places where like basically it broke before and we had to say, okay, yeah, we definitely need the LinkedIn link. So this is a place where Ryan was actually pressing buttons in the background every time and then made this beautiful workflow to not have to do that anymore.

**[8:23](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=503s)** It's a lot of of just chaining all of these together. It looks like this mess on the back end, but the real focus is is the experience. That's really what drives these decisions and and, sort of, what drives how it's set up in the back is, you know, really to focus on what the user experience is. Because again, with the decision of, you know, a founder or co-founder still in the loop, the biggest piece is like: "Okay, well, if there are friction points like can, what can we do to remove as much as possible to make this as smooth as possible with the understanding that, like, this person is going to be in the loop?" So we just want to like really focus on that.

**[8:55](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=535s)** I love this. I love this visual you're showing because I think it's good for people to understand it takes a lot to make stuff work. I think we we fall in this like magic button trap sometimes that you want to like one shot something or a lot of the most valuable things look like this on the back end. And spoiler alert, this is how engineers have been thinking for years, right? Their their code is is overwrought on the back end. And I'll just personally I've been at two companies that went through that moment of taking the CEO off the interview panel. And like I know the level of credibility that what you built has to give to the CEO so they feel comfortable cutting off it, dude. So like the idea that you spend so much time to Jen's point going through memory lane of all the mistakes or all the roadblocks and like beat each one and you have a CEO that feels like confident in your system is a pretty impressive testament, Ryan.

**[9:49](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=589s)** What's the impact been of this? Like how has it been since you since you've launched it? Like what have you seen?

**[9:54](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=594s)** I mean, we hear back from Varun. I don't know this based on data, but anecdotally it feels like we hear back from him on decisions much faster, especially if there needs to be a discussion. I feel like that happens faster because there's just a button staring at all of us saying, do you want to discuss this?

**[10:10](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=610s)** And I think it's also been really helpful. We've hired so many people who have become hiring managers. So I also think this process and having this experience for new hiring managers helps them understand the bar quickly, like what we are looking for that more quickly, because they're getting feedback directly from Faroun on how they put together their case to make a higher. I've been through this too where the the founder comes out of the process and I wish that he could meet everyone. He's my favorite closer. Both of them are, both Cream and Faroun. So it's it was scary for me to lose him in all of our interviews. So I think it just this is also giving me peace of mind that he is just still able to be part of every single loop that we put together.

**[10:50](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=650s)** Yeah, I mean, it's almost a flavor of a virtual hiring committee too, right? I mean, like

**[10:56](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=656s)** Totally. Yeah, absolutely. But I think the problem with the virtual like with hiring committees or putting together very big packets is frankly, they feel performative to me in a lot of like or the way I've understood them in other companies. As a recruiter, I was like, I'm jumping through all these hoops that I don't even like should I be even being the person that is advocating to hire this person? Like should probably be the hiring manager. So one of our other big roles for this is that recruiters do not fill out the the thesis scorecard. That is the hiring manager's job. They are the one who is making the case to hire this person onto their team. It should not be the recruiter who's Of course, recruiters help and are maybe sometimes coaching or giving feedback in the background before somebody hits submit, but it's the hiring manager's job to make the case. And again, with like the you know, don't use AI to write these.

**[11:40](https://www.youtube.com/watch?v=JtDI2LNtOzI&t=700s)** This is not a chance for us to see what great writers all of our hiring managers are. It's we want to understand their thought process, right? And what they're seeing in all these conversations that they have with the candidate. But it is that. It's certainly replacing a packet or a committee review.

