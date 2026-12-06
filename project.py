import argparse
import sys
import math
from core.core import User, UserAlreadyLoggedError
from core.shell import ProjectShell
from core.entities import Project
from simple_term_menu import TerminalMenu


def build_parser():
    parser = argparse.ArgumentParser(prog="TaskMg")
    subparsers = parser.add_subparsers(title="Sub Commands", dest="command")
    # Login Method
    parser_login = subparsers.add_parser("login", help="Start a user session")
    parser_login.add_argument("user", type=str)
    # Logout Method
    subparsers.add_parser("logout", help="End a user session")
    # PROJECTS
    # New Project
    parser_new_project = subparsers.add_parser("np", help="Create a new project")
    parser_new_project.add_argument("project_name", nargs="+")
    # List Projects
    parser_all_projects = subparsers.add_parser("projects", help="List all user's projects")
    parser_all_projects.add_argument('-c', '--comp', action='store_true')

    # Project dynamic context
    parser_view_project = subparsers.add_parser("project", help="Access a project's context")
    parser_view_project.add_argument("project_name", type=str)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    user = User.get_session_user()

    if args.command == "login":
        try:
            User.login(args.user)
        except UserAlreadyLoggedError as e:
            print(e)
    elif args.command == "logout":
        User.logout()
    else:
        # All other actions require logged in user
        if not user:
            print("User not logged in! Usage: taskmg login user-name")
            sys.exit(1)
        if args.command == "projects":
            # Get all projects from database
            projects = filter_projects(Project.get_all(user.id), args.comp)
            project_count = str(len(projects))
            if project_count == "0":
                print("User has not defined any (uncompleted) project. Try taskmg np project-name first!")
                sys.exit(1)

            # Format all project options for display
            options = [f"[{zero_pad(str(i+1), len(project_count))}] " + p["projectname"] for i, p in enumerate(projects)]
            page_size = 7
            max_page = math.ceil(len(options) / page_size)
            current_page = 0


            # Infinite loop to allow for pagination/navigation
            while True:
                page_start_index = page_size*current_page
                current_options = options[page_start_index:page_start_index+page_size]
                # Instantiate Simple Term Menu (from simple-term-menu documentation)
                terminal_menu = TerminalMenu(
                    current_options,
                    title="Choose a Project",
                    accept_keys=("enter", "n", "p"),
                    status_bar=f"Use n (next) and p (previous) keys to change pages"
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
                        go_to_project(user, strip_menu_counter(current_options[menu_entry_index]))
                    break

        elif args.command == "np":
            new_project = " ".join(args.project_name)
            project_created = Project.create(new_project)
            if project_created:
                print("Project added!")
            else:
                print("Project already exists!")

        elif args.command == "project":
            project = Project.get_by_name(args.project_name, user.id)
            if not project:
                print("Project does not exist! You can get existing projects by running 'taskmg projects'")
                sys.exit(1)

            go_to_project(user, project["projectname"])


        else:
            print("Program requires a command. Use -h for instructions. Sample usage: taskmg projects")


def go_to_project(user, projectname):
    # Initializes prompt loop for the selected project
    print("Type help for further commands")
    ProjectShell(user, projectname).cmdloop()


def strip_menu_counter(option):
    counter_pos = option.find("]")
    if counter_pos > -1:
        return option[option.find("]")+2:]
    else:
        return option

def zero_pad(number_str, total_char_count):
    left_pad = "0" * (total_char_count - len(number_str))
    return left_pad + number_str

def filter_projects(projects, completed=False):
    complete_filter = "true" if completed else "false"
    return [p for p in projects if p["iscompleted"] == complete_filter]


if __name__ == "__main__":
    main()
