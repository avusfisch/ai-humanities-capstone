# %% ------ Loading Stuff ---------------------------------------------------------------
from pathlib import Path
import pandas as pd
import json
import subprocess
from tqdm import tqdm

def find_root():
    marker="pyproject.toml"
    wd_path = Path.cwd()
    for sub_path in [wd_path, *wd_path.parents]:
        if (sub_path / marker).exists():
            return sub_path
    raise FileNotFoundError(f"No {marker} found above {wd_path}")
project_path = find_root()

data_path = project_path / "data" / "raw" / "full_data_DL.csv"
ild_path = project_path / "data" / "raw" / "ild_sample.pkl"
random_path = project_path / "data" / "raw" / "random_sample.pkl"

if random_path.exists() and ild_path.exists():
    random_sample_df = pd.read_pickle(random_path)
    ild_sample_df = pd.read_pickle(ild_path)
else:
    df = pd.read_csv(data_path, usecols=["id", "text", "community"])
    df = df[df["community"] != "rDreams"]
    
    ild_filter = df["text"].str.contains(r"\b[A-Z]*ILD\b")
    ild_sample_df = df[ild_filter].sample(n=200_000, random_state=1)
    ild_sample_df.to_pickle(ild_path)
    random_sample_df = df[~ild_filter].sample(n=200_000, random_state=1)
    random_sample_df.to_pickle(random_path)

# %% ------ Prompt Setup ----------------------------------------------------------------
sys_prompt = """ 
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
"""

SCHEMA = json.dumps({
    "type": "object",
    "properties": {"names": {"type": "array", "items": {"type": "string"}}},
    "required": ["names"],
    "additionalProperties": False,
})

command = [
    "claude", "-p",
    "--model", "haiku",
    "--effort", "high",
    "--output-format", "json",
    "--tools", "",
    "--system-prompt", sys_prompt,
    "--strict-mcp-config",
    "--mcp-config", '{"mcpServers":{}}',
    "--disable-slash-commands",
    "--setting-sources", "",
    "--no-session-persistence",
    "--json-schema", SCHEMA,
]

# %% ------ ILD Loop --------------------------------------------------------------------
output_path = project_path / "data" / "processed" / "ild_sample_techs.jsonl"

done_batches = set()
if output_path.exists():
    with open(output_path, "r", encoding="utf-8") as f:
        for line in f:
            done_batches.add(json.loads(line)["batch"])

batch_count = 100_000 // 100
# batch_count = 3

for i in tqdm(range(batch_count), desc="ild sample"):
    if i in done_batches:
        continue
    batch_posts = ild_sample_df.iloc[(i * 100):(i * 100 + 100)]["text"]
    posts_str = ""

    for p in range(len(batch_posts)):
        posts_str += "<post>" + batch_posts.iloc[p] + "</post>"

    response = subprocess.run(command, input=posts_str, capture_output=True, text=True)
    response_techs = json.loads(response.stdout)["structured_output"]["names"]

    output = {"batch": i, "techs": response_techs}
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(output) + "\n")

# %% ------ Random Loop -----------------------------------------------------------------
output_path = project_path / "data" / "processed" / "random_sample_techs.jsonl"

done_batches = set()
if output_path.exists():
    with open(output_path, "r", encoding="utf-8") as f:
        for line in f:
            done_batches.add(json.loads(line)["batch"])

batch_count = 200_000 // 100
# batch_count = 3

for i in tqdm(range(batch_count), desc="random sample"):
    if i in done_batches:
        continue
    batch_posts = random_sample_df.iloc[(i * 100):(i * 100 + 100)]["text"]
    posts_str = ""

    for p in range(len(batch_posts)):
        posts_str += "<post>" + batch_posts.iloc[p] + "</post>"

    response = subprocess.run(command, input=posts_str, capture_output=True, text=True)
    response_techs = json.loads(response.stdout)["structured_output"]["names"]

    output = {"batch": i, "techs": response_techs}
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(output) + "\n")
