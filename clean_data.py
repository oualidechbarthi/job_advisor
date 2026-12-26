import pandas as pd  # Tool to work with tables

df = pd.read_parquet("offers.parquet")  # Open the file saved in step 1

df = df[["job_title", "city", "function", "Profil recherché"]]  # Keep only the 4 columns we need
df = df.rename(columns={"Profil recherché": "profile"})  # Give this column a simpler name
print("At the start:", len(df))  # Count the offers

df = df.dropna(subset=["job_title", "function"])  # Remove offers with no title or no job field
print("Without missing values:", len(df))  # Count again

df["title_clean"] = df["job_title"].str.lower()  # Put the titles in small letters
df["title_clean"] = df["title_clean"].str.replace(r"\s+", " ", regex=True)  # Replace several spaces with one
df["title_clean"] = df["title_clean"].str.strip()  # Remove spaces at the start and the end

df = df.drop_duplicates(subset=["title_clean", "function"])  # Keep one copy of each title in each field
print("Without duplicates:", len(df))  # Count again

top10 = df["function"].value_counts().head(10).index  # Find the 10 most common fields
df = df[df["function"].isin(top10)]  # Keep only the offers in these 10 fields
print("With the 10 main fields:", len(df))  # Final number of offers

print((df["function"].value_counts(normalize=True) * 100).round(1))  # Show the % of each field
print("Empty profiles:", df["profile"].isna().sum())  # Count the offers with no profile text

df.to_parquet("clean_offers.parquet")  # Save the clean table in a new file
