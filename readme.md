# Task Mg - Task Manager
#### Video Demo:  <https://youtu.be/OWIuuYeyzI8>
#### Description:
Task Mg is a CLI application that allows users to keep track of their work or personal projects, with task lists. The projects and tasks can evolve to different states until completion, and tasks can be detailed with free form text notes.

### Users
Most of the application's features require a logged in user session. It can be easily created, without any credentials, through the login command.

### Projects
Users can add projects (taskmg np "Project Name"), as well as view current projects list (taskmg projects). Each project can be marked as completed, and the user can then access the list of completed projects (taskmg projects -c). It is also possible to access projects by name (taskmg project "Project Name").

### Project Tasks
Inside the context of a given project (after selecting it, either by picking it from the project list or accessing by name), it is possible to manage the project's tasks. The command list displays all the current tasks in the form of a selectable list. It is possible to add new tasks through the command nt (nt [Task Name]). It is also possible to delete the project (del).

### Task status
By accessing each task, it can be set to different states: standby, backlog, ongoing, or comp (completed). Each of these are commands that can be run inside the task's context to update the status. The standby status is the only one that requires a parameter representing the reason why the task is on hold. The task list can be filtered with additional parameters, to only include ongoing or completed tasks. The default status for a task is backlog, tasks under other statuses will display the current status after their name.

### Task Details
Still in the task's context, it is possible to register notes in free-form text, through the command notes. After running the command a prompt that supports multiline text is displayed, and after inserting the desired text, enter saves the notes. They can be accessed and modified at any time through the notes command.

There is also a command (details) to display the task's name, creation date and notes in a user friendly table. To exit the task's context and return to project's context the user can run commands back or exit. Command quit will exit the program altogether.

### Available Commands
#### Users
- taskmg login [username]: Logs a user in. If the user doesn't exist, it automatically creates it.
- taskmg logout: It logs the currently logged user out.
- taskmg -h: Displays instructions for the application commands.
#### Projects
- taskmg projects: Lists the active projects.
- taskmg projects -c: Lists the completed projects.
- taskmg project [project name]: Accesses a specific project's context by name.
- taskmg np [project name]: Creates a new project.
#### Project's Context
- nt [task name]: Creates a new task for the project.
- list: Lists all the project's active tasks.
- list -o: Lists project's ongoing tasks.
- list -c: Lists project's completed tasks.
- comp: Marks project as completed.
- del: Deletes the current project.
- help: Displays instructions for the application commands.
- exit / CTRL+D: Exits the application.
#### Task's Context
- details: It displays the task's details in table form.
- notes: It accesses the task's notes, and allows editing them.
- ongoing: Marks task as ongoing.
- backlog: Reverts task's status to backlog (original status).
- standby [reason]: Marks task's status as standby.
- comp: Marks task as completed.
- del: Deletes current task.
- help: Displays instructions for the application commands.
- back / exit / CTRL+D: Returns to the project's context.
- quit: Exits the application.


### Source Files
- *project.py* - The app's entry point. It handles the parser for the initial project commands and their logic.
- *test_project.py* - A pytest file to test the logic included on project.py
- *requirements.txt* - The dependencies to be installed along with the project. They can be installed through command "pip install -r requirements.txt".
- *pyproject.toml* - File responsible for installation of the taskmg command.
#### core Folder
- *core.py* - Handles the user logic, with class User
- *dal.py* - Establishes the connection with the data repositories, making the saving and retrieval of records abstract and allowing for a change of database implementation. Currently it stores data in local json files.
- *entities.py* - Handles logic of projects and tasks through classes Project and Task, with all the methods for the record interaction.
- *shell.py* - Handles command line logic for project and tasks menus interactivity.
#### data folder
- *projects.json* - Stores project data in json format.
- *session.json* - Stores the data for the session and keeping track of the currently logged user.
- *tasks.json* - Stores task data in json format.
- *users.json* - Stores user data in json   format.

### Technology Stack
The app is built with the standard Python 3 library, using argparse and cmd to handle CLI arguments and shell menus.
JSON is used as the format for data persistence.
Extra Python libraries are listed at the Dependencies section.

### Dependencies
The dependencies that require installing are listed at requirements.txt:

*simple-term-menu* - The package is responsible for menu interaction throughout the application.
*rich* - This library implements text formatting.
*pytest* - Library used to implement unit testing.
*prompt_toolkit* - Library used to handle text interactivity inside the command line context.

### Database / Data persistence
The data is kept locally through the use of json files, described at Source Files.

### Installation
It is possible to install the application through "pip install ." to access it with the command taskmg.

### Improvements
User logic: a possible improvement would be defining user credentials, upgrading app's security in authentication, and making user data persistable through different installations and devices.
Menu compatibility: the app's menus are compatible with Linux and MacOS terminals. Add-ons to make it available for Windows users are a next step improvement.
