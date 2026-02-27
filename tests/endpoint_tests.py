import json
from typing import List
import unittest
from fastapi.testclient import TestClient
import auth
from crud.session import create_session
from database import Base, SessionLocal, engine
from crud import activity
from endpoints.utils import create_activity_response
from main import app
import schema
from schema.activity import ActivityGet
from schema.session import SessionCreate
from utils import populate_test_data


class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Override the dependency
        cls.client = TestClient(app)
        cls.db = SessionLocal()

    def setUp(self):
        # Create tables
        Base.metadata.create_all(bind=engine)

        populate_test_data(self.db)

        self.testUser = schema.NewUser(
            user_name="TestUser",
            email="test@test.com",
            password="test123"
        )
        self.user = auth.create_new_user(self.testUser, self.db)
        self.maliciousTestUser = schema.NewUser(
            user_name="Evil",
            email="bad@evil.com",
            password="test123"
        )
        self.malicious_user = auth.create_new_user(self.maliciousTestUser, self.db)

        self.accs: List[schema.Activity] = []
        acc_gets: List[schema.ActivityGet] = []
        for i in range(10):
            # Add test activities to the database
            acc = activity.ActivityCreate(
                language_id=1,
                name=f"Testøvelse_{i}",
                branches=["Langrenn", "Alpint"],
                environments=["Inne", "Ute"],
                skill_levels=["Nybegynner", "Avansert"],
                categories=["Langrenn", "Alpint"],
                focus_groups=["Langrenn", "Alpint"],
                disabilities=["Rullestol", "Blind"],
                equipment=["Staur", "Ski"],
                goal="Spenst",
                description="Testøvelse",
                adaptations="None",
                tips="Ta med vann"
            )
            acc = create_activity_response(self.db, activity.create_activity(self.db, acc, self.user), 1)
            if i < 5:
                # Add a second language to the activity
                activity_body_data = schema.ActivityBody(
                language_id=2,
                name=f"Test Exercise_{i}",
                description="Test exercise",
                adaptations="None", 
                    tips="Bring water"
                )
                activity.add_activity_language(self.db, acc.id, self.user.id, activity_body_data)
            self.accs.append(acc)
            acc_gets.append(ActivityGet(id=acc.id))

        session_data = SessionCreate(
            language_id=1,
            title="Testøvelse Sesjon",
            description="Hellowrld",
            branches=["Langrenn"],
            categories=["Sport"],
            sections=1,
            section_titles=["Seksjon 1"],
            selected_activities=[[acc_gets[0], acc_gets[1], acc_gets[2],]]
        )
        self.session1: schema.Session = create_session(self.db, session_data, self.user)

        session_data2 = SessionCreate(
            language_id=1,
            title="Testøvelse Sesjon 2",
            description="Hellowrld",
            branches=["Alpint"],
            categories=["Sport"],
            sections=1,
            section_titles=["Seksjon 1"],
            selected_activities=[[acc_gets[3], acc_gets[4], acc_gets[5],]]
        )
        self.session2: schema.Session = create_session(self.db, session_data2, self.user)

    def tearDown(self) -> None:
        self.db.rollback()
        self.db.close()
        Base.metadata.drop_all(bind=engine)

    @classmethod
    def tearDownClass(cls):
        # This is run once for the entire class after all tests
        cls.db.rollback()  # Roll back any changes made to the database
        cls.db.close()     # Close the database session
        Base.metadata.drop_all(bind=engine)

    def test_login(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200)

    def test_login_wrong_password(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "wrongPassword"})
        self.assertEqual(response.status_code, 401)

    def test_new_user(self):
        new_user = {
            "user_name": "testuser2",
            "email": "string",
            "password": "testpassword"
        }
        response = self.client.post("/api/auth/new", json=new_user)
        self.assertEqual(response.status_code, 200)
        response = self.client.post(
            "/api/token", data={"username": "testuser2", "password": "testpassword"})
        self.assertEqual(response.status_code, 200)

    def test_get_current_user(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        response = self.client.get("/api/auth/current", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user_name"], self.testUser.user_name)

    def test_create_session(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        session_data = {
            "language_id": 1,
            "title": "Test Session",
            "description": "Hello world",
            "branches": ["Langrenn"],
            "categories": [
                "Alpint"
            ],
            "sections": 0,
            "section_titles": [
                "string"
            ],
            "selected_activities": [
                [
                    {
                        "id": 1
                    },
                    {
                        "id": 2
                    }
                ]
            ]
        }
        response = self.client.post(
            "/api/sessions", json=session_data, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Test Session")
        self.assertEqual(response.json()["branches"], [
                         {'id': 1, 'name': 'Langrenn'}])
        self.assertEqual(response.json()["categories"], [
                         {'id': 2, 'name': 'Alpint'}])

    def test_create_session_without_user(self):
        session_data = {
            "title": "Test Session",
            "description": "Hello world",
            "branches": ["Langrenn"],
            "categories": [
                "Alpint"
            ],
            "sections": 0,
            "section_titles": [
                "string"
            ],
            "selected_activities": [
                [
                    {
                        "id": 1
                    },
                    {
                        "id": 2
                    }
                ]
            ]
        }
        response = self.client.post("/api/sessions", json=session_data)
        self.assertEqual(response.status_code, 401)

    def test_read_session(self):
        response = self.client.get("/api/sessions/1/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Testøvelse Sesjon")
        self.assertEqual(response.json()["original_language_id"], 1)

    def test_read_sessions(self):
        response = self.client.get("/api/sessions")
        self.assertEqual(response.status_code, 200)

    def test_get_session_bodies(self):
        response = self.client.get(
            "/api/sessions/bodies",
            params={"language_id": 1, "session_ids": [self.session1.id, self.session2.id]}
        )
        self.assertEqual(response.status_code, 200, f"Error when fetching activity bodies, got {response.text}")
        res : List[schema.Session] = [schema.Session(**session) for session in response.json()]
        self.assertEqual(2, len(res), "Should get 2 sessions")
        self.assertEqual(res[0].title, "Testøvelse Sesjon")
        self.assertEqual(res[1].title, "Testøvelse Sesjon 2")


    def test_delete_session_without_user(self):
        response = self.client.delete("/api/sessions/1")
        self.assertEqual(response.status_code, 401)

    def test_delete_session_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete("/api/sessions/1", headers=headers)
        self.assertEqual(response.status_code, 403)

    def test_delete_session(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete("/api/sessions/1", headers=headers)
        self.assertEqual(response.status_code, 200)
        # Make sure no activties where deleted
        
        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[0].name)

        response = self.client.get(
            f"/api/activities/{self.accs[1].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[1].name)

        response = self.client.get(
            f"/api/activities/{self.accs[2].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[2].name)

    def test_update_session_without_user(self):
        update_session = {
            "title": "Updated",
            "description": "Updated",
            "branches": ["Ski"],
            "categories": ["Updated"],
            "sections": 2,
            "section_ids": [self.session1.sections[0].id],
            "section_titles": ["Updated", "Updated2"],
            "selected_activities": [
                [acc.id for acc in self.accs[7:]],
                [acc.id for acc in self.accs[4:6]],
            ],
        }

        response = self.client.put(
            f"/api/sessions/{self.session1.id}",
            json=json.dumps(update_session),
        )
        self.assertEqual(response.status_code, 401, "Unexpected status code when trying to update session without user")

    def test_update_session_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        update_session = {
            "branches": ["Alpint"],
            "categories": ["Updated"],
        }

        response = self.client.put(
            f"/api/sessions/{self.session1.id}",
            json=update_session,
            headers=headers
        )
        self.assertEqual(response.status_code, 403, f"Unexpected statuscode when updating session with wrong user, got {response.text}")

        self.assertCountEqual(
            [branch.name for branch in self.session1.branches],
            ["Langrenn"],
            "Branches changed"
        )
        self.assertCountEqual(
            [category.name for category in self.session1.categories],
            ["Sport"],
            "Categories changed"
        )

    def test_update_session(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        update_session = {
            "branches": ["Alpint"],
            "categories": ["Langrenn"],
        }

        response = self.client.put(
            f"/api/sessions/{self.session1.id}",
            json=update_session,
            headers=headers
        )
        self.assertEqual(response.status_code, 200, f"Could not update session, got {response.text}")

        self.db.refresh(self.session1)
        self.assertCountEqual(
            [branch.name for branch in self.session1.branches],
            ["Alpint"],
            "Branches did not update"
        )
        self.assertCountEqual(
            [category.name for category in self.session1.categories],
            ["Langrenn"],
            "Categories did not update"
        )

    def test_delete_section_without_user(self):
        response = self.client.delete("/api/sessions/section/1")
        self.assertEqual(response.status_code, 401)
    
    def test_delete_section_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete(f"/api/sessions/section/{self.session1.sections[0].id}", headers=headers)
        self.assertEqual(response.status_code, 403)

        response = self.client.get("/api/sessions/1/1")
        self.assertEqual(response.status_code, 200, "Trying do delete section with other user resulted in error when fetching session")
        session = schema.Session(**response.json())
        self.assertEqual(len(session.sections), len(self.session1.sections), "Unexpected number of sections after trying delete with wrong user")
    
    def test_delete_section(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete("/api/sessions/section/1", headers=headers)
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/api/sessions/1/1")
        self.assertEqual(response.status_code, 200, "Deleting section with resulted in error when fetching session")
        session = schema.Session(**response.json())
        self.assertEqual(len(session.sections), 0, "Unexpected number of sections after section delete")

        # Check that no activity where deleted when the section was deleted
        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[0].name)

        response = self.client.get(
            f"/api/activities/{self.accs[1].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[1].name)

        response = self.client.get(
            f"/api/activities/{self.accs[2].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity: schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, self.accs[2].name)
    
    def test_get_all_activities(self):
        limit = 2
        skip = 2
        response = self.client.get(
            f"/api/activities?limit={limit}&skip={skip}")
        self.assertEqual(response.status_code, 200)
        res = schema.ActivityPage(**response.json())
        self.assertEqual(2, len(res.activities),
                         f"Should get {2} acitivities but got {res.total}")
        self.assertEqual(res.activities[0].original_language_id, 1)
        
    def test_get_activity_bodies(self):
        response = self.client.get(
            "/api/activities/bodies",
            params={"language_id": 2, "activity_ids": [self.accs[0].id, self.accs[1].id, self.accs[6].id]}
        )
        self.assertEqual(response.status_code, 200, f"Error when fetching activity bodies, got {response.text}")
        res : List[schema.Activity] = [schema.Activity(**activity) for activity in response.json()]
        self.assertEqual(2, len(res), "Should get 2 activities")
        self.assertEqual(res[0].name, "Test Exercise_0")
        self.assertEqual(res[1].name, "Test Exercise_1")

    def test_create_activity(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        activity_data = {
            "language_id": 1,
            "name": "Test Activity",
            "branches": [
                "string"
            ],
            "environments": [
                "string"
            ],
            "skill_levels": [
                "string"
            ],
            "categories": [
                "string"
            ],
            "focus_groups": [
                "string"
            ],
            "disabilities": [
                "string"
            ],
            "equipment": [
                "string"
            ],
            "goal": "string",
            "description": "string",
            "adaptations": "string",
            "tips": "string"
        }
        response = self.client.post(
            "/api/activities", json=activity_data, headers=headers)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Test Activity")

    def test_create_activity_without_user(self):
        activity_data = {
            "name": "Test Activity",
            "branch": [
                "string"
            ],
            "environment": [
                "string"
            ],
            "skillevel": [
                "string"
            ],
            "categories": [
                "string"
            ],
            "focusGroup": [
                "string"
            ],
            "disabilities": [
                "string"
            ],
            "equipment": [
                "string"
            ],
            "goal": "string",
            "description": "string",
            "adaptations": "string",
            "tips": "string"
        }
        response = self.client.post("/api/activities", json=activity_data)
        self.assertEqual(response.status_code, 401)

    def test_search_session(self):
        search_params = {
            "plaintext": "Testøvelse Sesjon 2",
            "branch": None,
            "environment": None,
            "skillevel": None,
            "categories": None,
            "focusGroup": None,
            "disabilities": None
        }

        response = self.client.post(
            "/api/sessions/search",
            json=search_params,
            params={"skip": 0, "limit": 10}
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(len(data["sessions"]), 1)

        response = self.client.get(f"/api/sessions/{data['sessions'][0]['id']}/1")
        self.assertEqual(data["sessions"][0]["branches"][0]["name"], "Alpint")
        #Fetch full session with body to check title and branch
        session = schema.Session(**response.json())
        self.assertEqual(session.title, "Testøvelse Sesjon 2")
        self.assertEqual(session.branches[0].name, "Alpint")

    def test_delete_activity_without_user(self):
        response = self.client.delete(f"/api/activities/{self.accs[0].id}")
        self.assertEqual(response.status_code, 401)
        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, 'Testøvelse_0')

    def test_delete_activity_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete(f"/api/activities/{self.accs[0].id}", headers=headers)
        self.assertEqual(response.status_code, 403)
        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, 'Testøvelse_0')

    def test_delete_activity(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete(f"/api/activities/{self.accs[0].id}", headers=headers)
        self.assertEqual(response.status_code, 200)

        # Check that deleting activity did not delete session or section
        response = self.client.get("/api/sessions/1/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["sections"]), 1, "Section missing after deleting activity")
        self.assertEqual(len(response.json()["sections"][0]["activities"]), 2, "Unexpected amount of activity after activity delete")

    def test_update_activity_without_user(self):
        activity_data = {
            "name": "Updated Activity!",
            "branches": [
                "string"
            ],
            "environments": [
                "Inne"
            ],
            "skill_levels": [
                "Nybegynner"
            ],
            "categories": [
                "Langrenn"
            ],
            "focus_groups": [
                "Langrenn"
            ],
            "disabilities": [
                "Rullestol"
            ],
            "equipment": [
                "Staur"
            ],
            "goal": "Updated",
            "description": "Updated",
            "adaptations": "Updated",
            "tips": "Updated",
            "videoUrl":"http://updated.com/video2"
        }
        response = self.client.put(
            f"/api/activities/{self.accs[0].id}", json=activity_data)
        
        self.assertEqual(response.status_code, 401)

        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity : schema.Activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, 'Testøvelse_0')

    def test_update_activity_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        activity_data = {
            "language_id": 1,
            "name": "Updated Activity!",
            "branches": [
                "string"
            ],
            "environments": [
                "Inne"
            ],
            "skill_levels": [
                "Nybegynner"
            ],
            "categories": [
                "Langrenn"
            ],
            "focus_groups": [
                "Langrenn"
            ],
            "disabilities": [
                "Rullestol"
            ],
            "equipment": [
                "Staur"
            ],
            "goal": "Updated",
            "description": "Updated",
            "adaptations": "Updated",
            "tips": "Updated",
            "videoUrl":"http://updated.com/video2"
        }
        response = self.client.put(
            f"/api/activities/{self.accs[0].id}", json=activity_data, headers=headers)
        
        self.assertEqual(response.status_code, 403)

        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")
        
        self.assertEqual(response.status_code, 200)
        activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, 'Testøvelse_0')
        
    def test_update_activity(self):
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        activity_data = {
            "language_id": 1,
            "name": "Updated Activity!",
            "branches": [
                "Langrenn"
            ],
            "environments": [
                "Inne"
            ],
            "skill_levels": [
                "Nybegynner"
            ],
            "categories": [
                "Langrenn"
            ],
            "focus_groups": [
                "Barn"
            ],
            "disabilities": [
                "Rullestol"
            ],
            "equipment": [
                "Staur"
            ],
            "goal": "Updated",
            "description": "Updated",
            "adaptations": "Updated",
            "tips": "Updated",
            "videoUrl": "http://updated.com/video2"
        }
        response = self.client.put(
            f"/api/activities/{self.accs[0].id}", json=activity_data, headers=headers)
        
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/api/activities/{self.accs[0].id}/1")

        self.assertEqual(response.status_code, 200)
        activity : schema.Activity = schema.Activity(**response.json())
        self.assertCountEqual(
            [branch.name for branch in activity.branches], 
            ["Langrenn"],
            "Branch did not update"
            )
        self.assertCountEqual(
            [env.name for env in activity.environments], 
            ["Inne"],
            "Environments did not updte"
            )
        self.assertCountEqual(
            [level.name for level in activity.skill_levels], 
            ["Nybegynner"],
            "Skill levels did not update"
            )
        self.assertCountEqual(
            [cateogory.name for cateogory in activity.categories],
            ["Langrenn"],
            "Categories did not update"
            )
        self.assertCountEqual(
            [group.name for group in activity.focus_groups],
            ["Barn"],
            "Focus groups did not update"
            )
        self.assertCountEqual(
            [dis.name for dis in activity.disabilities], 
            ["Rullestol"],
            ["Disabilities did not update"]
            )
        self.assertCountEqual(
            [equip.name for equip in activity.equipment],
            ["Staur"],
            "Equipment did not update"
            )
        self.assertEqual(activity.videoUrl, "http://updated.com/video2")
        
    def test_search_activities(self):
        search_params = {
            "plaintext": None,
            "branch": ["Langrenn"],
            "environment": None,
            "skillevel": None,
            "categories": None,
            "focusGroup": None,
            "disabilities": None
        }

        response = self.client.post(
            "/api/activities/search",
            json=search_params,
            params={"skip": 0, "limit": 5}
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total"], 10)
        self.assertEqual(len(data["activities"]), 5)

    def test_empty_search_activities(self):
        search_params = {
        }

        response = self.client.post(
            "/api/activities/search",
            json=search_params,
            params={"skip": 0, "limit": 20}
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total"], 10)
        self.assertEqual(len(data["activities"]), 10)

    def test_empty_search_session(self):
        search_params = {}

        response = self.client.post(
            "/api/sessions/search",
            json=search_params,
            params={"skip": 0, "limit": 10}
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total"], 2)
        self.assertEqual(len(data["sessions"]), 2)

    def test_read_branches(self):
        response = self.client.get("/api/branches/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Langrenn"},
            {"id": 2, "name": "Alpint"},
        ]
        )

    def test_read_environments(self):
        response = self.client.get("/api/environments/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Inne"},
            {"id": 2, "name": "Ute"},
        ]
        )

    def test_read_skill_levels(self):
        response = self.client.get("/api/skill_levels/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Nybegynner"},
            {"id": 2, "name": "Avansert"},
        ]
        )

    def test_read_categories(self):
        response = self.client.get("/api/categories/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Langrenn"},
            {"id": 2, "name": "Alpint"},
            {"id": 3, "name": "Sport"},
        ]
        )

    def test_read_focus_groups(self):
        response = self.client.get("/api/focus_groups/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Barn"},
            {"id": 2, "name": "Ungdom"},
            {"id": 3, "name": "Langrenn"},
            {"id": 4, "name": "Alpint"},

        ]
        )

    def test_read_disabilities(self):
        response = self.client.get("/api/disabilities/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Rullestol"},
            {"id": 2, "name": "Blind"},
        ]
        )

    def test_read_equipment(self):
        response = self.client.get("/api/equipment/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(),
                         [
            {"id": 1, "name": "Staur"},
            {"id": 2, "name": "Ski"},
        ]
        )

        
    def test_create_activity_body(self):
        # Test creating a new activity body translation
        activity_body_data: schema.ActivityBody = {
            "language_id": 3,
            "name": "Die neue Testübung",
            "description": "Neue Beschreibung",
            "adaptations": "Neue Anpassungen",
            "tips": "Neue Tipps"
        }

        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.post(
            "/api/activities/1/body", 
            json=activity_body_data,
            headers=headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Die neue Testübung")
        self.assertEqual(response.json()["description"], "Neue Beschreibung")
        self.assertEqual(response.json()["adaptations"], "Neue Anpassungen")
        self.assertEqual(response.json()["tips"], "Neue Tipps")


    def test_update_activity_body(self):
        # Test updating an activity body
        activity_body_data = {
            "language_id": 2,
            "name": "Updated Activity",
            "description": "Updated description",
            "adaptations": "Updated adaptations",
            "tips": "Updated tips"
        }

        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.put(
            "/api/activities/1/body",
            json=activity_body_data,
            headers=headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Updated Activity")
        self.assertEqual(response.json()["description"], "Updated description")
        self.assertEqual(response.json()["adaptations"], "Updated adaptations")
        self.assertEqual(response.json()["tips"], "Updated tips")

    def test_update_activity_body_with_wrong_user(self):
        activity_body_data = {
            "language_id": 2,
            "name": "Updated Activity",
            "description": "Updated description",
            "adaptations": "Updated adaptations",
            "tips": "Updated tips"
        }

        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.put(
            "/api/activities/1/body",
            json=activity_body_data,
            headers=headers
        )
        self.assertEqual(response.status_code, 403)

        response = self.client.get("/api/activities/1/2")
        self.assertEqual(response.status_code, 200)
        activity = schema.Activity(**response.json())
        self.assertEqual(activity.name, "Test Exercise_0", "Name updated when it should not have been")
        self.assertEqual(activity.description, "Test exercise", "Description updated when it should not have been")
        self.assertEqual(activity.adaptations, "None", "Adaptations updated when it should not have been")
        self.assertEqual(activity.tips, "Bring water", "Tips updated when it should not have been")

    def test_delete_activity_body(self):
        # Test deleting an activity body translation
        response = self.client.post(
            "/api/token", data={"username": "TestUser", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete(
            "/api/activities/1/body/2",
            headers=headers
        )
        self.assertEqual(response.status_code, 200)

        # Verify the translation was deleted by trying to fetch it
        response = self.client.get("/api/activities/1/2")
        self.assertEqual(response.status_code, 404)

    def test_delete_activity_body_with_wrong_user(self):
        response = self.client.post(
            "/api/token", data={"username": "Evil", "password": "test123"})
        self.assertEqual(response.status_code, 200, "Could not log in")
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = self.client.delete("/api/activities/1/body/2", headers=headers)
        self.assertEqual(response.status_code, 403) 

    def test_delete_activity_body_without_user(self):
        response = self.client.delete("/api/activities/1/body/2")
        self.assertEqual(response.status_code, 401) 

    def test_get_languages(self):
        response = self.client.get("/api/languages/")
        self.assertEqual(response.status_code, 200)
        languages = response.json()
        self.assertEqual(len(languages), 2)  # Assuming populate_test_data adds 2 languages
        self.assertEqual(languages[0]["name"], "nb")
        self.assertEqual(languages[1]["name"], "en")

    def test_create_language(self):
        language_data = {"name": "es"}
        response = self.client.post("/api/languages/", json=language_data)
        
        self.assertEqual(response.status_code, 200)
        created_language = response.json()
        self.assertEqual(created_language["name"], "es")
        
        # Verify it was actually added
        response = self.client.get("/api/languages/")
        languages = response.json()
        self.assertEqual(len(languages), 3)
        self.assertTrue(any(lang["name"] == "es" for lang in languages))

    def test_create_duplicate_language(self):
        language_data = {"name": "nb"}  # Already exists from populate_test_data
        response = self.client.post("/api/languages/", json=language_data)
        self.assertEqual(response.status_code, 409)

if __name__ == "__main__":
    unittest.main()
