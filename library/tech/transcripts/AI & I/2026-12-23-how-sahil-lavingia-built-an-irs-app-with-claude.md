<!--SUMMARY-->
## Actionable summary
**Guest:** Sahil Lavingia, founder of Gumroad and an IT specialist at the IRS, who rebuilt the IRS mobile app with Claude; interviewed on stage at Every's Thesis conference by Brandon Gell, Every's COO  ·  **Show:** AI & I, 23 Dec 2026
**Tags:** ai coding, engineering, leadership, founder stories, careers, productivity

**When to use this:** You want a new tool or process approved inside a large, slow organisation.

**Big idea:** Lavingia argues that once AI makes building cheap, the work inside a big institution is the approvals, and the way through them is to arrive with the finished thing instead of a pitch.

**Frameworks & plays:**
- Build it before you ask. His words: "don't pitch ideas just do all of the work such that when they approve the thing you can go live". He took the finished app to the final go or no-go meeting with a kill switch, and told them "if you tell me not to release it, we'll not release it".
- Assume the people who approve things want what you want, and say so aloud. "They wanted it before you wanted it because they were there before you got there."
- Shorten the cycle until it fits the calendar. If something takes a year and a half to ship and filing season comes every year, "It's never going to get shipped". At 9 months it becomes shippable.
- Treat an approval chain as knowledge to write down. "It's not hard to email nine people. What's hard is memorizing the order of the nine people you have to email."

**Data & benchmarks:**
- By his account the IRS has "about 75,000 employees that do tax collection" and "about 5,000 of them work in it".
- The app took about 3,000 merged pull requests and "about 5 billion tokens" for "the last couple releases".
- The interviewer says the rebuild took 3 months. Lavingia thinks launching online payments took "six years seven years".

**Tools & prompts:**
- Claude wrote most of the app, and he merged the work himself.
- Claude connected to Jira, to ask why something happened years ago across what he calls 50,000 tickets.
- A clearance form "takes you like three hours". The answer given on stage is to let Claude fill it in: "we are hiring AI engineers, right? It's like use AI to apply."

**Contrarian take:**
- Lavingia says AI has made software engineering "super boring to me" because "nothing is hard", which is why he went looking for a harder problem.

**Steal this (do tomorrow):**
- Bring your next process change to its approver already working, with an easy way to switch it off.
<!--/SUMMARY-->

# How Sahil Lavingia Built an IRS App With Claude

- **Podcast:** AI & I
- **Channel:** Every
- **Date:** 2026-12-23
- **Duration:** 31:43
- **URL:** https://www.youtube.com/watch?v=VjnX5qfQXdk
- **Fetched:** 2026-12-27
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Subscribe to Every (free for 14 days): https://every.to/youtube-every-offer?utm_source=youtube&utm_campaign=thesis2027&utm_content=thesistalklessonsfromirs

What happens when AI-assisted development meets government software? At Thesis: 2027, Gumroad founder and IRS IT specialist Sahil Lavingia joins Every COO Brandon Gell to discuss building an IRS mobile app, working inside a large institution, and moving things forward by showing people what you’ve made.

Thesis: 2027 is made possible by our founding partners, Lovable and Notion.
Lovable is the fastest way to turn ideas into software people love: https://link.lovable.dev/every
Notion is the collaborative AI workspace where teams and agents work side by side: http://ntn.so/thesis

Timestamps:

0:00 Introduction
2:18 Why Sahil always wanted to work for the government
4:46 Running Gumroad at $100 million a year with one and a half people
5:43 Building software for America’s accounts receivable
8:20 Why government software lags behind the private sector
12:27 Zeno’s paradox and how shipping faster makes impossible projects possible
14:56 How one engineer and Claude rebuilt the IRS mobile app
20:36 Why AI made coding boring—and why the IRS is Sahil’s Mount Kilimanjaro
24:56 How AI makes navigating government bureaucracy easier
28:43 Sahil’s playbook for shipping inside large organizations

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=0s)** Yeah, there's a lot of jokes about time frames, you know, at the IRS,

**[0:04](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=4s)** right? Saho is telling me that every time he tells them his team it's done, they're like, "What do you mean it's done? We talked about this yesterday.

**[0:10](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=10s)** We're currently talking  about this.

**[0:13](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=13s)** Don't finish the sentence. I've already implemented your feedback. I know what you're going to say. It's implemented. It is already done."

**[0:21](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=21s)** Why would a tech darling CEO of Gumroad leave Silicon Valley to join the IRS? Sahil Levenia joined us at our annual conference thesis to talk about why when coding got really boring, he decided to find an even bigger problem to solve. And for him, that was bureaucracy. Within 3 months of joining the IRS, he rebuilt the entire mobile app. Well, maybe Claude did. And that wasn't even the hard part. The hard part was getting it approved. Sawill has really interesting things to say about what he thinks is newly possible with AI potentially solving bureaucracy. Let's get into it.

**[1:12](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=72s)** What's up everyone? My name is Brandon. I'm Every's COO. I'm here with Sahil Levindia.

**[1:18](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=78s)** Hello. uh founder of Gumroad and IT specialist at the IRS. What is an IT specialist? Someone who specializes in information technology. Uh so it's it's it's basically anyone who thinks about computers uh would be classified as an IT specialist. So you know if you're a software engineer, product designer, UX researcher, scrum master, etc. like if you're thinking about how do how do we ship software specifically

**[1:52](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=112s)** uh you are likely you know uh or or or hardware as well right so if you're like uh delivering a laptop

**[1:58](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=118s)** uh that would also be uh sort of put under the uh which I actually think is very preient to be honest because it's sort of like saying design engineer

**[2:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=126s)** it's like maybe we'll go back to IT specialist

**[2:08](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=128s)** instead of just a generalist right you're just hiring a software generalist

**[2:11](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=131s)** but you are a essentially a software engineer for the IRS

**[2:14](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=134s)** yes I want to go back how did you go from gumroad to working for the IRS.

**[2:20](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=140s)** How'd that transition happen

**[2:22](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=142s)** from Gumroad to government?

**[2:24](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=144s)** Kind of a tongue twister.

**[2:26](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=146s)** Uh yeah, I mean I've always wanted to work for the government to be honest. Like when I started building software when I was like a kid in middle school and high school, I always felt like the point of building software is to make people's lives better, right? To sort of take some interaction they have in their life and make it easier for them to call a cab or or what have you. uh and it doesn't you know you walk outside and you see all these things that the government touches and thinks about and uh manipulates in the physical world uh but I not I I didn't see a path to doing it you know uh I you know you needed like a master's degree and you know my role for example

**[3:02](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=182s)** you like the the government required that

**[3:04](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=184s)** for my role specifically for example you need a master's degree which I don't have so I had to kind of ask really nicely Um, and that's kind of why I did startups, right? I could like I just felt like this is I could do this. Like startups are something where you like you just Google some stuff and then you can start building stuff and you can like use a payment processor to start making money and you can like avoid all these gatekeepers effectively. So I just kind of like did that for a while and then I actually applied to when Gumroad, if you're not familiar with the story, we raised a bunch of venture capital, very traditional venture funded sort of company and then in 2015 we tried and failed to raise our series B. So we laid everyone off, went remote and kind of like since then I've been basically operating the business like profitably as sort of a very very boring sort of like pseudo bootstrap company. Um so around that time I actually applied to USDS when I sort of like automated Gumroad and was working on it like a couple hours a week. Uh the United States Digital Service that was spun up around then. Uh I never heard back. It's kind of a black box. Uh, and so, you know, I just kept working on Gum Road,

**[4:09](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=249s)** moved to Utah, took some creative fiction writing classes, learned to paint as one does, got married, had a kid, and then, uh, and then I heard about some, you know, some stuff happening, more tech people joining the government. Uh, and so I, you know, got into that and that's how I kind of got back into like this sort of like interest or passion or whatever of mine of uh, you know, just like wanting to ship software for lots of people and especially as like I do think AI is sort of I mean it took my job basically.

**[4:43](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=283s)** Yeah.

**[4:43](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=283s)** So what I mean to do something you are I I think a pretty unique individual in that you're not a software engineer but at Gumroad you wrote software. That was before AI existed.

**[4:54](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=294s)** You're you're a designer by trade. It's my understanding. Yeah. Or you consider yourself a designer.

**[4:58](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=298s)** So you started writing code even when AI didn't exist.

**[5:02](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=302s)** I did do that.

**[5:02](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=302s)** And then um AI came about

**[5:07](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=307s)** and you had to lay off the whole team. Now the Gumroad does $100 million a year with a team of two people.

**[5:14](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=314s)** Really? One and a half.

**[5:16](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=316s)** Yeah. Shako who's here, you know, full time.

**[5:18](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=318s)** There he is. the one Gumroad guy

**[5:20](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=320s)** fulltime

**[5:21](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=321s)** keeping it up

**[5:22](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=322s)** and we have part time does devops for us and then there's me I work I'm allowed to work on Gumroad one hour a week so I mean that is like a remarkable thing he is doing what you know this is the sort of one person billion dollar company that like actually is working uh I think I mean that's how I think about Gumroad right now um but we're not here to talk about Gumroad we're here to talk about the IRS so why don't you tell us a little bit about um what you do for the IRS

**[5:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=348s)** yeah So I work uh under online accounts. So IRS has about 75,000 employees that do tax collection. Uh and about 5,000 of them work in it. Uh which as I mentioned before like all the software, all the hardware all the way from the individual master file that was spun up in 1959 under JFK all the way to the new IRS mobile app that everyone should download for IRS Android. Uh

**[6:12](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=372s)** who built that?

**[6:13](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=373s)** I worked on it. Claw mostly, but uh uh I did uh you know, hit squash and merge uh 3,000 times. Uh and uh so that's like, you know, the the main thing we were able to get done the last couple months. Uh we have a lot more coming. IRS.gov is going to look quite different hopefully this filing season and beyond. I plan on you know, doing this for a long time, as long as I've done Gumroad hopefully. Uh so yeah like just basically like digital experience software products you know those are the kind of roles that you would kind of use to describe this stuff but like how do you make the taxpayer experience better

**[6:49](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=409s)** using you know software right like build apps take paper and digitize them you know email instead of mail uh eax instead of fax you know

**[7:03](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=423s)** message instead of call

**[7:04](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=424s)** when we were prepping for this one thing that

**[7:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=426s)** dark mode sorry

**[7:07](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=427s)** dark mode we need dark mode. Okay, Iris.gov is going to get dark mode this year. Just saying.

**[7:11](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=431s)** Thank you for Thank you for your service.

**[7:13](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=433s)** So, Sahill, you know, he was automating a lot of what he did has done uh built with Gumroad. And you were describing you wanted to go have a huge impact and you were describing the impact that IRS has. IRS processes 5.3 trillion. They have to process that through a payment processor. You're part of the team that enables that from 350 million people. I think it's I mean there's 350 million people in the US. I think it's probably tax returns is more like 150 or 200.

**[7:40](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=460s)** Yeah.

**[7:40](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=460s)** So it in it is the largest product in the United States

**[7:44](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=464s)** and what I want to

**[7:45](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=465s)** and every business right like so all business tax.

**[7:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=468s)** Mhm.

**[7:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=468s)** Like who processes Apple's taxes?

**[7:50](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=470s)** Yeah. So when we were catching up he was telling me that's what was inspiring him which I was just like amazed by.

**[7:57](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=477s)** You cannot work for a larger company than the IRS.

**[8:00](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=480s)** Yeah. That is

**[8:01](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=481s)** the US. I mean, the United States is like the most successful company ever created on earth, you know,

**[8:07](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=487s)** uh, next to maybe like the Catholic Church or something.

**[8:08](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=488s)** And the IRS is accounts receivable

**[8:10](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=490s)** and we are the accounts receivable. Yep.

**[8:12](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=492s)** Yeah. And it's software, right? What is accounts receivable?

**[8:15](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=495s)** So, I want to talk a little bit about that. So, um, why don't you fill us in about the journey of building the iPhone app, which is what you built or you brought you brought back from the dead is my understanding.

**[8:29](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=509s)** Yeah. And um in particular, I want to know why is that something that you were able to do in 3 months when my understanding is when you build software at the IRS traditionally pre AAI pre this um team coming into place that would have taken 10 years. So how'd you get it done in 3 months? What what is the environment that changed?

**[8:49](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=529s)** Yeah, a lot changed in the last couple years. Um, obviously there's like Doge and and those kinds of things that basically just put a lot more emphasis on the technology delivery part of a lot of these systems and a lot of emphasis on how much money we were giving to third party contractors uh to build a lot of this stuff and I think that is like one of the fundamental like what one of the things that has happened over the last 20 30 years uh and I was I was actually talking to DHH about this cuz you know he he's from Norway and Norway has decent government software and not great software engineers. like we have better software engineers in the US I would say. Uh and he was like I don't understand like why is this happen? Like you would expect like you have good software engineers why does the government software suck right? Um and it's kind of the it's like two sides of the same coin but like by nature of the private market being so good for software engineers. You just didn't really have that competency in you know the government. Like it's literally like if there's no good like there's it's hard to get paid $100,000 a year as a software engineer in Japan. So guess what? Software is pretty good

**[9:53](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=593s)** because you just you would just work on the highest most impactful thing given you get paid the same no matter what,

**[10:00](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=600s)** right? But in a society like America where it's sort of like, you know, uh like a sort of capitalist or or whatnot, like there's a lot of social mobility, right? You're going to you're not going to do what you love. You're going to do what gets your kid into college, right? And and so that I think has basically brain drained took out a lot of people. like if you're a lawyer, you're still going to go work for a lot of government agencies. But software, I think we we really saw like a shift in software people choosing not to work for the government. You know, even even the fact that, for example, like you're told that like at least I as a as a kid, I I I thought that like you couldn't smoke weed and then work for the government.

**[10:36](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=636s)** Like how many software engineers are you eliminating? Uh turns out that's not true, by the way. You can smoke weed and work for the government. So like don't let that

**[10:45](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=645s)** you're good.

**[10:46](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=646s)** phase you. You do have to come into the office though. Uh so you know but but but why why yeah like I I asked myself this a lot and I think I had a unique advantage because I worked briefly at Doge at the VA for 2 months and I had a really nice view on like a whole 420,000 person organization as special adviser to the chief of staff. So I could sort of see like what like why is this not happening? Like why you know because obviously you can have a lot of ideas but if you're not going to actually make them deliver them right like what's the point? And I really just felt like they want to make it happen. They just are reliant on a lot of thirdparty vendor contractors. And like how like take the IRS mobile app, right? That like had about 3,000 pull requests merged into it.  Like how how long would that take if you said we're we we can't write a single line of code ourselves? Like we have

**[11:36](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=696s)** traditionally how long has that taken? So we have

**[11:38](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=698s)** I would assume you know like the IRS online accounts uh like payments for example like when we launched website payments online I think uh six years seven years is what it what it took right now

**[11:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=708s)** and if we were going to build that feature right now how how quickly do you think we could get that done?

**[11:53](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=713s)** Oh we you know we with AI and also this team enabling people to ship

**[11:57](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=717s)** I mean I really believe I'm not speaking for the IRS on this specific point but I really believe that like like anything is achievable within a one-year period of time. like the one year is such a long period of time with the with the talent and people and impact that will effectively the ROI is almost like incalculable how you know like payback period on this stuff is just so obviously beneficial to automate some of these things and make it easier for people uh that yeah it just kind of I don't know like comes down to that it's kind of like there's a Zenos paradox this thing where like you know you like motion is impossible and that's sort of like how it feels sometimes where you actually like

**[12:34](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=754s)** look at Can you explain Zenos paradox everyone.

**[12:36](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=756s)** Yeah. Basically like you know like the like let's say you have something moving you know slowly and then you have something moving fast next to it right every time the thing gets closer that thing even though it's moving slower moves a little bit. So effectively it's not possible to catch up like how do you how do you cross something that is always able to move anyway you you like basically hyper analyze like a quantum movement and it it's impossible. It doesn't make sense. uh like you're moving a certain amount of time, you know, in an infinite it's it's it's it kind of breaks the brain a little bit to think about. Um and it just felt like a lot of this felt like that like motion isn't possible. Uh there's just too many things or like you know uh

**[13:16](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=796s)** but it it it is possible. I don't know how y

**[13:19](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=799s)** but like just doing it and meeting about it and then it it and like how how do we process like six trillion? I don't think anyone could tell you how like one person does not contain all of that knowledge. But the system started under Abe Lincoln, our founder, and then grew and didn't break along the way. And so it works. It's like a, you know, mitochondria, the powerhouse of the cell, right? Like that thing is uh it works. It's pretty complicated, but it works, you know. Uh

**[13:46](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=826s)** but yeah, I think I think I think there's a there's a lot more of these things like imagine like if it takes a year and a half to ship something, but we have filing season every year. It's never going to get shipped. So that thing goes from that's motion is impossible. But if you go from one and a half years to ship something to 9 months to ship something to all of a sudden it's it goes from not shippable to shippable,

**[14:07](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=847s)** right?

**[14:08](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=848s)** Is is the culture inside of the IRS or was it such that hey if this is not going to make this filing season it's not worth doing it anyway in which case you really kind of can't get anything done versus now you shipped a mobile app in 3 months.

**[14:22](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=862s)** It's slowly changing. Uh but you know it does confuse a lot of people like when I say like we can do that because they're always kind of like I don't how would how how would how would we do that? Uh like we're all you know the government you're hired to do a job, right? So in theory you're like always at capacity and then people leave and you don't sort of have always latitude to hire. So like how do we how can we do more than what we're currently doing? We only hire to do things that Congress tells us to do. So we we don't overhire. And then you're coming in and saying there are all these things we can now do, but we how is that? We haven't hired anyone new. We've actually just lost 25,000 people and we've added one you you know and it's like well it takes one to build a mobile app. Like you guys have done all the hard work like you built IMF, you built the endpoints, you built the the authentication layer that connects to IDM and now login.gov which launched, you know, a week ago, uh, on the 29th, uh, which is amazing.

**[15:20](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=920s)** You're building an IRS rapper.

**[15:22](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=922s)** Yeah, I'm a I'm a I'm a I was a Chad GPT rapper. Now I'm an IMF rapper. Uh, I'm a rapper. I'm a designer. What are designers, right? We just wrap around really complex systems and make it easy to use. Uh, and so, yeah, I think we just sort of, you know, and you do have to do a lot of explanation, right? Because I can't just say, oh, I can ship a mobile app by filing season. like they're going to ask some questions. Yep.

**[15:45](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=945s)** You know,

**[15:46](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=946s)** uh fair like what language are you going to use? All these things that like if you were working out with a vendor, you wouldn't really even be able to answer necessarily, right? So, like it's hard to even say like for example, you know, I said, "Okay, you know, I think we should we have this app that does it's called IRS to go with a two uh in the app store and and uh you know, we're planning on on decommissioning it because we want people to use the mobile website, but if we rewrote it in Expo built on React Native, we could use the same codebase to power the web and the mobile app so we don't have any extra development costs, right?" Like, who within the IRS would would come up with that idea? and then you would have to do it. It's like just those it's like the design engineer like often those roles aren't in

**[16:27](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=987s)** Are you hiring somebody to do that right now?

**[16:29](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=989s)** So yeah.

**[16:30](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=990s)** All right. Those are the kinds of things where you have to sort of see the system and be like okay how like motion is impossible. This the organization with the what it had decided not to do this. So how do I reframe or look at it from a different perspective to actually say oh no actually the exact same organization making the exact same decisions with the same inputs actually it's different different output right different output and that's all and it has to the answer always has to be AI it has to be because that's the only difference y

**[17:03](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1023s)** in the last year right so like the answer is always like I'm the chisel to the stone you know everything's a stone to a chisel and you know and you know I'm I'm I'm I'm always like, "Yeah, we can do this. It's just me and Claude."

**[17:15](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1035s)** Right. Sah is telling me that every time he tells them his team, "It's done," they're like, "What do you mean it's done? We talked about this yesterday."

**[17:22](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1042s)** Yeah, we talked. We are We are We are currently talking about this.

**[17:28](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1048s)** Yeah.

**[17:30](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1050s)** All right. I have my last question.

**[17:31](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1051s)** You don't have Don't finish the sentence. I've already implemented your feedback. I know what you're going to say.

**[17:36](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1056s)** It's implemented. you know, uh,

**[17:38](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1058s)** unfort that's mind-blowing to people that, you know, just generally are not really working with tech this technology, let alone have not built a product themselves.

**[17:46](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1066s)** Yeah, there's a lot of jokes about time frames, you know, at the IRS where they, you know, they're like,

**[17:53](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1073s)** you're bending minds, right?

**[17:55](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1075s)** When do you think you can get this done? You know, like two

**[17:57](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1077s)** yesterday

**[17:58](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1078s)** 15 213 maybe, you know, like that like that's how instead of like, you know, October or November, which is like how you normally would think about it.

**[18:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1086s)** Yeah. Uh do you know how many tokens you've you've burned building this app?

**[18:12](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1092s)** Yes, about five billion I think uh for for the last couple releases about 5 billion tokens.

**[18:19](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1099s)** Um so my last question for you before we opened it up to QA is um the IRS is hiring. Uh what would they be building? You know, what is this is your your invitation to build with you?

**[18:30](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1110s)** Yeah. I mean do you love working with the IRS like in your daily lives? Like do you like do you does it does it is like zero pain, zero times, like super like just the like like like it would be so easy that you would almost like prefer using it over Tik Tok. But if I if I That's the goal.

**[18:50](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1130s)** That's the goal. But is there So that is a

**[18:53](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1133s)** It's so easy to It's just like any anything that takes any time, money, or energy dealing with taxes is a problem to solve. And as long as that's not zero, there's work to be done.

**[19:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1146s)** What do you think the How is the opportunity changing like culturally right now? As in going to work for the like I may want to do that, but like going to work for the government, I'm going to be underpaid. likely compared to like going work for a big tech company like what really drove you internally to want to work in public service like this? Yeah. Well, I mean I mentioned the first part which is just impact and just it's hard to find that kind of impact but you can find it. I mean it's it's there many places healthcare companies or open AI anthropic like they are affecting lots of people. Uh but they're all kind of capitalistic and I I'm a fan of capitalism. I will say like it's pretty good at allocating resources to many many many problems but it's just not good at allocating resources to certain problems like tax software being painless. It's just not good at you know it did okay. I actually think like the relationship and all these things I can't really talk about cuz I worked at the IRS like it's not bad. I like honestly think that average American have like a crazy terrible time but when it's bad it's really bad you know. Um, and it's just capitalism doesn't touch this. And so it's hard to like, you

**[20:11](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1211s)** can't pay someone like $700,000 a year to go work at the IRS, even though they may be generating $70 million a year of value. You just can't do it. It's not Singapore, you know, that's just not the way that things, you know, if Congress wants to make it like that, like they can if they, you know, they have to vote on it. And I mean, it's a it would be a a a legislative change, right? Um, but yeah, and and then it's just the intellectual challenge, honestly. Like it's like a like I don't know where you guys stand on this but AI has made software engineering and just like super boring to me like there's no effort ever required at in in my opinion like nothing is hard you know nothing is hard uh it's like why why would I do it like I did it for fun partly comes from the challenge like you climb a mountain for the challenge if you you don't take an elevator to the top of Mount Kilimanjaro no one would I think if you built that you know um maybe some would but most wouldn't you know, it wouldn't be a, you know, peak, a pinnacle, like what you do after you retire type situation. This is my Mount Kilimanjaro. This is like what is the hardest software, you know, want to point my brain at this thing and see if

**[21:17](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1277s)** I can figure it out or wrap my head around the entire system. The IRS is up there, you know, in complexity. Uh,

**[21:23](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1283s)** sounds like if you have the itch for public service, it now is a really good career option for you and you

**[21:29](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1289s)** Yeah, I think I think there's so many reasons not to, right? So, there's obviously the reasons to I think. But then there's so many there there were so many reasons not to and like Yeah. Like for example, dealing with all the paperwork. Like for example, you have to apply. You have to fill out the clearance thing. It takes you like three hours.

**[21:45](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1305s)** Well, now you have Claude do it.

**[21:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1308s)** Yep.

**[21:48](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1308s)** So, oh, I don't want to deal with USA jobs.gov. Then don't.

**[21:53](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1313s)** Mhm.

**[21:55](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1315s)** Yep.

**[21:55](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1315s)** You know, we are hiring AI engineers, right? It's like use AI to apply. Yeah. All right. Let's let's open up some questions. Go for it. Yeah. I

**[22:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1326s)** kind of wanted to test the boundary conditions a little bit. So, I think one of the former AC uh Acorn's founders is building a new startup called I think it's Treasury. Anyway, the premise is to change your relationship to your taxes by giving full visibility into where those dollars go. Do you imagine that sort of thing being part of a different relationship to the IRS in the future? Yeah, I mean it's a it's more of a policy thing than like a process thing which would be like you know the White House or the Congress or whatever would have to decide like what should be in the app you know they could infor they could put that in the app if they wanted to you know but I personally think like anyone can take their transcripts which are available on your account and just ask Chat GBT like hey my 2024 taxes were this where did it go all we would be doing is doing it for you and putting it in the app which we may want to do I I I don't think it's a terrible idea necessarily. The main issue would be you know like we would have to then pay for the tokens which would be a lot 100 million people who use this stuff right so it's a lot of tokens I think it's more likely that you know again speaking

**[23:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1386s)** more personally like how I would generally approach software is just like having it's an app right so just share transcript to chat GBT and then do that maybe you give example prompts or something like that right um so I think I think there are ways to do it and I think one of the really fun challenges honestly of working at the IRS is you literally have to serve everyone you can't be political about about it. You can't be agist about it. You can't be blind. You have to this app has to work for blind people, right? It has to work for everybody. Uh and it's going to be open source. So hopefully every every everyone else who wants software this accessible can have an example of all that stuff because it's not necessarily easy to do. But cloud helps a lot. Um, but you know, you have to think about it like, you know, I can come up with an idea that says, man, like, you know, I have this this thing that I care about, you know, but like what what should be in the IRS app? That's a hard, you know, that's not up to me, you know.

**[24:00](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1440s)** Um, but certainly I I I think it's not a bad idea to like basically civic education effectively like using the government has not traditionally like even interfaced with like with the person like we don't, you know, it's just kind of this invisible thing. most of the time. And I think that's like a new cultural thing that's happening. Social media and like people talk, you know, like it's kind of still new. Congress kind of does it now a lot because you got to do that to win elections. But the government, I think we're still learning kind of like how to how to do that. Um, you know, like our Twitter handle right now is IRS news. Should be IRS. You know, we're going to make that change soon hopefully. Um, but you know, like that like I think I think uh yeah, it's it's it's definitely possible. Uh, and you know, the the fun part is getting your idea shot down, right? Because then then you feel really proud about the ideas that like actually got delivered to everybody, like made it through the gauntlet, you know? Crazy.

**[24:56](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1496s)** All right. So, uh, you went from a one and a half person team to 5,000 inside of a 75,000 person or. Um, one of the things that we might hear about on the outside reading books like Recoding America, you hear about the culture inside of government being one of like cover your ass, you know, make sure that you're not going to get fired by taking a risk that blows up. Um, so, you know, we often hear about a bit of like a race to mediocrity when when we hear about c the culture in government. Um, so I'm curious how you've been able to well one, what is your assessment of the current sort of culture and what's the management like? What is level of bureaucracy? And how are you able to operate with agency and how could other people who choose to go down this path operate with high agency within you know this giant system?

**[25:51](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1551s)** Yeah. I mean to be honest I really don't it doesn't it feels like working at a startup you know it feels like working on my own company like I just think about what are we trying to deliver to taxpayers like or or the customer like what how do we get how do we just improve the thing that we're shipping and then how do we do it and there are a lot of really hard parts about the quote unquote bureaucracy but it's honestly shocking to me how I you know I almost have trained myself to in the same way that you know people say the government does, right? Like you kind of get jaded and you're like there's no way they're going to like let me change like the the Twitter handle and then they do. I I have been surprised hearing stories from you about how much the team at the Iris like wants to get it done

**[26:39](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1599s)** and I had that same feeling and and I've really changed

**[26:44](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1604s)** well just like

**[26:45](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1605s)** the employees that joined right the day before I did like I don't even know like it's just that you you enter a system you're not familiar with it and you just try to match a little bit and like you just need to like deal with the fog of war and all that stuff. I think the hard part is like learning. It's so much complexity. It's like, oh, I have to get approvals from nine people. That's not hard. It's not hard to email nine people. What's hard is memorizing the order of the nine people you have to email. But like that's to me that's not the that's not bureaucracy. That's just like your job is hard. Like you know, we need to do a better job recording this down, writing it down so the next person who joins, you know, but again AI makes all this like infinitely easier, right? Like I have access to Jira through Claude. How much easier does that make navigating bureaucracy if I have 50,000 Jura tickets? Like, hey, why did the site go down uh in, you know, July 2023? I don't know. I joined in 2025, but I'm the one who can give you the answer to that because I'm the one, you know, fastest reach for the pistol in my pocket, right? And uh think about like how crazy that is that someone could be like, "Hey, I think we

**[27:51](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1671s)** should build this. Here's a prototype." The prototype is based on all of the code that we have access to and all of the Jura tickets that we have access to, which is like 10 years worth. QA it. Let me know if I can ship it to production. Oh, I can. Okay. Can I get funding for the servers? You know, uh, so that but it's it's shocking. I think there's so much learn helplessness. No, we can't. Um, you know, it's like, well, we includes me now, so we should revisit that. Uh, but it's hard. It, you know, you got to learn how to how to have that conversation and make it collaborative, not like competitive. And obviously, I am tagged with like the Doge word, so like many of my co-workers are scared shitless of me. Uh, once they get to know me, especially in person, I think they're they're they're, you know, that changes. But yeah,

**[28:41](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1721s)** all right, we got a challenge, a fun challenge.

**[28:44](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1724s)** This the story is incredible. It's like it's such an inspiring case study because it's just the it's at the upper edge of the quadrant, right, of like hard and high impact and and it makes it feel silly that I have to go do the same process at like

**[28:58](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1738s)** a mid-market P owned uh health technology. It's the same with Unix servers and they have the legacy code that's like 15 years old as opposed to you said Abraham Lincoln.

**[29:09](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1749s)** Yeah, we have good excuses. What excuses do you guys have? So like when I when I go when I go map this story onto their experience and try and I I want to be able to say to them like they did it at the IRS, you can do it too. What's like the you know three simple tricks? What's what's when you write your book, what are the chapter titles going to be of like here's how you get this done in your organization too?

**[29:31](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1771s)** There's a great book uh called Blockers by Michael Lewis uh which came out a month ago uh New York Times bestseller. It features me at the IRS actually. So, if you want to read up about how to actually how that happened at the IRS, you can do it from a really good writer. Uh, and maybe I'll be played by Cindy Sweeney or something like that. Hoping. Uh, but no, three simple tricks. I mean, one is assuming that they want they want what you want. Like, you can't assume that these people are like blocking you or obstructing you or don't want what's best for the taxpayer, right? Like, they want what's best for the taxpayer. They wanted it before you wanted it because they were there before you got there.

**[30:08](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1808s)** So, I think that's really important. like acknowledging that and like I have to vocally say that so they know that that's what I they may not even believe me when I say that right but I that's what I believe uh two like use like build things like don't pitch ideas just do all of the work such that when they approve the thing you can go live like I met the CEO about the app you know and I like the final go no-go meeting uh

**[30:32](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1832s)** yeah it takes no work to say he did it how much work is it going to take to get this live it is already done. The work is done. I just have to hit a button. I actually don't even have to hit the button. It's there's a kill switch which goes off at the end of the meeting. So, if you tell me not to release it, we'll not release it.

**[30:52](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1852s)** Yeah.

**[30:54](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1854s)** And they're like, "You're joking, right?" I'm like, "I mean, it's not it's not a joke. It's not that hard to like hit the

**[31:00](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1860s)** You're doing you're doing much more thinking than you are building about how to position it, how to actually structure it.

**[31:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1866s)** The building is easy.

**[31:06](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1866s)** The building is easy.

**[31:08](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1868s)** Yeah. I mean any of you could just say like what should the IRS app look like? Go to like the new GPT images too and then paste you know iterate on that a bit until you like what you see and then feed that to Opus 5.5 and

**[31:20](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1880s)** well you can't do anything to IMF only I can do that.

**[31:24](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1884s)** Y

**[31:25](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1885s)** so we got to do it you know but yeah in theory that that is the hard part right like connecting the dots.

**[31:31](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1891s)** Um

**[31:32](https://www.youtube.com/watch?v=VjnX5qfQXdk&t=1892s)** all right well that's our time. Thank you so much everybody. Thank you everyone.

