import cmd
import sys
import math
import argparse
import shlex
from core.core import User
from core.entities import Task, Project
from simple_term_menu import TerminalMenu
from prompt_toolkit import prompt
from prompt_toolkit.key_binding import KeyBindings
from rich.console import Console
from rich.table import Table

# Prepare prompt toolkit keys
bindings = KeyBindings()

# Newline


@bindings.add("c-j")  # Ctrl+J
@bindings.add("c-n")  # Ctrl+N
def _(event):
    event.current_buffer.insert_text("\n")

# Submit


@bindings.add("enter", eager=True)
def _(event):
    event.current_buffer.validate_and_handle()  # submit on plain Enter

# Exit edition


@bindings.add("escape")
def _(event):
    event.app.exit(result=None)  # signal cancellation


class ProjectShell(cmd.Cmd):

    def __init__(self, user_data, project_name: str):
        super().__init__()
        self.project = project_name
        self.user = user_data
        self.prompt = self.project + "/ $ "
        # self.new_task_parser = argparse.ArgumentParser(prog="nt")
        # self.new_task_parser.add_argument("task_name", nargs="+")

    def do_exit(self, _):
        """Exits the program. Usage: exit"""
        print()
        return True

    def do_EOF(self, _):
        """Exit the program. Usage: CTRL + D"""
        print()
        return True

    # Handle task creation
    def do_nt(self, line):
        """Create a new task. Usage: nt <task name>
        Everything typed after 'nt' is treated as the task name."""

        new_task = Task.create(line.strip(), self.user.id, self.project)
        if new_task:
            print("Task was created!")
        else:
            print("Task already exists!")

    def do_comp(self, _):
        """Mark current project as completed. Usage: comp
        The project will not show on taskmg projects main list, unless -c flag is used."""
        result = Project.mark_complete(self.project)
        if result:
            print("Project marked as complete!")
        else:
            print("Error updating project")

    def do_del(self, _):
        """Delete project from database. Usage: del
        This action cannot be undone"""
        result = Project.delete(self.project)
        if result:
            print("Project deleted!")
            return True
        else:
            print("Error deleting project")

    # List all the existing tasks
    def do_list(self, line):
        """Lists all the (uncompleted) tasks associated with the project. Usage: list
        Use -o to display only ongoing tasks or -c to display only completed tasks"""
        parser = argparse.ArgumentParser(prog="list")
        group = parser.add_mutually_exclusive_group()
        group.add_argument("-o", "--ongoing",
                           action="store_true", help="Display current tasks")
        group.add_argument("-c", "--comp", action="store_true",
                           help="Display completed tasks")

        args = parser.parse_args(shlex.split(line))

        tasks = Task.get_all(self.user.id, self.project,
                             args.ongoing, args.comp)
        if str(len(tasks)) == "0":
            if args.ongoing:
                print("Project has no ongoing tasks.")
            elif args.comp:
                print("Project has no completed tasks.")
            else:
                print("Project has no tasks. Try adding one!")
            return
        else:
            options = [
                f"[{str(i+1).zfill(len(str(len(tasks))))}] "
                + t["taskname"]
                + (
                    " -> Ongoing"
                    if t["status"] == "ongoing"
                    else ""
                )
                + (
                    " -> Stand By: " + t["standby_reason"]
                    if t["status"] == "standby"
                    else ""
                )
                for i, t in enumerate(tasks)
            ]
            page_size = 7
            max_page = math.ceil(len(options) / page_size)
            current_page = 0

            # Infinite loop to allow for pagination/navigation
            while True:
                page_start_index = page_size*current_page
                current_options = options[page_start_index:page_start_index+page_size]
                # Instantiate Simple Term Menu (from simple-term-menu documentation)
                title = "Choose a Task"
                if args.comp:
                    title = title + " - Completed"
                elif args.ongoing:
                    title = title + " - Ongoing"
                terminal_menu = TerminalMenu(
                    current_options,
                    title= title,
                    accept_keys=("enter", "n", "p"),
                    status_bar=f"Use n (next) and p (previous) keys to change pages",
                )

                menu_entry_index = terminal_menu.show()
                chosen_key = terminal_menu.chosen_accept_key
                if chosen_key == "n":
                    if current_page < max_page - 1:
                        current_page += 1
                elif chosen_key == "p":
                    if current_page > 0:
                        current_page -= 1
                else:
                    if menu_entry_index is not None:
                        user = User.get_session_user()
                        # Initializes prompt loop for the selected task
                        print("Task's context. Type help for further commands")
                        TaskShell(user, self.project,
                                  current_options[menu_entry_index]).cmdloop()
                    break


class TaskShell(cmd.Cmd):

    def __init__(self, user_data, project_name: str, task_name: str):
        super().__init__()
        self.taskname = task_name[task_name.find("]")+2:]
        task = Task.get_by_name(self.taskname, project_name, user_data.id)
        self.project = project_name
        self.user = user_data
        self.notes = task["notes"]
        self.created_date = task["created_date"]
        self.prompt = project_name + " -> " + \
            task_name[task_name.find("]")+2:] + "/ $ "

        # self.delete_task_parser = argparse.ArgumentParser(prog="del")

    def do_quit(self, _):
        """Exits the program. Usage: quit"""
        print()
        sys.exit(0)

    def do_exit(self, _):
        """Returns to the project context. Usage: exit"""
        print()
        return True

    def do_back(self, _):
        """Returns to the project context. Usage: back"""
        print()
        return True

    def do_EOF(self, _):
        """Returns to the project context. Usage: CTRL + D"""
        print()
        return True

    def do_comp(self, _):
        """Mark current task as completed. Usage: comp
        The task will not show on the tasks main list, unless -c flag is used."""

        result = Task.update_status("complete", self.taskname, self.project)
        if result:
            print("Task marked as complete!")
        else:
            print("Error updating task")

    def do_ongoing(self, _):
        """Marks task as ongoing. Usage: ongoing
        This information will be highlighted on the tasks list"""
        result = Task.update_status("ongoing", self.taskname, self.project)
        if result:
            print("Task marked as ongoing!")
        else:
            print("Error updating task")

    def do_backlog(self, _):
        """Marks task as backlog. Usage: backlog"""
        result = Task.update_status("backlog", self.taskname, self.project)
        if result:
            print("Task marked as Backlog!")
        else:
            print("Error updating task")

    def do_standby(self, line):
        """Marks task as standby. Usage: standby reason
        This information will be highlighted on the tasks list"""
        reason = line.strip()
        if reason == "":
            print("Reason for Stand By required. usage: standby reason-for-standby")
            return
        result = Task.update_status(
            "standby", self.taskname, self.project, reason)
        if result:
            print("Task marked as Stand By!")
        else:
            print("Error updating task")

    def do_del(self, _):
        """Delete task from database. Usage: del
        This action cannot be undone"""
        result = Task.delete(self.taskname, self.project)
        if result:
            print("Task deleted!")
            return True
        else:
            print("Error deleting task")

    def do_notes(self, _):
        """Displays the task's descriptive notes for edition. Usage: notes
        Any change made to this multiline content will be commited to the database after submission/enter"""

        print(f"Task's notes: (CTRL+J for new line)")
        notes = prompt("", default=self.notes,
                       multiline=True, key_bindings=bindings)
        result = Task.update_notes(notes, self.taskname, self.project)

        if result:
            self.notes = notes
            print("Task updated!")
        else:
            print("Error updating task")

    def do_details(self, _):
        """Displays the task's details. Usage: details"""

        console = Console()
        table = Table(title="Task Info")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Name", self.taskname)
        table.add_row("Created At", self.created_date)
        table.add_row("Notes", self.notes)

        console.print(table)
