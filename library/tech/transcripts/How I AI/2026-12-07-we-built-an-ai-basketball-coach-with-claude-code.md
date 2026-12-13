<!--SUMMARY-->
## Actionable summary
**Guest:** Bill Dettering and Mike Murphy, high school basketball coaches and co-founders of Hoopsalytics, a basketball video and stats platform, interviewed by host Claire Vo. They are describing their own product, and Dettering previously founded Zingtree. Captions garble the company name, so it follows the episode description.  ·  **Show:** How I AI, 07 Dec 2026
**Tags:** ai, ai product, ai coding, data and analytics, founder stories, startups, management, team building

**When to use this:** You have specialist know-how and a pile of performance data, and you want an AI assistant that interprets the data the way you would instead of giving generic output.

**Big idea:** Dettering says the prompts are the product's "secret sauce", because they carry what an expert knows to look for and how each number should be read.

**Frameworks & plays:**
- Explain every metric and why it matters inside the prompt. Their assistant first read pace backwards, treating a higher number as faster when it means slower, and they fixed it by telling the model how to interpret the stat.
- Feed the model your own vocabulary. Murphy coaches shooting with his "three Rs" of room, rhythm and range, writes those words into his comments on clips, and the assistant returns each player's shooting evaluation and practice plan in those terms.
- Test models by eye against cases you know. Dettering coaches a game, reads the generated summary and checks it matches what he saw, using OpenRouter to swap models.
- Choose the model on cost as well as quality. Dettering says the most expensive model would be "prohibitively expensive" for this job and that cheaper, faster models are just as good for it.
- Keep the expert as the decider. Dettering does not always follow the suggested starting lineup, and says "if I'm going to overrule the AI, I usually got, got a good reason". He warns against what he calls "cognitive surrender".
- Push back with specifics when the output is wrong. Murphy corrects a scouting report with an instruction such as "We want to keep him out of the paint" and asks for a new one.
- Use Claude Code on an older codebase. Dettering says it learned how their PHP and MySQL product was built, so he can now ask in plain language for a statistic to be added to a report.

**Data & benchmarks:**
- The platform produces about 120 data points per box score, plus full play by play. One example on screen showed a team scoring 1.11 points per possession while a named player was on the floor.
- Murphy says a scouting report that once meant watching three games and three more hours of breakdown now takes minutes.

**Tools & prompts:**
- Claude Code for development, OpenRouter for model testing, and currently an OpenAI model in production after starting on Gemini.
- Vo's nine-year-old son saves a Claude analysis of his team's stats as a PDF, gives it to Gamma to make a presentation, and prints it for his coach. His own addition was a section on what each teammate can teach and learn from another.

**Contrarian take:**
- Vo tells technology executives that these coaches are "smoking you in terms of running the performance of their team based on data", and says she wants the same view of chemistry and performance when deciding who goes on a project.

**Steal this (do tomorrow):**
- Add a short glossary to your recruiting analytics prompt that says what each metric means and which direction is good.
- Write your own interview feedback vocabulary into the prompt so that summaries come back in the words your hiring managers already use.
<!--/SUMMARY-->
# We built an AI basketball coach with Claude Code

- **Podcast:** How I AI
- **Channel:** How I AI
- **Date:** 2026-12-07
- **Duration:** 40:57
- **URL:** https://www.youtube.com/watch?v=Bg-lonhuqQ8
- **Fetched:** 2026-12-13
- **Source:** YouTube captions via TranscriptAPI (en)

## Episode description

Bill Dettering and Mike Murphy are the coaches and co-founders behind Hoopsalytics, a basketball video, stats, and AI platform now used by teams around the world. Bill is a lifelong software entrepreneur (he previously founded Zingtree) and a high school coach. Mike is a former college player who coaches high school basketball in San Francisco. In this episode, they show how Claude Code helped them add an AI assistant coach to their PHP and MySQL product, and how they encode their coaching expertise into prompts that turn game data into summaries, scouting reports, lineup recommendations, and shooting evaluations in a coach’s own vocabulary. Plus, my son Henry makes his How I AI debut with the report he built for his coach using Claude and Gamma.

*What you’ll learn:*
1. Why prompts are where your expertise becomes a product
2. How Claude Code helped modernize a PHP and MySQL app
3. The basketball stat the AI read backwards
4. How they test models with OpenRouter and what they skip
5. How AI helps coaches make lineup decisions from box scores
6. Why shooting reports should use the coach’s own words
7. What my son Henry built with Claude and Gamma
8. How AI can get kids off screens

*Brought to you by:*
WorkOS—Make your app enterprise-ready, with SSO, SCIM, RBAC, and more: https://workos.com?utm_source=lennys_howiai&utm_medium=podcast&utm_campaign=q22025
GiveDirectly—Send cash to the world’s poorest: https://givedirectly.org/howiai

*In this episode, we cover:*
(00:00) Intro
(

## Transcript

Each paragraph starts with a timecode linking to that moment on YouTube. A new paragraph marks a change of speaker where the captions show one (speaker names are not available).

**[0:00](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=0s)** Every now and then on the podcast, I'd like to bring on a surprising use of AI. We've seen the Vibe Coders, we've seen the software engineers, we've seen the product managers, and the designers. I like to bring on guests that are a little surprising. We've had John Blackburn, the 91-year-old who taught himself software engineering. We had Jesse Janey, who's using AI to help homeschool their kids in a really cool way. And today we have Coach Mike and Coach Bill who are using data, stats, and AI to help coach their high school basketball teams a little bit better. Even though this episode is a lot about basketball, it's also about how to unlock data that was really expensive or hard to analyze before, democratize expertise by encoding what you know as an expert into AI, and how AI can make things accessible to everyone yes, even my 9-year-old kid that wasn't accessible before. Let's get to it. This episode is brought to you by WorkOS.  AI has already changed how we work. Tools are helping teams write better code, analyze customer data, and even handle support tickets automatically.

**[1:06](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=66s)** But there's a catch.  These tools only work well when they have deep access to company systems. Your co-pilot needs to see your entire codebase. Your chatbot needs to search across internal docs. And for enterprise buyers, that raises serious security concerns. That's why these apps face intense IT scrutiny from day one. To pass, they need secure authentication, access  controls, audit logs, the whole suite of enterprise features. Building all that from scratch, it's a massive lift. That's where WorkOS comes in. WorkOS gives you drop-in APIs for enterprise features so your app can become enterprise-ready and scale up market faster. Think of it like Stripe for enterprise features. OpenAI, Perplexity, and Cursor are already using WorkOS to move faster and meet  enterprise demands.

**[1:56](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=116s)** Join them and hundreds of other industry at workos.com. Start building today. Well, coach Bill, coach Mike, welcome to how I AI. When I started this podcast, I honestly did not predict that one day I would be interviewing people about the use of AI in coaching basketball, but here we are in late 2026 and AI has gone into every part of our lives and I have three boys and that means that AI has gone into basketball in our lives. So I just have to hear I know that this company started before AI, but tell us you know, just a very short version of how how you got to where we are today with this product.

**[2:43](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=163s)** Yeah, I mean, I'm been a lifelong software entrepreneur and developer and you know, sort of a later in life basketball coach and you know, we saw some of the other things that were out there, especially video link stats and I was like, wow, that's really cool. So I was like, you know, I think I can build that. So, uh, went ahead and, and you know, did the first version of it. And then, um, brought Mike on, who's been a lifelong friend and basketball teammate, and Mike's got a lot of basketball chops, and, um, he's been a great partner in this. And we've just kind of evolved this over time, you know, getting more and more coaches on board, getting a lot of feedback, you know, building it, you know, and MySQL and PHP and and everything, um, you know. And then, you know, in the last year or so, we've discovered that, you know, Cloud Code could really help us out um, and this is kind of a cool use case for Cloud because a lot of the infrastructure was there, and Cloud basically was, is able to, you know, go through and, you know, learn how we do things.  And, you know, I, you know, can communicate to Cloud now and Vibe Code things and say, okay, you know, you know, add this statistic to

**[3:50](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=230s)** this report, or, you know, make this, uh, you know, chat thing work this way. And, you know, it's pretty remarkable how well it does that. You know, like everything else with AI, it's a collaboration. You know, there are some, you know, back and forths, um, but obviously it's been a big game changer for us.

**[4:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=248s)** Explain to those of us who are not basketball coaches, although with the amount of basketball being played in my house, I feel like I'm maybe a part-time basketball coach. So tell us just taking a step back, you know, what problem were coaches or players having before? What was hard about this? And what was the the solution that you wanted before we got to the PHP and the sequel and all that kind of stuff?

**[4:33](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=273s)** So I mean I think, you know, speaking as a coach, you know, you're always trying to make the best decisions, right? And you know, again running a business is kind of the same deal. And you know, if you've got, you know, good data behind your decisions, it gives you like a whole another level of insight of things that, you know, you might miss or just other ways to kind of justify what you're doing, you know, both with kids and with you know, parents that are always asking about playing time. But you know, I was kind of inspired by Moneyball, you know, which obviously came out like 20 years ago, but it's sort of the same principle. You know, we take, you know, all the play by play data in a basketball game and you know, we mark all the assists and turnovers and rebounds and shots and you know, inbound plays and such. And we get a really deep analysis into what happened during each game and what each, you know, players done and player combinations and lineups and that sort of thing. Again, the the real problem is you know, how do you make the best possible decisions as a coach, you know, who do you play, you know, when do you play them, what do you do in special situations? And having

**[5:33](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=333s)** good data really gives you an edge over coaches that are just kind of winging it with you know, their their preconceived biases or whatever.

**[5:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=341s)** Yeah, so for the the founders and the product people out there that are maybe like, oh, you know, I don't play sports or I don't have kids, why is this episode relevant to me? I think what you said is is really valid, which is all good businesses, all good teams, all good you know, products make decisions based on data. And what I think is really interesting about this moment right now with AI in particular is you can mine data from sources that were very challenging or expensive to mine data from before and you can put that to work in your business. And so it's not just us like enterprise software folks out here where we're and don't tell anybody where we're tracking every click and every button. You know, we of course have very easy structured data that we can query and figure out make and make decisions about our business or our team.

**[6:31](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=391s)** But with something like a basketball game or or a sports team, that data is a little harder to pull out because it's not structured. It's in videos. You have to combine it with kind of your experience and know and there's a lot a lot more variables actually in in what you have to analyze. And so how has AI helped you crack this data problem in in the past couple years?

**[6:57](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=417s)** You know, before AI, we produced such great in-depth stats, insightful stats and analytics that we would tell coaches who are interested in the platform, "You know, the Hoop Solutics platform is is like getting another assistant coach that specializes in stats and analytics that, you know, can whisper in your ear and say, 'Hey, you know, this kid, when he's on the floor, our steal percentage goes up.'" You know, we need it we need to get a steal right now. Maybe we should put him in the game. And the and the coach might not think of that. And you know, that same idea, you know, carries over into the AI. So now, not only do you get the deep stats and analytics, but you get the AI to compress and synthesize all that information and then present it to the coach and give another angle that the coach may not have looked for, and be able to use the AI to explore the angles that the coach is interested in. You know, my best player is out. What's my next best lineup rotation? You know, we're playing a team that is really aggressive, you know, with in transition. You know, how do we defend them? Who are my best, you know, defensive players per points per possession? And the AI is then able to

**[8:04](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=484s)** synthesize all that information and present a scouting report to a coach in minutes, whereas prior to that, you'd have to watch three games. There's three hours. You'd have to break it down. There's another three hours. You know, coaches have lives, you know, they have uh families, you know, they have other responsibilities to be able to wake up in the morning and, you know, see the stats and analytics and then ask your AI assistant, you know, we've got this upcoming game. What's a good practice plan for us, you know, to get ready for it? You know, it's just it's so efficient.

**[8:35](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=515s)** You know, and and to Mike's point too, a lot of the coaches don't understand a lot of the analytics that that we produce, but the AI can interpret it for them and say, okay, you know, this is you want to play these five guys and here's why. And again, we generate on 120 different data points in our box scores, and we've got full play by plays and that sort of thing. And you know, it's kind of just a way of, uh, mining the diamonds in the rough, if you will, and just making it accessible to people that are less, uh, you know, savvy with, you know, analytics and stats and that sort of thing.

**[9:05](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=545s)** Well, let's let's take a look at it. And while you're kind of walk through through this, one of the things that I am really interested for you to talk us through is this opportunity I do feel like exists for entrepreneurs and for subject matter experts right now, which is using AI, or combining AI into a product, to encode your own expertise into a system. And so not only is this interesting from a technical point point of view, but you two as coaches had to like tune this system to say this is what what a a great coach should look at or think about. And so as you show it to us, I'm just curious, you know, if you can talk us through places where your personal expertise intersected this product, but I'll hand it over to you, Bill, to kind of walk us through a little bit of what what you're talking about.

**[9:52](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=592s)** You know, one of the things that makes us special is sort of uh how we um formulate the prompts. You know, you know, coach can maybe, you know, take a box car from something and ask something and get some sort of idea from it, but as we've been working with this, you know, our prompts, that's sort of our secret sauce again. It's uh, you know, what we had ask the AI to look at and how how it's supposed to look at things is another way that you get better results. And again, anyone using AI, you know, as you know well know, prompts are, you know, sort of the the black art to this, right?

**[10:26](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=626s)** You know, there's another way that we do it as well where you can be very custom in your approach to your teaching. And so for me, like one of the things that I really emphasize with shooting is the three Rs. Uh, uh, and we talked about this at Tiger Camp a little bit this summer. Uh, you need room, you need rhythm, and you need to be in your range. So the three Rs. So when I break down shot analysis, I talk about, you know, shots in my clips and comments that I create for a player, and we talk about the three Rs. And then the AI breaks down the analysis not only of the shot on, you know, the attributes that we include with our with our packages in terms of catch and shoot off the dribble, you know, a step back, you know, really basketball-centric terms.

**[11:18](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=678s)** Um, but then it uses the uh personalized vocabulary that I use and creates a scatter report and a shooting evaluation for a player, um, you know, with the coach's terminology, which is a real, you know, unique way to um, to teach and to coach because you're not just getting, you know, stuff that's pulled. You're using the stuff that, you know, you use every day in in your practices and in games. So that to me is like a maximum game changer.

**[11:49](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=709s)** Well, and I'm going to give everybody listening a reason to stick around to the end because we are going to have a guest appearance from my oldest son, my nine-year-old, who has been at Tiger Camp and plays basketball. And while you were saying that, let me tell you, such an interesting downstream effect of what you just said, which is, yes, in our house we also use and we we analyze we do secondary analysis of this data with AI, which is what my oldest is going talk about. And we were looking at his stats, and we were saying, wow, Henry's shooting percentage is really high compared to some people on his team. And you know what we realized? He gets in range. That's that was the trick. It wasn't that he was necessarily better, but it was that he was better at getting in shooting range. And so, you know, there is this like very I see Henry backstage smiling, but there is this applied science that you can do. And I love what you say about teaching because so much of what AI I tell everybody, AI is right now is such an awesome moment to learn. Whether you're learning to code or play basketball or do algebra or make movies, whatever it is, you have this sort of like infinitely patient, highly tunable tutor that can

**[13:03](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=783s)** speak your language. It doesn't have to speak this person's language or that person's. It can speak your language. It can speak your team's language. And I think that general framework is a really good one to bring to any way you use AI, which is explain this to me. Make this data work for my team. Make this data work for us or how we operate as a business. And I think that is is a very very good insight on on how to prompt and and use AI. But let let's take a look at it. So tell me kind of like a couple workflows that you think are very high impact for a coach, for a team that they can do and and where AI intersects that.

**[13:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=821s)** Yeah. And just to your point too, you know, all uses of AI that we do and what people I think people should do is collaboration, right? It's not just, you know, giving up to the AI and having it tell it what to do. Um and you'll see as some of the the examples here, you know, the AI gives us some insights, but really it's it's not a replacement for the coach. It's a like Mike says, it's an an assistant for the coach. Um so I think that's really important.

**[14:04](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=844s)** You know, it doesn't always have to just be that, right? AI should be fun too. And Bill, why don't you share, you know, that Bill and I were watching a game together at his high school uh where he coaches. And um he had done a little thing with his AI for his team. And I Go ahead, Bill, about the um the comps.

**[14:23](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=863s)** Yeah. So one of the things that I Actually, this is one of the examples I have, but um uh we did an NBA player comp for all of our players. So, you know, uh you know, one one kid thought it was Luka Dončić and he was Luka Dončić. Uh the other kid also thought it was Luka Dončić and he turned in to be Buddy Hield. Um

**[14:42](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=882s)** And you should have seen the kids' faces in the reactions. Uh we were in the stands and as soon as they opened up their phones and they were looking at what Bill had created for them, the smiles and like, you know, just like ribbing and um you know, it just was a really cool moment. Um and that's all part of it, right? You know, basketball's supposed to be fun and if you can use the AI to even make it more fun, why not?

**[15:03](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=903s)** Well, you all are at least Mike, you know my middle child. I think I have a Draymond Green  in my in my home.

**[15:09](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=909s)** That's good.

**[15:09](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=909s)** be better.

**[15:11](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=911s)** All right. So let's uh let's let's dive into it. Let's let's show a little bit of what we're talking about.

**[15:16](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=916s)** So I'm screen sharing here and I'll try to talk through it. Um so the first one is just a simple um uh  uh game analysis, right? A lot of the insights we get are based upon the deep box score data that we produce. So here's an example of some of the things we do. You know, you've got your opportunities. It says turnovers, turnover percentage. Um one of the important things is points per possession or PPP. So you can see for each player uh how productive the team is offensively. You're looking at this guy, Jeff, you know, when he's on the floor, the team scores 1.11 points per possession every time he's on the floor. And then likewise, defensively, how much do they give up? And then the net is uh you know, are they making more points or less points than the opponent? Sort of like a plus minus. And again, the AI can take all these things. You know, a coach may not really completely understand net PPP and why it's valuable, but when you ask uh our AI assistant about different players, we tell it, okay, here's why a net PPP is important and it uses information to come up with a better analysis and insight.

**[16:23](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=983s)** I have a question for you, which is how oh we're going to make basketball bench soon, but my question was how much were was AI out of the box good at this analysis versus how much you really had to tune and instruct this particular system?

**[16:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1001s)** Yeah, I mean initially we just sort of gave it these things and um you know it would sort of let it run run with it and you know it it it needed a little bit more explanation on why certain things were important. Now for example initially we we measured pace, right you know how many how fast uh you get a shot up um and initially it thought that uh a higher number was faster pace, but it turns out a higher number is slower pace. So that's an example of something where we had to explain to the AI okay when you're measuring um you know the speed of play looking at this this is how you interpret that. For all these different things, there's usually an an explanation about why it's important. And again use, you know, Mike and I as coaches, we kind of know what to look for, and we've sort of added that expertise into the prompts so that, um, you get a better idea of or the AI gets a better idea of of how to interpret the data that we provide it.

**[17:34](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1054s)** And then I have to ask this question because people love love this, but is there a model that's better at basketball analysis than the other? Do you all have a favorite?

**[17:42](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1062s)** Uh yeah. Um so and we and we've changed over time we started with the with Gemini um and we continually test um we use open router to test different models. Um you know right now I think it's a it's a open AI model, but that may change in the future. Um but open router has been really good about letting us just try different things and see the results and uh kind of pick and choose you know what looks the best to us as coaches from you know our own biases.

**[18:09](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1089s)** And so, for um, for folks that you know like are running their own we call them Evals are you just, you know (cuz this is how I do my Evals, so there's no shame in it), which is you run it, you look at it, you say, "Good, not so good, worse," and you're just kind of doing that over a couple different example prompts? Or do you have you all gotten to the place where you've built a more structured system around this?

**[18:30](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1110s)** Uh, it's it's more just, uh, kind of looking at the examples and, you know, and, you know, we kind of know. I mean, I'll coach a game and I'll have a pretty good idea of what happened, and then, you know, I'll look at the game summary, and we'll just make sure that the the model is giving accurately what we think, and sometimes it will show insights. It's like, oh yeah, maybe we better look at that. Um and so there's a you know a a cost performance analysis. Um I were not using Fable for this cuz it would be prohibitively expensive. But you don't really need to use Fable for it too. You can use you know some of the other models which are really just as good and and faster and you know just more economical.

**[19:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1148s)** Okay, I'm not I am going to work with you all to build Sports Bench, and we're going to figure out definitively and scientifically which model is is the best at this over time. And every time OpenAI or Anthropic releases a model, they're going to say, "We're going to look at the the Hoops Analytics Sports Bench, see which one out .performs"

**[19:25](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1165s)** Yeah, and actually one of the tests I did is I had it the different models um predict the final score of a game um without feeding it the data of the game um which was kind of interesting. And you know different models did go better. Again, it was just sort of a one off kind of a fun experiment, but I think that's one way to benchmark it right is if you can tie it to real data.

**[19:47](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1187s)** This podcast is taking me lots of places, but synthetic basketball uh predictions was not the place I expected. Okay, so you start with all this data and you pull it in and then AI can give you as a coach a couple insights. Can you walk us through like what do you think the top two or three insights that you're getting out of all this data or how you make it actionable for a team?

**[20:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1208s)** Sure. So one of the reports I'm showing on screen here is a win impact ranking for different players on the team. So which players are more um likely to help us win games by playing? Um so that's obviously a good one. Um starting lineups, right? It's like, who should be in my starting lineup? Um, so the example on screen that I'm showing is, you know, here's a starting lineup analysis, um, areas for improvement. Um, and again, there's, you know, it's not necessarily your five best players, but also the chemistry. I don't always go with this, but it does give me another way to look at it, and just kind of, you know, if I'm going to overrule the AI, I usually got, got a good reason. But sometimes it's like, "Hey, you know, actually this kind of makes more sense and let's try it this way."

**[20:54](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1254s)** This episode is brought to you by Give Directly, a nonprofit that puts money directly in the hands of the world's poorest people,  no strings attached. Give Directly's model means you don't have to wonder where your donation goes and if it does any good. They use mobile money, a technology across Africa that lets people receive cash on a basic phone. Give Directly signs people up and pays them through a text message. And Give Directly  is innovating with their use of AI. During a crisis, they use satellite imagery and cell phone metadata to find the people most impacted and send emergency cash straight to their phones. AI lets them sift through tons of data in a matter of minutes, getting aid out  in hours, not weeks.

**[21:36](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1296s)** That's what I love about Give Directly's model. It's not only simple, efficient, and dignified, it's building on mobile phone technology to get cash to people in need quickly.  If you're just hearing about Give Directly, don't donate yet. Just go read up on how it works at  givedirectly.org/howia I did and I found it really eye-opening. That's givedirectly.org/howia I have to call out something as a technology executive and somebody that's run large teams is, y'all, my my fellow like CTOs, CPOs, VPs, whatever out there, these basketball coaches are smoking you in terms of running the performance of their team based on data. I was looking at this, I was like, oh man, I want this for my engineers.

**[22:25](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1345s)** I want this like, who should I put on this project based on their team performance, their chemistry, all this kind of stuff. What I love about about this is you're just you have we have the data. We have the data and we can drive insights. And I think what is, you know, put like AI aside inspiring about how you all think about it is you're unafraid to bring the data to help you make decisions about these human systems that ultimately help everybody win together. And so I'm just quick side car on this. How do your players feel about all this all this data? I mean, you all coach some some tough kids and some some strong players. I'm sure they're into it. But but how do they kind of like think about these stats and this these insights that you're driving out of AI?

**[23:10](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1390s)** Yeah, I think Mike has a good insight cuz he's done this with his players a lot.

**[23:15](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1395s)** Let let me share my screen for a moment, Bill.

**[23:17](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1397s)** Yeah.

**[23:18](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1398s)** So here we are in a box score that we generate, you know, so this is an offensive box score. So, you know, you can customize the view for other offensive box score stats. And then there's multiple other box scores. And then once we do that, then we go to a screen where we can add comments. So this comments, our hands are out, footwork is good, balance, body alignment, shoulder square, release looks good. Uh but drift to the left is not ideal. And then I go to my AI assistant. And I use all of those comments. And here's what it tells me, an executive summary, uh shooting statistics, the shot profile. And it uses my terminology in the uh analysis. So that when the player is looking at it, he knows that he needs to have room, rhythm, and range. Is there enough room? What's the rhythm? What's the range? And here are his development priorities. And here's the recommended practice plan, footwork series, target hands, coach's conclusion. So, you know, it not just gives you uh you know, an evaluation of the shots and just video and like stats, but now you're getting into this is professional level. Like if if you were to hire a you know, a coach, a a a coach, even they would have a hard time,

**[24:29](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1469s)** you know, breaking down the shot like this because they don't have the data behind it. We have the data, and then we have the AI assistant which, you know, completely makes you know the analysis phenomenal. You know, just beyond you know what anybody else would normally get.

**[24:46](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1486s)** What I love about this generally is there's maybe two things that I say a lot about AI that this really demonstrates. One is especially when it comes to kids or younger adults, people are like I don't want my kids sucked into the borg with AI. And I say do you the best people that I know are using AI relative to kids are using it to get their kids off screens. They're giving them reason things to do away from the computer. So for us, I mean that is things like what kind of drills can our kids do or or can they do a math worksheet on a piece of paper. AI does not have to be used simply to sit somebody in front of a screen and look at things. There can be pieces of that of course, but you can use AI to get you offline and doing something in the real life a lot better. And I think my friend Jesse who homeschools her kids, who's been on the the podcast before and mulling to her episode, she does this great job. People are always stressed out that she's using AI to school her kids and I'm like no, she's using AI to get her kids outside and do interesting things. And I think that's really powerful. The other thing is look not everybody can afford a personal basketball coach. Not every in in even

**[25:57](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1557s)** very talented people cannot afford it. And so, you know, even very good teams, not every team can afford everything that other teams can afford. So being able to democratize some of this expertise and some of this insight and let people access expertise in a cost effective way, I think it's really powerful and I think it lets people do better work and reach their potential and make things more more accessible in a way that maybe wasn't before. And that's why I'm I'm pretty optimistic about all this stuff. I don't find it very dystopian. I actually find it really empowering for for folks.

**[26:31](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1591s)** Yeah, and it's your point too about using AI to get the kids off their screens, right? Because they can come back and they, you know, get some insights. It's like, no, they go back on the basketball court and they practice shooting more because they've got more of a direction to go.

**[26:44](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1604s)** Okay, so with that, I'm going to bring our backstage guest um on stage. So we've got my oldest son, Henry. Welcome to your first episode of how I AI. Um folks in the comments, I'm playing with the idea of how I AI kids, so let me know if that's something you'd be interested in. But  but Henry, tell me a little bit about what you do with the stats from your basketball games and how you use Claude.

**[27:13](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1633s)** I um save the stats from some of my basketball games and give them to Claude and ask and ask Claude to analyze it. So it comes up with like scored 103 points.  Your opponent scored 31.

**[27:35](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1655s)** This was not a very balanced league. Not this

**[27:39](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1659s)** That's a lot of points for a youth league.

**[27:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1661s)** It comes up with like these charts.

**[27:43](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1663s)** And so what kind of things are you looking for? What kind of information do you want out of Claude?

**[27:47](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1667s)** I look at it more once I make the presentation.

**[27:52](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1672s)** Okay, so so you get let me just explain for folks. So you put your stats in and you ask analyze our our data and it tells you stuff like this, like your superpower is defense. You guys out score your opponents by a significant amount. When you shoot, you shoot See, I told you guys, when you shoot, you shoot smart, close to the basket, you're getting in range. Um scroll down. So so Claude tells you all this information, but you don't want to keep it just in Claude, right? Who do you want to give it to?

**[28:21](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1701s)** I want to give it to my coach.

**[28:24](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1704s)** And why do you want to give it to your coach? When do you give it to him?

**[28:26](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1706s)** During our practices.

**[28:28](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1708s)** During practice. And what is your goal to give it to coach?

**[28:31](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1711s)** To help him.

**[28:32](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1712s)** To help

**[28:32](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1712s)** him with what?

**[28:33](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1713s)** Coaching.

**[28:35](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1715s)** Coaching. To help him with coaching. Do you think that this information helps you guys pick what to practice or what to focus on or who to play?

**[28:44](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1724s)** Yeah. Uh like more more how people can like practice.

**[28:50](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1730s)** Yeah, so Henry's goal with all this stuff is to take this data and then tell his fellow teammates what what they can work on and help his coach figure out what what drills. So after you get this in a Claude, how how do you get into gamma?

**[29:03](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1743s)** I save the Claude response as a PDF

**[29:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1748s)** Mhm.

**[29:09](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1749s)** and give it to gamma.

**[29:11](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1751s)** Yep. And so you ask it you give it to gamma and then can you walk through can you show us the the presentation, baby? So you put together a shot chart analysis and how you can learn from each other and then you give each player number 15 number of 24 gets what they're doing great and what they can improve. And then this is my favorite part, coach Bill and coach Mike, what they can learn from each other. So the original version of this said you could really shoot a little bit more like Henry. I didn't think that was going to be an effective coaching technique.

**[29:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1781s)** Especially coming  from Henry.

**[29:44](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1784s)** Especially coming from Henry. I said Henry, I don't think that's really an effective way, but he said, oh, you know, number 57, you can teach number 24 and 23 how to do this or number 15, you can learn from Henry how to do why. And so what I love about this you all talk about, you know, bringing this into your own language, Henry really wanted to take this and bring this into language that his team could learn from each other, which is just another extension of how to customize this information for someone else. And then Henry, what do you do with this? You print this out, right?

**[30:23](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1823s)** Yeah, but like not in this color.

**[30:26](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1826s)** Yeah, but you print it out and then who do you give it to?

**[30:29](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1829s)** My coach.

**[30:31](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1831s)** And then what do you tell him before practice?

**[30:33](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1833s)** Coach Ray, I made this to us win.

**[30:38](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1838s)** To help us win. So, thank you, Henry. Great guest appearance. I know you're nervous. Very good job.

**[30:45](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1845s)** Every Every coach would love to have a player like Henry on their team.

**[30:48](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1848s)** Yeah, seriously. And you know what's really cool about this, too, is what you can teach teammates and can learn from teammates. And And Henry, did you make that as part of your prompt or did the Claude do that for you or how did that get in here? You came up with that. I remember. That wasn't right out of Claude, right? You said this is how I want to do it.

**[31:06](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1866s)** Yeah.

**[31:06](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1866s)** Yeah, which which is a really cool prompt. In fact, Henry, if it's okay with you, I'm going to steal that for my next practice.

**[31:13](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1873s)** Okay, that's fine.

**[31:14](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1874s)** That's fine. And if you all need a assistant coach and a intern for for data analysis, you can you can borrow borrow Henry.

**[31:25](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1885s)** And And actually just just really quick, what I noticed about Henry's thing, too, is he used one of our in-depth reports to generate all this stuff. So, it's our game flow which has again a lot of deep data like that, the rim shots, the short mid-ranges, and that all came into the analysis and you know uh

**[31:41](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1901s)** Take it Take it anywhere further.

**[31:42](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1902s)** to the coach, yeah. And all the way to coach Ray.

**[31:45](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1905s)** Yeah, and you know what? So So, this is funny. He takes the data, puts it in a Claude, then he he makes a presentation, and then despite his, you know, first podcast experience a little a little nervous, he comes to mom and he says, mom, you're really good at public speaking. How would you tell coach how to do this? So, you know, part of it is not Again, like you know, getting kids to do things in person, people hear me say, oh, my kids use AI to analyze their basketball games and they think I'm raising, you know, a bunch of nerds hunched over their computer watching tape. Yes, and also teaching them math and teaching them how to speak and be a leader and being creative and thinking about how can I communicate things to different people and I just find that AI is is a tool for all this stuff and

**[32:32](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1952s)** Yeah, and it's it's a resource you can bounce ideas off of, too. I mean, I know a lot of people using it as like therapists, for example, because they feel more comfortable not talking through it first to get ideas and you know I think that's legit to a certain degree, right?

**[32:45](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1965s)** Exactly. Yep. Well, this has been super fun. I'm just, you know, curious. We will wrap up with my my lightning round questions and we will people don't know we're recording on Thanksgiving so we will get back to our our cooking and our meals and our families in just a minute. But to to wrap up I want to kind of ask a couple lightning round questions. I think my first lightning round questions is let's put aside the stats and analysis and let's put aside coding. What have what is kind of your newest latest greatest kind of use cases for AI that maybe you didn't show us in this in this episode?

**[33:19](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=1999s)** far as for like helping coaches improve better?

**[33:22](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2002s)** Just in general. In general. What's one that we maybe haven't thought of?

**[33:25](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2005s)** Um

**[33:26](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2006s)** Or that you think is cool.

**[33:27](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2007s)** Yeah, so you know one of the things we're trying to do is we're we're trying to get more kids across the boards. So I wanted to come up with sort of a practice drill on how to do this and and we only have a half a court to use. So basically I you know asked Claude to you know create a drill and came up with this beautiful thing with the diagrams and the court setup and the rules and everything and I tweaked it a little bit. Um but it was you know pretty mind-blowing that I could do this especially with the diagram. So I thought it was really cool.

**[33:55](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2035s)** give you I'm going to give you a tip which is next time ask it to make a video explaining the full drill because Fable and Opus are very good at making videos so you can say use this is the tool I use Hyper Frames to make a video from this drill and I bet it'll do a good job. So that's going to be my little homework for you because I've been using a lot of Claude Opus 55 and Fable 52 to do explainer videos and I do think over the past two or three months they've gotten much better at diagrams and now they're much better at illustrating those diagrams and animating those diagrams so I think you could probably do something pretty interesting.

**[34:35](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2075s)** Yeah, initially when I did diagrams it would just basically do like ASCII artwork. So I was really surprised to see it do this. Yeah, and we can actually try to do it with that would be kind of interesting to see if it can do like animated things even like for inbounds plays. If I can describe the inbound play and have it create a diagram and a video it would be pretty awesome.

**[34:56](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2096s)** Exactly. Amazing. Well, I love this. Michael, any fun use cases from you on AI even not related to Hoop alytics that you think are fun or that you rely on on everyday basis?

**[35:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2108s)** A real fun thing for me is when I can impress my players with my analytical and math skills, because some, some of them are just blown away when I, when I get into the, you know, down into the, you know, the dirty deeds with, you know, effective field goal percentage and why, you know, we, we don't shoot these shots, and, and I throw numbers at them, and they're like, "You know, what are you talking about?" And yet, you know, I feel like, you know, you know, one of the smarter guys in the gym at that point, so that's always, you know, kind of a, you know. And then, of course, explaining it helps me explain why, you know, we do things, and, you know, so, you know, we talk about, you know, the multiple ways that we're able to help kids learn now whether it's through the AI assistant, or, you know, through the video, or, you know, showing them the plays and diagrams. So, you know, to your point earlier, you know, AI is just another tool that we use to help kids get better and to improve their basketball IQ.

**[36:09](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2169s)** Well, I love that I have two coaches on the podcast because my last lightning round question that I ask everyone that comes on the pod very interested in your answer which is: When AI is not listening to you, when Claude is making you an ugly ASCII diagram when you know it can do better, how do you prompt? Do you yell? Does your coaching mindset come into how you prompt when you're frustrated with AI? Bill, you're laughing so you have to go first.

**[36:39](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2199s)** Yeah. I it's it's kind of funny because when I to Claude, I invariably am very polite. So I'll say, please can you? You know, and I just think I don't really need to be polite, but I'll just do it anyway. And yeah, I don't know. I mean, I'm kind of a patient person, so I don't I yell at Claude, but I do, you know, feel like I'm talking to a person a lot because it is, you know, it communicates in a very human-like way. Um kind of scary kind of cold.

**[37:08](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2228s)** You know, I I like it when I ask it for a scouting report and it gives me back something that I know is not right. And I'm I will then go back to it and say, we don't want to close out hard on this kid. We want to keep him out of the paint. Um re-evaluate, you know, the process again and and give me another scouting report. And it does. And then I can tweak it again. So I just like that, you know, it never takes anything personal, right? It just it just comes back, you know, stronger and better every single time. Um and so, you know, it just it just keeps speaking that to the fact that we have these revolutionary tools that we can collaborate with, you know, to get the outcomes we're looking for.

**[37:52](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2272s)** Yeah, and to my earlier point too, again, using AI as a collaboration. I mean, you don't want to uh encounter a cognitive surrender when using this stuff, right? You got to, you know, look at what you get back from it, evaluate it, and sometimes you have to big peeper and, you know, sort of redirect it to uh you know, your depth of knowledge. Um yeah.

**[38:11](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2291s)** when there's a human in the loop. Especially when you're like, how do I then translate this

**[38:15](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2295s)** Yeah.

**[38:16](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2296s)** for another another person. I think that's where a lot of the expertise comes into play, and that's why I think humans will have a very important role to play for a very very long time. Um well, uh coach Mike, coach Bill, this has been so fun. Thank you for joining the podcast. Where can we find you and how can we be helpful?

**[38:34](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2314s)** Uh so our our uh basketball system is at hoopsanalytics.com. It's h o o p s a l y t i c s .com. And we also have other sports under the sports analytics  um moniker, which is sports a t i c s.net. So we've got volleyball, soccer, flag football, and you know we'll be coming up with other sports in the future. Um but again the same depth the same depth of knowledge we get for basketball we can also do with some of these other sports too. So it's for coaches of just about anything and you know we're going to keep plowing ahead and and thanks to Claude and AI um we aim to have some awesome tools for coaches to just make better decisions and get their players more engaged and have fun.

**[39:18](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2358s)** Yeah and we just have coaches you know now on the platform from all over the world and uh you know we're getting referrals from coaches in basketball to coaches in volleyball. We had a a new a new club just signed up in Iceland you know we've got teams in Australia. We're in you know really literally all over the world. We're working with uh really high-level organizations as well as you know our Hawaiian AAU team and you know just every single type of basketball program you know uh the 3x3 world you know we've got a custom platform for that. That's growing, flag football's growing. So you know we're using you know our what Bill said you know our core our foundation and now we're being able to you know to grow it quickly um you know with you know what we've been able to establish. So that's really exciting for us.

**[40:02](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2402s)** Well I'm going to send you all the Silicon Valley Claude pilled nine-year-old basketball players. So that's going to be your next your next wave  your next wave of of users. Well you guys this has been so fun. Thank you so much for joining How I AI and showing us how AI can fit into any team, any role as long as you have some data.

**[40:23](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2423s)** Yeah and and some human expertise.

**[40:27](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2427s)** Thank you Flair.

**[40:29](https://www.youtube.com/watch?v=Bg-lonhuqQ8&t=2429s)** Thanks so much for watching. If you enjoyed the show please like and subscribe here on YouTube or even better leave us a comment with your thoughts. You can also find this podcast on Apple Podcasts, Spotify, or your favorite podcast app. Please consider leaving us a rating and review which will help others find the show. You can see all our episodes and learn more about the show at howi.ai.com. See you next time.

