import os
import json
import torch
from PIL import Image
from torchvision import models, transforms


# ============================================================
# SETTINGS
# ============================================================

MODEL_PATH = "model/crop_disease_model.pth"
CLASS_PATH = "model/class_names.json"

IMG_SIZE = 224

# Minimum confidence for a normal diagnosis
CONFIDENCE_THRESHOLD = 0.70


# ============================================================
# DEVICE
# ============================================================

device = torch.device("cpu")


# ============================================================
# DISEASE INFORMATION
# ============================================================

DISEASE_INFO = {

    "Tomato_Late_blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "symptoms": [
            "Dark brown or black patches may appear on leaves.",
            "Lesions can expand quickly in cool and humid conditions.",
            "Affected leaves may become dry and die."
        ],
        "prevention": [
            "Avoid prolonged leaf wetness.",
            "Maintain good spacing between plants.",
            "Remove badly affected plant material.",
            "Keep the field clean and well ventilated."
        ],
        "care": [
            "Monitor plants regularly.",
            "Avoid unnecessary overhead irrigation.",
            "Use locally approved disease-management practices."
        ]
    },

    "Tomato_Early_blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "symptoms": [
            "Brown spots may develop on older leaves.",
            "Spots can develop concentric ring patterns.",
            "Severely affected leaves may yellow and fall."
        ],
        "prevention": [
            "Remove severely affected leaves.",
            "Keep adequate spacing between plants.",
            "Avoid unnecessary leaf wetness.",
            "Maintain good field sanitation."
        ],
        "care": [
            "Inspect older leaves regularly.",
            "Use appropriate crop-management practices.",
            "Follow locally approved disease-control guidance."
        ]
    },

    "Tomato_Bacterial_spot": {
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "symptoms": [
            "Small dark spots can appear on leaves.",
            "Spots may enlarge under favorable conditions.",
            "Fruit may also develop small lesions."
        ],
        "prevention": [
            "Avoid working with wet plants.",
            "Maintain good field sanitation.",
            "Use healthy planting material.",
            "Avoid unnecessary overhead irrigation."
        ],
        "care": [
            "Remove severely affected plant material.",
            "Monitor new growth.",
            "Follow locally approved bacterial disease-management guidance."
        ]
    },

    "Tomato_Leaf_Mold": {
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "symptoms": [
            "Yellow patches may appear on the upper leaf surface.",
            "Olive or gray fungal growth may develop underneath leaves.",
            "Disease is favored by high humidity."
        ],
        "prevention": [
            "Improve air circulation.",
            "Avoid excessive humidity around foliage.",
            "Avoid unnecessary overhead irrigation."
        ],
        "care": [
            "Remove heavily affected leaves.",
            "Keep plants adequately spaced.",
            "Monitor humidity and leaf wetness."
        ]
    },

    "Tomato_Septoria_leaf_spot": {
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "symptoms": [
            "Small circular spots may appear on older leaves.",
            "Spots can have dark margins.",
            "Affected leaves may yellow and drop."
        ],
        "prevention": [
            "Remove affected leaves.",
            "Keep the field clean.",
            "Avoid unnecessary overhead irrigation.",
            "Maintain good plant spacing."
        ],
        "care": [
            "Monitor lower leaves regularly.",
            "Remove heavily affected foliage.",
            "Follow locally approved management practices."
        ]
    },

    "Tomato_Spider_mites_Two_spotted_spider_mite": {
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mite Damage",
        "symptoms": [
            "Fine speckling may appear on leaves.",
            "Leaves may become yellow or bronze.",
            "Fine webbing can appear during severe infestation."
        ],
        "prevention": [
            "Inspect the underside of leaves.",
            "Avoid excessive plant stress.",
            "Monitor plants regularly during hot and dry conditions."
        ],
        "care": [
            "Remove heavily damaged leaves when appropriate.",
            "Monitor mite population regularly.",
            "Use locally approved pest-management guidance."
        ]
    },

    "Tomato__Target_Spot": {
        "crop": "Tomato",
        "disease": "Target Spot",
        "symptoms": [
            "Brown circular lesions may appear on leaves.",
            "Lesions may develop ring-like patterns.",
            "Severe infection can cause leaf drop."
        ],
        "prevention": [
            "Maintain good air circulation.",
            "Avoid prolonged leaf wetness.",
            "Remove severely affected plant material."
        ],
        "care": [
            "Inspect leaves regularly.",
            "Maintain field sanitation.",
            "Follow locally approved disease-management guidance."
        ]
    },

    "Tomato__Tomato_mosaic_virus": {
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus",
        "symptoms": [
            "Leaves may show mottled light and dark green patterns.",
            "Leaves can become distorted.",
            "Plant growth may become reduced."
        ],
        "prevention": [
            "Use clean tools.",
            "Remove suspected infected plants.",
            "Avoid unnecessary handling of plants.",
            "Use healthy planting material."
        ],
        "care": [
            "Separate suspected infected plants.",
            "Maintain good sanitation.",
            "Follow local agricultural guidance."
        ]
    },

    "Tomato__Tomato_YellowLeaf__Curl_Virus": {
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus",
        "symptoms": [
            "Leaves may curl upward.",
            "Leaves can become yellow.",
            "Plant growth may become stunted."
        ],
        "prevention": [
            "Monitor for insect vectors such as whiteflies.",
            "Remove severely affected plants when appropriate.",
            "Use healthy planting material."
        ],
        "care": [
            "Regularly inspect new growth.",
            "Control vectors according to local agricultural guidance.",
            "Maintain field hygiene."
        ]
    },

    "Potato___Early_blight": {
        "crop": "Potato",
        "disease": "Early Blight",
        "symptoms": [
            "Dark brown lesions may develop on leaves.",
            "Lesions can show concentric rings.",
            "Older leaves are often affected first."
        ],
        "prevention": [
            "Maintain good field sanitation.",
            "Avoid unnecessary leaf wetness.",
            "Provide adequate plant nutrition."
        ],
        "care": [
            "Monitor older leaves.",
            "Remove severely affected foliage when appropriate.",
            "Follow local disease-management guidance."
        ]
    },

    "Potato___Late_blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "symptoms": [
            "Dark water-soaked lesions may develop.",
            "Lesions can expand rapidly.",
            "High humidity can favor disease development."
        ],
        "prevention": [
            "Avoid prolonged leaf wetness.",
            "Maintain good field sanitation.",
            "Monitor plants frequently during favorable weather."
        ],
        "care": [
            "Remove severely affected plant material.",
            "Monitor disease progression.",
            "Follow locally approved management guidance."
        ]
    },

    "Pepper__bell___Bacterial_spot": {
        "crop": "Bell Pepper",
        "disease": "Bacterial Spot",
        "symptoms": [
            "Small dark spots may develop on leaves.",
            "Lesions can enlarge under favorable conditions.",
            "Fruit may develop spots during severe infection."
        ],
        "prevention": [
            "Use healthy planting material.",
            "Maintain field sanitation.",
            "Avoid unnecessary overhead irrigation.",
            "Avoid handling wet plants."
        ],
        "care": [
            "Monitor new growth.",
            "Remove severely affected plant material.",
            "Follow locally approved disease-management guidance."
        ]
    }
}


# ============================================================
# LOAD CLASSES
# ============================================================

with open(
    CLASS_PATH,
    "r",
    encoding="utf-8"
) as file:

    class_names = json.load(file)


num_classes = len(class_names)


# ============================================================
# LOAD MODEL
# ============================================================

model = models.mobilenet_v3_small(
    weights=None
)

in_features = model.classifier[-1].in_features

model.classifier[-1] = torch.nn.Linear(
    in_features,
    num_classes
)


model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=device
    )
)

model = model.to(device)

model.eval()


# ============================================================
# IMAGE TRANSFORM
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (IMG_SIZE, IMG_SIZE)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ============================================================
# HEADER
# ============================================================

print("\n===================================")
print("🌾 AI KISAN DOCTOR")
print("===================================")


# ============================================================
# IMAGE INPUT
# ============================================================

image_path = input(
    "\n📸 Enter leaf image path: "
).strip().strip('"')


if not os.path.isfile(image_path):

    print("\n❌ Image file not found.")

    exit()


# ============================================================
# OPEN IMAGE
# ============================================================

try:

    image = Image.open(
        image_path
    ).convert("RGB")

except Exception as error:

    print("\n❌ Invalid image file.")

    print(error)

    exit()


# ============================================================
# PREDICTION
# ============================================================

image_tensor = transform(
    image
).unsqueeze(0)


with torch.no_grad():

    output = model(
        image_tensor
    )

    probabilities = torch.softmax(
        output,
        dim=1
    )

    confidence, predicted = torch.max(
        probabilities,
        1
    )


predicted_index = predicted.item()

confidence_value = confidence.item()

prediction = class_names[
    predicted_index
]


# ============================================================
# LOW CONFIDENCE CHECK
# ============================================================

if confidence_value < CONFIDENCE_THRESHOLD:

    print("\n===================================")
    print("⚠️ LOW CONFIDENCE RESULT")
    print("===================================")

    print(
        f"\nAI confidence: "
        f"{confidence_value * 100:.2f}%"
    )

    print(
        "\nThe AI is not confident enough."
    )

    print(
        "Please upload a clear close-up photo "
        "of the affected leaf."
    )

    print(
        "\nDo not use this result as a final diagnosis."
    )

    exit()


# ============================================================
# GET DISEASE INFO
# ============================================================

info = DISEASE_INFO.get(
    prediction
)


# ============================================================
# DISPLAY RESULT
# ============================================================

print("\n===================================")
print("🌱 DIAGNOSIS RESULT")
print("===================================")


if info:

    print(
        f"\n🌾 Crop: {info['crop']}"
    )

    print(
        f"🦠 Disease: {info['disease']}"
    )

else:

    print(
        f"\n🦠 Prediction: {prediction}"
    )


print(
    f"🎯 Confidence: "
    f"{confidence_value * 100:.2f}%"
)


if info:

    print("\n🔍 COMMON SYMPTOMS")

    for symptom in info["symptoms"]:

        print(
            f"• {symptom}"
        )


    print("\n🌿 PREVENTION")

    for item in info["prevention"]:

        print(
            f"• {item}"
        )


    print("\n💧 BASIC CROP CARE")

    for item in info["care"]:

        print(
            f"• {item}"
        )


print("\n===================================")

print(
    "⚠️ This AI result is for guidance only."
)

print(
    "For serious crop damage, consult a "
    "local agricultural expert."
)

print("===================================\n")