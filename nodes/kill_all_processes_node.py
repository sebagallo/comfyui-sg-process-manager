from ..process_manager import ProcessManager
from comfy.comfy_types.node_typing import IO

class KillAllProcessesNode:
    """
    ComfyUI node to kill all managed processes.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
            }
        }

    RETURN_TYPES = (IO.ANY, "BOOLEAN", "STRING")
    RETURN_NAMES = ("trigger", "success", "status")

    FUNCTION = "kill_all_processes"
    CATEGORY = "Process Management"

    def kill_all_processes(self, trigger):
        """
        Kill all managed processes.
        """
        success, message = ProcessManager.kill_all_processes()
        return (trigger, success, message)
