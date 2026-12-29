"""A pytest plugin: does a class use a name its base class already uses for something else?

A skill builds on a class from another package (TeacherSkill, OVOSSkill …). When that package gets a new
method with a name the skill already had, the skill's own method is called in its place, with arguments it
does not know. Nothing says so until somebody hits it. This looks at every class of the repo the tests have
loaded and fails the run for:

- a private method (_name) whose arguments are not named as the base class's: the same name by accident
- any method that cannot take the arguments the base class's needs, or needs more than it is given

    PYTHONPATH=tools/family_names pytest -p family_names tests

An override that is meant has the base class's argument names, so it passes.
"""
import inspect
import os
import sys

ANY = (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)


def _function(value):
    value = getattr(value, "__func__", value)
    return value if inspect.isfunction(value) else None


def _arguments(function, static):
    """(all positional arguments' names, how many of them are needed, takes any)"""
    ps = list(inspect.signature(function).parameters.values())
    ps = ps if static else ps[1:]
    pos = [p for p in ps if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    return ([p.name.lstrip("_") for p in pos], sum(p.default is p.empty for p in pos), any(p.kind in ANY for p in ps))


def clash(name, own, base):
    """Why own cannot stand in for base, or None."""
    mine, theirs = _function(own), _function(base)
    if not mine or not theirs:
        return None
    names, needs, free = _arguments(mine, isinstance(own, staticmethod))
    base_names, base_needs, base_free = _arguments(theirs, isinstance(base, staticmethod))
    if not free and len(names) < base_needs:
        return f"takes {len(names)} argument(s), the base class's needs {base_needs}"
    if not base_free and needs > len(base_names):
        return f"needs {needs} argument(s), the base class's takes {len(base_names)}"
    if name.startswith("_") and not free and not base_free:
        n = max(needs, base_needs)
        if names[:n] != base_names[:n]:
            return f"has the arguments ({', '.join(names)}), the base class's has ({', '.join(base_names)})"
    return None


def _file(cls):
    return os.path.realpath(getattr(sys.modules.get(cls.__module__), "__file__", None) or os.sep)


def classes(root):
    """The repo's own classes among what is loaded, not the tests'."""
    seen = set()
    for module in list(sys.modules.values()):
        for cls in list(vars(module).values()) if hasattr(module, "__dict__") else ():
            if not isinstance(cls, type) or cls in seen:
                continue
            seen.add(cls)
            path = os.path.relpath(_file(cls), root).split(os.sep)
            if path[0] not in ("..", "test", "tests") and "site-packages" not in path:
                yield cls


def clashes(root):
    root = os.path.realpath(root)
    found = set()
    for cls in classes(root):
        for name, own in list(vars(cls).items()):
            if name.startswith("__"):
                continue
            for base in cls.__mro__[1:]:
                if name not in vars(base):
                    continue
                if not _file(base).startswith(root + os.sep) or "site-packages" in _file(base):
                    why = clash(name, own, vars(base)[name])
                    if why:
                        found.add(f"{cls.__name__}.{name} {why} ({base.__module__}.{base.__name__})")
                break
    return sorted(found)


def pytest_sessionfinish(session, exitstatus):
    session.config._family_names = found = clashes(str(session.config.invocation_params.dir))
    if found and exitstatus == 0:
        session.exitstatus = 1


def pytest_terminal_summary(terminalreporter, config):
    found = getattr(config, "_family_names", [])
    if found:
        terminalreporter.section("names the base class already uses")
        for line in found:
            terminalreporter.write_line("NAME " + line)
