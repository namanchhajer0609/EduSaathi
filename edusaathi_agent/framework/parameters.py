
from .categories import CATEGORIES

FRAMEWORK_ID = "EDUS-PF"
FRAMEWORK_VERSION = "1.0.0"

PARAMETERS = {
    "P01": {"name": "Realistic Orientation", "category": "A"},
    "P02": {"name": "Investigative Orientation", "category": "A"},
    "P03": {"name": "Artistic Orientation", "category": "A"},
    "P04": {"name": "Social Orientation", "category": "A"},
    "P05": {"name": "Enterprising Orientation", "category": "A"},
    "P06": {"name": "Conventional Orientation", "category": "A"},

    "P07": {"name": "Fluid Reasoning", "category": "B"},
    "P08": {"name": "Verbal Comprehension", "category": "B"},
    "P09": {"name": "Quantitative Reasoning", "category": "B"},
    "P10": {"name": "Visual-Spatial Reasoning", "category": "B"},
    "P11": {"name": "Working Memory", "category": "B"},
    "P12": {"name": "Auditory Processing", "category": "B"},
    "P13": {"name": "Processing Speed", "category": "B"},

    "P14": {"name": "Sustained and Selective Attention", "category": "C"},
    "P15": {"name": "Inhibitory Control", "category": "C"},
    "P16": {"name": "Cognitive Flexibility", "category": "C"},
    "P17": {"name": "Planning and Prioritisation", "category": "C"},
    "P18": {"name": "Metacognitive Awareness", "category": "C"},
    "P19": {"name": "Self-Regulated Learning", "category": "C"},

    "P20": {"name": "Openness to Experience", "category": "D"},
    "P21": {"name": "Conscientiousness", "category": "D"},
    "P22": {"name": "Extraversion", "category": "D"},
    "P23": {"name": "Agreeableness", "category": "D"},
    "P24": {"name": "Emotional Reactivity", "category": "D"},

    "P25": {"name": "Emotional Awareness", "category": "E"},
    "P26": {"name": "Emotional Regulation", "category": "E"},
    "P27": {"name": "Empathy and Perspective-Taking", "category": "E"},
    "P28": {"name": "Communication and Active Listening", "category": "E"},
    "P29": {"name": "Collaboration and Conflict Resolution", "category": "E"},
    "P30": {"name": "Ethical and Responsible Judgement", "category": "E"},

    "P31": {"name": "Achievement Orientation", "category": "F"},
    "P32": {"name": "Independence and Autonomy", "category": "F"},
    "P33": {"name": "Recognition and Advancement", "category": "F"},
    "P34": {"name": "Relationships and Belonging", "category": "F"},
    "P35": {"name": "Support Preferences", "category": "F"},
    "P36": {"name": "Working-Condition Preferences", "category": "F"},

    "P37": {"name": "Future Orientation", "category": "G"},
    "P38": {"name": "Personal Agency", "category": "G"},
    "P39": {"name": "Exploratory Curiosity", "category": "G"},
    "P40": {"name": "Career Self-Efficacy", "category": "G"},
    "P41": {"name": "Career Decision-Making Competence", "category": "G"},

    "P42": {"name": "Sense of Purpose and Meaning", "category": "H"},
    "P43": {"name": "Spiritual Connectedness", "category": "H"},
    "P44": {"name": "Inner Peace and Reflective Awareness", "category": "H"},
    "P45": {"name": "Awe, Wonder and Transcendence", "category": "H"},
}


def get_parameter(parameter_id: str):
    parameter = PARAMETERS.get(parameter_id)

    if not parameter:
        return None

    return {
        "parameter_id": parameter_id,
        "name": parameter["name"],
        "category": parameter["category"],
        "category_name": CATEGORIES[parameter["category"]]["name"],
        "framework_id": FRAMEWORK_ID,
        "framework_version": FRAMEWORK_VERSION,
    }


def get_all_parameters():
    return {
        parameter_id: get_parameter(parameter_id)
        for parameter_id in PARAMETERS
    }


def get_parameters_by_category(category_code: str):
    return {
        parameter_id: get_parameter(parameter_id)
        for parameter_id, parameter in PARAMETERS.items()
        if parameter["category"] == category_code
    }
