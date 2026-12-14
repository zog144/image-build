"""Read-only conservative generation retention contract for reclamation owners.

Call under the Image-build Project lock and coordinate the controller/root
writer fence before deleting anything. This module never deletes a generation.
A retained verified import is pinned until a separately reviewed retirement
contract exists, including when no adopted descendant is active.
"""
import re
from pathlib import Path
from .errors import ImageBuildError
from .portable_generation import _json, _read, MAX_MANIFEST, MAX_ENVELOPE

ID = re.compile("[0-9a-f]{64}")


def _fail(message):
    raise ImageBuildError("generation retention: " + message)


def _generation(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        _fail("invalid retained generation identity")
    return value


def _present(path):
    return path.exists() or path.is_symlink()


def _directory(path):
    if path.is_symlink() or not path.is_dir() or path.resolve() != path.absolute():
        _fail("missing or redirected store: " + str(path))
    return path


def _read_record(path, limit):
    try:
        return _json(_read(path, limit))
    except (OSError, ValueError, TypeError) as error:
        _fail("unreadable retained record: " + str(path) + ": " + str(error))


def protected_generations(state):
    """Return a conservative set; malformed or unresolved custody fails closed.

    The source compiler root must be retained for the lifetime of its local
    receipt. Local predecessor graphs are immutable canonical evidence, not
    additional physical root copies. Also retain active and unfinished
    pipeline selections. Reclamation owners must union their own live runtime
    and grant/reference protections; absence here is NOT deletion permission.
    """
    base = Path(state).absolute() / "image-build"
    if not _present(base):
        return set()
    _directory(base)
    store = base / "generations"
    if _present(store):
        _directory(store)
    protected = set()
    verified_imports = set()
    imports = base / "imports"
    if _present(imports):
        for op in _directory(imports).iterdir():
            if op.name.startswith(".preparing-"):
                # Initial metadata scratch only: no accepted intent may
                # coexist here, but refuse reclamation while unresolved.
                _fail("unresolved import intent preparation")
            gen = _generation(op.name)
            _directory(op)
            intent = _read_record(op / "intent.json", MAX_ENVELOPE)
            if intent.get("generation") != gen or intent.get("kind") != "portable-generation-import-intent-v1":
                _fail("import intent identity differs")
            verified = op / "verified.json"
            if _present(verified):
                receipt = _read_record(verified, MAX_ENVELOPE)
                from .metadata import identity
                if (receipt.get("generation") != gen or receipt.get("intent") != identity(intent)
                        or receipt.get("transfer_id") != intent.get("transfer_id")):
                    _fail("verified import receipt differs")
                candidate, published = op / gen, store / gen
                if _present(candidate) == _present(published):
                    _fail("verified import custody unresolved")
                custody = _directory(published if _present(published) else candidate)
                if _read_record(custody / "import-receipt.json", MAX_ENVELOPE) != receipt:
                    _fail("import custody receipt differs")
                st = custody.lstat()
                root = _directory(custody / "root").lstat()
                if (receipt.get("directory_inode") != [st.st_dev, st.st_ino]
                        or receipt.get("root_inode") != [root.st_dev, root.st_ino]):
                    _fail("import custody inode differs")
                protected.add(gen)
                verified_imports.add(gen)
            elif _present(store / gen):
                _fail("published import lacks verified checkpoint")
    for name in ("active", "toolchain-active"):
        path = base / name
        if _present(path):
            if not path.is_symlink():
                _fail("active pointer is not a symlink")
            target = path.readlink()
            if len(target.parts) != 2 or target.parts[0] != "generations":
                _fail("invalid active generation pointer")
            gen = _generation(target.name)
            _directory(store / gen)
            protected.add(gen)
    pipelines = base / "pipelines"
    if _present(pipelines):
        for folder in _directory(pipelines).iterdir():
            _directory(folder)
            record = _read_record(folder / "pipeline.json", MAX_ENVELOPE)
            if record.get("pipeline_id") != folder.name:
                _fail("pipeline identity differs")
            if record.get("status") in ("prepared", "running", "pending") and not record.get("released"):
                selection = Path(record["selection"])
                gen = _generation(selection.name)
                if selection != store / gen:
                    _fail("unfinished pipeline selection outside store")
                _directory(selection)
                protected.add(gen)
    if _present(store):
        for folder in _directory(store).iterdir():
            gen = _generation(folder.name)
            _directory(folder)
            m = _read_record(folder / "manifest.json", MAX_MANIFEST)
            if m.get("generation") != gen:
                _fail("published generation identity differs")
            if _present(folder / "import-receipt.json") and gen not in verified_imports:
                _fail("import receipt lacks retention journal")
            if "compiler_lineage" in m.get("inputs", {}):
                # A v2 custody-only import's original historical root is on
                # another Host; do not infer a local physical dependency.
                if _present(folder / "import-receipt.json"):
                    if gen not in protected:
                        _fail("import receipt lacks retention journal")
                    continue
                origin = _generation(m["inputs"]["compiler_lineage"]["adopted_generation"])
                if origin not in verified_imports:
                    _fail("descendant has no retained imported ancestor")
                _directory(store / origin)
    return protected
