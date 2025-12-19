from ..process_manager import ProcessManager
from comfy.comfy_types.node_typing import IO

class ListProcessesNode:
    """
    ComfyUI node to list all managed process keys.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "trigger": (IO.ANY,),
            }
        }

    RETURN_TYPES = (IO.ANY, ["STRING"])
    RETURN_NAMES = ("trigger", "process_keys")

    FUNCTION = "list_processes"
    CATEGORY = "Process Management"

    def list_processes(self, trigger):
        """
        List all currently managed process keys.
        """
        keys = ProcessManager.get_process_keys()
        return (trigger, keys)
