"""Unit tests for User Profile and Setup Wizard module."""

from pathlib import Path
import unittest

from app.config.user_profile import UserProfile, load_user_profile, save_user_profile


class TestUserProfile(unittest.TestCase):
    """Test suite for single-user profile configuration."""

    def test_user_profile_defaults(self):
        """Verify preconfigured single-user defaults."""
        profile = UserProfile()
        self.assertEqual(profile.primary_role, "DevOps Engineer")
        self.assertIn("Senior DevOps Engineer", profile.secondary_roles)
        self.assertIn("Cloud Engineer", profile.secondary_roles)
        self.assertEqual(profile.preferred_experience, "8+ Years")
        self.assertIn("Remote", profile.preferred_locations)
        self.assertIn("Bangalore", profile.preferred_locations)
        self.assertEqual(profile.employment_type, "Full Time")
        self.assertEqual(profile.ollama_host, "http://localhost:11434")
        self.assertEqual(profile.ollama_model, "qwen2.5:3b")

    def test_save_and_load_profile(self):
        """Test profile serialization and loading."""
        profile = UserProfile(
            full_name="Jane DevOps",
            email="jane@devops.org",
            first_run_completed=True,
        )
        save_user_profile(profile)
        loaded = load_user_profile()
        self.assertEqual(loaded.full_name, "Jane DevOps")
        self.assertEqual(loaded.email, "jane@devops.org")
        self.assertTrue(loaded.first_run_completed)


if __name__ == "__main__":
    unittest.main()
