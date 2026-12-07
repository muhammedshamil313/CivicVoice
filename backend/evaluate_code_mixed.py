
import pandas as pd

# Load the working dataset
df = pd.read_csv("data/grievances_labeling.csv")

# Malayalam-English group: 49 code-mixed, 11 Romanized only
malayalam_labels = {
    "c016": "Romanized Malayalam",
    "c017": "Malayalam-English",
    "c018": "Malayalam-English",
    "c019": "Romanized Malayalam",
    "c020": "Malayalam-English",
    "c021": "Malayalam-English",
    "c022": "Malayalam-English",
    "c023": "Malayalam-English",
    "c024": "Romanized Malayalam",
    "c025": "Malayalam-English",
    "c026": "Malayalam-English",
    "c027": "Malayalam-English",
    "c028": "Malayalam-English",
    "c029": "Malayalam-English",
    "c030": "Malayalam-English",
    "c061": "Malayalam-English",
    "c062": "Malayalam-English",
    "c063": "Malayalam-English",
    "c064": "Malayalam-English",
    "c065": "Malayalam-English",
    "c066": "Malayalam-English",
    "c067": "Malayalam-English",
    "c068": "Malayalam-English",
    "c069": "Malayalam-English",
    "c070": "Malayalam-English",
    "c071": "Malayalam-English",
    "c072": "Malayalam-English",
    "c073": "Malayalam-English",
    "c074": "Malayalam-English",
    "c075": "Malayalam-English",
    "c106": "Malayalam-English",
    "c107": "Romanized Malayalam",
    "c108": "Malayalam-English",
    "c109": "Romanized Malayalam",
    "c110": "Romanized Malayalam",
    "c111": "Malayalam-English",
    "c112": "Malayalam-English",
    "c113": "Romanized Malayalam",
    "c114": "Romanized Malayalam",
    "c115": "Romanized Malayalam",
    "c116": "Malayalam-English",
    "c117": "Malayalam-English",
    "c118": "Malayalam-English",
    "c119": "Malayalam-English",
    "c120": "Romanized Malayalam",
    "c151": "Malayalam-English",
    "c152": "Malayalam-English",
    "c153": "Romanized Malayalam",
    "c154": "Malayalam-English",
    "c155": "Malayalam-English",
    "c156": "Malayalam-English",
    "c157": "Malayalam-English",
    "c158": "Malayalam-English",
    "c159": "Malayalam-English",
    "c160": "Malayalam-English",
    "c161": "Malayalam-English",
    "c162": "Malayalam-English",
    "c163": "Malayalam-English",
    "c164": "Malayalam-English",
    "c165": "Malayalam-English",
}

# Hindi-English group: 41 code-mixed, 19 Romanized only
hindi_labels = {
    "c031": "Romanized Hindi",
    "c032": "Romanized Hindi",
    "c033": "Hindi-English",
    "c034": "Hindi-English",
    "c035": "Romanized Hindi",
    "c036": "Hindi-English",
    "c037": "Hindi-English",
    "c038": "Hindi-English",
    "c039": "Romanized Hindi",
    "c040": "Hindi-English",
    "c041": "Hindi-English",
    "c042": "Hindi-English",
    "c043": "Hindi-English",
    "c044": "Hindi-English",
    "c045": "Hindi-English",
    "c076": "Hindi-English",
    "c077": "Hindi-English",
    "c078": "Hindi-English",
    "c079": "Hindi-English",
    "c080": "Hindi-English",
    "c081": "Hindi-English",
    "c082": "Hindi-English",
    "c083": "Hindi-English",
    "c084": "Hindi-English",
    "c085": "Hindi-English",
    "c086": "Hindi-English",
    "c087": "Hindi-English",
    "c088": "Hindi-English",
    "c089": "Hindi-English",
    "c090": "Hindi-English",
    "c121": "Romanized Hindi",
    "c122": "Romanized Hindi",
    "c123": "Hindi-English",
    "c124": "Romanized Hindi",
    "c125": "Romanized Hindi",
    "c126": "Hindi-English",
    "c127": "Hindi-English",
    "c128": "Hindi-English",
    "c129": "Hindi-English",
    "c130": "Romanized Hindi",
    "c131": "Hindi-English",
    "c132": "Hindi-English",
    "c133": "Hindi-English",
    "c134": "Romanized Hindi",
    "c135": "Hindi-English",
    "c166": "Romanized Hindi",
    "c167": "Hindi-English",
    "c168": "Romanized Hindi",
    "c169": "Romanized Hindi",
    "c170": "Romanized Hindi",
    "c171": "Romanized Hindi",
    "c172": "Romanized Hindi",
    "c173": "Hindi-English",
    "c174": "Romanized Hindi",
    "c175": "Hindi-English",
    "c176": "Hindi-English",
    "c177": "Hindi-English",
    "c178": "Hindi-English",
    "c179": "Romanized Hindi",
    "c180": "Hindi-English",
}

# Apply the labels using scenario IDs
all_labels = {**malayalam_labels, **hindi_labels}

df["text_type"] = df["scenario_id"].map(all_labels).fillna(df["text_type"])

# Save the working dataset
df.to_csv("data/grievances_labeling.csv", index=False)

# Display and verify results
print("\nUPDATED TEXT TYPE COUNTS:")
print(df["text_type"].value_counts())

print("\nMALAYALAM AND HINDI LABEL COUNTS:")
print(
    df[df["language_type"].isin(["Malayalam-English", "Hindi-English"])]
    .groupby(["language_type", "text_type"])
    .size()
)

print("\nRemaining records needing review:")
print((df["text_type"] == "Needs review").sum())

print("\nSaved successfully: data/grievances_labeling.csv")
