from .process_manager import ProcessManager
from .nodes.start_process_node import StartProcessNode
from .nodes.kill_process_node import KillProcessNode
from .nodes.list_processes_node import ListProcessesNode
from .nodes.kill_all_processes_node import KillAllProcessesNode

NODE_CLASS_MAPPINGS = {
    "StartProcess": StartProcessNode,
    "KillProcess": KillProcessNode,
    "ListProcesses": ListProcessesNode,
    "KillAllProcesses": KillAllProcessesNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "StartProcess": "Start Process",
    "KillProcess": "Kill Process",
    "ListProcesses": "List Processes",
    "KillAllProcesses": "Kill All Processes",
}
