# Reports to grab manually

The weekly job writes this list: reports it found within the 8-week window but
could NOT fetch in full (email-gated, login/member-walled, or PDF behind a form).
Grab any you want the full text of, then drop the PDF into `reports/_inbox/`
(or paste the text) and it gets ingested and indexed automatically. Delete a
line once it has been captured full.

## Currently outstanding (as of 2026-09-17)

- REC/2026-09-07-report-on-jobs-september-2026.md — KPMG and REC UK Report on Jobs, September edition (August data). Full index data confirmed subscription-only (economics@spglobal.com); the KPMG page states "Full reports and historical data from the KPMG and REC, UK Report on Jobs are available by subscription." This is a genuine registration/subscription wall, not a fetch failure — treat as a **permanent gate**, do not retry. Press-release summary is captured in full; record stays `Extraction: partial`. The August edition (REC/2026-08-10-report-on-jobs-august-2026.md) is superseded and stays in the library as-is.

## Resolved this pass (2026-09-17)

- CIPD/2026-08-16-labour-market-outlook-summer-2026.md — upgraded to full text. The source PDF at cipd.org was directly downloadable (no gate); re-fetched and parsed in full.
- iCIMS/2026-09-10-workers-teaching-themselves-ai-skills.md — upgraded to full text. The full 16-page "September 2026 Workforce Report" PDF was found via icims.com/company/corporate-newsroom/research/, served through a FlowPaper flipbook whose PDF download endpoint (`.../docs/<filename>.pdf`) was reachable directly; not gated, just not linked from the press release page.

## Flagged 2026-09-30 (not ingested)

- Draup, "Macro Labor Market Trends 2026: A Draup Perspective" (press release dated 2026-09-30 on PR Newswire: prnewswire.com/news-releases/draup-report-finds-ai-builder-roles-now-claim-27-of-tech-demand-as-companies-rethink-hiring-302893864.html). Vendor report on its own dataset ("more than one billion tracked profiles and job descriptions", cohort data corroborated against the Stanford Digital Economy Lab). Full report is behind a form on the Draup site. Borderline under the reputability bar (vendor press release, methodology only described in one line), so flagged for a human look rather than ingested. Headline figures in the release: AI Builder roles at 27% of technology demand; internships and contract roles 27% of early-career hiring, up from 13% in 2020.
- Indeed Hiring Lab UK, "UK Labour Market Snapshot, September 2026" (published 2026-09-28, hiringlab.indeed.com/uk/blog/2026/09/28/uk-labour-market-snapshot-september-2026/). Watchlist item, new edition in window. The fetch returned "Too many redirects" on every attempt, so it is not captured. If it still fails next week, drop the PDF or text into _inbox/.

## Flagged 2026-10-07

- Criteria Corp, Ninth Annual Hiring Benchmark Report 2026-2027 (published 2026-10-06, criteriacorp.com/research/2026-2027-hiring-benchmark-report). Ingested as partial (press release plus landing-page preview, 1,027 US hiring professionals). Full report is behind a download form; drop the PDF into _inbox/ to upgrade.
- Indeed Hiring Lab UK, UK Labour Market Snapshot September 2026 (published 2026-09-28): still returns "Too many redirects" on 2026-10-07 (2nd week). Not captured.

## Flagged 2026-10-17

- ISE/2026-10-14-student-recruitment-report-2026.md - ISE Student Recruitment Report 2026 (ise.org.uk/knowledge/research/606/ise_student_recruitment_report_2026). Ingested as partial: only the sample (155 employers, 1.7m+ applications, 31,577 hires) is on the ISE page; the statistics come from press coverage (Resultsense 14 Oct, HR Grapevine 15 Oct). Full report is members-only or about 216.67 GBP plus VAT. Drop the PDF into _inbox/ for the full text.
- iCIMS/2026-10-08-workforce-report-october-2026.md - October 2026 Workforce Report: only the 8 Oct press release was read, the full report PDF was not retrieved.
- REC/2026-10-10-report-on-jobs-october-2026.md and Bullhorn weekly indicator (weeks ending 26 Sep and 3 Oct): public headline figures only, full data is subscription or members-only.
- Indeed Hiring Lab UK, UK Labour Market Snapshot (September and October 2026): not retried this run (it failed twice before with "Too many redirects"); a search found no October edition. Left for next week.


## Flagged 2026-11-04

- ONS/2026-10-20-labour-market-overview-uk-october-2026.md - public bulletin, headline sections only via page extract; re-read for full text if wanted (ons.gov.uk bulletin uklabourmarket/october2026).
- REC/2026-09-29-jobsoutlook-september-2026.md - press release only (Onrec republish); full JobsOutlook on rec.uk.com not read.
- Bullhorn/2026-10-20-staffing-industry-indicator-week-ending-october-10.md - SIA page 403 to bots; search excerpts only, members-only analysis.
- Indeed Hiring Lab UK snapshot September/October 2026: no October edition found by search; still uncaptured.

## Flagged 2026-11-09

- Bullhorn/2026-11-03-staffing-industry-indicator-week-ending-october-24.md - public SIA news summary only; full report members-only. Week ending 17 Oct edition (published about 27 Oct) not held.

## Flagged 2026-11-16

- Employ/2026-10-14-recruiter-nation-report-2026.md - Employ 2026 Recruiter Nation Report, "The Recruiter Recalibration: Resetting the Hiring Playbook" (lever.co/resources/2026-recruiter-nation-report). Ingested as partial from the press release and Employ's Jobvite blog; the full report sits behind a free email form. Drop the PDF into _inbox/ to upgrade.
- REC/2026-11-09-report-on-jobs-november-2026.md - KPMG and REC UK Report on Jobs, November edition (October data). Press release only; index values and full data are subscription-only (permanent gate, as for earlier editions).
- Resolved: Indeed Hiring Lab UK snapshot. The October 2026 edition (published 2026-10-26) was captured in full via the site's public posts feed (Indeed/2026-10-26-uk-labour-market-snapshot-october-2026.md). The September edition is superseded and will not be chased.
- Not yet published at run time: ONS Labour market overview November 2026 (scheduled 17 November 2026) and CIPD Labour Market Outlook autumn 2026 (none found; cipd.org returns 403 to fetches). Check next run.

## Flagged 2026-11-22

- Hays/2026-11-18-uk-workforce-trends-salary-guide-2027.md - Hays UK Workforce Trends & Salary Guide 2027 (hays.co.uk/salary-guide, published 18 November 2026). Ingested as partial from the landing page and the launch press release (via Onrec). The guide itself, a set of specialist reports with the salary and day rate tables, is behind a free email form. Drop the PDFs into _inbox/ to upgrade.
- NACE/2026-11-18-job-outlook-2027.md - NACE Job Outlook 2027 (naceweb.org/research/reports/job-outlook/2027/, published November 2026). Ingested as partial from the landing page and NACE's 18 November findings article (311 US employers). The full report is free behind a form. Drop the PDF into _inbox/ to upgrade.
- Robert Walters, Salary Survey UK 2027 (robertwalters.co.uk/our-services/salary-survey.html). Not ingested: the page is live for 2027 but carries no publish date and no stated sample, the headline numbers load only as animated counters, and the guide is behind a form. Title and link only.
- iCIMS and Kyle & Co., 2026 Talent Transformation Yearbook (surveys of 1,000 US job seekers and 500 HR and talent leaders, employer survey September 2026). Not fetched: no public report page or release date was found; its headline findings are captured second-hand inside iCIMS/2026-11-10-workforce-report-november-2026.md. Worth grabbing in full if it can be found on icims.com.
- Resolved: CIPD Labour Market Outlook autumn 2026 captured in full (CIPD/2026-11-12-labour-market-outlook-autumn-2026.md); the PDF downloaded directly even though the CIPD landing page still returns 403. ONS Labour market overview November 2026 captured in full (ONS/2026-11-17-labour-market-overview-uk-november-2026.md).
- Not yet published at run time: Indeed Hiring Lab UK Labour Market Snapshot for November 2026 (the October edition came out on the 26th). Check next run.

## Flagged 2026-11-29

- iCIMS and Kyle & Co., 2026 Talent Transformation Yearbook: AI Progress Report (icims.com/talent-class-yearbook/, page first published 2026-10-27). The report page has now been found, but the report itself is behind an email form and the page shows only five headline figures, so nothing new was stored. Its main findings are already held second-hand inside iCIMS/2026-11-10-workforce-report-november-2026.md. Drop the PDF into _inbox/ for the full text.
- Robert Walters, Salary Survey UK 2027 (robertwalters.co.uk/our-services/salary-survey.html): unchanged from last week. Still behind a form, still no publish date or stated sample on the page, headline numbers still load only as animated counters. Title and link only.
- Nothing new was ingested as partial this week: all four reports added on 2026-11-29 (Indeed UK snapshot November, Bullhorn week ending 14 November, Indeed and Glassdoor 2027 US trends report, Robert Half 2027 UK Salary Guide) were read in full from free public pages.
- Resolved: Indeed Hiring Lab UK Labour Market Snapshot for November 2026 (published 2026-11-24) captured in full.
- Not yet published at run time: KPMG and REC UK Report on Jobs December edition, iCIMS December Workforce Report, ONS Labour market overview December (scheduled 2026-12-15), ManpowerGroup Employment Outlook Survey Q1 2027 (the Q4 edition came out in the second week of September, so the next is expected in the second week of December). Check next run.

## Flagged 2026-12-07

- Nothing new was ingested as partial this week: both reports added on 2026-12-07 (SIA and Bullhorn Staffing Indicator week ending 21 November, hackajob What Talent Wants 2027) were read in full from free public pages. hackajob's methodology section showed only the sample sizes, so fieldwork dates are not held.
- Metaview, "Referral Benchmark" report: listed by title in the RecOps Roundup of 3 December, but the link was a tracked redirect and a search did not find it. Title only. If it exists as a report, drop the PDF or the link into _inbox/.
- Not yet published or not found at run time: KPMG and REC UK Report on Jobs December edition (earlier editions came out on the 7th to 10th), iCIMS December Workforce Report, ManpowerGroup Employment Outlook Survey Q1 2027, ONS Labour market overview December (scheduled 2026-12-15). Check next run.
- Still outstanding from earlier weeks, unchanged: iCIMS and Kyle & Co. Talent Transformation Yearbook (form), Robert Walters Salary Survey UK 2027 (form, undated), Hays 2027 guide PDFs, NACE Job Outlook 2027 PDF, Employ Recruiter Nation PDF. None was retried this run.

## Flagged 2026-12-13

- iCIMS, December 2026 Workforce Report (icims.com/company/corporate-newsroom/research/, flipbook at https://77600727.flowpaper.com/ICIMSMonthlyInsightsDec2026FINAL/). Blocked, nothing stored: the flipbook pages came back as images with no readable text and the PDF address that worked in earlier months returned 404. No December press release was found. The newsroom page's own one-line summary is all that was readable ("The U.S. pulled back sharply in November while EMEA eased slightly, and job openings still outpace hires in both regions."). Drop the PDF into _inbox/.
- REC/2026-12-07-report-on-jobs-december-2026.md - KPMG and REC UK Report on Jobs, December edition (November data, published 2026-12-07). Press release only; index values and full data are subscription-only (permanent gate, as for earlier editions).
- ManpowerGroup/2026-12-08-employment-outlook-survey-q1-2027.md - ManpowerGroup Employment Outlook Survey Q1 2027 (released 2026-12-08). Ingested as partial from the global press release (PR Newswire text) and Onrec's coverage of the UK release. The complete report with country and sector tables was not captured: manpowergroup.com returned a bot check, manpowergroup.co.uk returned 403 and no PDF was at the Q4 address pattern. Drop the global and UK PDFs into _inbox/ to upgrade.
- Greenhouse/2026-11-19-future-of-hiring-employer-report-2026.md - Greenhouse 2026 Future of Hiring Employer Report (1,347 recruiters and hiring managers). Ingested as partial from the US and the UK and Ireland press releases and Greenhouse's blog; the report is a download behind a form (greenhouse.com/blog/conversational-ai-candidate-pipeline). Drop the PDF into _inbox/ to upgrade.
- Greenhouse/2026-10-20-future-of-hiring-candidate-report-2026.md - Greenhouse 2026 Future of Hiring Candidate Report (2,800+ job seekers). Ingested as partial from the US press release of 20 October; the report itself (greenhouse.com/blog/good-ai-interview-screening) was not captured and the UK and Ireland results are not held. Drop the PDF into _inbox/ to upgrade.
- Greenhouse, The Hire Standard, fall 2026 edition (greenhouse.com/recruiting-benchmarks; US platform data to August 2026, 161.8 million applications across 9,473 companies). Not ingested: the page carries no publish date, so it could not be placed inside the 8 week window, and the report is behind a form. Title and link only. Headline figures on the landing page: 194 applications per hire, 62 days to fill, 33% of openings unfilled.
- Gartner, "2026 Benchmarks to Manage the Recruiting Function" (gartner.com/en/documents/8658997, listed as published 20 November 2026). Seen in search only; client-only document, not fetched.
- REC/2026-11-27-jobsoutlook-november-2026.md - REC JobsOutlook, August to October 2026. Ingested as partial from the press release as republished by Onrec (dated 27 November 2026); the REC's own release and the full report on rec.uk.com were not found, so the sample size and fieldwork dates are not held and the REC's own publication day is unconfirmed.
- Not yet published at run time: ONS Labour market overview December (scheduled 2026-12-15), Indeed Hiring Lab UK Labour Market Snapshot December (due late December). Check next run.
- Still outstanding from earlier weeks, unchanged and not retried: Metaview Referral Benchmark (title only), iCIMS and Kyle & Co. Talent Transformation Yearbook (form), Robert Walters Salary Survey UK 2027 (form, undated), Hays 2027 guide PDFs, NACE Job Outlook 2027 PDF, Employ Recruiter Nation PDF.

## Flagged 2026-12-20

- Nothing new was ingested as partial this week: all three reports added on 2026-12-20 (ONS Labour market overview December, SIA and Bullhorn Staffing Indicator week ending 5 December, Indeed Hiring Lab "Young UK Jobseekers Lose Confidence About Finding Work") were read in full from free public pages. The Indeed post does not state its survey sample size.
- Recruitment Accountants, Recruitment Industry Benchmarking Report Q3 2026 (recruitmentaccountants.com/recruitment-industry-benchmarking-report-q3-2026/, published 2026-12-01, also listed on uk.apsco.org on 2026-12-08 as partner content). Not ingested, flagged for a human look: a publisher new to the library (an accountancy firm, data from 133 UK recruitment agencies), agency finance figures that sit outside the tag list, and the report itself is behind a form. Headline figures on the public page: net fee income up 5.4% on Q2, temporary and contractor NFI up 15.2%, permanent down 2.9%, EBITDA 8.9% of NFI.
- Sapphire with APSCo, Contractor Census 2026 (uk.apsco.org/resources/contractor-census-2026-481469533421, listed 2026-12-03; report page on wearesapphire.co.uk). Not ingested: partner content from an umbrella company, behind a form, no fieldwork dates or method beyond "over 1,000 contractors and 113 recruitment businesses", and only three figures on the public page. Title and link only.
- Metaview, "The Candidate Attention Report: 400k hours of outreach prove customization wins" (content.metaview.ai/the-candidate-attention-report-400k-hours-of-outreach-prove-customization-wins/, published 2026-12-15). Read in full but not ingested, flagged for a human look: it is a product piece for Metaview's fillmore outreach agent with no method section. It cites 1.8 million messages across 1,973 roles at 536 companies, but does not say which messages, period or definitions sit behind each booked-call rate, part of it is Metaview's own hiring only (16,228 candidates, 42 roles), and the "400k hours" in the title is never explained.
- Ashby, "Quality of Hire" Talent Trends report (ashbyhq.com/talent-trends-report/reports/quality-of-hire; 35,000+ scorecards across nearly 15,000 hires). Not held in the library. The page's own data gives a publish date of 2026-09-08, which is outside the 8 week window, so it was not ingested. Free to read on the page if wanted. An "EMEA Recruiter Productivity" report is also listed there with no date shown; not checked.
- iCIMS, December 2026 Workforce Report: not retried (blocked last week); a search still found no December press release.
- Not yet published or not found at run time: Indeed Hiring Lab UK Labour Market Snapshot December (the feed's newest snapshot is still 24 November), REC JobsOutlook (newest found is still August to October), APSCo and Bullhorn Recruitment Trends Snapshot for December 2026. Check next run. Next ONS Labour market overview: 2027-01-19.
- Still outstanding from earlier weeks, unchanged and not retried: Metaview Referral Benchmark (title only), iCIMS and Kyle & Co. Talent Transformation Yearbook (form), Robert Walters Salary Survey UK 2027 (form, undated), Greenhouse Hire Standard fall 2026 (form, undated), Gartner recruiting benchmarks (client-only), Hays 2027 guide PDFs, NACE Job Outlook 2027 PDF, Employ Recruiter Nation PDF, Greenhouse Future of Hiring PDFs, ManpowerGroup Q1 2027 PDFs.

## Flagged 2026-12-27

- Nothing new was ingested as partial this week: all four reports added on 2026-12-27 (Indeed Hiring Lab UK Labour Market Snapshot December, REC and Lightcast Labour Market Tracker for November, Employment Hero Annual Jobs Report 2026, SHRM Q4 2026 Labor Demand and Shortage Review) were read in full from free public pages or a free PDF. Not captured: the interactive charts on the REC tracker page and in the SHRM article.
- HR Brew, "Hiring isn't expected to change much in early 2027" (hr-brew.com/stories/2027-hiring-change-little-hr-brew-survey, published 2026-12-11). Read in full but not ingested, flagged for a human look: the publisher is a trade news site polling its own readers ("a November survey of 273 HR Brew readers"), with no fieldwork dates, weighting or country stated. Free to read. Headline figures on the page: 56% of businesses plan to hire 25 or fewer workers in the first half of 2027; 47% expect candidates wanting higher pay or better perks to be a challenge; 13% expect spotting AI-generated applications to be one.
- American Staffing Association, ASA Staffing Index Monthly Report, December 2026 (americanstaffing.net/posts/2026/12/23/staffing-index-edges-down-in-december/, published 2026-12-23). Read in full but not ingested, flagged for a human look: a short weekly and monthly US temp employment index that overlaps the SIA and Bullhorn indicator already held weekly, and the release gives no count of the staffing firms behind it. Say if it should join the watchlist. Headline: index at 91, staffing jobs 1.7% below the same week last year.
- Not yet published or not found at run time: SIA and Bullhorn Staffing Indicator for the week ending 12 December (no report at the 22 December address, and Bullhorn's page still shows the week ending 5 December), REC JobsOutlook (newest found is still August to October), APSCo and Bullhorn Recruitment Trends Snapshot for December 2026. Check next run. Next ONS Labour market overview: 2027-01-19. Totaljobs says its Salary Trends Report 2027 launches in January.
