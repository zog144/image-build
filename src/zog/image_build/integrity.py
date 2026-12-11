"""Explicit filesystem-content policy; source/recipe/record identities stay intact."""
from .errors import ImageBuildError

FULL = "full"
DEVELOPMENT = "development"
FINAL = "development-final-sha256"
POLICIES = (FULL, DEVELOPMENT, FINAL)

def policy(value=FULL):
    if value not in POLICIES:
        raise ImageBuildError("unsupported filesystem integrity policy: "+str(value))
    return value

def from_inputs(inputs):
    return policy(inputs.get("integrity_policy", FULL))

def metadata_rows(rows):
    return [{k:v for k,v in row.items() if k!="sha256"} for row in rows]

def validate_rows(rows, *, hashes):
    import re
    if not isinstance(rows,list):
        raise ImageBuildError("invalid filesystem inventory")
    for row in rows:
        if not isinstance(row,dict):
            raise ImageBuildError("invalid filesystem inventory row")
        if row.get("kind")=="file":
            if hashes:
                if not isinstance(row.get("sha256"),str) or not re.fullmatch("[0-9a-f]{64}",row["sha256"]):
                    raise ImageBuildError("required filesystem digest absent or invalid")
            elif "sha256" in row:
                raise ImageBuildError("metadata-only inventory contains content digest")
        elif "sha256" in row:
            raise ImageBuildError("non-file inventory contains content digest")

def describe(value):
    value=policy(value)
    return {"policy":value,
            "inventory_scope":"publication-sha256-capture" if value==FINAL else
                "metadata-only" if value==DEVELOPMENT else "full",
            "subsequent_content_verification":value==FULL}

def tree(root, value=FULL):
    from .filesystem import inventory
    return inventory(root) if policy(value)==FULL else inventory(root,content_hashes=False)

def matches(root, rows, value=FULL, *, captured=False):
    """Never infer a downgrade from missing digests; caller supplies frozen policy."""
    value=policy(value)
    validate_rows(rows,hashes=value==FULL or (value==FINAL and captured))
    actual=tree(root,value)
    return actual==(rows if value==FULL else metadata_rows(rows))
