# Labels that tell Claude what kind of tool each one is
from mcp_types import ToolAnnotations

# only looks, changes nothing
READ_ONLY = ToolAnnotations(read_only_hint=True)

# adds something new, removes nothing
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False)

# changes or removes something that already exists
DESTRUCTIVE = ToolAnnotations(read_only_hint=False, destructive_hint=True)
