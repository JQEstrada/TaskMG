import os
import json
from datetime import datetime
from core.dal import create_entity_if_not_exists, get_file_data

class User:

    __SESSION_FILE_PATH = "./data/session.json"
    __USERS_FILE_PATH = "./data/users.json"

    def __init__(self, id: 0, name, login_time: None):
        self._id = id
        self._name = name
        self._login_time = login_time

    @property
    def id(self):
        return self._id

    @property
    def name(self):
        return self._name

    @property
    def login_time(self):
        return self._login_time

    @classmethod
    def get_session_user(cls):

        os.makedirs("data", exist_ok=True)
        if not os.path.exists(cls.__SESSION_FILE_PATH):
            open(cls.__SESSION_FILE_PATH, "w").close()

        with open(cls.__SESSION_FILE_PATH, "r+") as s:
            data = s.read()
            user = None
            if data:
                session_data = json.loads(data)
                user = User(session_data["id"], session_data["user"], session_data["user"])
            return user

    @classmethod
    def logout(cls):

        os.makedirs("data", exist_ok=True)

        with open(cls.__SESSION_FILE_PATH, "w") as s:
            pass

    @classmethod
    def login(cls, username):

        os.makedirs("data", exist_ok=True)
        user = cls.get_session_user()
        if user:
            raise UserAlreadyLoggedError("There is a currently logged in user")

        user = cls.__get_user(cls, username)
        if not user:
            create_entity_if_not_exists(get_file_data(cls.__USERS_FILE_PATH), {"username": username}, cls.__USERS_FILE_PATH, 0, "username")
            user = cls.__get_user(cls, username)

        with open(cls.__SESSION_FILE_PATH, "w") as s:
            data = json.dumps({"id": user["id"], "user": username, "logged_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}, separators=(',', ':'))
            s.write(data)

    def __get_user(cls, username):

        user_data = get_file_data(cls.__USERS_FILE_PATH)
        current_user = [u for u in user_data if u["username"] == username]
        if len(current_user) > 0:
            return current_user[0]
        return None


class UserAlreadyLoggedError(Exception):

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)





