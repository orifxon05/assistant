import unittest

from privacy import (
    is_personal_information_request,
    is_phone_number_request,
    phone_share_permission_status,
)


class PrivacyTests(unittest.TestCase):
    def test_detects_common_uzbek_phone_requests(self):
        self.assertTrue(is_phone_number_request("Raqamingni ber"))
        self.assertTrue(is_phone_number_request("telefon nomering qanaqa?"))
        self.assertFalse(is_phone_number_request("Telefonim buzilib qoldi"))

    def test_detects_other_personal_information_requests(self):
        self.assertTrue(is_personal_information_request("Uy manziling qayerda?"))
        self.assertTrue(is_personal_information_request("What is your address?"))
        self.assertFalse(is_personal_information_request("Uyga bugun borasanmi?"))
        self.assertFalse(is_personal_information_request("Qayerda yaxshi ovqat bor?"))
        self.assertTrue(is_personal_information_request("Sen qayerdasan?"))
        self.assertTrue(is_personal_information_request("Orifxon qayerda?", "Orifxon"))

    def test_phone_permission_matches_only_the_named_user(self):
        status = {
            "phone_share_once": {
                "owner_id": "owner",
                "user_id": "12345",
                "expires_at": 500,
            }
        }

        self.assertEqual(phone_share_permission_status(status, 12345, 400, "owner"), (True, False))
        self.assertEqual(phone_share_permission_status(status, 54321, 400, "owner"), (False, False))

    def test_expired_phone_permission_is_removed(self):
        status = {
            "phone_share_once": {
                "owner_id": "owner",
                "user_id": "12345",
                "expires_at": 500,
            }
        }

        self.assertEqual(phone_share_permission_status(status, 12345, 500, "owner"), (False, True))
        self.assertNotIn("phone_share_once", status)

    def test_permission_from_different_owner_is_removed(self):
        status = {
            "phone_share_once": {
                "owner_id": "other-owner",
                "user_id": "12345",
                "expires_at": 500,
            }
        }

        self.assertEqual(phone_share_permission_status(status, 12345, 400, "owner"), (False, True))
        self.assertNotIn("phone_share_once", status)


if __name__ == "__main__":
    unittest.main()
