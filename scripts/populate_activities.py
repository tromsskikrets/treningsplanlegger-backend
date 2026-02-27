import argparse
import json
from tqdm import tqdm
from schema import NewUser, ActivityCreate
from crud.activity import create_activity
from auth import create_new_user
from models import Activity, Image, Branch, Environment, SkillLevel, Category, FocusGroup, Disability, Equipment
from database import get_db
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# Print current working directory and Python path for debugging
print("Current working directory:", os.getcwd())
print("Python path:", sys.path)

VIDEO_URL = "https://www.youtube.com/watch?v=3OeHXf20ns8"


def positive_int(value):
    ivalue = int(value)
    if ivalue <= 0:
        raise argparse.ArgumentTypeError(
            f"Invalid value: {value}. --nusers must be a positive integer greater than 0.")
    return ivalue


def get_or_create(session, model, name):
    instance = session.query(model).filter_by(name=name).first()
    if not instance:
        instance = model(name=name)
        session.add(instance)
        session.commit()
        session.refresh(instance)
    return instance


def ensure_entities_in_db(json_data, session):
    for item in json_data:
        branch_names = item['Meta'].get('Branch', [])
        for name in branch_names:
            get_or_create(session, Branch, name)

        environment_names = item['Meta'].get('Environment', [])
        for name in environment_names:
            get_or_create(session, Environment, name)

        skill_level_names = item['Meta'].get('Skillevel', [])
        for name in skill_level_names:
            get_or_create(session, SkillLevel, name)

        category_names = item['Meta'].get('Keywords', [])
        for name in category_names:
            get_or_create(session, Category, name)

        focus_group_names = item['Meta'].get('FocusGroup', [])
        for name in focus_group_names:
            get_or_create(session, FocusGroup, name)

        disability_names = item['Meta'].get('Disabilities', [])
        for name in disability_names:
            get_or_create(session, Disability, name)

        equipment_names = item.get('Equipment', [])
        for name in equipment_names:
            get_or_create(session, Equipment, name)

    print("Keywords populated")


def populateUsers(nusers: positive_int, db):

    newUsers = []
    for i in tqdm(range(nusers)):
        newUsers.append(
            NewUser(
                user_name=f"testUser_{i}",
                email=f'test{i}@email.com',
                password=f'test{i}'
            )
        )
    users = [create_new_user(newUser, db) for newUser in newUsers]
    print(newUsers[0])
    print("Users populated")
    return users


def addSessions():
    pass


def populate_database(json_data, session, users):
    ensure_entities_in_db(json_data, session)
    for idx, item in tqdm(enumerate(json_data)):
        branch_names = item['Meta'].get('Branch', [])
        environment_names = item['Meta'].get('Environment', [])
        skill_level_names = item['Meta'].get('Skillevel', [])
        category_names = item['Meta'].get('Keywords', [])
        focus_group_names = item['Meta'].get('FocusGroup', [])
        disability_names = item['Meta'].get('Disabilities', [])
        equipment_names = item.get('Equipment', [])

        create_activity(
            session,
            ActivityCreate(
                name=item['Name'],
                user_id=users[idx % len(users)],
                description=item.get('Description', ''),
                adaptations=item.get('Adaptations', ''),
                tips=item.get('Tips', ''),
                videoUrl=VIDEO_URL,
                branch=branch_names,
                environment=environment_names,
                skillevel=skill_level_names,
                categories=category_names,
                focusGroup=focus_group_names,
                equipment=equipment_names,
                disabilities=disability_names
            ),
            user=users[idx % len(users)]
        )
    print("Activity population complete.")


if __name__ == "__main__":
    json_data = []
    parser = argparse.ArgumentParser(
        prog="Populate activities",
        description="Populates the database with activities from a json file"
    )
    parser.add_argument(
        'filename', help="Path to a valid json file with activities")
    parser.add_argument('--nusers', type=positive_int,
                        help="Number of users to create", default=10)
    parser.add_argument(
        '--images_dir', help="Path to the directory containing image files", default=None)

    args = parser.parse_args()
    if not os.path.isfile(args.filename):
        parser.error(f'{args.filename} does not exist')
    if args.images_dir is not None and not os.path.isdir(args.images_dir):
        parser.error(f'{args.images_dir} does not exist or is not a directory')

    with open(args.filename, 'r') as f:
        try:
            json_data = json.load(f)
        except json.JSONDecodeError:
            parser.error(f"{args.filename} is not a valid json file")
    db = next(get_db())
    users = populateUsers(args.nusers, db=db)
    populate_database(json_data, session=db, users=users)
