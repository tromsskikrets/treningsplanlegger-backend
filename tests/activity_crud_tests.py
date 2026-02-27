import unittest
import auth
from database import Base, engine, SessionLocal
from schema import ActivityCreate, UploadImage
from crud.activity import (
    activity_search, create_activity, get_all_activities, get_activity_by_id,
    update_activity, delete_activity, add_activity_language, update_activity_language,
    delete_activity_language
)
from crud.image import upload_image
import schema
from utils import populate_test_data
from schema.utils import SearchParamaters


class TestCRUDOperations(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(bind=engine)
        self.db = SessionLocal()
        populate_test_data(self.db)

        activity_data = [
            ActivityCreate(
                language_id=1,
                name="Testøvelse1",
                branches=["Langrenn"],
                environments=["Inne", "Ute"],
                skill_levels=["Nybegynner", "Avansert"],
                categories=["Langrenn", "Alpint"],
                focus_groups=["Barn", "Ungdom"],
                disabilities=["Rullestol", "Blind"],
                equipment=["Staur", "Ski"],
                description="Testøvelse1 beskrivelse",
                adaptations="None",
                tips="Ta med vann",
                videoUrl="http://example.com/video1",
            ),
            ActivityCreate(
                language_id=1,
                name="Testøvelse2",
                branches=["Alpint"],
                environments=["Ute"],
                skill_levels=["Avansert"],
                categories=["Alpint"],
                focus_groups=["Ungdom"],
                disabilities=["Blind"],
                equipment=["Ski"],
                description="Testøvelse2 beskrivelse",
                adaptations="None",
                tips="Ta med vann",
                videoUrl="http://example.com/video2",
            ),
            ActivityCreate(
                language_id=1,
                name="Testøvelse3",
                branches=[],
                environments=[],
                skill_levels=[],
                categories=[],
                focus_groups=[],
                disabilities=[],
                equipment=[],
                description="Testøvelse",
                adaptations="None",
                tips="Ta med vann",
                videoUrl="http://example.com/video",
            )
        ]

        userData = schema.NewUser(
            user_name="testUser",
            email="test@test.com",
            password="test123"
        )
        self.user = auth.create_new_user(userData, self.db)

        for data in activity_data:
            create_activity(self.db, data, self.user)
        newLanguage = ActivityCreate(
            language_id=2,
            name="TestExercise1",
            branches=["Langrenn"],
            environments=["Inne", "Ute"],
            skill_levels=["Nybegynner", "Avansert"],
            categories=["Langrenn", "Alpint"],
            focus_groups=["Barn", "Ungdom"],
            disabilities=["Rullestol", "Blind"],
            equipment=["Staur", "Ski"],
            description="TestExercise1",
            adaptations="None",
            tips="Bring water",
            videoUrl="http://example.com/video1",
        )
        add_activity_language(self.db, 1, self.user.id, newLanguage)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=engine)

    def test_get_all_activities(self):
        total, activities = get_all_activities(self.db, skip=0, limit=2)
        self.assertEqual(total, 3)
        self.assertEqual(len(activities), 2)
        self.assertEqual(activities[0].bodies[0].name, "Testøvelse1")
        self.assertEqual(activities[1].bodies[0].name, "Testøvelse2")

        total, activities = get_all_activities(self.db, skip=2, limit=2)
        self.assertEqual(total, 3)
        self.assertEqual(len(activities), 1)
        self.assertEqual(activities[0].bodies[0].name, "Testøvelse3")

    def test_get_activity_by_id(self):
        activity = get_activity_by_id(self.db, 1)
        self.assertIsNotNone(activity)
        self.assertEqual(activity.bodies[0].name, "Testøvelse1")
        self.assertCountEqual(
            [branch.name for branch in activity.branches], ["Langrenn"])
        self.assertCountEqual(
            [env.name for env in activity.environments], ["Inne", "Ute"])
        self.assertCountEqual([level.name for level in activity.skill_levels], [
                              "Nybegynner", "Avansert"])
        self.assertCountEqual([cateogory.name for cateogory in activity.categories], [
                              "Langrenn", "Alpint"])
        self.assertCountEqual(
            [group.name for group in activity.focus_groups], ["Barn", "Ungdom"])
        self.assertCountEqual([dis.name for dis in activity.disabilities], [
                              "Rullestol", "Blind"])
        self.assertCountEqual(
            [equip.name for equip in activity.equipment], ["Staur", "Ski"])
        self.assertEqual(activity.bodies[0].description, "Testøvelse1 beskrivelse")
        self.assertEqual(activity.bodies[0].adaptations, "None")
        self.assertEqual(activity.bodies[0].tips, "Ta med vann")
        self.assertEqual(activity.videoUrl, "http://example.com/video1")

    def test_add_language_to_activity(self):
        updated_data = ActivityCreate(
            language_id=2,
            name="Updated Language",
            description="Test exercise",
            adaptations="Nothing",
            tips="Drink water",
            branches=[],
            environments=[],
            skill_levels=[],
            categories=[],
            focus_groups=[],
            disabilities=[],
            equipment=[],
            videoUrl="http://example.com/updated_video"
        )

        _ = add_activity_language(
            self.db,
            3,
            self.user.id,
            updated_data
        )

        updated_activity = get_activity_by_id(self.db, 3)
        self.assertEqual(len(updated_activity.bodies), 2)
        self.assertEqual(updated_activity.bodies[0].name, "Testøvelse3")
        self.assertEqual(updated_activity.bodies[1].name, "Updated Language")

        self.assertEqual(updated_activity.bodies[0].description, "Testøvelse")
        self.assertEqual(updated_activity.bodies[1].description, "Test exercise")
        self.assertEqual(updated_activity.bodies[0].adaptations, "None")
        self.assertEqual(updated_activity.bodies[1].adaptations, "Nothing")
        self.assertEqual(updated_activity.bodies[0].tips, "Ta med vann")
        self.assertEqual(updated_activity.bodies[1].tips, "Drink water")

    def test_delete_language_on_activity(self):
        delete_activity_language(self.db, 1, 2, self.user.id)

        activity = get_activity_by_id(self.db, 1)
        self.assertEqual(len(activity.bodies), 1)
        self.assertEqual(activity.bodies[0].name, "Testøvelse1")

    def test_update_activity_language(self):
        updated_data = ActivityCreate(
            language_id=2,
            name="Updated exercise",
            branches=[],
            environments=[],
            skill_levels=[],
            categories=[],
            focus_groups=[],
            disabilities=[],
            equipment=[],
            description="Updated description",
            adaptations="Updated",
            tips="Eat something",
            videoUrl="http://example.com/updated_video"
        )

        updated_activity = update_activity_language(
            self.db,
            1,
            self.user.id,
            updated_data
        )

        self.assertEqual(updated_activity.name, "Updated exercise")
        self.assertEqual(updated_activity.description, "Updated description")
        self.assertEqual(updated_activity.adaptations, "Updated")
        self.assertEqual(updated_activity.tips, "Eat something")

        activity = get_activity_by_id(self.db, updated_activity.activity_id)

        self.assertCountEqual(
            [branch.name for branch in activity.branches],
            ["Langrenn"]
        )
        self.assertCountEqual(
            [env.name for env in activity.environments],
            ["Ute", "Inne"]
        )
        self.assertCountEqual(
            [level.name for level in activity.skill_levels],
            ["Avansert", "Nybegynner"]
        )
        self.assertCountEqual(
            [cateogory.name for cateogory in activity.categories],
            ["Alpint", "Langrenn"]
        )
        self.assertCountEqual(
            [group.name for group in activity.focus_groups],
            ["Barn", "Ungdom"]
        )
        self.assertCountEqual(
            [dis.name for dis in activity.disabilities],
            ["Blind", "Rullestol"]
        )
        self.assertCountEqual(
            [equip.name for equip in activity.equipment],
            ["Ski", "Staur"]
        )
        self.assertEqual(activity.videoUrl,
                         "http://example.com/video1")

    def test_update_activity(self):
        updated_data = ActivityCreate(
            language_id=1,
            name="Oppdatertøvelse",
            branches=["Alpint", "Langrenn"],
            environments=["Ute"],
            skill_levels=["Avansert"],
            categories=["Alpint", "Langrenn"],
            focus_groups=["Barn"],
            disabilities=["Blind"],
            equipment=["Ski"],
            description="Oppdatert beskrivelse",
            adaptations="Ingen",
            tips="Drikk vann",
            videoUrl="http://example.com/updated_video"
        )
        updated_activity = update_activity(
            self.db,
            3,
            self.user.id,
            updated_data
        )
        self.assertCountEqual(
            [branch.name for branch in updated_activity.branches],
            ["Alpint", "Langrenn"]
        )
        self.assertCountEqual(
            [env.name for env in updated_activity.environments],
            ["Ute"]
        )
        self.assertCountEqual(
            [level.name for level in updated_activity.skill_levels],
            ["Avansert"]
        )
        self.assertCountEqual(
            [cateogory.name for cateogory in updated_activity.categories],
            ["Alpint", "Langrenn"]
        )
        self.assertCountEqual(
            [group.name for group in updated_activity.focus_groups],
            ["Barn"]
        )
        self.assertCountEqual(
            [dis.name for dis in updated_activity.disabilities],
            ["Blind"]
        )
        self.assertCountEqual(
            [equip.name for equip in updated_activity.equipment],
            ["Ski"]
        )
        self.assertEqual(updated_activity.videoUrl,
                         "http://example.com/updated_video")

    def test_delete_activity(self):
        deleted_activity = delete_activity(self.db, 1, self.user.id)
        self.assertIsNotNone(deleted_activity)
        self.assertEqual(deleted_activity.id, 1)
        self.assertIsNone(get_activity_by_id(self.db, 1))

    def test_upload_image_to_activity(self):
        image_data = UploadImage(
            name="TestImage",
            image_data=b'TestImageData',
            is_thumbnail=False,
            activity_id=1
        )
        new_image = upload_image(self.db, image_data)
        self.assertEqual(new_image.description, "TestImage")
        self.assertEqual(new_image.image_data, b'TestImageData')
        self.assertEqual(new_image.activity_id, 1)
        self.assertEqual(new_image.is_thumbnail, False)

    def test_search_plaintext(self):
        search_params = SearchParamaters(
            plaintext="Testøvelse1",
            branch=None,
            environment=None,
            skillevel=None,
            categories=None,
            focusGroup=None,
            disabilities=None
        )
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 1)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 1)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")
        self.assertEqual(results[1].bodies[0].name, "Testøvelse2")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")
        self.assertEqual(results[1].bodies[0].name, "Testøvelse2")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 1)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")
        self.assertEqual(results[1].bodies[0].name, "Testøvelse2")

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
        total, results = activity_search(self.db, search_params)
        self.assertEqual(total, 2)
        self.assertEqual(results[0].bodies[0].name, "Testøvelse1")
        self.assertEqual(results[1].bodies[0].name, "Testøvelse2")


if __name__ == '__main__':
    unittest.main()
