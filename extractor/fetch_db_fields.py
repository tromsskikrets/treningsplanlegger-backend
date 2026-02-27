from database import get_db  
from crud import misc

def fetch_db_fields():
    db = next(get_db())
    return {
        "branches":misc.get_all_branches(db),
        "environments": misc.get_all_environments(db),
        "skill_levels": misc.get_all_skill_levels(db),
        "categories": misc.get_all_categories(db),
        "focus_groups": misc.get_all_focus_groups(db),
        "disabilities": misc.get_all_disabilities(db),
        "equipment": misc.get_all_equipment(db),
    }

def clean_db_fields(fields_data):
    """
    Cleans the database fields data by removing any None values.
    """
    cleaned_data = {
    "branches": [branch.name for branch in fields_data["branches"]],
    "environments": [env.name for env in fields_data["environments"]],
    "skill_levels": [level.name for level in fields_data["skill_levels"]],
    "categories": [cat.name for cat in fields_data["categories"]],
    "focus_groups": [group.name for group in fields_data["focus_groups"]],
    "disabilities": [dis.name for dis in fields_data["disabilities"]],
    "equipment": [eq.name for eq in fields_data["equipment"]],
    }
    return cleaned_data