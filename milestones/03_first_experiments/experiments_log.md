# Milestone 3 — First Experiments Log
**Due: 27.11.2026**

## Overview
As described in the pitch, the first goal of the project is to obtain a list
of lucid dream induction technique names which can then be used to obtain
candidate posts from the full dataset. To ensure that this list is as extensive
as possible and also includes less prominent techniques/technique names not
covered by the scientific literature or community guides/wikis, I used Claude
Code to search the dataset for additional technique names.

## Setup
A large number of lucid dreaming techniques follows a similar naming convention
(e.g. Mnemonic Induced Lucid Dream, Senses Initiated Lucid Dream, Wake Initiated
Lucid Dream, ...), with techniques most often being referred to by their
acronyms (e.g. MILD, SSILD, WILD, ...). For this reason I first used a regex
filter to obtain a random sample of 100k posts which match this *ILD pattern.
Additionally, a second random sample of 200k posts which did not match the *ILD
filter was drawn. 

To keep subscription usage within a feasible range, given the size of the two
samples, I decided that Haiku 5.5 would most likely be the best fit for the
task. On the Artificial Analysis benchmark it scores similar to or above Sonnet
5.5 (low), Sonnet (medium) and Opus 5.5 (low) at about 1/4 to 1/2 of the price
<sup>[1](https://slopalytics.com/)</sup>, which also roughly transfers to
subscription usage.

## Tests
### Test Run I
To evaluate Haiku's performance I used Opus 5.5 (xhigh) to create a benchmark
set, consisting of 200 ILD-posts, containing about 70 unique technique names.
I then used Opus to orchestrate Haiku test runs at different reasoning settings,
with 20 runs per condition, all run via Claude Code's headless mode, using the
following Prompt:

```
Your job is to extract lucid dream induction technique names from online
posts.

Definitions:
A lucid dream induction technique is any method aimed at inducing lucid dreams;
this includes cognitive and behavioral methods such as MILD, WILD, WBTB, FILD,
reality checks, and so on, but also substances (e.g. galantamine, Vitamin B6,
...) and devices (e.g. the NovaDreamer) as well as apps and external
stimulation methods.

A technique name is any label used to refer to a lucid dream induction
technique. The full name of a technique (e.g. Mnemonic Induction of Lucid
Dreams, reality checks, ...), abbreviations (e.g. MILD, RCs), different
spellings (e.g. M.I.L.D., reality-checks), alternative namings (e.g. mnemonic
initiated lucid dream, reality testing) as well as misspellings, all count as
new/separate technique names.

Extract each unique verbatim technique name contained in the post batch. The
names will eventually be used to compile an extensive a list of lucid
dream induction technique names. Candidates will also later be checked manually,
so sensitivity is more important than specificity here. If you are not sure if a
name candidate is a real induction technique name, still include it.

Return all identified induction technique names in JSON as a list:
{"names": [...]}. Include each mentioned technique name only once.
```

Performance was as follows:

| Model (effort)  | Recall in % (Median) |
|-----------------|---------------------:|
| Haiku (medium)  |                   61 |
| Haiku (high)    |                   69 |
| Haiku (xhigh)   |                   74 |
| Opus (low)      |                   87 |

**What I noticed:**
Based on those numbers Haiku seems to perform better at higher reasoning, which
is to be expected. Interestingly though even though Artificial Analysis
benchmark results suggest about equal performance of Opus 5.5 (low) and Haiku
(xhigh), Opus still notably outperforms Haiku (xhigh) in this task. Another
noteworthy observation are the differences in runtime introduced by the
reasoning levels, with Haiku (xhigh) taking more than twice as long as Haiku
(high), while the increase from medium to high was less prominent. I hence
decided to exclude Haiku (xhigh) as a candidate for the full extraction run, as
it was already apparent that this would take over 24h (without parallel runs)
just for high reasoning.

### Test Runs II
I then discussed the identified weaknesses with Opus and updated the prompt
as follows:

```
Your job is to extract lucid dream induction technique names from online
forum posts. The names will be used to build a regex filter that finds posts
mentioning induction techniques in a dataset of about 5 million posts. Every
spelling the filter should match must be on the list, so the exact written
form of each name matters as much as the technique itself.

<definitions>
A lucid dream induction technique is any method aimed at inducing lucid dreams;
this includes cognitive and behavioral methods such as MILD, WILD, WBTB, FILD,
reality checks, and so on, but also substances (e.g. galantamine, Vitamin B6)
and devices (e.g. the NovaDreamer) as well as apps and external stimulation
methods.

A technique name is any label used to refer to a lucid dream induction
technique. The full name of a technique (e.g. Mnemonic Induction of Lucid
Dreams, reality checks, ...), abbreviations (e.g. MILD, RCs), different
spellings (e.g. M.I.L.D., reality-checks), alternative namings (e.g. mnemonic
initiated lucid dream, reality testing) as well as misspellings, all count as
new/separate technique names.
</definitions>

<instructions>
- Copy each name exactly as it appears in the post, character for character:
  keep capitalization, dots, hyphens, apostrophes, word endings and spelling
  errors (e.g. "W.I.L.D", "realty check", "VILDing"). Never correct or
  normalize a name.
- Strings that differ in any character are separate entries. "MILD", "mild",
  "M.I.L.D." and "MILD'ing" are four entries. Only drop exact duplicates.
- Only return names that occur in the posts. The example names in this prompt
  count only if a post contains them.
- Include generic terms (e.g. "binaural beats", "melatonin") when a post
  presents them as a way to become lucid. They are filtered by hand later.
- Include methods that a poster invents, proposes, or names only once.
- Methods used only to stabilize or prolong a dream after becoming lucid are
  not induction techniques.
- When unsure whether a candidate counts, include it. A missed name is lost for
  good; a false candidate costs only a few seconds of manual review.
</instructions>
```

To evaluate the changes I again used Opus to orchestrate test runs on a new
sample of ILD posts, again consisting of 200 posts. This time also
varying the batch size handed to Haiku.

| Effort (batches) | Recall in % (Median) |
|------------------|---------------------:|
| Low (1×200)      |                   67 |
| Low (2×100)      |                   74 |
| Medium (1×200)   |                   73 |
| Medium (2×100)   |                   78 |
| High (1×200)     |                   77 |
| High (2×100)     |                   84 |

**What I noticed:**
The new prompt seems to have increased performance. Decreasing the batch size
seems to increase performance to a similar extent as increasing reasoning
levels. 

### Test Run III

Lastly, another test run was done on the non ILD random sample.

| Effort (batches) | Recall in % (Median) |
|------------------|---------------------:|
| High (2×100)     |                   89 |

**What I noticed:**
The new prompt + smaller batches setup also appears to perform well on 
non-ILD posts.


## Limitations 
I did not test for statistical significance in the test runs, however given the
decent size of the benchmark batches + the 20 runs per configuration, in
combination with the consistency of the observed pattern, I believe this to be
less relevant.

All Haiku runs were graded against the technique names extracted by Opus, which
were not manually reviewed and therefore themselves might not accurately
represent the entirety of technique names present in the benchmark batches.
Given the generally impressive capability of Opus 5.5 and the fact that this
search is only aimed at identifying additional techniques to the most
prominent techniques already covered by the scientific literature and
popular guides, this potential bias can be assumed to be unlikely to
meaningfully affect the main findings, it has to be kept in mind however when
interpreting the results for the less popular techniques.

## Full Run
The full run was implemented via a python script which first draws the random
ILD and non-ILD posts samples and then passes them to Claude Code in headless
mode in batches of 100 posts.

The full name extraction run is still running while writing this. Once it's
done duplicates will be removed and identified names will be checked for
relevance.
