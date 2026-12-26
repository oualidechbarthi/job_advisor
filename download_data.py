from datasets import load_dataset  # Tool that downloads datasets from Hugging Face

data = load_dataset("adlbh/rekrute-2005-2022", split="train")  # Download all the job offers
df = data.to_pandas()  # Convert them to a pandas table

df.to_parquet("offers.parquet")  # Save the table on your computer (smaller and faster than CSV)

print("Rows and columns:", df.shape)  # Show the size of the table
print(df[["job_title", "city", "function"]].head())  # Show the first 5 offers
print(df["function"].value_counts().head(10))  # Show the 10 most common job fields
print(df[["job_title", "city", "function"]].isna().sum())  # Count the missing values
