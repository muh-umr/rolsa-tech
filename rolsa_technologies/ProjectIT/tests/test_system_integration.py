import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import unittest

from unittest.mock import patch
from user_service import register_user
from database import get_all_users

class TestSystemIntegration(unittest.TestCase):
    @patch('user_service.send_welcome_email')
    def test_register_user_and_send_email(self, mock_send_email):
        #arrange
        user_data = {"name":"Alice", "email":"alice2@gmail.com"}
        mock_send_email.return_value= True

        #Act
        result=register_user(user_data)

        #assert
        self.assertEqual(result['name'], "Alice")
        self.assertIn(user_data, get_all_users())
        mock_send_email.assert_called_once_with("alice2@gmail.com")

if __name__=="__main__":
    unittest.main()