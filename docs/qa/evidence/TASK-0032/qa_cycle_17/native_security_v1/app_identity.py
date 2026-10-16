def is_expected_desktop_app(value):
    """Pinned IApp.get_app_filename observed stem, not the launch-file path."""
    return type(value) is str and value == 'llmpda.sim'
