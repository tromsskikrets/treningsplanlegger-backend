from typing import Dict, List, Any

def generate_activity_prompt(flattened_content: str, number_of_activities: str, db_fields_and_data: Dict[str, List[Any]]) -> str:
    """
    Generates a ChatGPT prompt to filter and return data based on predefined options.

    :param flattened_content: str, the JSON data to be processed by ChatGPT.
    :return: str, the prompt string.
    """

    branch_opts = ", ".join(db_fields_and_data.get("branches", []))
    environment_opts = ", ".join(db_fields_and_data.get("environments", []))
    skill_level_opts = ", ".join(db_fields_and_data.get("skill_levels", []))
    focus_group_opts = ", ".join(db_fields_and_data.get("focus_groups", []))
    disability_opts = ", ".join(db_fields_and_data.get("disabilities", []))
    equipment_opts = ", ".join(db_fields_and_data.get("equipment", []))
    categories_opts = ", ".join(db_fields_and_data.get("categories", []))
    # Create the prompt string with detailed instructions
    prompt = (
        f"Analyze the following JSON data for activities and extract JSON objects with the specified field names. "
        f"A total of {number_of_activities} activities will be returned, where each activity is treated as a JSON object."
        "Clearly define the start and end of each activity in JSON format."
        "The output language must match the input language from the category options."
        "Do NOT wrap the JSON objects in an array or any other structure. Return them as standalone JSON objects."
        "If fields are empty do not set them as null or none."


        "Ensure all category labels are lowercase, while other data retains its original casing. Return only the JSON object, with no extra formatting, text, or code blocks."
        "- **Branch Options**: " + branch_opts + "\n"
        "- **Environment Options**: " + environment_opts + "\n"
        "- **Skill Level Options**: " + skill_level_opts + "\n"
        "- **Focus Group Options**: " + focus_group_opts + "\n"
        " -**Disability Options**: " + disability_opts + "\n"
        " -**Equipment Options**: " + equipment_opts + "\n"
        " -**Categories Options**: " + categories_opts + "\n"
        
        "### Classification Criteria\n"
        "Use your judgment to the options provided:\n\n"
        
        "- **Name** (`name`): Include the activity's name.\n"
        "- **Description** (`description`): Provide the complete, non-repetitive description of the activity. Ensure that any goal, variations and tips found are included as separate sections within this field, each separated by an empty line**\n"
        "- **Categories**:(`categories`): Set relevant disabilities based on the disability options providedif no matches leave this field as an empty list.\n"
        "- **Environments** (`environments`): Set environments that best align with the specified options, if no matches are found, leave this field as an empty list.\n"
        "- **Branch** (`branches`): Set branches that best align with the specified options, if no matches are found, leave this field as an empty list.\n"
        "- **Disabilities** (`disabilities`): Set relevant disabilities based on the disability options provided, if no matches are found, leave this field as an empty list.\n"
        "- **Focus Groups** (`focus_groups`): Set focus groups that best align with the specified options, if no matches are found, leave this field as an empty list.\n"
        "- **Skill Levels** (`skill_levels`): Set skill levels that best match the skill level options, if no matches are found, leave this field as an empty list.\n"
        "- **Equipment** (`equipment`): Set equipment that best match the equipment options, if no matches are found, leave this field as an empty list.\n\n"
        "- **Video URL** (`videoUrl`): Include if available. If a url is not provided set it as an empty string.\n"
        "- **Images** (`images`): Include all images as provided in a list, if no url is found leave this field as an empty list.\n"




        f"### JSON Data\n{flattened_content}"
    )

    return prompt