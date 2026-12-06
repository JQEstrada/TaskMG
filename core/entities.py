from core.dal import create_entity_if_not_exists, get_file_data, update_entity, delete_record
from core.core import User

class Project:

    __PROJECTS_FILE_PATH = "./data/projects.json"

    def __init__(self, name):
        self._name = name
        self._is_complete = false

    @property
    def name(self):
        return self._name

    def is_complete(self):
        return self._is_complete

    @classmethod
    def create(cls, project_name):
        current_user = User.get_session_user()
        return create_entity_if_not_exists(get_file_data(cls.__PROJECTS_FILE_PATH), {"projectname": project_name, "iscompleted": "false"}, cls.__PROJECTS_FILE_PATH, current_user.id, "projectname")

    @classmethod
    def delete(cls, name):
        current_user = User.get_session_user()
        project = cls.get_by_name(name, current_user.id)
        return delete_record(get_file_data(cls.__PROJECTS_FILE_PATH), project, cls.__PROJECTS_FILE_PATH)

    @classmethod
    def mark_complete(cls, name):
        current_user = User.get_session_user()
        project = cls.get_by_name(name, current_user.id)
        project["iscompleted"] = "true"
        return update_entity(get_file_data(cls.__PROJECTS_FILE_PATH), project, cls.__PROJECTS_FILE_PATH)

    @classmethod
    def get_all(cls, user_id=0):
        return get_file_data(cls.__PROJECTS_FILE_PATH, user_id)


    @classmethod
    def get_by_name(cls, name, user_id=0):
        projects = get_file_data(cls.__PROJECTS_FILE_PATH, user_id)
        project = next((proj for proj in projects if proj["projectname"] == name), None)
        return project


class Task:

    __TASKS_FILE_PATH = "./data/tasks.json"

    def __init__(self, name):
        self._name = name

    @property
    def name(self):
        return self._name

    @classmethod
    def create(cls, task_name, user_id, project_name, notes=""):
        # Task Status: one of four values: backlog, ongoing, completed, standby
        key_value_pairs = {"taskname": task_name, "projectname": project_name, "notes": notes, "status": "backlog"}
        return create_entity_if_not_exists(get_file_data(cls.__TASKS_FILE_PATH), key_value_pairs, cls.__TASKS_FILE_PATH, user_id, "taskname")

    @classmethod
    def get_all(cls, user_id=0, project_name="", is_ongoing=False, is_completed=False):
        tasks = get_file_data(cls.__TASKS_FILE_PATH, user_id, project_name)
        if is_ongoing:
            tasks = [t for t in tasks if t["status"] == "ongoing"]
        elif is_completed:
            tasks = [t for t in tasks if t["status"] == "complete"]
        else:
            tasks = [t for t in tasks if t["status"] != "complete"]

        return tasks

    @classmethod
    def update_status(cls, new_status, name, projectname, detail=""):
        current_user = User.get_session_user()
        task = cls.get_by_name(name, projectname, current_user.id)
        task["status"] = new_status
        if new_status == "standby":
            task["standby_reason"] = detail
        return update_entity(get_file_data(cls.__TASKS_FILE_PATH), task, cls.__TASKS_FILE_PATH)

    @classmethod
    def get_by_name(cls, name, projectname, userid=0):
        if " -> Ongoing" in name:
            name = name[0:name.find(" -> Ongoing")]
        tasks = get_file_data(cls.__TASKS_FILE_PATH, userid, projectname)
        task = next((t for t in tasks if t["projectname"] == projectname and t["taskname"] == name), None)
        return task

    @classmethod
    def delete(cls, name, projectname):
        current_user = User.get_session_user()
        task = cls.get_by_name(name, projectname, current_user.id)
        return delete_record(get_file_data(cls.__TASKS_FILE_PATH), task, cls.__TASKS_FILE_PATH)

    @classmethod
    def update_notes(cls, new_notes, name, projectname):
        current_user = User.get_session_user()
        task = cls.get_by_name(name, projectname, current_user.id)
        task["notes"] = new_notes
        return update_entity(get_file_data(cls.__TASKS_FILE_PATH), task, cls.__TASKS_FILE_PATH)
