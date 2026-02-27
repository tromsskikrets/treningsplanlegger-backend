
from models.misc import Branch, Disability, Environment, Equipment, FocusGroup, Category, SkillLevel, Language


def populate_test_data(db):
    languages = ["nb", "en"]
    branches = ["Langrenn", "Alpint"]
    environments = ["Inne", "Ute"]
    skill_levels = ["Nybegynner", "Avansert"]
    focus_groups = ["Barn", "Ungdom"]
    categories = ["Langrenn", "Alpint"]
    disabilities = ["Rullestol", "Blind"]
    equipment_list = ["Staur", "Ski"]

    for name in branches:
        branch = Branch(name=name)
        db.add(branch)

    for name in environments:
        environment = Environment(name=name)
        db.add(environment)

    for name in categories:
        category = Category(name=name)
        db.add(category)

    for name in skill_levels:
        skill_level = SkillLevel(name=name)
        db.add(skill_level)

    for name in focus_groups:
        focus_group = FocusGroup(name=name)
        db.add(focus_group)

    for name in disabilities:
        disability = Disability(name=name)
        db.add(disability)

    for name in equipment_list:
        equipment = Equipment(name=name)
        db.add(equipment)
    
    for name in languages:
        language = Language(name=name)
        db.add(language)

    db.commit()
