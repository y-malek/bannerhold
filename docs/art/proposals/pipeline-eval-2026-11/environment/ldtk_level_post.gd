@tool
# Gate 4 environment test: the LDtk importer's level post-import script. The importer saves each level as its own
# scene; nodes made by the entity post-import are only saved with it when the level root owns them.

func post_import(level: LDTKLevel) -> LDTKLevel:
	_own(level, level)
	return level

func _own(node: Node, root: Node) -> void:
	for c in node.get_children():
		if c.owner != root:
			c.owner = root
		_own(c, root)
