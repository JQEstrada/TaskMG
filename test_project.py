from project import zero_pad, strip_menu_counter, filter_projects

def test_zero_pad():
    assert zero_pad("3", 2) == "03"
    assert zero_pad("16", 2) == "16"
    assert zero_pad("24", 5) == "00024"


def test_strip_menu_counter():
    assert strip_menu_counter("[01] First Project") == "First Project"
    assert strip_menu_counter("First Project") == "First Project"
    assert strip_menu_counter("[02] Second Project") == "Second Project"


def test_filter_projects():
    project_list = [{"iscompleted": "true"}, {"iscompleted": "false"}, {"iscompleted": "true"}]
    assert filter_projects(project_list) == [{"iscompleted": "false"}]
    assert filter_projects(project_list, True) == [{"iscompleted": "true"}, {"iscompleted": "true"}]
