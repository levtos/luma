"""The domain core stays pure and keeps the dependency direction (design D1, §3.2)."""

import ast
import sys
from collections.abc import Iterator
from pathlib import Path

PACKAGE = Path(__file__).parents[2] / "src" / "kaleido_luma"
ALLOWED = sys.stdlib_module_names | {"kaleido_sdk", "kaleido_luma"}
# Anything that reaches outside: I/O, processes, network, randomness, threads.
FORBIDDEN = {
    "asyncio",
    "http",
    "io",
    "multiprocessing",
    "os",
    "pathlib",
    "random",
    "secrets",
    "shutil",
    "socket",
    "sqlite3",
    "ssl",
    "subprocess",
    "tempfile",
    "threading",
    "time",
    "urllib",
    "uuid",
}
CLOCK_CALLS = {"now", "today", "utcnow", "time", "monotonic", "perf_counter"}
# Lower number = lower layer. A module may import only from its own or lower layers.
LAYERS = {
    "contracts": 0,
    "facts": 0,
    "observations": 0,
    "settings": 0,
    "state": 0,
    "quality": 0,
    "rules": 1,
    "design": 2,
    "execution": 3,
    "colouring": 3,  # picture colours on top of the finished rules
    "testmode": 3,  # colour test and simulation from the view
    "measuring": 3,  # a triggered run: it plans with design and reads execution
    "explain": 4,
    "__init__": 5,
}


def _modules() -> Iterator[tuple[str, ast.Module]]:
    for path in sorted(PACKAGE.rglob("*.py")):
        yield (
            path.relative_to(PACKAGE).parts[0].removesuffix(".py"),
            ast.parse(path.read_bytes()),
        )


def _imports(tree: ast.Module) -> Iterator[str]:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module
            if node.module == "kaleido_luma":
                yield from (f"kaleido_luma.{alias.name}" for alias in node.names)


def test_only_the_sdk_and_the_standard_library_are_imported() -> None:
    for name, tree in _modules():
        for module in _imports(tree):
            assert module.split(".")[0] in ALLOWED, (name, module)


def test_no_io_randomness_or_clock_in_the_core() -> None:
    for name, tree in _modules():
        for module in _imports(tree):
            assert module.split(".")[0] not in FORBIDDEN, (name, module)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                assert node.func.attr not in CLOCK_CALLS, (name, node.func.attr)
            assert not isinstance(node, ast.Global | ast.Nonlocal), name


def test_imports_point_only_towards_lower_layers() -> None:
    for name, tree in _modules():
        assert name in LAYERS, f"Add {name} to the layer table"
        for module in _imports(tree):
            parts = module.split(".")
            if parts[0] == "kaleido_luma" and len(parts) > 1:
                target = parts[1]
                assert LAYERS[target] <= LAYERS[name], (name, module)


def test_preparation_is_never_imported_by_evaluate() -> None:
    for name, tree in _modules():
        if name == "prepare":
            continue
        assert not any(".prepare" in module for module in _imports(tree)), name
