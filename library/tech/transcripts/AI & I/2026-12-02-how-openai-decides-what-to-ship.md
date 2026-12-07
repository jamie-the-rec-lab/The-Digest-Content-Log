<!--SUMMARY-->
## Actionable summary
**Guest:** Andrew Ambrosino of OpenAI, who helped build Codex and works on the ChatGPT desktop experience, interviewed on stage by Dan Shipper at Every's Thesis: 2027 event. He is describing his own employer's products.  ·  **Show:** AI & I, 02 Dec 2026
**Tags:** ai product, ai agents, product strategy, product management, product design, team building, future of work, ai coding

**When to use this:** You have built workflows or tools on top of AI and every new model seems to break them, or you are deciding how a team should keep up with model releases.

**Big idea:** Ambrosino says that when models leap every three to six months you have to hold what you built "so much more loosely", because many features are crutches for a weakness the next model will not have.

**Frameworks & plays:**
- Treat workaround features as temporary. His examples are plan mode and goal mode in Codex, built because the model once needed a separate planning step or a push to keep running. He says he no longer uses plan mode.
- Judge your work by the outcome, not the tool. He says he now contributes features without writing code himself and describes it as "the Legos got a little bit bigger".
- Split the team into explorers and shippers. Dan Shipper describes Every's frontier team, which has no ongoing product responsibilities and only tests new models and tools, then tells the people who are shipping which changes are worth adopting.
- Give a new agent a familiar shape. Ambrosino argues persistent agents work for more people because they behave like an assistant that speaks first, for example flagging an important email, which solves the empty box problem of a blank task thread.
- Hand recurring coordination work to a persistent agent. His team runs multiple desktop releases a week and replaced the person waiting in Slack for late changes with an agent that runs the release.
- Be careful with team agents and permissions. He warns against an agent that can leak one person's private Slack messages about another.
- Go where your heaviest users complain. He stays on X because he says nowhere else combines speed with a feel for what is working, and an agent triages the feedback he asks for.

**Data & benchmarks:**
- Ambrosino says 40 million people use Codex and the ChatGPT work product, and that ChatGPT has 1.2 billion users. These are his figures, stated on stage.
- He says OpenAI releases a product as soon as it clicks internally, with "no lead time whatsoever".
- His target for the app clean-up is that "every click should be 100 milliseconds".

**Contrarian take:**
- Ambrosino says a bottom-up culture gives better long-term outcomes but that "there's no single person who is approving every feature", which is why the app has become cluttered.
- He admits "AI isn't exactly clicking for the world" and says labs do not always show their best results in a way people can use.

**Steal this (do tomorrow):**
- List the workarounds in your own AI workflows and test whether the current model still needs each one.
- Name one person whose job for a week is only to test the newest model against your team's real tasks and report back.
<!--/SUMMARY-->

# How OpenAI Decides What to Ship

- **Podcast:** AI & I
- **Channel:** Every
- **Date:** 2026-12-02
- **Duration:** 28:33
- **URL:** https://www.youtube.com/watch?v=k1HRgjZgCQk
- **Fetched:** 2026-12-07
- **Source:** YouTube captions via TranscriptAPI (asr-en)

## Episode description

Subscribe to Every (free for 14 days): https://every.to/youtube-every-offer?utm_source=youtube&utm_campaign=thesis2027&utm_content=thesistalkbuildingproducts

How do you build a product when the next model could make some of your features obsolete?

At Thesis: 2027, OpenAI's Andrew Ambrosino, who helped build Codex, joins Every's Dan Shipper to discuss why builders shouldn't get attached to what they've built, why people warm to agents that act like coworkers, and how OpenAI plans to declutter an app after months of shipping fast. 

Thesis: 2027 is made possible by our founding partners, Lovable and Notion.
Lovable is the fastest way to turn ideas into software people love: https://link.lovable.dev/every
Notion is the collaborative AI workspace where teams and agents work side by side: http://ntn.so/thesis

*Links to resources mentioned in the episode:*

Andrew Ambrosino: https://ambrosino.io
Dan's piece on how Codex happened: https://every.to/p/how-codex-happened
Dan's earlier conversation with Andrew and Thibault Sottiaux on AI & I: https://every.to/podcast/how-openai-s-codex-team-uses-their-coding-agent
Codex: https://chatgpt.com/codex/
ChatGPT: https://chatgpt.com
OpenAI's dots: https://openai.com/index/introducing-dots/
The Every agent: https://every.to/agent 
OpenClaw: https://every.to/guides/claw-school

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=0s)** There's this thing that's happening in AI which is the models are improving um all the time and every 3 to six months they get so much better that they kind of like break the previous product paradigm and as a product builder you have to be able to then I guess sort of throw out what you've had before and then there's all these sorts of like how do you know what to build and how do you know whether to build it as the same app or you know there's a lot of places to go there. So what is it like building on on that frontier and and how do you think as a product builder about making a product form factor that uh that has to change so often?

**[0:36](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=36s)** Yeah. Um I mean the biggest cheat code that we have as you know is using it right we are the largest group of people that use the app is us. Um, but I think it does really require um I don't know if like ego death is the right the right term for this. I think that that's a bit dramatic. But uh you know everything that we used to do with like you know polishing parts of the app and and and really locking in these things you just you have to hold them so much more loosely. Um because as we've seen like you know plan mode why is plan mode still in the app?

**[1:13](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=73s)** I don't know. Right.

**[1:14](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=74s)** That's an interesting one. Yeah. Yeah.

**[1:16](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=76s)** You do you don't use it anymore?

**[1:17](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=77s)** No.

**[1:18](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=78s)** Okay.

**[1:18](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=78s)** I think that Yeah. There there's this kind of set of crutches like plan mode like even goal which is basically at any given time

**[1:26](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=86s)** the model is really great at these things. It struggles a little bit to do X thing but X thing is important to do the rest of it right which is hey we needed to plan a thing before we built it and the context needed to be separated or um you know we need this thing to keep running until the goal is met which Aster can now do without gold mode but you know so you build these crutches um but in terms of the overall experience I think like it is one of the hardest things to do which is say you know 40 million people using codecs and chat work and this experience but next model might make the form factor kind of outdated.

**[2:02](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=122s)** Yeah. Well, let's let's like dive into that because I think the the thing that you're you're currently thinking about is you had codeex, you merged it into chatbt for work. Um uh

**[2:12](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=132s)** flawlessly

**[2:13](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=133s)** flaw flawlessly famously flawlessly

**[2:16](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=136s)** were no notes. Um and now you've added dot um and uh and that that is a persistent agent which is like has a different way of working that that does go down into like the codeex of your computer but it is just different. So h how are you thinking about that um and and making it coherent and and and uh uh work inside of the the architecture you have? Yeah, I this is probably um it's one of the things that is most difficult to calibrate, right? Because you could it's not unknown to us that like there's a lot of things here in the app that maybe there should be fewer of them. I I am the first person to say this. Um but at the same time, right, you've got research advances that come that say, hey, now this thing can run all the time and be a persistent agent with the power of codeex. we, you know, if if our job is to put AGI out there for everybody and make it usable, then, you know, we shouldn't hold back dots until we merge this other stuff. We should just throw, you know, um, obviously there's a balance here. Obviously, I think we're kind of teetering on the edge of maybe uh, we need to delete some stuff.

**[3:28](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=208s)** Um, but I think, you know, OpenAI is a research lab. The bent is always towards if there's something that we believe is very magical,

**[3:36](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=216s)** let's give it to people in a way that that feels right. um do I get you know uh change how I use dot versus a regular codeex thread versus whatever like all the time

**[3:46](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=226s)** I have no idea like I don't have a system sometimes I'm  like this this feels dotreated I'm going to you know

**[3:52](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=232s)** uh you know and I would like those things to work together a bit better

**[3:56](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=236s)** um but you know we're all we're all figuring this stuff out is we I think part of part of what's interesting about openai is basically like as soon as the product is interesting for us to use internally we give it to everybody like there's no lead there's There's no lead time whatsoever. There's no I mean marketing hates this. Um cuz like you know can't even make screenshots. Yeah. Uh but it's like the minute it clicks for us it's it's out.

**[4:18](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=258s)** Why?

**[4:21](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=261s)** How many reasons do you want Dan?

**[4:23](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=263s)** Your best give your best one.

**[4:25](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=265s)** I mean I think we're really antsy for cool thing you know to to get model capability in everybody's hands.

**[4:31](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=271s)** I think we're very impatient group of people in that way. Um now obviously things are changing and we have to become more patient and um both because of model capabilities but also because like you know look at the app and look at how many things we're generated but um I think historically it's always been like hey look at this thing we're all doing we want to share this

**[4:49](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=289s)** with everybody right

**[4:50](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=290s)** yeah so one of the interesting things I feel like is part of what made the codeex app so special at first is you started as a green field thing

**[4:59](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=299s)** it was like not in the chatbt app I mean there was an earlier one that was but uh the codec desktop app was Greenfield, right? And there's something so clean and sparkly about that that

**[5:09](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=309s)** um when you look at something like DOT, the the interesting thing about Codex is so clean and sparkly, but then it's such a pain to merge.

**[5:15](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=315s)** Yeah.

**[5:16](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=316s)** And with DOT, it seems like you kind of went the opposite direction, which is like instead of having to merge it painfully later, like let's uh let's push it into the existing app, but then you deal with like how coherent and consistent is it? So when you're as a product builder, when you're weighing those alternatives, how do you weigh them and what do you think is the best move? I think it's hard to look at the dot example and ignore that the codeex part happened

**[5:43](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=343s)** and all of the you know

**[5:45](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=345s)** yes we've got these you know stacked parallel bats all the time and sometimes it makes sense to do them out but like the amount of merge uh you know the hard stuff like it was very difficult to kind of come to terms with like how these things fit together we're still doing this right and I think there you know some some uh shying away from like that there's also the immense distribution that chat has 1.2 billion users use chatb aentic um kind of embodied experience of a personal assistant like is

**[6:20](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=380s)** is important to get to people then like let's give it to a

**[6:24](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=384s)** 1.2 billion users and not ask them to download a new thing. Um what are you seeing with persistent agents and how they are being adopted beyond like the people like us who are who are super super clued in like is is that working as a paradigm and if so who is it working for?

**[6:41](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=401s)** Yeah. Um and I I think I've told you this but I for a long time was like anti- embodiment. I was like, I can ask Codex for all of this stuff like I can.

**[6:52](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=412s)** And by embodiment, you mean like a character or

**[6:54](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=414s)** like uh you know, if you look at something like dot or or any of these, right? There's a few there's a few aspects that kind of create this embodiment. And character is one of them. It's not I think it's kind of like the the final shell of it, but I think it's also that things like automations are much they're like much more built in. They're not like, you know, a list of automations that are going to run like a clock. It's like it it is it is shaped more like a a co-orker or as an assistant, right? It's it's not exactly personified, but it's closer in that direction. Um it's single threaded usually, right? Like this kind of thing, right? Um for a while I was like, you know, I just spin up a new task every time I want to do something and it works the same. The memory is shared. It can automate stuff. But I think what's sort of interesting that is making these things work is that it's it's skeworphic in a way. So if you if you go back to 2007 with the iPhone, you know, fundamentally new thing that we were, you know, all starting to use, like the notes app is leather and paper, right?

**[7:57](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=477s)** The the stuff and and all of those things were sort of limiting in a way, right, to soft, you know, designing software with physical materials is like actually sort of limiting both on your speed and the expressiveness of of what you can do. Um but what it did was it built a bridge from from like you know before times to after times and I think that what this um embodiment that is is like sort of personesque now it's not I think we want to be careful not to fully embody these things um but it's one of those things that again we don't need it right you can do it with things like codeex yeah

**[8:32](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=512s)** right the complexity can like seep through but it's a really good way for these things to feel familiar and solve the like empty box codeex thread Right. And

**[8:42](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=522s)** because it's like, "Hey, I'm your dot. Like, what do you want to do today?" Or, "Here's here's a few things for us to do."

**[8:46](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=526s)** Yeah. You, you know, connect your email and then then, you know, it says, "Hey, you got an email about this. It seems important." You know,

**[8:54](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=534s)** that is interesting. And and and you feel like, uh, that has has that expanded the number of people who are using agents beyond, you know, what what it was before? And who are those kinds of people?

**[9:06](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=546s)** Yeah. Um yeah, I think it's it's it has it's certainly also changed a lot of how we use agents internally. Um

**[9:15](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=555s)** it's even for there's like a lot of mundane tasks we do like every week we have multiple releases of the desktop app

**[9:25](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=565s)** and we got to a point

**[9:26](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=566s)** 12

**[9:27](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=567s)** uh multiple maybe 12. Um, and we kind of all got to a point where we were like, why are we on call for this?

**[9:35](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=575s)** Mhm.

**[9:35](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=575s)** And why is somebody like sitting on Slack and just, you know, waiting for people to be like, hey, I also need to cherrypick my change in today like

**[9:44](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=584s)** that that nobody wants that, right? And so we just made a a dot

**[9:48](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=588s)** and it's like a great form factor for this where it's like, hey, you know, so and I can't remember its name, but um, we need to get a release out today because this feature is going live. What's this data? you know, it just it does the whole thing now.

**[10:00](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=600s)** And you and is the way that you work with it internally because I do think, you know, whatever OpenAI is doing internally is a good bell weather for where things are going. Um,

**[10:09](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=609s)** some of the stuff sometimes we're just weird.

**[10:11](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=611s)** Uh, depends on where you look and um uh but so is is the way it works uh you know, I would interact with your dot or there's dots that are sort of like free floating that no one is in charge of or uh like are there a bunch of dots in there? Is there one that everyone talks to for this one thing or how does it work?

**[10:29](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=629s)** I can't tell you that yet.

**[10:32](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=632s)** Interesting. Uh okay, good to know. We'll stay tuned for that. Um

**[10:38](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=638s)** I mean I think uh you know this is something that we we we've all got dots. We've, you know, got them in Slack. Um

**[10:45](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=645s)** they've got, you know, we're we're being careful here. There's a lot of like permissions things when you do team dots that uh or like team agents of any sort, right? Yeah. uh you know, you don't want to exfill somebody's Slack private messages about this other person. And you know, it's it's the whole thing.

**[10:58](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=658s)** I mean, I want that.

**[10:59](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=659s)** Yeah, you want that. But you're in charge.

**[11:02](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=662s)** You just want a surveillance.

**[11:03](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=663s)** Yeah, I do. Yeah, obviously. Um uh I do. I This is actually a thing. I like I have my dot reading transcripts and then tell me like where is there a decision that I should put my finger on like a 50-50 decision in meetings that I'm not in?

**[11:20](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=680s)** Of course. very helpful. Also, there's like is it it's weird that my DOT's reading meeting transcripts, you know, so there's a there's a balance.

**[11:28](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=688s)** There's, you know, and the the total flip side, too, there's there have been so many um cases with these personal agents where it was really hard to get, you know, my mother or something to to use chat work or codeex or, you know, like less codeex chat work maybe, but like dot is is super easy. It's super digestible. It's like it's just a media, right? So I think on the like who is using the stuff, it's um it is definitely replacing internal workflows and it's expanding who is kind of at the frontier.

**[12:02](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=722s)** Cool. So we have some time for questions. If you have a question, please raise your hand and we'll have someone come and give you a mic. Anyone have a question?

**[12:10](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=730s)** Yeah, if you could stand up and I think we'll have someone to give you a mic. Is there someone? We got Tyler over there. He's good.

**[12:26](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=746s)** Own the um the relationship with the user and we're all using dot like what becomes of third party agents that bring their own sort of governance and whatnot. They're all going to live behind the scene. When you delegate, we're not going to know. Um is everything just becoming a tool call at the end of the day? Like what's after GPTs and MCPs? like what's next?

**[12:49](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=769s)** Yeah. I mean, it's it's a it's an interesting question. I don't I don't think that we sit here and say like, well, we want everyone's agent to be our agent. I think we we always feel like through, you know, the partnership between research and product and open AAI that, you know, we've got the special opportunity to, you know, bring model capabilities, harness capabilities, our plug-in ecosystem, our apps together in a way that is really magical. But we've also got a huge partner network that either builds plugins for chat GBT or uses our APIs to run their own agents. We I mean some of them right here. Um, but I think we want I mean we want to see all of it and and I think um all of it's been um pretty successful, well loved for different reasons and I I don't see a world where we you know want to eat want to eat everything.

**[13:43](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=823s)** I don't know.

**[13:44](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=824s)** I think I think your agent might eat everything. The every agent

**[13:47](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=827s)** I would love that.

**[13:48](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=828s)** Yeah.

**[13:49](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=829s)** If we if we out competed dot I would be

**[13:51](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=831s)** I heard it's good.

**[13:52](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=832s)** It it's pretty good. You should try this every Slack agent. Check it out. Uh we got a hand over there

**[13:58](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=838s)** in the back. Uh, nope. You're Yeah, that you with the green with the green lanyard. Yes.

**[14:05](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=845s)** Hey everybody. Um, quick question. You've got a lot of stuff hanging out from the sort of various iterations of Chat GPT over time. Uh, it feels like a really hard problem to manage, but we've also all tried to install plugins or manage skills. How are you thinking about how you keep the craft level up or how you manage it given how fast you want to move on everything else? Yeah, I this the over the past two weeks I think I finally kind of snapped on this as I maybe tweeted about um where you know I was using it I was using some of the new other apps and I was getting kind of nostalgic and I was like oh man I remember February when we had had this like really simple fast  thing um and I want that back and uh and so we're going to fix this now there's there's kind of two components to it to what's going on here. And one is we have a 1.2 billion users. We've got a huge plug-in network. We've got all of this stuff that some of these new explorations in the market are unencumbered by. Right? So there's, you know, certain amount of simplicity that we're not going to get to. Um, but at the same time, I also look at our app and I'm like, yeah, but none of that is the reason why it has to be this way.

**[15:20](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=920s)** Right? So, you know, I think over the next few weeks, um, we're going to try to try to make this really nice really quickly. Like, every click should be 100 milliseconds, right? Like, these toggles need to get out of the way. Um, we've got a path to this. You know, it's it's it's driving us crazy, believe me.

**[15:38](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=938s)** How does that work? Like, so you make that list and you send it off to like the unreleased model and then it just like does all of it or

**[15:44](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=944s)** So, have you ever seen when Michael Scott declares bankruptcy?

**[15:47](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=947s)** Yes.

**[15:47](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=947s)** Yeah. It's basically like that. just declared that it was a

**[15:52](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=952s)** best practice best practice. You heard it here first.

**[15:54](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=954s)** Um I mean if you're curious though like OpenAI is a you know very bottoms up culture and so sometimes it is really about like how do you rally everybody around this problem and we have successfully done that I can leak today.

**[16:10](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=970s)** What are the tradeoffs? What are the good things and what are the what are the harder things about having a bottoms sub culture and how does that work?

**[16:18](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=978s)** Trying to figure it out. No, I mean I think what you get is you get a uh long-term advantage on outcomes. Like it's a it's a high variance type of situation. You've got a lot of people trying things at the same time. They're all overlapping. They're all frustrated with each other all the time. Um but it's it's much better for like long term. What's interesting? What can we put out there? And then it's like short term.

**[16:47](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1007s)** Yeah. It's kind of frustrating, right? because you're like, you know, you I open the app in production and I'm like, what's that tab right there? I've never seen that before. That seems like this other thing over here, right? So, it's it's a very hard thing to coordinate. Um there's no there's no single person. Um don't tell I said this, but there's no single person who is approving every feature that gets into this experience, right? Um so, you know, it's it's a mixed bag, but I think it's it's on it's it's much better.

**[17:13](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1033s)** You've been on a recruiting uh streak recently. Uh Cat Woo joined uh this week. Tell me uh what's the secret? What's the magic? What what's everyone uh coming over for?

**[17:25](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1045s)** People love the mission. They love the way that we work. I mean, part of the bottoms up nature of it. Um they love the research direction. Uh when we let them in a little bit, like people are really excited. Cat's excited. Pierre's excited.

**[17:42](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1062s)** Oh yeah, Pier.

**[17:43](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1063s)** Other people I'm not going to talk about are excited.

**[17:45](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1065s)** Yes. Yes. We we we've discussed this.

**[17:47](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1067s)** You're excited.

**[17:48](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1068s)** Yeah, I'm I'm excited.

**[17:49](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1069s)** Can we confirm today?

**[17:50](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1070s)** No, I'm uh  this is not an announcement. Um uh Okay, more questions

**[17:56](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1076s)** in the front. Yes, you. Yes.

**[18:00](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1080s)** Oh, uh someone will bring you a mic. Someone will bring you a mic.

**[18:04](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1084s)** Sorry.

**[18:06](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1086s)** No, no, no, no. Uh I think I'm I'm messing up the mic system. Uh

**[18:11](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1091s)** that's okay.

**[18:11](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1091s)** I will I'll do it better next time. Okay. So, uh, we know there's a lot of dudes here today.

**[18:18](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1098s)** What?

**[18:20](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1100s)** And there's a lot of dudes making the stuff. Yes.

**[18:22](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1102s)** And so, I want to build for women certain things. And I guess I'm trying to figure out what

**[18:30](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1110s)** like how do I do that? How do I build within a system that feels very male and not like me? And how do I push against that? Like I I know that you're just one person working at one organization, but I I genuinely think you will have a good opinion and and it's it's that open. I don't really care what you say. I just want your opinion.

**[18:55](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1135s)** Yeah. Uh I haven't noticed. Um, you know, I I am someone I think Open AAI tries to be generally like very moderate about everything we do and very clear-headed and I think I'll speak for myself like I think that diverse teams make better things long term. I think that sometimes you can get a bit of performance by everybody being exactly the same and you know being very legible to how they talk to each other and things like that but over you know long period of time it's you are going towards a local a local optimization that it's like not good and we also know I mean this has also become painfully obvious that like AI isn't exactly clicking for the world right like people are not and it's both because you know like people don't know exactly what to do with it or like what or like the the labs are not always showing like their top results and it's like a lot of, you know, stuff that isn't obvious. I I think it's a problem that is uh that we need to solve. I don't have like a great take on it, but I I agree with you.

**[20:08](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1208s)** Uh Tyler, do you want to do you want to pick someone so I don't force you to run? Yeah. Great.

**[20:15](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1215s)** Um thanks for everything. Uh changed my life. Um good to hear. you you and some others are on Twitter a lot

**[20:23](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1223s)** occasionally.

**[20:24](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1224s)** Yeah. And uh we you actually replied to me recently. You said I'm right here. I'm like it's comforting. I thank you for that. Like but

**[20:32](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1232s)** why why are you spending your scarce time on a platform that your doc could be scraping that what's what's the role of of being on X in your role as a product manager versus just getting out of the way and letting the feedback roll in and the system figure it out? Dopamine. No. Yeah. Yeah. A few things. Somebody um told me today to get off Twitter, so it's a it's a thing I should think about. Um a few things. So the dot I do actually use my dot a lot for Twitter, right? Um when you know when I post like, hey, what's what are you feeling about our products or you know about how things are going and uh please send me complaints, right? Like those are not going to the trash can. like the dot is triaging that we um we are all and every time there's a new model we try a new approach to like whatever the software factory looks like we're like hey new model we should try everything right we should try looping through all the Twitter feedback a lot of it's tough because it's product like decisions that are conflicting like you know should we merge this thing or not right but I think like why I why I'm there why Tibo's there why others there it's like pretty deep in how we ran Codex early on. It's like we wanted to hear from

**[21:49](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1309s)** people who were using this all the time. I don't think that there's any current place on the internet to get that like combination of speed talking to people and like feel of what's working and what isn't and like very clear that this is not representative of like the world, right? Like there's a kind of a you know a very specific thing but I think like one of the things that made codeex really click for people is that we were there listening and we were there changing things when people didn't like stuff and other companies weren't right. It's incredibly important. Um our DX team is great. They build alongside us. Like we're all kind of the same team here and I I don't know like I I go online people are saying stuff and I'm like how should we change that? Um, I don't know. I don't really know any other way,

**[22:42](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1362s)** but thank you.

**[22:44](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1364s)** Uh, over there. Uh, you you have a sweater on. Yes. Stripe sweater.

**[22:52](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1372s)** Um, hi. Thank you so much for taking the time today. Um, I'm an individual contributor at my company and I love to build agents and, you know, all the cool stuff to help out my team, but um, I have a day job, too. So, whenever a new model comes out, it feels like everything kind of collapses in on itself a little bit. And I'm kind of curious to know, and this is probably partially to my own inexperience and just kind of throwing spaghetti at the wall, but I'm curious if you have any recommendations on how to futureproof repeatable tasks that um or make that transition to a new model a lot smoother for those of us that are like, "Oh my gosh, I I have 10 minutes to try and fix this." Um what are what are your thoughts there?

**[23:45](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1425s)** I think for us what we find is that we have to stay curious. We have to constantly like re-evaluate how we work and it is it is hard in in many ways, right? like you get used to something you you know if you're good at your job you usually find workflows where you're like you know this way of work I come in I do you know this is how I triage what needs to be done this is you know and and you want to get really good at that um and then all of a sudden like that's not the problem to be solved. So I think what we try to do is just be very honest with ourselves about like what what outcome are we really trying to affect here and that is going to require different skills at different times. Um I like I don't I contribute features to our stuff now but I don't write any code per se. And I think that this has been one of those things that I thought I would be more scared of this moment than I have been. And now I kind of like I feel like I'm doing the same job and then I kind of go back and said, "How was I doing this a year, you know, two years ago?" I'm like, "Okay, that is not at all the same job." But to me, it's like I want to build this thing that people really love that showcases the

**[25:01](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1501s)** research and now I can change bigger things at once. And like that's how I kind of view it. And I'm like, "Okay, the Legos got a little bit bigger, right?" But um it's always like you know I catch myself doing it too that like oh I know React pretty well I think and I know like this CSS property and the reasons that everybody uses it wrong and like you know stuff like that and I'm like okay that's you know that's not the stuff that's not the outcome here that's the tools but I think you know it's it's not it's not easy and it it it should be exciting but I myself yeah I'm always like what should I do One thing that's worked for us and I'm curious if there's anything similar at OpenAI is we like we have the same problem where model drops or or we get a model that we need to test and uh there's always this pull between do I go and do the work that I need to do to like ship this new feature write this article or do I do try this new model to to understand like if I need to change my workflow and what its powers are and the way that we solved this is we established a frontier team and the frontier team's job is just like constantly be testing new things like all the time and they have no ongoing

**[26:14](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1574s)** product responsibilities for example. So they never have to make that trade-off. And having that separation of concerns lets us have some people who are just experimenting all the time and then some people who are in charge of just being locked in and shipping. And then you the people who are on the frontier team, you make it a point to surface the things that start to work so that people who are in charge of other things can you sort of filter the noise for them and you're like actually okay, we just found this new workflow. You should change this. And then they can just kind of keep doing their jobs. And I I think that is that is quite helpful because if you're on the frontier team you're like great there's something new came out amazing I get to test it and if you're not you're like great I don't have to pay attention to this new model came out because someone else is going to do it for me and that has been really effective. We yeah we have some versions of this. I think we generally name them less and it's more of a like you've got a lot of teams work on a lot of things and you know some team is going to find something that works and they're like hey we're really we you know this is a

**[27:11](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1631s)** new team and we want to like push the envelope here or or maybe it's a team like open claw that is just like always experimenting and then like this things you know you kind of talk to people about what's working and you're like oh that you know we could really fix that process.

**[27:24](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1644s)** Yeah. So, we've we've got time for one one more question.

**[27:30](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1650s)** Uh, any chance of us getting multiple dots anytime soon? And that might sound like more of a curiosity about product update, but really more interested in your thinking behind why or why not?

**[27:43](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1663s)** Yeah. Um, yes, for one, uh, this is, you know, we'll have more soon, obviously. Um, we're working on this whole model and how it works. We we really wanted to get a single dot right. Um and we're still kind of iterating there on what that is and how proactive it is is it and like how efficient is it and all this kind of stuff. Um but obviously whether you're working alone and you want to just kind of assign different roles or you're on a team and you want to work you know together in Slack or in something like that like these are all use cases that we're um doing a lot of experimentation with.

**[28:22](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1702s)** All right. I think that's all we have time for. Andrew, thank you so much.

**[28:26](https://www.youtube.com/watch?v=k1HRgjZgCQk&t=1706s)** Thank you.

