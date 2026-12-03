from dataclasses import dataclass
from datetime import date
from drafter import *


# A record for one assignment.
@dataclass
class Assignment:
    title: str
    subject: str
    due_date: str
    completed: bool


# A record for one study goal.
@dataclass
class StudyGoal:
    description: str
    subject: str
    completed: bool


# Website data. Every field is used by the website.
@dataclass
class State:
    assignments: list[Assignment]
    study_goals: list[StudyGoal]
    selected_subject: str
    message: str
    show_completed: bool


# HOME PAGE
@route
def index(state: State) -> Page:
    """Show the home page and the main website links."""
    return Page(state, [
        Header("My Study Planner"),
        "Welcome to your personal study planner!",
        "\nStay organized, track assignments, and reach your goals.",
        "\n\n" + state.message,
        Button("View Assignments", "assignments"),
        Button("Add Assignment", "add_assignment"),
        Button("Study Goals", "goals"),
        Button("Add Study Goal", "add_goal"),
        Button("View Progress", "progress"),
        "\n\nUse this website to stay on top of your schoolwork!"
    ])


# SAVE NAME ROUTE
@route
def save_name(state: State, student_name: str) -> Page:
    """Save the student's name and return to the home page."""
    state.student_name = student_name.strip()
    if state.student_name == "":
        state.message = "Your name was cleared."
    else:
        state.message = "Your name was saved."
    return index(state)


# VIEW ASSIGNMENTS PAGE
@route
def assignments(state: State) -> Page:
    """Display assignments using the selected subject and completion filters."""
    content = [
        Header("My Assignments"),
        state.message,
        "\nFilter by subject:",
        SelectBox(
            "subject",
            ["All", "Math", "Science", "English", "History",
             "Programming", "Other"],
            state.selected_subject
        ),
        "\nShow completed assignments:",
        CheckBox("show_completed", state.show_completed),
        Button("Apply Filters", "filter_assignments"),
        "\n"
    ]

    today = date.today().isoformat()
    found = False

    for index, assignment in enumerate(state.assignments):
        subject_matches = (
            state.selected_subject == "All"
            or assignment.subject == state.selected_subject
        )
        completion_matches = (
            state.show_completed or not assignment.completed
        )

        if subject_matches and completion_matches:
            found = True
            content.append(Header(assignment.title, level=3))
            content.append("Subject: " + assignment.subject)
            content.append("\nDue date: " + assignment.due_date)

            if assignment.completed:
                content.append("\nStatus: Completed")
            elif assignment.due_date < today:
                content.append("\nStatus: Overdue")
            else:
                content.append("\nStatus: In progress")

            content.append("\n")
            content.append(Button(
                "Change Completion Status",
                "toggle_assignment",
                arguments={"assignment_index": index}
            ))
            content.append("\n\n")

    if not found:
        content.append("No assignments match these filters.")

    content.extend([
        "\n",
        Button("Add Assignment", "add_assignment"),
        Button("Home", "index")
    ])
    return Page(state, content)


# ADD ASSIGNMENT PAGE
@route
def add_assignment(state: State) -> Page:
    """Display the form for creating an assignment."""
    return Page(state, [
        Header("Add a New Assignment"),
        "Enter the assignment information below.",
        "\nAssignment title:",
        TextBox("title"),
        "\nSubject:",
        SelectBox(
            "subject",
            ["Math", "Science", "English", "History",
             "Programming", "Other"]
        ),
        "\nDue date:",
        TextBox("due_date", "", kind="date"),
        "\nAlready completed?",
        CheckBox("completed"),
        "\n",
        Button("Save Assignment", "save_assignment"),
        Button("Back to Assignments", "assignments"),
        Button("Home", "index")
    ])


# SAVE ASSIGNMENT ROUTE
@route
def save_assignment(state: State, title: str, subject: str,
                    due_date: str, completed: bool) -> Page:
    """Validate and save a new assignment."""
    if title.strip() == "":
        state.message = "Please enter an assignment title."
        return add_assignment(state)
    elif due_date == "":
        state.message = "Please select a due date."
        return add_assignment(state)
    else:
        state.assignments.append(Assignment(
            title.strip(), subject, due_date, completed
        ))
        state.message = "Your assignment was added successfully!"
        return assignments(state)


# CHANGE ASSIGNMENT COMPLETION
@route
def toggle_assignment(state: State, assignment_index: int) -> Page:
    """Switch an assignment between completed and incomplete."""
    if 0 <= assignment_index < len(state.assignments):
        assignment = state.assignments[assignment_index]
        assignment.completed = not assignment.completed
        state.message = "Assignment status updated!"
    else:
        state.message = "That assignment could not be found."
    return assignments(state)


# FILTER ASSIGNMENTS
@route
def filter_assignments(state: State, subject: str,
                       show_completed: bool) -> Page:
    """Save the selected assignment filters."""
    state.selected_subject = subject
    state.show_completed = show_completed
    state.message = "Assignment filters updated."
    return assignments(state)


# STUDY GOALS PAGE
@route
def goals(state: State) -> Page:
    """Display all study goals and their completion statuses."""
    content = [
        Header("My Study Goals"),
        state.message,
        "\nHere are your current study goals:\n"
    ]

    if len(state.study_goals) == 0:
        content.append("You have not added any study goals yet.")

    for index, goal in enumerate(state.study_goals):
        content.append(Header(goal.description, level=3))
        content.append("Subject: " + goal.subject)

        if goal.completed:
            content.append("\nStatus: Completed")
        else:
            content.append("\nStatus: In progress")

        content.append("\n")
        content.append(Button(
            "Change Goal Status",
            "toggle_goal",
            arguments={"goal_index": index}
        ))
        content.append("\n\n")

    content.extend([
        Button("Add Study Goal", "add_goal"),
        Button("View Progress", "progress"),
        Button("Home", "index")
    ])
    return Page(state, content)


# ADD STUDY GOAL PAGE
@route
def add_goal(state: State) -> Page:
    """Display the form for creating a study goal."""
    return Page(state, [
        Header("Create a Study Goal"),
        "What would you like to accomplish?",
        "\nStudy goal:",
        TextArea("description", "", rows=4),
        "\nChoose a subject:",
        SelectBox(
            "subject",
            ["Math", "Science", "English", "History",
             "Programming", "Other"]
        ),
        "\n",
        Button("Save Goal", "save_goal"),
        Button("View Goals", "goals"),
        Button("Home", "index")
    ])


# SAVE STUDY GOAL ROUTE
@route
def save_goal(state: State, description: str, subject: str) -> Page:
    """Validate and save a new study goal."""
    if description.strip() == "":
        state.message = "Please enter a study goal."
        return add_goal(state)
    else:
        state.study_goals.append(StudyGoal(
            description.strip(), subject, False
        ))
        state.message = "Your study goal was saved!"
        return goals(state)


# CHANGE STUDY GOAL COMPLETION
@route
def toggle_goal(state: State, goal_index: int) -> Page:
    """Switch a study goal between completed and incomplete."""
    if 0 <= goal_index < len(state.study_goals):
        goal = state.study_goals[goal_index]
        goal.completed = not goal.completed
        state.message = "Study goal status updated!"
    else:
        state.message = "That study goal could not be found."
    return goals(state)


# PROGRESS PAGE
@route
def progress(state: State) -> Page:
    """Calculate and display assignment and study-goal progress."""
    completed_assignments = 0
    completed_goals = 0

    for assignment in state.assignments:
        if assignment.completed:
            completed_assignments += 1

    for goal in state.study_goals:
        if goal.completed:
            completed_goals += 1

    total_assignments = len(state.assignments)
    total_goals = len(state.study_goals)

    content = [
        Header("My Progress"),
        "Track how much you have accomplished!",
        Header("Assignment Progress", level=2),
        "Completed assignments: " + str(completed_assignments),
        "\nTotal assignments: " + str(total_assignments),
        "\n"
    ]

    if total_assignments > 0:
        percentage = (
            completed_assignments / total_assignments
        ) * 100
        content.append(
            "Assignment completion: " + str(round(percentage, 1)) + "%"
        )
    else:
        content.append("You have not added any assignments yet.")

    content.extend([
        "\n",
        Header("Study Goal Progress", level=2),
        "Completed goals: " + str(completed_goals),
        "\nTotal study goals: " + str(total_goals),
        "\n"
    ])

    if total_goals > 0:
        goal_percentage = (completed_goals / total_goals) * 100
        content.append(
            "Goal completion: " + str(round(goal_percentage, 1)) + "%"
        )
    else:
        content.append("You have not added any study goals yet.")

    content.extend([
        "\n",
        Button("View Assignments", "assignments"),
        Button("View Study Goals", "goals"),
        Button("Home", "index")
    ])
    return Page(state, content)


# UNIT TESTS
# These tests use a separate State object so the website's starting data
# remains empty. Each route that can be directly tested is exercised here.
def test_routes() -> None:
    """Run basic unit tests for the website's routes and state changes."""
    test_state = State(
        [],
        [],
        "All",
        "Test message",
        False
    )

    # Test routes that display pages.
    assert isinstance(index(test_state), Page)
    assert isinstance(assignments(test_state), Page)
    assert isinstance(add_assignment(test_state), Page)
    assert isinstance(goals(test_state), Page)
    assert isinstance(add_goal(test_state), Page)
    assert isinstance(progress(test_state), Page)

    # Test adding an assignment.
    save_assignment(
        test_state, "Practice problems", "Math", "2099-01-01", False
    )
    assert len(test_state.assignments) == 1
    assert test_state.assignments[0].title == "Practice problems"

    # Test assignment filtering and completion.
    filter_assignments(test_state, "Math", True)
    assert test_state.selected_subject == "Math"
    assert test_state.show_completed is True
    toggle_assignment(test_state, 0)
    assert test_state.assignments[0].completed is True

    # Test adding and completing a study goal.
    save_goal(test_state, "Review chapter one", "Science")
    assert len(test_state.study_goals) == 1
    toggle_goal(test_state, 0)
    assert test_state.study_goals[0].completed is True


# Run the tests before starting the website.
test_routes()


# START THE WEBSITE
start_server(
    State(
        [],
        [],
        "All",
        "Welcome! Start by adding an assignment.",
        False
    ),
    site_title="My Study Planner"
)
