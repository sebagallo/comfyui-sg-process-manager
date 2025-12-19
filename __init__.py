from .process_manager import ProcessManager
from .nodes.start_process_node import StartProcessNode
from .nodes.kill_process_node import KillProcessNode
from .nodes.list_processes_node import ListProcessesNode
from .nodes.kill_all_processes_node import KillAllProcessesNode
from .nodes.kill_process_by_pid_node import KillProcessByPidNode
from .nodes.kill_process_by_name_node import KillProcessByNameNode

NODE_CLASS_MAPPINGS = {
    "StartProcess": StartProcessNode,
    "KillProcess": KillProcessNode,
    "ListProcesses": ListProcessesNode,
    "KillAllProcesses": KillAllProcessesNode,
    "KillProcessByPid": KillProcessByPidNode,
    "KillProcessByName": KillProcessByNameNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "StartProcess": "Start Process",
    "KillProcess": "Kill Process",
    "ListProcesses": "List Processes",
    "KillAllProcesses": "Kill All Processes",
    "KillProcessByPid": "Kill Process by PID",
    "KillProcessByName": "Kill Process by Name",
}
