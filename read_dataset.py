import pandas as pd

# Step 1: Load dataset
df = pd.read_csv("training.1600000.processed.noemoticon.csv", encoding='latin-1')

# Step 2: Show first few rows
print(df.head())

# Step 3: Show total rows and columns
print("Shape:", df.shape)
