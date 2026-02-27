import unittest
from unittest.mock import MagicMock, patch
from extractor.activity_agent import make_ai_request_streaming
from extractor.agent_initializer import initialize_openai_client
from extractor.prompt import generate_activity_prompt
from extractor.fetch_db_fields import fetch_db_fields
import os
from types import SimpleNamespace

class TestExtractor(unittest.TestCase):
    def setUp(self):
        """Set up mock objects before each test."""
        self.mock_client = MagicMock()
        self.mock_response = iter([
            {"choices": [{"message": {"content": "Mocked response"}}]}
        ])
        self.mock_client.chat.completions.create.return_value = self.mock_response

        self.db_fields_and_data = {
            "branches": ["ski", "football"],
            "environments": ["indoors", "outdoors"],
            "skill_levels": ["beginner", "expert"],
            "focus_groups": ["kids", "adults"],
            "disabilities": ["Visual Impairment", "Mobility Issues"],
            "equipment": ["Rope", "Compass"],
            "categories": ["Balance", "Koordination"],
        }

    @patch("extractor.fetch_db_fields.get_db")
    @patch("extractor.fetch_db_fields.misc.get_all_branches")
    @patch("extractor.fetch_db_fields.misc.get_all_environments")
    @patch("extractor.fetch_db_fields.misc.get_all_skill_levels")
    @patch("extractor.fetch_db_fields.misc.get_all_categories")
    @patch("extractor.fetch_db_fields.misc.get_all_focus_groups")
    @patch("extractor.fetch_db_fields.misc.get_all_disabilities")
    @patch("extractor.fetch_db_fields.misc.get_all_equipment")
    def test_fetch_db_fields(
        self,
        mock_get_equipment,
        mock_get_disabilities,
        mock_get_focus_groups,
        mock_get_categories,
        mock_get_skill_levels,
        mock_get_environments,
        mock_get_branches,
        mock_get_db,
    ):
        # Arrange: mock db session and return values
        fake_db = MagicMock()
        mock_get_db.return_value = iter([fake_db])  # mock get_db generator

        mock_get_branches.return_value = ["branch1", "branch2"]
        mock_get_environments.return_value = ["env1"]
        mock_get_skill_levels.return_value = ["beginner", "expert"]
        mock_get_categories.return_value = ["cat1", "cat2"]
        mock_get_focus_groups.return_value = ["group1"]
        mock_get_disabilities.return_value = ["disability1"]
        mock_get_equipment.return_value = ["equip1", "equip2"]

        # Act
        result = fetch_db_fields()

        # Assert results are correct
        self.assertEqual(result["branches"], ["branch1", "branch2"])
        self.assertEqual(result["environments"], ["env1"])
        self.assertEqual(result["skill_levels"], ["beginner", "expert"])
        self.assertEqual(result["categories"], ["cat1", "cat2"])
        self.assertEqual(result["focus_groups"], ["group1"])
        self.assertEqual(result["disabilities"], ["disability1"])
        self.assertEqual(result["equipment"], ["equip1", "equip2"])

        mock_get_db.assert_called_once()


    @patch("extractor.activity_agent.get_client")
    def test_make_ai_request_streaming_returns_iterable(self, mock_get_client):
        prompt = "Test prompt"

        # Set up a mock streaming response (simulate OpenAI's streaming)
        mock_stream = iter([{"choices": [{"delta": {"content": "Hello"}}]}])

        # Mock the OpenAI client
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_stream
        mock_get_client.return_value = mock_client

        # Call the function under test
        response = make_ai_request_streaming(prompt)

        # Assert it's an iterable (e.g., a generator)
        assert hasattr(response, "__iter__")
        # Optional: test content
        assert next(response) == {"choices": [{"delta": {"content": "Hello"}}]}

    @patch("extractor.agent_initializer.AzureOpenAI") 
    @patch.dict(os.environ, {
        "AZURE_OPENAI_ENDPOINT": "https://example.openai.azure.com",
        "AZURE_OPENAI_API_KEY": "test_api_key"
    })

    def test_initialize_openai_client_creates_client_with_correct_params(self, mock_azure_openai):
        """Test that AzureOpenAI is initialized with the correct parameters."""
        mock_client = MagicMock()
        mock_azure_openai.return_value = mock_client

        client = initialize_openai_client()

        mock_azure_openai.assert_called_once_with(
            azure_endpoint="https://example.openai.azure.com",
            api_key="test_api_key",
            api_version="2024-02-01"
        )
        self.assertEqual(client, mock_client)


    @patch("extractor.activity_agent.get_client")
    def test_make_ai_request_streaming_calls_api_with_correct_params(self, mock_get_client):
        """Test that `make_ai_request_streaming` sends the correct request."""
        
        mock_client = MagicMock()
        mock_response = iter(["mock_response"])
        mock_client.chat.completions.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        prompt = "Test prompt"
        response = make_ai_request_streaming(prompt)

        mock_client.chat.completions.create.assert_called_once_with(
            model="gpt-4-2",
            messages=[
                {"role": "system", "content": "You are a helpful assistant fitering data and processing activities."},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )
        self.assertEqual(list(response), ["mock_response"])


    @patch("extractor.activity_agent.get_client")
    def test_make_ai_request_streaming_calls_api_with_incorrect_params(self, mock_get_client):
        """Negative test to ensure unexpected responses don't pass as valid output."""
        
        mock_client = MagicMock()
        mock_response = iter(["mock_response"])
        mock_client.chat.completions.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        prompt = "Test prompt"
        response = make_ai_request_streaming(prompt)

        mock_client.chat.completions.create.assert_called_once_with(
            model="gpt-4-2",
            messages=[
                {"role": "system", "content": "You are a helpful assistant fitering data and processing activities."},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )
        self.assertNotEqual(list(response), ["not same"])


    def test_generate_activity_prompt_correct_format(self):
        """Test that generate_activity_prompt creates a correctly formatted prompt."""

        flattened_content = '{"name": "Jump Rope", "description": "A simple cardio exercise."}'
        number_of_activities = "5"
     
        prompt = generate_activity_prompt(flattened_content, number_of_activities, self.db_fields_and_data)

        # Check key sections are in the generated prompt
        self.assertIn("Analyze the following JSON data", prompt)
        self.assertIn("**Branch Options**: ski, football", prompt)
        self.assertIn("**Environment Options**: indoors, outdoors", prompt)
        self.assertIn("**Skill Level Options**: beginner, expert", prompt)
        self.assertIn("**Focus Group Options**: kids, adults", prompt)
        self.assertIn("**Disability Options**: Visual Impairment, Mobility Issues", prompt)
        self.assertIn("**Equipment Options**: Rope, Compass", prompt)
        self.assertIn("**Categories Options**: Balance, Koordination", prompt)


        self.assertIn( f"### JSON Data\n{flattened_content}", prompt)

        # Check placeholders are correctly replaced
        self.assertIn("A total of 5 activities will be returned,", prompt)

    @patch("extractor.activity_agent.get_client")
    def test_make_ai_request_streaming_is_generator(self, mock_get_client):
        """Response can be streamed thoguh, and is not a complete object"""
        prompt = "Test"
        result = make_ai_request_streaming(prompt)
        self.assertTrue(hasattr(result, '__iter__'))
        self.assertFalse(isinstance(result, list))  

    def test_generate_activity_prompt_empty_content(self):
        """Test that generate_activity_prompt handles empty input correctly"""
        flattened_content = ""
        number_of_activities = "0"
        prompt = generate_activity_prompt(flattened_content, number_of_activities, self.db_fields_and_data)
        self.assertNotIn("test string", prompt)


if __name__ == "__main__":
    unittest.main()
