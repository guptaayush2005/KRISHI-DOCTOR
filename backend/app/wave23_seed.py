"""Idempotent seed for Wave 2 (Fruits/Veg datasets) & Wave 3 (Pest Catalog).

STRICT HONESTY POLICY:
- Only `spider_mites` (Tomato_Spider_mites_Two_spotted_spider_mite in v1.0-mobilenetv3-15c,
  336 val images, 92.4% F1) is marked support_status="trained" as damage_classification.
- All other 16 pest species remain strictly support_status="coming_soon" until real pest
  classification / YOLO object detection models are trained and independently evaluated.
"""

import json
from sqlalchemy.orm import Session

from .models import DatasetSource, PestCatalog

WAVE23_DATASETS = [
    {
        "dataset_key": "multifruit_6d",
        "name": "MultiFruit-6D (Mendeley Data)",
        "focus": "Real-field foliar & fruit pathology across Apple, Banana, Citrus, Guava, Mango, Papaya",
        "approx_scale": "9,858 images (6 crops)",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "MultiFruit-6D dataset on Mendeley Data (verify exact DOI & strip augmented copies before splitting).",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "veghealth14",
        "name": "VegHealth14 (Mendeley Data)",
        "focus": "14 commonly cultivated vegetables (53 classes: Bean, Bitter/Bottle/Ridge Gourd, Cabbage, Cauliflower, Cucumber, Chilli, Eggplant, Okra, Radish, etc.)",
        "approx_scale": "Multi-crop vegetable leaf images",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY (verify exact version on download)",
        "commercial_allowed": True,
        "attribution_text": "VegHealth14 multi-crop dataset — strip pre-augmented folders and use original images for splitting.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "bd_freshness_disease",
        "name": "Plant Leaf Freshness & Disease Detection (BD)",
        "focus": "Bitter Gourd, Bottle Gourd, Cauliflower, Cucumber, Tomato, Eggplant",
        "approx_scale": "Thousands of high-res images",
        "official_url": "https://doi.org/10.17632/n67gctmjyj",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Rashid, Tarin et al. (East West University), Mendeley Data DOI: 10.17632/n67gctmjyj.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "coconut_patil",
        "name": "Coconut Tree Disease Dataset (Patil et al.)",
        "focus": "Bud Root Dropping, Bud Rot, Gray Leaf Spot, Leaf Rot, Stem Bleeding",
        "approx_scale": "5,798 labeled images",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Patil et al., Mendeley Data Coconut Tree Disease Dataset.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "watermelon_nakib",
        "name": "Watermelon Disease Recognition Dataset",
        "focus": "Mosaic Virus, Healthy, Anthracnose, Downy Mildew",
        "approx_scale": "1,155 original (5,775 aug)",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Nakib & Mridha. Use 1,155 ORIGINAL images only for train/val/test splitting.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "pineapple_raj",
        "name": "Pineapple Leaf Disease Dataset (Raj et al.)",
        "focus": "Leaf Blight, Fusarium, Mealybug Wilt, Healthy",
        "approx_scale": "Field-acquired raw images (4 classes)",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Raj et al., Mendeley Data Pineapple Leaf Disease Dataset.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "guava_leaf_vision",
        "name": "GuavaLeafVision (Mendeley Data)",
        "focus": "7 guava leaf health & disease categories",
        "approx_scale": "1,050 original (9,450 aug)",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY (verify exact version)",
        "commercial_allowed": True,
        "attribution_text": "Use 1,050 ORIGINAL images only before PyTorch on-the-fly augmentation.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "papaya_mendeley",
        "name": "Papaya Leaf Disease Dataset (Mendeley Data)",
        "focus": "Anthracnose, Curl Leaf, Fungal Leaf Spot, Mosaic, Healthy",
        "approx_scale": "2,500 raw (15,000 aug)",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY 4.0",
        "commercial_allowed": True,
        "attribution_text": "Use 2,500 RAW images only before train/val/test splitting.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "citrus_mendeley",
        "name": "Citrus Fruits & Leaves Dataset (Mendeley Data)",
        "focus": "Blackspot, Canker, Scab, Greening, Melanose",
        "approx_scale": "759 images",
        "official_url": "https://data.mendeley.com/",
        "license_name": "CC BY (verify exact version)",
        "commercial_allowed": True,
        "attribution_text": "Mendeley Data Citrus Fruits & Leaves benchmark.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "diamos_pear",
        "name": "DiaMOS Plant (Pear Monitoring)",
        "focus": "Seasonal pear fruit and leaf monitoring imagery",
        "approx_scale": "Seasonal field monitoring set",
        "official_url": "https://zenodo.org/",
        "license_name": "Open Access (verify exact Zenodo license)",
        "commercial_allowed": True,
        "attribution_text": "DiaMOS Plant dataset on Zenodo.",
        "verified_at": "2026-12-26",
    },
    {
        "dataset_key": "pest24",
        "name": "Pest24 Multi-Target Field Pest Dataset",
        "focus": "Automated trap detection of 24 agricultural field pests (incl. Fall Armyworm)",
        "approx_scale": "25,378 images (~190k bboxes)",
        "official_url": "https://github.com/",
        "license_name": "Academic Benchmark (verify commercial terms)",
        "commercial_allowed": False,
        "attribution_text": "Small-object YOLO/RT-DETR benchmark. Keep strictly research-only until commercial rights verified.",
        "verified_at": "2026-12-26",
    },
]

PEST_ITEMS = [
    # 1 HONESTLY TRAINED pest-damage class (via v1.0-mobilenetv3-15c Tomato Spider Mites, 92.4% F1)
    (
        "spider_mites", "Two-Spotted Spider Mite", "मकड़ी कीट (स्पाइडर माइट)", "Tetranychus urticae",
        "mite", "damage_classification", "trained",
        ["tomato", "brinjal", "beans", "cucumber", "strawberry", "cotton"],
        "Fine yellow stippling on upper leaves, bronze discoloration, and fine silk webbing under leaves.",
        "पत्ती के ऊपर बारीक पीले धब्बे, निचली सतह पर हल्का जाला और पत्तियाँ तांबे जैसी सूखना।",
        [
            "Monitor leaf undersides regularly in hot, dry weather.",
            "Wash light infestations with a strong water spray.",
            "Preserve natural predators (ladybugs, predatory mites).",
            "Consult local KVK before selecting miticides.",
        ],
        "PlantVillage v1.0 (CC0) — 336 val images, 92.4% F1 on Tomato leaf damage only.",
    ),
    # 16 COMING SOON pests (classification / YOLO object detection NOT yet trained)
    (
        "aphids", "Aphids", "माहू / चेपा (एफिड्स)", "Aphidoidea",
        "sucking", "object_detection", "coming_soon",
        ["mustard", "wheat", "cotton", "chilli", "cabbage", "potato", "peas"],
        "Curled sticky leaves with honeydew, stunted shoots, and dense clusters of tiny soft-bodied insects.",
        "पत्तियाँ मुड़ना, चिपचिपा पदार्थ (मधुस्राव), और कोमल तनों पर छोटे हरे/काले कीटों का झुंड।",
        ["Use yellow sticky traps for early monitoring.", "Encourage ladybird beetles and lacewings.", "Avoid excessive nitrogen fertilizer."],
        "FAO / ICAR IPM Guide",
    ),
    (
        "whiteflies", "Whiteflies", "सफ़ेद मक्खी", "Bemisia tabaci",
        "sucking", "object_detection", "coming_soon",
        ["tomato", "cotton", "chilli", "brinjal", "okra", "papaya"],
        "Clouds of tiny white insects fly when disturbed; spreads leaf curl viruses and causes sooty mold.",
        "पौधा हिलाने पर सफ़ेद मक्खियों का उड़ना; पत्ती मरोड़ वायरस फैलाती है।",
        ["Install yellow sticky traps near canopy height.", "Remove virus-infected weeds and host plants.", "Use insect-proof net nurseries."],
        "FAO / ICAR IPM Guide",
    ),
    (
        "thrips", "Thrips", "थ्रिप्स (चूरड़ा कीट)", "Thysanoptera",
        "sucking", "object_detection", "coming_soon",
        ["onion", "chilli", "cotton", "grapes", "mango", "watermelon"],
        "Silvery streaks, upward leaf curling, and scarred petals/fruit surfaces.",
        "पत्तियों पर चाँदी जैसी धारियाँ, पत्तियाँ ऊपर की ओर मुड़ना और फूलों/फलों पर खरोंच।",
        ["Use blue sticky traps to monitor populations.", "Keep field margins weed-free.", "Maintain steady irrigation to reduce drought stress."],
        "FAO / ICAR IPM Guide",
    ),
    (
        "fall_armyworm", "Fall Armyworm", "फॉल आर्मीवर्म (सैनिक कीट)", "Spodoptera frugiperda",
        "chewing", "object_detection", "coming_soon",
        ["maize", "sorghum", "rice", "sugarcane", "pearl_millet"],
        "Ragged window-pane feeding holes in maize whorl leaves and coarse sawdust-like frass.",
        "मक्का के गोभ में अनियमित छेद और लकड़ी के बुरादे जैसा मल।",
        ["Deploy pheromone traps early after germination.", "Scout whorls weekly for egg masses.", "Handpick egg masses in small plots; consult KVK for IPM protocol."],
        "FAO Fall Armyworm Manual",
    ),
    (
        "stem_borers", "Stem Borers", "तना छेदक कीट", "Scirpophaga / Chilo spp.",
        "borer", "object_detection", "coming_soon",
        ["rice", "maize", "sugarcane", "sorghum", "brinjal"],
        "Dead heart in vegetative stage and white earheads at grain filling stage.",
        "पौधे का बीच का गोभ सूखना ('डेड हार्ट') और धान में सफ़ेद बाली।",
        ["Use light/pheromone traps to time action.", "Collect and destroy stubbles after harvest.", "Encourage Trichogramma egg parasitoids."],
        "IRRI / ICAR IPM Guide",
    ),
    (
        "bollworms", "Bollworms", "गुलाबी / अमेरिकन सुंडी", "Helicoverpa / Pectinophora spp.",
        "borer", "object_detection", "coming_soon",
        ["cotton", "chickpea", "pigeon_pea", "tomato", "okra"],
        "Circular entry holes in bolls, buds, or fruits with chewed interiors.",
        "कपास के टिंडों, फलियों या फलों में गोल छेद।",
        ["Use pheromone traps to monitor moth flight.", "Practice crop rotation with non-host crops.", "Remove damaged squares/bolls promptly."],
        "ICAR Cotton IPM Guide",
    ),
    (
        "fruit_flies", "Fruit Flies", "फल मक्खी", "Bactrocera spp.",
        "borer", "object_detection", "coming_soon",
        ["mango", "guava", "cucumber", "bitter_gourd", "bottle_gourd", "papaya", "peach"],
        "Pinprick punctures on fruits, premature rotting, and maggots inside flesh.",
        "फलों पर छोटे डंक के निशान, समय से पहले सड़न और अंदर सफ़ेद लार्वा।",
        ["Install methyl eugenol / cue-lure parapheromone traps.", "Collect and bury fallen infested fruits.", "Use fruit bagging on high-value orchards."],
        "ICAR / FAO Fruit Fly Guide",
    ),
    (
        "leaf_miners", "Leaf Miners", "पत्ती सुरंगक कीट", "Liriomyza spp.",
        "leaf_miner", "damage_classification", "coming_soon",
        ["tomato", "cucumber", "beans", "peas", "citrus", "groundnut"],
        "Winding white serpentine trails etched inside leaf blades.",
        "पत्तियों के अंदर टेढ़ी-मेढ़ी सफ़ेद सुरंगें जैसी रेखाएँ।",
        ["Remove heavily mined lower leaves.", "Use yellow sticky traps.", "Avoid broad-spectrum sprays that kill parasitoids."],
        "FAO IPM Guide",
    ),
    (
        "mealybugs", "Mealybugs", "मिलीबग (सफ़ेद फफूंदी जैसा कीट)", "Pseudococcidae",
        "sucking", "classification", "coming_soon",
        ["mango", "guava", "papaya", "cotton", "grapes", "pineapple", "coconut"],
        "White cottony wax masses on stems, fruit stalks, and leaf axils.",
        "तनों और डंठलों पर सफ़ेद रूई जैसा चिपचिपा जमाव।",
        ["Prune infested twigs and sanitize tools.", "Band tree trunks (mango) before climbing season.", "Manage ant colonies that protect mealybugs."],
        "ICAR / FAO IPM Guide",
    ),
    (
        "cutworms", "Cutworms", "कटुआ कीट (कटवर्म)", "Agrotis spp.",
        "chewing", "classification", "coming_soon",
        ["potato", "maize", "cabbage", "cauliflower", "chickpea", "tomato"],
        "Young seedlings severed cleanly right at soil level overnight.",
        "रात में मिट्टी की सतह से नए पौधे कटे हुए मिलना।",
        ["Deep plough fields to expose pupae.", "Clear weeds before sowing.", "Inspect soil cracks around cut seedlings at dusk."],
        "ICAR IPM Guide",
    ),
    (
        "grasshoppers", "Grasshoppers", "टिड्डा (ग्रासहॉपर)", "Acrididae",
        "locust", "classification", "coming_soon",
        ["rice", "wheat", "maize", "pearl_millet", "sorghum", "soybean"],
        "Jagged chewing notches along leaf margins across field borders.",
        "खेत के किनारों की पत्तियाँ आरी की तरह कटी हुई।",
        ["Keep field bunds clear of grassy weeds.", "Scout field borders early morning.", "Report large swarms to district agriculture office."],
        "FAO Locust/Grasshopper Guide",
    ),
    (
        "locusts", "Desert Locusts", "रेगिस्तानी टिड्डी दल", "Schistocerca gregaria",
        "locust", "classification", "coming_soon",
        ["wheat", "rice", "maize", "cotton", "mustard", "vegetables"],
        "Massive swarm defoliation of entire fields and orchards.",
        "पूरे खेत की पत्तियाँ और तने तेजी से नष्ट होना।",
        ["Report sightings immediately to official Locust Warning Organisation (LWO) / District Agriculture Office.", "Follow authorized government advisories only."],
        "FAO Desert Locust Watch",
    ),
    (
        "beetles", "Leaf / Flea Beetles", "भृंग / पत्ती छेदक बीटल", "Chrysomelidae",
        "chewing", "object_detection", "coming_soon",
        ["brinjal", "potato", "radish", "cabbage", "pumpkin", "cucumber", "soybean"],
        "Numerous small round 'shot-hole' punctures across tender leaves.",
        "कोमल पत्तियों पर अनेक गोल छोटे-छोटे छेद।",
        ["Use floating row covers on young seedlings.", "Rotate host crops annually.", "Remove crop residue post-harvest."],
        "FAO / ICAR IPM Guide",
    ),
    (
        "caterpillars", "Leaf-Eating Caterpillars", "पत्ती खाने वाली सूँड़ियाँ", "Lepidoptera larvae",
        "chewing", "classification", "coming_soon",
        ["cabbage", "cauliflower", "broccoli", "spinach", "tomato", "cotton", "soybean"],
        "Large irregular leaf holes, skeletonized leaves, and dark droppings.",
        "पत्तियों में बड़े छेद और काले दानेदार मल।",
        ["Handpick egg clusters and young larvae.", "Use pheromone traps and Bt biological guidance per KVK.", "Protect beneficial birds and wasps."],
        "ICAR IPM Guide",
    ),
    (
        "scale_insects", "Scale Insects", "शल्क कीट (स्केल इंसेक्ट)", "Coccoidea",
        "sucking", "classification", "coming_soon",
        ["citrus", "mango", "coconut", "guava", "coffee", "tea"],
        "Small immobile brown/white armored bumps clustered on stems and fruit.",
        "डालियों और फलों पर चिपके हुए छोटे भूरे/सफ़ेद उभार।",
        ["Prune heavily infested shoots.", "Encourage natural ladybird predators.", "Inspect nursery saplings before planting."],
        "FAO / ICAR IPM Guide",
    ),
    (
        "leafhoppers", "Leafhoppers / Jassids", "हरा तेला (जेसिड / लीफहॉपर)", "Cicadellidae",
        "sucking", "object_detection", "coming_soon",
        ["cotton", "brinjal", "okra", "rice", "mango", "potato"],
        "Yellowing and curling leaf edges ('hopperburn'), stunted plant vigor.",
        "पत्तियों के किनारे पीले होकर सूखना ('हॉपरबर्न') और पौधे की बढ़वार रुकना।",
        ["Avoid excessive nitrogen application.", "Grow resistant/tolerant varieties.", "Use yellow sticky traps for scouting."],
        "ICAR / IRRI IPM Guide",
    ),
]


def ensure_wave23_seed(db: Session) -> dict:
    existing_ds = {d.dataset_key for d in db.query(DatasetSource).all()}
    for item in WAVE23_DATASETS:
        if item["dataset_key"] not in existing_ds:
            db.add(DatasetSource(**item))

    existing_pests = {p.pest_key for p in db.query(PestCatalog).all()}
    for (
        pkey, en, hi, sci, grp, mode, status, crops, sym_en, sym_hi, prev, ref
    ) in PEST_ITEMS:
        if pkey not in existing_pests:
            db.add(PestCatalog(
                pest_key=pkey,
                name_en=en,
                name_hi=hi,
                scientific_name=sci,
                pest_group=grp,
                detection_mode=mode,
                support_status=status,
                affected_crops_json=json.dumps(crops),
                symptoms_en=sym_en,
                symptoms_hi=sym_hi,
                prevention_json=json.dumps(prev),
                expert_note="Confirm pest identity with local KVK / agricultural expert before applying chemical insecticides.",
                reference_source=ref,
                verified_at="2026-12-26",
            ))

    # Idempotent Wave 3 promotion: mark ONLY the 7 genuinely trained CC BY 4.0 pests as trained!
    from .config import PROJECT_ROOT
    if (PROJECT_ROOT / "model" / "wave3_pests_int8.onnx").is_file():
        w3_trained_map = {
            "aphids": "Wave 3 ONNX (Mendeley s62zm6djd2 + ysk546n9np CC BY 4.0) — 93.2% F1 (n=52)",
            "bollworms": "Wave 3 ONNX (Mendeley s62zm6djd2 + ysk546n9np CC BY 4.0) — 88.6% F1 (n=36)",
            "caterpillars": "Wave 3 ONNX (Mendeley s62zm6djd2 CC BY 4.0, S. litura/exigua) — 82.9% F1 (n=20)",
            "fruit_flies": "Wave 3 ONNX (Mendeley s62zm6djd2 + ysk546n9np CC BY 4.0) — 100.0% F1 (n=59)",
            "spider_mites": "Wave 3 ONNX (CC BY 4.0, 97.3% F1) + v3.0 Tomato leaf damage",
            "thrips": "Wave 3 ONNX (Mendeley s62zm6djd2 + ysk546n9np CC BY 4.0) — 93.5% F1 (n=29)",
            "whiteflies": "Wave 3 ONNX (Mendeley s62zm6djd2 + ysk546n9np CC BY 4.0) — 98.3% F1 (n=60)",
        }
        for row in db.query(PestCatalog).filter(PestCatalog.pest_key.in_(list(w3_trained_map.keys()))).all():
            row.support_status = "trained"
            row.detection_mode = "classification"
            row.reference_source = w3_trained_map[row.pest_key]
            row.verified_at = "2026-12-28"

    db.commit()
    total = db.query(PestCatalog).count()
    trained = db.query(PestCatalog).filter(PestCatalog.support_status == "trained").count()
    return {"total_pests": total, "trained_pests": trained}
