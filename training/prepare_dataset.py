import os
import shutil
import random

# ============================================================
# SETTINGS
# ============================================================

SOURCE_DIR = os.path.join(
    "plantvillage",
    "PlantVillage"
)

OUTPUT_DIR = "dataset"

TRAIN_DIR = os.path.join(
    OUTPUT_DIR,
    "train"
)

VAL_DIR = os.path.join(
    OUTPUT_DIR,
    "val"
)

TRAIN_RATIO = 0.8

random.seed(42)


# ============================================================
# CHECK SOURCE
# ============================================================

if not os.path.exists(SOURCE_DIR):
    print("ERROR: PlantVillage dataset folder not found.")
    print("Expected:")
    print(SOURCE_DIR)
    exit()


# ============================================================
# CREATE OUTPUT FOLDERS
# ============================================================

os.makedirs(TRAIN_DIR, exist_ok=True)
os.makedirs(VAL_DIR, exist_ok=True)


# ============================================================
# GET VALID CLASSES
# ============================================================

all_items = os.listdir(SOURCE_DIR)

classes = []

for item in all_items:

    full_path = os.path.join(
        SOURCE_DIR,
        item
    )

    # Only folders containing images are considered classes
    if not os.path.isdir(full_path):
        continue

    image_files = [
        file for file in os.listdir(full_path)
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png")
        )
    ]

    if len(image_files) > 0:
        classes.append(item)


# Sort for consistent order
classes.sort()


print("\n===================================")
print("VALID DISEASE CLASSES")
print("===================================")

for number, class_name in enumerate(classes, start=1):
    print(number, "->", class_name)

print("\nTotal classes:", len(classes))


# ============================================================
# PREPARE DATA
# ============================================================

total_images = 0

for class_name in classes:

    source_class_dir = os.path.join(
        SOURCE_DIR,
        class_name
    )

    train_class_dir = os.path.join(
        TRAIN_DIR,
        class_name
    )

    val_class_dir = os.path.join(
        VAL_DIR,
        class_name
    )

    os.makedirs(
        train_class_dir,
        exist_ok=True
    )

    os.makedirs(
        val_class_dir,
        exist_ok=True
    )

    image_files = [
        file for file in os.listdir(
            source_class_dir
        )
        if file.lower().endswith(
            (".jpg", ".jpeg", ".png")
        )
    ]

    random.shuffle(image_files)

    split_index = int(
        len(image_files) * TRAIN_RATIO
    )

    train_images = image_files[:split_index]

    val_images = image_files[split_index:]

    # -----------------------------
    # Copy training images
    # -----------------------------

    for image in train_images:

        source = os.path.join(
            source_class_dir,
            image
        )

        destination = os.path.join(
            train_class_dir,
            image
        )

        shutil.copy2(
            source,
            destination
        )

    # -----------------------------
    # Copy validation images
    # -----------------------------

    for image in val_images:

        source = os.path.join(
            source_class_dir,
            image
        )

        destination = os.path.join(
            val_class_dir,
            image
        )

        shutil.copy2(
            source,
            destination
        )

    total_images += len(image_files)

    print(
        f"\n{class_name}"
    )

    print(
        f"  Total: {len(image_files)}"
    )

    print(
        f"  Train: {len(train_images)}"
    )

    print(
        f"  Validation: {len(val_images)}"
    )


# ============================================================
# COMPLETE
# ============================================================

print("\n===================================")
print("DATASET PREPARATION COMPLETE")
print("===================================")

print(
    "Total classes:",
    len(classes)
)

print(
    "Total images:",
    total_images
)

print(
    "\nTraining folder:",
    TRAIN_DIR
)

print(
    "Validation folder:",
    VAL_DIR
)

print(
    "\nNext step: train the AI model."
)