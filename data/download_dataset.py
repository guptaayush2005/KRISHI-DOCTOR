import kagglehub
import os
import shutil

print("Downloading PlantVillage dataset...")
print("Please wait...")

path = kagglehub.dataset_download(
    "emmarex/plantdisease"
)

print("\nDataset downloaded successfully!")
print("Downloaded location:")
print(path)

destination = os.path.abspath("plantvillage")

if os.path.exists(destination):
    print("\nDataset folder already exists.")
else:
    shutil.copytree(path, destination)
    print("\nDataset copied to:")
    print(destination)

print("\nSTEP 6 COMPLETE!")