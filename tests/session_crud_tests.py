# tests/test_session_crud_operations.py
import unittest
import auth
from database import Base, engine, SessionLocal
from schema import SessionCreate, SessionUpdate, ActivityCreate, ActivityGet
from crud.session import create_session, fetch_session, get_sessions, session_search, update_session, delete_session
from crud.activity import create_activity
import schema
from schema.utils import SearchParamaters
from utils import populate_test_data


class TestSessionCRUDOperations(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(bind=engine)
        self.db = SessionLocal()
        populate_test_data(self.db)

        # Create an example activity for the session
        activity_data = ActivityCreate(
            language_id=1,
            name="Testøvelse",
            branches=["Langrenn", "Alpint"],
            environments=["Inne", "Ute"],
            skill_levels=["Nybegynner", "Avansert"],
            categories=["Langrenn"],
            focus_groups=["Langrenn", "Alpint", "Ungdom"],
            disabilities=["Rullestol", "Blind"],
            equipment=["Staur", "Ski"],
            goal="Spenst",
            description="Testøvelse",
            adaptations="None",
            tips="Ta med vann"
        )

        userData = schema.NewUser(
            user_name="testUser",
            email="test@test.com",
            password="test123"
        )
        self.user = auth.create_new_user(userData, self.db)

        activity = create_activity(self.db, activity_data, self.user)
        self.activity = ActivityGet(id=activity.id)

        session_data = SessionCreate(
            language_id=1,
            title="Testøvelse Sesjon",
            description="Hellowrld",
            branches=["Langrenn"],
            categories=["Sport"],
            sections=1,
            section_titles=["Seksjon 1"],
            selected_activities=[[self.activity]]
        )
        self.session1 = create_session(self.db, session_data, self.user)

        session_data2 = SessionCreate(
            language_id=1,
            title="Testøvelse Sesjon 2",
            branches=["Alpint"],
            description="Hellowrld",
            categories=["Sport"],
            sections=1,
            section_titles=["Seksjon 1"],
            selected_activities=[[self.activity]]
        )
        self.session2 = create_session(self.db, session_data2, self.user)

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=engine)

    def test_create_session(self):
        session_data = SessionCreate(
            language_id=1,
            title="Testøvelse Sesjon",
            description="Hellowrld",
            branches=["Langrenn"],
            categories=["Sport"],
            sections=1,
            section_titles=["Seksjon 1"],
            selected_activities=[[self.activity]]
        )
        new_session = create_session(self.db, session_data, self.user)

        self.assertEqual(new_session.bodies[0].title, "Testøvelse Sesjon")
        self.assertCountEqual(
            [branch.name for branch in new_session.branches], ["Langrenn"])
        self.assertCountEqual(
            [category.name for category in new_session.categories], ["Sport"])
        self.assertEqual(new_session.sections_count, 1)
        self.assertEqual(len(new_session.sections), 1)
        self.assertEqual(new_session.sections[0].bodies[0].title, "Seksjon 1")
        self.assertEqual(len(new_session.sections[0].activities), 1)
        self.assertEqual(
            new_session.sections[0].activities[0].bodies[0].name, "Testøvelse")

    def test_get_session(self):
        fetched_session = fetch_session(self.db, self.session1.id)
        self.assertIsNotNone(fetched_session)
        self.assertEqual(fetched_session.bodies[0].title, "Testøvelse Sesjon")
        self.assertCountEqual(
            [branch.name for branch in fetched_session.branches], ["Langrenn"])
        self.assertCountEqual(
            [category.name for category in fetched_session.categories], ["Sport"])
        self.assertEqual(fetched_session.sections_count, 1)
        self.assertEqual(len(fetched_session.sections), 1)
        self.assertEqual(fetched_session.sections[0].bodies[0].title, "Seksjon 1")
        self.assertEqual(len(fetched_session.sections[0].activities), 1)
        self.assertEqual(
            fetched_session.sections[0].activities[0].bodies[0].name, "Testøvelse")

    def test_get_sessions(self):
        sessions = get_sessions(self.db)
        self.assertEqual(len(sessions), 2)

    def test_update_session(self):
        update_data = SessionUpdate(
            branches=["Alpint"],
            categories=["Alpint"],
        )
        updated_session = update_session(
            self.db, self.session1.id, update_data, self.user.id)

        self.assertCountEqual(
            [branch.name for branch in updated_session.branches], ["Alpint"])
        self.assertCountEqual(
            [category.name for category in updated_session.categories], ["Alpint"])
        self.assertEqual(updated_session.sections_count, 1)
        self.assertEqual(len(updated_session.sections), 1)

    def test_delete_session(self):
        deleted_session = delete_session(
            self.db,
            self.session1.id,
            self.user.id)
        self.assertIsNotNone(deleted_session)
        self.assertEqual(deleted_session.id, self.session1.id)
        self.assertIsNone(fetch_session(self.db, self.session1.id))

    def test_search_plaintext(self):
        search_params = SearchParamaters(
            plaintext="Testøvelse Sesjon 2",
            branch=None,
            environment=None,
            skillevel=None,
            categories=None,
            focusGroup=None,
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 1)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon 2")

    def test_search_branch(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=["Langrenn"],
            environment=None,
            skillevel=None,
            categories=None,
            focusGroup=None,
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 1)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")

    def test_search_environment(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=None,
            environment=["Ute"],
            skillevel=None,
            categories=None,
            focusGroup=None,
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")
        self.assertEqual(results[1].bodies[0].title, "Testøvelse Sesjon 2")

    def test_search_skillevel(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=None,
            environment=None,
            skillevel=["Avansert"],
            categories=None,
            focusGroup=None,
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")
        self.assertEqual(results[1].bodies[0].title, "Testøvelse Sesjon 2")

    def test_search_categories(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=None,
            environment=None,
            skillevel=None,
            categories=["Langrenn"],
            focusGroup=None,
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")
        self.assertEqual(results[1].bodies[0].title, "Testøvelse Sesjon 2")

    def test_search_focusGroup(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=None,
            environment=None,
            skillevel=None,
            categories=None,
            focusGroup=["Ungdom"],
            disabilities=None
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")
        self.assertEqual(results[1].bodies[0].title, "Testøvelse Sesjon 2")

    def test_search_disabilities(self):
        search_params = SearchParamaters(
            plaintext="",
            branch=None,
            environment=None,
            skillevel=None,
            categories=None,
            focusGroup=None,
            disabilities=["Blind"]
        )
        total, results = session_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].title, "Testøvelse Sesjon")
        self.assertEqual(results[1].bodies[0].title, "Testøvelse Sesjon 2")


if __name__ == '__main__':
    unittest.main()
